from backend.speak import synthesize


class FakeStream:
    def __init__(self, audio: bytes):
        self.audio = audio

    def read(self):
        return self.audio


class FakePolly:
    def __init__(self, engines=("generative",)):
        self.engines = set(engines)
        self.calls = []

    def synthesize_speech(self, **kwargs):
        self.calls.append(kwargs)
        if kwargs["Engine"] not in self.engines:
            raise RuntimeError(f"{kwargs['Engine']} is unavailable")
        return {"AudioStream": FakeStream(b"ID3fake-mp3")}


def test_speak_uses_kajal_generative(monkeypatch):
    fake = FakePolly()
    monkeypatch.setattr("backend.speak.polly", fake)
    monkeypatch.setattr("backend.speak._cache", {})
    assert synthesize("The cook said thoda sa salt.") == b"ID3fake-mp3"
    assert fake.calls == [
        {
            "Text": "The cook said thoda sa salt.",
            "VoiceId": "Kajal",
            "Engine": "generative",
            "LanguageCode": "en-IN",
            "OutputFormat": "mp3",
        }
    ]


def test_speak_falls_back_to_neural_and_reuses_the_clip(monkeypatch):
    fake = FakePolly(engines=("neural",))
    monkeypatch.setattr("backend.speak.polly", fake)
    monkeypatch.setattr("backend.speak._cache", {})
    assert synthesize("Ask the cook.") == b"ID3fake-mp3"
    assert synthesize("Ask the cook.") == b"ID3fake-mp3"
    assert [call["Engine"] for call in fake.calls] == ["generative", "neural"]
