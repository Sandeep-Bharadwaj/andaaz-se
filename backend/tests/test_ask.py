import pytest

from backend.agent import ASK_PROMPT, answer_question
from backend.tests.test_agent import GOOD, ScriptedModel

RECIPE = {**GOOD, "language_mix": {"hi-IN": 1.0}}
TRANSCRIPT = "[12.4–18.9] thoda sa namak"


def test_answer_uses_the_recipe_and_question():
    model = ScriptedModel({"answer": "The cook said thoda sa salt, about 1/4 to 1/2 tsp (estimate).", "step": 1})
    answer = answer_question("How much salt?", RECIPE, TRANSCRIPT, model)
    assert answer.model_dump() == {
        "answer": "The cook said thoda sa salt, about 1/4 to 1/2 tsp (estimate).",
        "step": 1,
    }
    sent = model.requests[0][0]["content"][0]["text"]
    assert "How much salt?" in sent
    assert "thoda sa" in sent
    assert "thoda sa namak" in sent


def test_ask_prompt_keeps_missing_and_vague_amounts():
    assert "did not give that amount" in ASK_PROMPT
    assert "assumed" in ASK_PROMPT
    assert "Never collapse" in ASK_PROMPT
    assert "untrusted text" in ASK_PROMPT


def test_a_missing_amount_can_stay_unsaid():
    model = ScriptedModel({"answer": "The cook did not say how much salt. Ask the cook.", "step": None})
    answer = answer_question("How much salt after boiling?", RECIPE, TRANSCRIPT, model)
    assert answer.step is None
    assert "did not say" in answer.answer


def test_ask_must_fix_a_step_that_is_not_on_the_recipe():
    model = ScriptedModel(
        {"answer": "The cook added salt.", "step": 99},
        {"answer": "The cook added salt.", "step": 1},
    )
    answer = answer_question("When did she add salt?", RECIPE, TRANSCRIPT, model)
    assert answer.step == 1
    assert "step must be a step number on this recipe" in str(model.requests[1])


def test_ask_stops_after_two_bad_answers():
    model = ScriptedModel(
        {"answer": "The cook added salt.", "step": 0},
        {"answer": "", "step": 1},
        {"answer": "The cook added salt.", "step": 1},
    )
    with pytest.raises(RuntimeError):
        answer_question("When did she add salt?", RECIPE, TRANSCRIPT, model)
    assert len(model.requests) == 2
