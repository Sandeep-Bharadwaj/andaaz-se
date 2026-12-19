import pytest
from pydantic import ValidationError

from backend.agent import Recipe

RECIPE = {
    "title": "Gajar ka halwa",
    "servings": None,
    "ingredients": [
        {"name": "ghee", "spoken_quantity": "thoda sa", "estimate": "1 to 2 tbsp (estimate)", "vague": True}
    ],
    "steps": [
        {
            "n": 1,
            "instruction": "Fry the grated carrots in ghee.",
            "original_words": "gajar ko ghee mein bhuno",
            "cue": "The carrots look soft and darker.",
            "time_hint": None,
            "heat": "low",
            "vague_notes": [],
            "start_s": 12.4,
            "end_s": 18.9,
        }
    ],
    "questions_for_cook": ["How much ghee?"],
    "language_mix": {"hi-IN": 0.8, "en-IN": 0.2},
}


def test_recipe_survives_a_json_round_trip():
    recipe = Recipe.model_validate(RECIPE)
    assert Recipe.model_validate_json(recipe.model_dump_json()) == recipe


def test_ingredient_must_say_whether_its_amount_is_vague():
    ingredient = {k: v for k, v in RECIPE["ingredients"][0].items() if k != "vague"}
    with pytest.raises(ValidationError):
        Recipe.model_validate({**RECIPE, "ingredients": [ingredient]})


def test_vague_amount_cannot_become_a_single_exact_estimate():
    ingredient = {**RECIPE["ingredients"][0], "estimate": "2 tbsp"}
    with pytest.raises(ValidationError):
        Recipe.model_validate({**RECIPE, "ingredients": [ingredient]})
