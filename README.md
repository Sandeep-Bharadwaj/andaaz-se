# Andaaz Se

Record a home cook talking while they cook, in Hindi, English or a mix of both, and get back a step-by-step recipe that a first-timer can follow.

- Each step keeps a short clip of the cook's own voice, so you can tap it and hear them say it.
- Vague amounts like "thoda sa" or "jab tak rang badal jaaye" are kept, flagged and explained. They are never silently turned into fake precision.

Built solo for [WeMakeDevs Winter Hacks](https://www.wemakedevs.org/aws/winter), 17 to 20 December 2026.

## Status

- [ ] **Milestone 1:** recording → S3 → Transcribe → timed segments, from the command line
- [ ] **Milestone 2:** segments → recipe JSON, plus a voice clip for each step
- [ ] **Milestone 3:** upload, progress and recipe in the browser

## How it works

```
recording → Amazon S3 → Amazon Transcribe → timed segments
                                                  ↓
            recipe page ← voice clips ← Strands Agents recipe agent
```

## Setup

You need Python 3.10 or newer and an AWS account.

```bash
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

aws login                     # or any other way of signing in to AWS
aws s3 mb s3://YOUR-BUCKET-NAME --region us-east-1
cp .env.example .env          # then set S3_BUCKET in .env
```

The AWS user you sign in with needs to read and write that bucket and run Transcribe jobs.

## Run it

```bash
python -m backend.pipeline recording.m4a
```

This uploads the recording, transcribes it, saves the raw transcript under `output/` and prints timed segments.

The default is a mix of Indian English and Hindi. For a recording in one other language, name it: `--languages kn-IN` for Kannada.

To see the web page with its sample recipe, run this and open http://localhost:8000. Uploading from the page doesn't work yet: it needs the web API from Milestone 3.

```bash
python -m http.server 8000 --directory frontend
```

Run the tests with `pytest`. They don't need AWS.

## AWS services used

| Service | What it does here |
|---|---|
| Amazon S3 | Stores recordings, transcripts, voice clips and recipes |
| Amazon Transcribe | Turns mixed Hindi and English speech into text with a time for every word |
| Strands Agents | AWS open-source agent framework that will write the recipe (Milestone 2) |

## Credits

Recordings, fonts and libraries, with links and licences, are in [docs/credits.md](docs/credits.md).

## AI tools used

- Claude Code (Claude Opus 5.5)

## Licence

[MIT](LICENSE)
