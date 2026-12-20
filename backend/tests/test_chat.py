"""The recipe chat: typed and spoken questions, spoken answers, and the signed streaming link."""

import base64
import io
import json
import wave
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient

from backend import ratelimit
from backend.agent import Answer, answer_question
from backend.app import SAMPLE_RECIPE, app
from backend.listen import QuestionAudioProblem, check_question_audio, streaming_url
from backend.speak import voice_language
from backend.tests.test_agent import ScriptedModel
from backend.tests.test_ask import RECIPE, TRANSCRIPT
from backend.transcribe import TranscribeFailed

client = TestClient(app)


def wav(seconds: float, rate: int = 16_000, channels: int = 1) -> bytes:
    out = io.BytesIO()
    with wave.open(out, "wb") as recording:
        recording.setnchannels(channels)
        recording.setsampwidth(2)
        recording.setframerate(rate)
        recording.writeframes(b"\x00\x00" * channels * int(seconds * rate))
    return out.getvalue()


@pytest.fixture
def answers(monkeypatch):
    """Answer every question with a fixed reply, and record what the chat sent."""
    seen = {}

    def fake_answer(question, recipe, transcript="", history=None):
        seen.update(question=question, recipe=recipe, transcript=transcript, history=history)
        return Answer(answer=seen.get("reply", "The cook said thoda sa salt."), step=seen.get("step"))

    spoken = []

    def fake_speech(text, language):
        spoken.append((text, language))
        return b"ID3" + language.encode()

    monkeypatch.setattr("backend.app.answer_question", fake_answer)
    monkeypatch.setattr("backend.app.synthesize", fake_speech)
    seen["spoken"] = spoken
    return seen


def test_one_cook_question_is_answered_and_the_others_are_left_alone(answers):
    sample = json.loads(SAMPLE_RECIPE.read_text(encoding="utf-8"))
    chosen = sample["recipe"]["questions_for_cook"][0]
    body = client.post("/sample/chat", json={"cook_question": 1, "speak": False}).json()
    assert body["question"] == chosen
    assert answers["question"] == chosen
    assert sample["recipe"]["questions_for_cook"][1] not in answers["question"]


def test_a_cook_question_that_is_not_on_the_recipe_is_rejected(answers):
    response = client.post("/sample/chat", json={"cook_question": 30, "speak": False})
    assert response.status_code == 422


def test_a_typed_question_gets_an_answer_and_its_voice(answers):
    response = client.post("/sample/chat", json={"question": "  How much salt? ", "history": [{"question": "What do I need?", "answer": "Baby corn."}]})
    assert response.status_code == 200
    body = response.json()
    assert body["question"] == "How much salt?"
    assert body["heard"] is None
    assert body["answer"] == "The cook said thoda sa salt."
    assert base64.b64decode(body["audio"]) == b"ID3en-IN"
    assert body["voice"] == "en-IN"
    assert answers["history"] == [("What do I need?", "Baby corn.")]
    assert "[" in answers["transcript"]  # the sample's timed transcript


def test_a_hindi_answer_is_read_in_hindi_and_kannada_is_left_to_the_phone(answers):
    answers["reply"] = "थोड़ा सा नमक डालें।"
    hindi = client.post("/sample/chat", json={"question": "कितना नमक?"}).json()
    assert hindi["voice"] == "hi-IN"
    answers["reply"] = "ಸ್ವಲ್ಪ ಉಪ್ಪು ಹಾಕಿ."
    kannada = client.post("/sample/chat", json={"question": "ಎಷ್ಟು ಉಪ್ಪು?"}).json()
    assert kannada["audio"] is None and kannada["voice"] is None
    assert answers["spoken"] == [("थोड़ा सा नमक डालें।", "hi-IN")]


def test_no_voice_when_speaking_is_off(answers):
    body = client.post("/sample/chat", json={"question": "How much salt?", "speak": False}).json()
    assert body["audio"] is None and body["voice"] is None
    assert answers["spoken"] == []


def test_the_answer_still_arrives_when_polly_fails(answers, monkeypatch):
    def broken(text, language):
        raise RuntimeError("Polly is down")

    monkeypatch.setattr("backend.app.synthesize", broken)
    body = client.post("/sample/chat", json={"question": "How much salt?"}).json()
    assert body["answer"] == "The cook said thoda sa salt."
    assert body["audio"] is None and body["voice"] is None


def test_a_spoken_question_is_written_down_then_answered(answers, monkeypatch):
    heard = {}

    def fake_transcribe(audio, language):
        heard.update(audio=audio, language=language)
        return "how much salt"

    monkeypatch.setattr("backend.app.transcribe_question", fake_transcribe)
    recording = wav(2)
    body = client.post("/sample/chat", json={"audio": base64.b64encode(recording).decode(), "language": "kn-IN"}).json()
    assert heard == {"audio": recording, "language": "kn-IN"}
    assert body["heard"] == "how much salt"
    assert body["question"] == "how much salt"
    assert answers["question"] == "how much salt"


@pytest.mark.parametrize(
    "problem, message",
    [
        (QuestionAudioProblem("Keep a spoken question under 30 seconds."), "Keep a spoken question under 30 seconds."),
        (TranscribeFailed("Unsupported sample rate."), "Amazon Transcribe couldn't make out that question. Try again, closer to the phone, or type it."),
    ],
)
def test_a_spoken_question_that_cannot_be_read_gets_a_message(problem, message, answers, monkeypatch):
    def fails(audio, language):
        raise problem

    monkeypatch.setattr("backend.app.transcribe_question", fails)
    response = client.post("/sample/chat", json={"audio": base64.b64encode(wav(2)).decode()})
    assert response.status_code == 422
    assert response.json()["detail"] == message


def test_silence_is_not_sent_on_to_the_model(answers, monkeypatch):
    monkeypatch.setattr("backend.app.transcribe_question", lambda audio, language: "")
    response = client.post("/sample/chat", json={"audio": base64.b64encode(wav(2)).decode()})
    assert response.status_code == 422
    assert "didn't catch a question" in response.json()["detail"]
    assert "question" not in answers


def test_audio_that_is_not_base64_is_refused(answers):
    response = client.post("/sample/chat", json={"audio": "not base64!"})
    assert response.status_code == 422
    assert response.json()["detail"] == "That recording didn't come through. Try again."


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"question": "   "},
        {"question": "x" * 401},
        {"question": "Hi", "language": "fr-FR"},
        {"question": "Hi", "history": [{"question": "q", "answer": "a"}] * 7},
    ],
)
def test_a_bad_chat_turn_is_refused_before_any_aws_call(body, answers):
    assert client.post("/sample/chat", json=body).status_code == 422
    assert "question" not in answers


def test_job_chat_waits_until_the_recipe_is_ready(answers, monkeypatch):
    from backend.app import jobs

    monkeypatch.setitem(jobs, "20261219-084600-abcdef", {"status": "writing"})
    response = client.post("/jobs/20261219-084600-abcdef/chat", json={"question": "How much salt?"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Wait until the recipe is ready."


@pytest.mark.parametrize(
    "seconds, rate, channels, message",
    [
        (0.2, 16_000, 1, "I didn't hear a question"),
        (32, 16_000, 1, "under 30 seconds"),
        (2, 44_100, 1, "didn't come through"),
        (2, 16_000, 2, "didn't come through"),
    ],
)
def test_question_audio_must_be_a_short_16khz_mono_wav(seconds, rate, channels, message):
    with pytest.raises(QuestionAudioProblem, match=message):
        check_question_audio(wav(seconds, rate, channels))


def test_question_audio_that_is_not_a_wav_is_refused():
    with pytest.raises(QuestionAudioProblem):
        check_question_audio(b"ID3 an mp3, not a wav")
    assert check_question_audio(wav(3)) == 3


@pytest.mark.parametrize(
    "language, expected",
    [
        ("auto", {"identify-language": ["true"], "language-options": ["en-IN,hi-IN"]}),
        ("kn-IN", {"language-code": ["kn-IN"]}),
    ],
)
def test_the_streaming_link_is_signed_for_the_chosen_language(language, expected, monkeypatch):
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "AKIDEXAMPLETESTONLY")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "not-a-real-secret")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "not-a-real-token")
    url = urlparse(streaming_url(language, region="us-east-1"))
    query = parse_qs(url.query)
    assert url.scheme == "wss"
    assert url.netloc == "transcribestreaming.us-east-1.amazonaws.com:8443"
    assert url.path == "/stream-transcription-websocket"
    assert query["media-encoding"] == ["pcm"] and query["sample-rate"] == ["16000"]
    assert query["X-Amz-Expires"] == ["300"]
    assert query["X-Amz-Security-Token"] == ["not-a-real-token"]
    assert query["X-Amz-Credential"][0].startswith("AKIDEXAMPLETESTONLY/")
    assert "/us-east-1/transcribe/aws4_request" in query["X-Amz-Credential"][0]
    assert len(query["X-Amz-Signature"][0]) == 64
    for name, value in expected.items():
        assert query[name] == value


def test_listen_url_returns_the_link(monkeypatch):
    monkeypatch.setattr("backend.app.streaming_url", lambda language: f"wss://example/{language}")
    response = client.post("/listen-url", json={"language": "kn-IN"})
    assert response.json() == {"url": "wss://example/kn-IN", "sample_rate": 16000}
    assert client.post("/listen-url", json={"language": "ta-IN"}).status_code == 422


@pytest.mark.parametrize("path", ["/sample/chat", "/jobs/20261219-084600-abcdef/chat"])
def test_chat_counts_against_the_daily_limit(path, monkeypatch):
    ratelimit.reset()
    monkeypatch.setattr(ratelimit, "LIMIT", 1)
    monkeypatch.setattr("backend.app.answer_question", lambda *args, **kwargs: Answer(answer="Ok.", step=None))
    monkeypatch.setattr("backend.app.synthesize", lambda text, language: b"ID3")
    monkeypatch.setattr("backend.app.finished_recipe", lambda job_id: RECIPE)  # no S3 in tests
    monkeypatch.setattr("backend.app.transcript_text", lambda job_id: TRANSCRIPT)
    client.post(path, json={"question": "Hi"})
    blocked = client.post(path, json={"question": "Hi"})
    assert blocked.status_code == 429
    ratelimit.reset()


def test_a_streaming_link_does_not_use_up_the_answer(monkeypatch):
    ratelimit.reset()
    monkeypatch.setattr(ratelimit, "LIMIT", 1)
    monkeypatch.setattr("backend.app.streaming_url", lambda language: "wss://example")
    monkeypatch.setattr("backend.app.answer_question", lambda *args, **kwargs: Answer(answer="Ok.", step=None))
    monkeypatch.setattr("backend.app.synthesize", lambda text, language: b"ID3")
    assert client.post("/listen-url", json={"language": "auto"}).status_code == 200
    assert client.post("/sample/chat", json={"question": "Hi"}).status_code == 200
    ratelimit.reset()


@pytest.mark.parametrize(
    "text, language",
    [("Add a little salt.", "en-IN"), ("थोड़ा सा नमक", "hi-IN"), ("Add thoda sa नमक", "hi-IN"), ("ಸ್ವಲ್ಪ ಉಪ್ಪು", None)],
)
def test_voice_language_follows_the_script(text, language):
    assert voice_language(text) == language


def test_earlier_turns_reach_the_model_for_follow_up_questions():
    model = ScriptedModel({"answer": "40 to 50 seconds, the cook said.", "step": 1})
    answer_question("And how long?", RECIPE, TRANSCRIPT, model, history=[("When do I stir?", "After it sets.")])
    sent = model.requests[0][0]["content"][0]["text"]
    assert "Earlier in this chat, oldest first:\nQ: When do I stir?\nA: After it sets." in sent
    assert sent.index("Earlier in this chat") < sent.index("Question: And how long?")


def test_speech_is_cached_per_language(monkeypatch):
    from backend.speak import synthesize
    from backend.tests.test_speak import FakePolly

    fake = FakePolly()
    monkeypatch.setattr("backend.speak.polly", fake)
    monkeypatch.setattr("backend.speak._cache", {})
    synthesize("नमक", "hi-IN")
    synthesize("नमक", "hi-IN")
    synthesize("नमक", "en-IN")
    assert [call["LanguageCode"] for call in fake.calls] == ["hi-IN", "en-IN"]
