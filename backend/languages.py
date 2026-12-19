"""Languages the recipe pipeline can transcribe."""

# Batch languages Amazon Transcribe supports, limited to the ones this page offers.
LANGUAGES = {
    "hi-IN": {"name": "Hindi", "native": "हिन्दी"},
    "en-IN": {"name": "English", "native": "English"},
    "ta-IN": {"name": "Tamil", "native": "தமிழ்"},
    "te-IN": {"name": "Telugu", "native": "తెలుగు"},
    "kn-IN": {"name": "Kannada", "native": "ಕನ್ನಡ"},
    "ml-IN": {"name": "Malayalam", "native": "മലയാളം"},
    "mr-IN": {"name": "Marathi", "native": "मराठी"},
    "bn-IN": {"name": "Bengali", "native": "বাংলা"},
    "gu-IN": {"name": "Gujarati", "native": "ગુજરાતી"},
    "pa-IN": {"name": "Punjabi", "native": "ਪੰਜਾਬੀ"},
    "or-IN": {"name": "Odia", "native": "ଓଡ଼ିଆ"},
    "ne-NP": {"name": "Nepali", "native": "नेपाली"},
}

# Transcribe can detect these together in one mixed recording.
MIXED = {"en-IN", "hi-IN", "ta-IN", "te-IN"}


def catalog() -> list[dict]:
    return [
        {
            "code": code,
            "name": info["name"],
            "native": info["native"],
            "mixed_english": code in MIXED and code != "en-IN",
        }
        for code, info in LANGUAGES.items()
    ]


def check_languages(languages: list[str]) -> list[str]:
    codes = list(dict.fromkeys(languages))
    if not codes:
        raise ValueError("Choose the language the cook is speaking.")
    unknown = [code for code in codes if code not in LANGUAGES]
    if unknown:
        raise ValueError("That language is not supported.")
    if len(codes) > 1 and any(code not in MIXED for code in codes):
        raise ValueError("This language has to be chosen on its own.")
    return codes
