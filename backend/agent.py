"""Recipe schema, and the Strands agent that fills it in (Milestone 2)."""

from pydantic import BaseModel


class Ingredient(BaseModel):
    name: str  # "carrots (gajar)"
    spoken_quantity: str | None  # "ek kilo", "thoda sa"
    estimate: str | None  # "about 1 kg", "1 to 2 tbsp (estimate)"
    vague: bool


class Step(BaseModel):
    n: int
    instruction: str  # plain English, imperative, one action
    original_words: str  # what the cook actually said
    cue: str | None  # how to know it's done: look, smell, sound, texture
    time_hint: str | None  # "about 20 min", "until it thickens"
    heat: str | None  # "low", "medium"
    vague_notes: list[str]  # explanations of andaaz-style amounts
    start_s: float
    end_s: float


class Recipe(BaseModel):
    title: str
    servings: str | None
    ingredients: list[Ingredient]
    steps: list[Step]
    questions_for_cook: list[str]  # gaps the agent couldn't fill
    language_mix: dict[str, float]  # from Transcribe language_codes
