"""Runs the real Strands loop, with a stand-in for the model."""

import copy
import json

import pytest
from strands.models import Model

from backend.agent import write_recipe
from backend.segments import Segment

SEGMENTS = [
    Segment(12.42, 18.88, "गाजर को घी में भूनो, ghee thoda sa."),
    Segment(20.11, 24.04, "अब चीनी डालो, ek cup."),
]


def step(n: int, start_s: float, end_s: float) -> dict:
    return {
        "n": n,
        "instruction": "Fry the carrots in the ghee.",
        "original_words": "gajar ko ghee mein bhuno",
        "cue": None,
        "time_hint": None,
        "heat": None,
        "vague_notes": [],
        "start_s": start_s,
        "end_s": end_s,
        "visual_cue": None,
    }


GOOD = {
    "title": "Gajar ka halwa",
    "servings": "2 to 3 people (assumed)",
    "ingredients": [{"name": "ghee", "spoken_quantity": "thoda sa", "estimate": "1 to 2 tbsp (estimate)", "vague": True, "assumed": False}],
    "steps": [step(1, 12.4, 18.9), step(2, 20.1, 24.0)],
    "questions_for_cook": ["How much ghee?"],
}


class ScriptedModel(Model):
    """Gives the answers it was handed, one per request, and remembers what it was sent."""

    def __init__(self, *answers: dict):
        self.answers = list(answers)
        self.requests = []

    async def stream(self, messages, tool_specs=None, system_prompt=None, **kwargs):
        self.requests.append(copy.deepcopy(messages))
        answer = json.dumps(self.answers.pop(0))
        yield {"messageStart": {"role": "assistant"}}
        yield {"contentBlockStart": {"start": {"toolUse": {"name": tool_specs[0]["name"], "toolUseId": str(len(self.requests))}}}}
        yield {"contentBlockDelta": {"delta": {"toolUse": {"input": answer}}}}
        yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "tool_use"}}

    def update_config(self, **config):
        pass

    def get_config(self):
        return {}

    def structured_output(self, *args, **kwargs):
        raise NotImplementedError


def test_agent_reads_the_timed_transcript():
    model = ScriptedModel(GOOD)
    assert write_recipe(SEGMENTS, model).title == "Gajar ka halwa"
    assert "[12.4–18.9] गाजर को घी में भूनो, ghee thoda sa." in model.requests[0][0]["content"][0]["text"]


@pytest.mark.parametrize(
    ("change", "complaint"),
    [
        ({"steps": [step(1, 20.1, 24.0), step(2, 12.4, 18.9)]}, "order of the recording"),
        ({"steps": [step(1, 12.4, 18.9), step(3, 20.1, 24.0)]}, "numbered 1, 2, 3"),
        ({"steps": [step(1, 24.0, 20.1)]}, "start_s must be before end_s"),
        ({"steps": [step(1, 12.4, 24.0)]}, "at most 8 seconds"),
        ({"steps": [step(1, 12.4, 13.0)]}, "at least 2 seconds"),
        ({"steps": [step(1, 13.0, 18.9)]}, "from the transcript lines"),
        (
                {"ingredients": [{"name": "ghee", "spoken_quantity": None, "estimate": None, "vague": False}]},
                "mark it assumed",
        ),
    ],
)
def test_agent_must_fix_an_answer_that_breaks_a_rule(change, complaint):
    model = ScriptedModel({**GOOD, **change}, GOOD)
    assert write_recipe(SEGMENTS, model).model_dump() == GOOD
    assert complaint in json.dumps(model.requests[1])


def test_agent_stops_after_three_bad_answers():
    model = ScriptedModel(*[{**GOOD, "steps": []}] * 5)
    with pytest.raises(RuntimeError):
        write_recipe(SEGMENTS, model)
    assert len(model.requests) == 3
