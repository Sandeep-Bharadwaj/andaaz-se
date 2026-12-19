import pytest

from backend.languages import catalog, check_languages


def test_catalog_lists_indian_languages_and_english():
    codes = [item["code"] for item in catalog()]
    assert codes[:2] == ["hi-IN", "en-IN"]
    assert "ta-IN" in codes and "kn-IN" in codes and "ml-IN" in codes


def test_mixed_languages_are_allowed_only_when_transcribe_can_detect_them():
    assert check_languages(["en-IN", "ta-IN"]) == ["en-IN", "ta-IN"]
    with pytest.raises(ValueError, match="on its own"):
        check_languages(["en-IN", "kn-IN"])
