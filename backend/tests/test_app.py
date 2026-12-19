import io
import json
import re

import pytest
from fastapi.testclient import TestClient

from backend.agent import Answer
from backend.app import JOB_ID, SAMPLE_TRANSCRIPT, app, jobs
from backend.pipeline import new_job_id, recipe_key
from backend.transcribe import transcript_key

client = TestClient(app)
VALID_JOB = "20261219-084600-abcdef"


class FakeS3:
    class exceptions:
        class NoSuchKey(Exception):
            pass

        class ClientError(Exception):
            pass

    def __init__(self, objects=None):
        self.objects = objects or {}

    def get_object(self, Bucket, Key):
        if Key not in self.objects:
            raise self.exceptions.NoSuchKey()
        return {"Body": io.BytesIO(json.dumps(self.objects[Key]).encode())}

    def generate_presigned_url(self, *args, **kwargs):
        raise AssertionError("Q&A should not sign clip links")


def test_new_job_id_matches_the_app_pattern():
    assert re.fullmatch(JOB_ID, new_job_id())


@pytest.mark.parametrize("job_id", ["nope", "20261219-084600", "20261219-084600-ABCDEF", "../recipes"])
def test_status_hides_a_malformed_job_id(job_id):
    assert client.get(f"/jobs/{job_id}").status_code == 404


@pytest.mark.parametrize(
    "body",
    [
        {"job_id": "nope", "languages": ["hi-IN"]},
        {"job_id": VALID_JOB, "languages": []},
        {"job_id": VALID_JOB, "languages": ["fr-FR"]},
        {"job_id": VALID_JOB, "languages": ["kn-IN", "hi-IN"]},
        {"job_id": VALID_JOB, "languages": ["ml-IN", "en-IN"]},
    ],
)
def test_start_rejects_a_bad_job_request(body):
    assert client.post("/jobs", json=body).status_code == 422


def test_upload_url_rejects_a_file_that_is_not_a_recording():
    response = client.post("/upload-url", json={"filename": "notes.txt"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Use an mp3, m4a, wav, mp4 or webm file."


def refuse_aws(*args, **kwargs):
    raise AssertionError("this test should not call AWS")


@pytest.mark.parametrize("question", ["", "   ", "x" * 401])
def test_ask_rejects_a_bad_question(question, monkeypatch):
    monkeypatch.setattr("backend.app.answer_question", refuse_aws)
    assert client.post("/sample/ask", json={"question": question}).status_code == 422


def test_sample_ask_uses_the_local_recipe_and_transcript(monkeypatch):
    seen = {}

    def fake_answer(question, recipe, transcript=""):
        seen.update(question=question, recipe=recipe, transcript=transcript)
        return Answer(answer="The cook did not say how much salt for the boiling water.", step=3)

    monkeypatch.setattr("backend.app.answer_question", fake_answer)
    monkeypatch.setattr("backend.app.s3", FakeS3())
    response = client.post("/sample/ask", json={"question": "How much salt after boiling?"})
    assert response.status_code == 200
    assert response.json() == {
        "answer": "The cook did not say how much salt for the boiling water.",
        "step": 3,
    }
    assert seen["question"] == "How much salt after boiling?"
    assert seen["recipe"]["title"].startswith("Crispy Chilli Baby Corn")
    assert "200g" in seen["transcript"]
    assert "थोड़ा सा नमक" in seen["transcript"]
    assert SAMPLE_TRANSCRIPT.read_text(encoding="utf-8") == seen["transcript"]
    assert "accountId" not in seen["transcript"]


@pytest.mark.parametrize("job_id", ["nope", "20261219-084600", "20261219-084600-ABCDEF"])
def test_job_ask_hides_a_malformed_job_id(job_id, monkeypatch):
    monkeypatch.setattr("backend.app.answer_question", refuse_aws)
    assert client.post(f"/jobs/{job_id}/ask", json={"question": "How much salt?"}).status_code == 404


def test_job_ask_waits_until_the_recipe_is_ready(monkeypatch):
    monkeypatch.setattr("backend.app.answer_question", refuse_aws)
    jobs[VALID_JOB] = {"status": "transcribing"}
    try:
        response = client.post(f"/jobs/{VALID_JOB}/ask", json={"question": "How much salt?"})
    finally:
        jobs.pop(VALID_JOB, None)
    assert response.status_code == 400
    assert response.json()["detail"] == "Wait until the recipe is ready."


def test_job_ask_loads_the_recipe_and_transcript(monkeypatch):
    seen = {}
    recipe = {"title": "Ghee", "steps": [{"n": 1}]}
    transcript = {
        "results": {
            "items": [
                {
                    "type": "pronunciation",
                    "start_time": "0.5",
                    "end_time": "1.2",
                    "alternatives": [{"content": "Ghee"}],
                },
                {
                    "type": "pronunciation",
                    "start_time": "1.3",
                    "end_time": "2.6",
                    "alternatives": [{"content": "daalo"}],
                },
                {"type": "punctuation", "alternatives": [{"content": "."}]},
            ]
        }
    }

    def fake_answer(question, loaded, text=""):
        seen.update(question=question, recipe=loaded, transcript=text)
        return Answer(answer="Add the ghee.", step=1)

    monkeypatch.setattr("backend.app.answer_question", fake_answer)
    monkeypatch.setattr(
        "backend.app.s3",
        FakeS3({recipe_key(VALID_JOB): recipe, transcript_key(VALID_JOB): transcript}),
    )
    response = client.post(f"/jobs/{VALID_JOB}/ask", json={"question": "What do I add first?"})
    assert response.status_code == 200
    assert response.json() == {"answer": "Add the ghee.", "step": 1}
    assert seen["recipe"] == recipe
    assert "Ghee daalo." in seen["transcript"]


def test_job_ask_says_when_the_transcript_is_missing(monkeypatch):
    seen = {}
    recipe = {"title": "Ghee", "steps": [{"n": 1}]}

    def fake_answer(question, loaded, text=""):
        seen["transcript"] = text
        return Answer(answer="Add the ghee.", step=1)

    monkeypatch.setattr("backend.app.answer_question", fake_answer)
    monkeypatch.setattr("backend.app.s3", FakeS3({recipe_key(VALID_JOB): recipe}))
    response = client.post(f"/jobs/{VALID_JOB}/ask", json={"question": "What do I add first?"})
    assert response.status_code == 200
    assert "transcript unavailable" in seen["transcript"]


def test_job_ask_hides_a_missing_recipe(monkeypatch):
    monkeypatch.setattr("backend.app.answer_question", refuse_aws)
    monkeypatch.setattr("backend.app.s3", FakeS3())
    assert client.post(f"/jobs/{VALID_JOB}/ask", json={"question": "How much salt?"}).status_code == 404


def test_job_ask_returns_a_retry_message_when_answering_fails(monkeypatch):
    monkeypatch.setattr("backend.app.s3", FakeS3({recipe_key(VALID_JOB): {"title": "Ghee", "steps": []}}))
    monkeypatch.setattr("backend.app.answer_question", lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("no")))
    response = client.post(f"/jobs/{VALID_JOB}/ask", json={"question": "How much salt?"})
    assert response.status_code == 500
    assert response.json()["detail"] == "Something went wrong on our side. Try again in a minute."


@pytest.mark.parametrize("text", ["", "   ", "x" * 501])
def test_speak_rejects_bad_text(text, monkeypatch):
    monkeypatch.setattr("backend.app.synthesize", refuse_aws)
    assert client.post("/speak", json={"text": text}).status_code == 422


def test_speak_returns_polly_audio(monkeypatch):
    monkeypatch.setattr("backend.app.synthesize", lambda text: b"ID3" + text.encode())
    response = client.post("/speak", json={"text": "  Ask the cook.  "})
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"
    assert response.content == b"ID3Ask the cook."


def test_speak_returns_a_retry_message_when_polly_fails(monkeypatch):
    monkeypatch.setattr("backend.app.synthesize", lambda text: (_ for _ in ()).throw(RuntimeError("no")))
    response = client.post("/speak", json={"text": "Ask the cook."})
    assert response.status_code == 500
    assert response.json()["detail"] == "Something went wrong on our side. Try again in a minute."




class SigningS3:
    def generate_presigned_url(self, method, Params, ExpiresIn):
        return f"https://bucket.example/{Params['Key']}?signed"


@pytest.mark.parametrize("name, content_type", [("kitchen.webm", "audio/webm"), ("kitchen.ogg", "audio/ogg"), ("kitchen.m4a", "audio/mp4")])
def test_upload_url_accepts_a_recording_made_in_the_browser(name, content_type, monkeypatch):
    monkeypatch.setattr("backend.app.config.S3_BUCKET", "bucket")
    monkeypatch.setattr("backend.app.s3", SigningS3())
    response = client.post("/upload-url", json={"filename": name})
    assert response.status_code == 200
    assert response.json()["content_type"] == content_type
    assert response.json()["upload_url"].split("?")[0].endswith("/source" + name[name.index("."):])


def test_status_reports_a_job_that_vercel_stopped(monkeypatch):
    import time

    from backend.app import STALLED

    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setitem(jobs, VALID_JOB, {"status": "writing", "started": time.time() - 400})
    assert client.get(f"/jobs/{VALID_JOB}").json() == {"status": "failed", "error": STALLED}
    monkeypatch.setitem(jobs, VALID_JOB, {"status": "writing", "started": time.time() - 30})
    assert client.get(f"/jobs/{VALID_JOB}").json()["status"] == "writing"


def test_a_job_left_writing_after_a_restart_can_start_again(monkeypatch):
    started = []

    class RestartS3:
        class exceptions:
            class ClientError(Exception):
                pass

            class NoSuchKey(Exception):
                pass

        def list_objects_v2(self, Bucket, Prefix):
            return {"Contents": [{"Key": f"uploads/{VALID_JOB}/source.webm", "Size": 1000}]}

        def head_object(self, Bucket, Key):
            raise self.exceptions.ClientError()

        def get_object(self, Bucket, Key):
            return {"Body": io.BytesIO(json.dumps({"status": "writing", "started": 1}).encode())}

        def put_object(self, **kwargs):
            return {}

    monkeypatch.setattr("backend.app.config.S3_BUCKET", "bucket")
    monkeypatch.setattr("backend.app.s3", RestartS3())
    monkeypatch.setattr("backend.app.work", lambda *args: started.append(args[0]))
    jobs.pop(VALID_JOB, None)

    response = client.post("/jobs", json={"job_id": VALID_JOB, "languages": ["hi-IN"]})
    assert response.status_code == 200
    assert started == [VALID_JOB]


def test_status_keeps_a_long_job_running_off_vercel(monkeypatch):
    import time

    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.setitem(jobs, VALID_JOB, {"status": "transcribing", "started": time.time() - 4000})
    body = client.get(f"/jobs/{VALID_JOB}").json()
    assert body["status"] == "transcribing"
    assert body["elapsed_s"] >= 4000


def test_limit_tells_the_page_the_longest_recording():
    from backend.pipeline import MAX_MINUTES

    assert client.get("/limit").json()["max_minutes"] == MAX_MINUTES


class FinishedJobS3:
    class exceptions:
        class NoSuchKey(Exception):
            pass

        class ClientError(Exception):
            pass

    def __init__(self, objects=None):
        self.objects = objects or {}

    def get_object(self, Bucket, Key):
        if Key not in self.objects:
            raise self.exceptions.NoSuchKey()
        return {"Body": io.BytesIO(json.dumps(self.objects[Key]).encode())}

    def list_objects_v2(self, Bucket, Prefix):
        contents = [{"Key": key} for key in self.objects if key.startswith(Prefix)]
        return {"Contents": contents} if contents else {}

    def generate_presigned_url(self, method, Params, ExpiresIn):
        return f"https://bucket.example/{Params['Key']}?signed"


def test_finished_job_includes_the_input_transcript(monkeypatch):
    recipe = {"title": "Ghee", "steps": [{"n": 1}]}
    transcript = {
        "results": {
            "items": [
                {
                    "type": "pronunciation",
                    "start_time": "0.5",
                    "end_time": "1.2",
                    "alternatives": [{"content": "Ghee"}],
                },
                {
                    "type": "pronunciation",
                    "start_time": "1.3",
                    "end_time": "2.6",
                    "alternatives": [{"content": "daalo"}],
                },
                {"type": "punctuation", "alternatives": [{"content": "."}]},
            ]
        }
    }
    monkeypatch.setattr("backend.app.config.S3_BUCKET", "bucket")
    monkeypatch.setattr(
        "backend.app.s3",
        FinishedJobS3({
            recipe_key(VALID_JOB): recipe,
            transcript_key(VALID_JOB): transcript,
            f"uploads/{VALID_JOB}/source.m4a": {},
        }),
    )
    jobs.pop(VALID_JOB, None)
    body = client.get(f"/jobs/{VALID_JOB}").json()
    assert body["status"] == "done"
    assert body["recipe"] == recipe
    assert "[0.5–2.6] Ghee daalo." in body["transcript"]


def test_finished_job_still_loads_when_the_transcript_is_missing(monkeypatch):
    recipe = {"title": "Ghee", "steps": [{"n": 1}]}
    monkeypatch.setattr("backend.app.config.S3_BUCKET", "bucket")
    monkeypatch.setattr("backend.app.s3", FinishedJobS3({recipe_key(VALID_JOB): recipe}))
    jobs.pop(VALID_JOB, None)
    body = client.get(f"/jobs/{VALID_JOB}").json()
    assert body["status"] == "done"
    assert body["recipe"] == recipe
    assert body["transcript"] == ""
