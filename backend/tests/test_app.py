import re

import pytest
from fastapi.testclient import TestClient

from backend.app import JOB_ID, app
from backend.pipeline import new_job_id

client = TestClient(app)
VALID_JOB = "20261219-084600-abcdef"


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
    ],
)
def test_start_rejects_a_bad_job_request(body):
    assert client.post("/jobs", json=body).status_code == 422


def test_upload_url_rejects_a_file_that_is_not_a_recording():
    response = client.post("/upload-url", json={"filename": "notes.txt"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Use an mp3, m4a, wav or mp4 file."


def test_ask_rejects_an_empty_question():
    assert client.post("/sample/ask", json={"question": ""}).status_code == 422
