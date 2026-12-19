from backend.agent import Answer, answer_question
from backend.tests.test_agent import GOOD, ScriptedModel


def test_answer_uses_the_recipe_and_question():
    model = ScriptedModel({"answer": "The cook said thoda sa salt, about 1/4 to 1/2 tsp (estimate).", "step": 1})
    recipe = {**GOOD, "language_mix": {"hi-IN": 1.0}}
    answer = answer_question("How much salt?", recipe, "[12.4–18.9] thoda sa namak", model)
    assert answer == Answer(answer="The cook said thoda sa salt, about 1/4 to 1/2 tsp (estimate).", step=1)
    sent = model.requests[0][0]["content"][0]["text"]
    assert "How much salt?" in sent
    assert "thoda sa namak" in sent
