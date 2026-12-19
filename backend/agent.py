"""The recipe agent: turns the timed transcript of a cook talking into a Recipe."""

import json
from pathlib import Path

from botocore.config import Config
from pydantic import BaseModel, Field, model_validator
from strands import Agent
from strands.models import BedrockModel

from backend import config
from backend.segments import Segment

GLOSSARY = (Path(__file__).parent / "glossary.yaml").read_text(encoding="utf-8")

SYSTEM_PROMPT = f"""\
You listen to home cooks talking while they cook and write down a recipe that someone else can follow.

The transcript comes as timed lines, [start–end] words, with times in seconds. A machine wrote it from everyday
kitchen talk in Hindi, English or Kannada, often mixed. Expect misheard words, and use the dish and the glossary to
work out what was meant. If a cooking verb or amount looks like a bad transcription, ask the cook instead of guessing.
Keep original_words close to the transcript line, in Latin letters.

Steps
- Follow the order of the recording, with one action in each step.
- When the cook says the same thing twice, write it once.
- Leave out greetings, stories and advertising, but keep whatever they reveal about the cooking: how it should look,
  smell, sound or feel, how long it takes, what can go wrong.
- Point each step at the moment the cook says it, so that playing it back makes sense on its own.
- Keep each step between 2 and 8 seconds. Copy start_s and end_s from the transcript lines. If one action takes longer, pick the clearest 2 to 8 seconds of it.
- The instruction, original_words, cue, heat, time, and that 2 to 8 second window must be the same moment. If the clip would not make the instruction make sense, split the step.
- Keep a warning with the action it protects. If the cook later says not to stir for 40 to 50 seconds, write that before "fry until golden", even if she said golden first.
- Put a cue or heat on a step only if that window contains it. Oil that is still heating is not oil that is hot.

Amounts
- Cooks often measure "andaaz se", by feel. Never turn that into an exact quantity.
- Give an exact amount only when the cook said one.
- When the amount is vague, keep the cook's words and give a sensible range marked as an estimate.
- Words like jitna, thoda, thoda sa and thode se are vague. Do not add extra flour, water or salt the cook did not measure.
- When the cook gave no amount at all, leave it empty.
- Do not copy an amount from one ingredient onto another. If the cook said 1/2 tsp red chilli powder and later named Kashmiri chilli powder with no amount, leave the Kashmiri amount empty.
- Ask the cook about every vague or missing amount that could spoil the dish.

Glossary
{GLOSSARY}"""


class Ingredient(BaseModel):
    name: str = Field(description='In English, with the cook\'s word in brackets if it differs: "carrots (gajar)"')
    spoken_quantity: str | None = Field(
        description='The amount in the cook\'s own words, in Latin letters: "ek kilo", "thoda sa". Null if not said.'
    )
    estimate: str | None = Field(
        description='The amount in plain English. Exact if the cook was exact: "1 kg". A range if they were vague: '
        '"1 to 2 tbsp (estimate)". Null if the cook gave no amount.'
    )
    vague: bool = Field(description='True if the cook gave the amount by feel, like "thoda sa" or "andaaz se"')

    @model_validator(mode="after")
    def exact_amounts_were_said(self):
        if self.estimate and not self.spoken_quantity and not self.vague:
            raise ValueError("the cook gave no amount, so estimate must be null or vague must be true")
        hedges = ("estimate", " to ", "about", "around", "roughly")
        if self.vague and self.estimate and not any(hedge in self.estimate.lower() for hedge in hedges):
            raise ValueError("a vague amount needs a range marked as an estimate, not a single exact number")
        return self


class Step(BaseModel):
    n: int = Field(description="1, 2, 3 and so on")
    instruction: str = Field(description="One action in plain English, as an instruction a beginner can follow")
    original_words: str = Field(
        description="What the cook said for this step, in their own language but in Latin letters: "
        '"gajar ko ghee mein bhuno"'
    )
    cue: str | None = Field(
        description='How to know this step is done, by look, smell, sound or feel: "the ghee separates". It is shown '
        'after the words "Ready when". Null if the cook didn\'t say.'
    )
    time_hint: str | None = Field(description='How long it takes, only if the cook said so: "about 20 min". Else null.')
    heat: str | None = Field(description='"low", "medium" or "high", only if the cook said so. Else null.')
    vague_notes: list[str] = Field(
        description='A sentence for each vague amount used in this step, saying what it means here: "Thoda sa ghee is '
        'probably 1 to 2 tbsp for this much carrot (estimate)." Usually empty.'
    )
    start_s: float = Field(description="When the cook starts saying it: the start time of a transcript line")
    end_s: float = Field(
        description="When they finish: the end time of the same line, or of one soon after. Must be 2 to 8 seconds after start_s."
    )

    @model_validator(mode="after")
    def starts_before_it_ends(self):
        if self.start_s >= self.end_s:
            raise ValueError("start_s must be before end_s")
        if self.end_s - self.start_s > 8:
            raise ValueError("each step must last at most 8 seconds so its voice clip can cover the whole step")
        if self.end_s - self.start_s < 2:
            raise ValueError("each step must last at least 2 seconds so its voice clip can cover the whole step")
        return self


class WrittenRecipe(BaseModel):
    """The recipe the cook described."""

    title: str = Field(description="The name of the dish")
    servings: str | None = Field(description='Only if the cook said so: "4 people". Else null.')
    ingredients: list[Ingredient] = Field(min_length=1)
    steps: list[Step] = Field(min_length=1)
    questions_for_cook: list[str] = Field(description="Short questions about what is missing or unclear, for the cook to answer")

    @model_validator(mode="after")
    def steps_are_in_order(self):
        if [step.n for step in self.steps] != list(range(1, len(self.steps) + 1)):
            raise ValueError("steps must be numbered 1, 2, 3 and so on")
        starts = [step.start_s for step in self.steps]
        if starts != sorted(starts):
            raise ValueError("steps must follow the order of the recording, so start_s can't go backwards")
        return self


class Recipe(WrittenRecipe):
    language_mix: dict[str, float]  # from Transcribe, not from the model


def bedrock_model(model_id: str | None = None) -> BedrockModel:
    return BedrockModel(
        model_id=model_id or config.MODEL_ID,
        region_name=config.AWS_REGION,
        max_tokens=32_000,
        # It can think for a while before it sends the first word.
        boto_client_config=Config(read_timeout=300),
    )


ASK_PROMPT = """\
You answer questions about one cooking recording.

Use only the recipe and the transcript. Never invent an amount, time, or step the cook did not give.
If the cook was vague, keep their words and say the amount is an estimate.
If the recording does not answer the question, say so and suggest asking the cook.
Keep the answer short, in plain English. If the question is about one step, give that step number.
"""


class Answer(BaseModel):
    answer: str = Field(description="A short plain-English answer grounded in the recipe and transcript")
    step: int | None = Field(description="The step number the answer is about, or null")


def answer_question(question: str, recipe: dict, transcript: str = "", model=None) -> Answer:
    """Answer a question from the finished recipe and, when we have it, the timed transcript."""
    agent = Agent(
        model=model or bedrock_model(config.QA_MODEL_ID),
        system_prompt=ASK_PROMPT,
        callback_handler=None,
    )
    prompt = (
        f"Question: {question.strip()}\n\n"
        f"Recipe:\n{json.dumps(recipe, ensure_ascii=False, indent=2)}\n\n"
        f"Transcript:\n{transcript or '(no transcript, use the recipe and the cook words on each step)'}"
    )
    result = agent(prompt, structured_output_model=Answer, limits={"structured_output_attempts": 2})
    if result.structured_output is None:
        raise RuntimeError("The agent gave no answer")
    return result.structured_output


def write_recipe(segments: list[Segment], model=None) -> WrittenRecipe:
    """Ask the agent for the recipe.

    When its answer breaks one of the rules here, Strands sends the error back and the agent corrects itself.
    """
    starts = {round(segment.start_s, 1) for segment in segments}
    ends = {round(segment.end_s, 1) for segment in segments}

    class RecipeFromTranscript(WrittenRecipe):
        @model_validator(mode="after")
        def times_come_from_the_transcript(self):
            for step in self.steps:
                if step.start_s not in starts or step.end_s not in ends:
                    raise ValueError(f"step {step.n}: copy start_s and end_s from the transcript lines")
            return self

    agent = Agent(model=model or bedrock_model(), system_prompt=SYSTEM_PROMPT, callback_handler=None)
    transcript = "\n".join(str(segment) for segment in segments)
    result = agent(transcript, structured_output_model=RecipeFromTranscript, limits={"structured_output_attempts": 3})
    if result.structured_output is None:
        raise RuntimeError(f"The agent gave no valid recipe ({result.stop_reason})")
    return result.structured_output
