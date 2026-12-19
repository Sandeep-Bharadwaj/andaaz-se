import boto3
import pytest
from botocore.stub import Stubber

from backend.transcribe import language_mix, start_job


@pytest.mark.parametrize(
    ("languages", "language_settings"),
    [
        (["en-IN", "hi-IN"], {"IdentifyMultipleLanguages": True, "LanguageOptions": ["en-IN", "hi-IN"]}),
        (["en-IN", "ta-IN"], {"IdentifyMultipleLanguages": True, "LanguageOptions": ["en-IN", "ta-IN"]}),
        (["kn-IN"], {"LanguageCode": "kn-IN"}),
        (["ml-IN"], {"LanguageCode": "ml-IN"}),
    ],
)
def test_start_job_uses_mixed_mode_only_for_several_languages(languages, language_settings):
    client = boto3.client(
        "transcribe", region_name="us-east-1", aws_access_key_id="test", aws_secret_access_key="test"
    )
    with Stubber(client) as stub:
        stub.add_response(
            "start_transcription_job",
            {},
            {
                "TranscriptionJobName": "job-1",
                "Media": {"MediaFileUri": "s3://bucket/uploads/job-1/source.m4a"},
                "MediaFormat": "m4a",
                "OutputBucketName": "bucket",
                "OutputKey": "transcripts/job-1.json",
                **language_settings,
            },
        )
        start_job(client, "bucket", "job-1", "uploads/job-1/source.m4a", languages)
        stub.assert_no_pending_responses()


def test_language_mix_is_empty_when_transcribe_gives_no_language_times():
    assert language_mix({"results": {}}) == {}


def test_language_mix_is_a_share_of_speech_time():
    transcript = {
        "results": {
            "language_codes": [
                {"language_code": "hi-IN", "duration_in_seconds": 30.0},
                {"language_code": "en-IN", "duration_in_seconds": 10.0},
            ]
        }
    }
    assert language_mix(transcript) == {"hi-IN": 0.75, "en-IN": 0.25}


def test_wait_for_job_names_the_reason_transcribe_gave(monkeypatch):
    from backend.transcribe import TranscribeFailed, wait_for_job

    class Failed:
        def get_transcription_job(self, TranscriptionJobName):
            return {"TranscriptionJob": {"TranscriptionJobStatus": "FAILED", "FailureReason": "Unsupported sample rate."}}

    with pytest.raises(TranscribeFailed, match="Unsupported sample rate"):
        wait_for_job(Failed(), "job")
