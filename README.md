# Andaaz Se

Every winter there is a dish that only one person in the family knows how to make: gajar ka halwa when the red carrots arrive, ellu bella for Sankranti, plum cake for Christmas. They cook it by feel and explain it as they go. Andaaz Se records that, in Hindi, English, a mix of both, or Kannada, and turns it into a step-by-step recipe that a first-timer can follow.

**Live:** https://andaaz-se-amber.vercel.app. The live site allows 10 AWS requests a day for everyone, and recordings of up to 8 minutes.

- Record on a phone while they cook, or add a recording you already have.
- Each step keeps a short clip of the cook's own voice, so you can tap it and hear them say it.
- Vague amounts like "thoda sa" or "jab tak rang badal jaaye" are kept, flagged and explained. They are never silently turned into fake precision.
- Amounts the cook never said become questions for the cook. One button sends them on WhatsApp, with a link to the recipe.
- You can ask a question about the finished recipe and hear the answer read aloud. The answer uses only what the cook said.

Built solo for [WeMakeDevs Winter Hacks](https://www.wemakedevs.org/aws/winter), theme "Winter and the festive season", 17 to 20 December 2026.

## Status

- [x] **Milestone 1:** recording → S3 → Transcribe → timed segments, from the command line
- [x] **Milestone 2:** segments → recipe JSON, plus a voice clip for each step
- [x] **Milestone 3:** upload, progress and recipe in the browser
- [x] **Milestone 4:** record in the browser, send the cook's questions on WhatsApp, and run live on Vercel, which reaches AWS as its own IAM user, limited to `deploy/vercel-iam-policy.json`
- [x] **Milestone 5:** talk to the recipe: ask by voice or text, in Hindi, English or Kannada, and hear the answer

The command-line pipeline has saved live jobs under `output/`. Those folders, and the demo recordings in `samples/`, are gitignored, so a fresh clone will not contain them.

Saved jobs on this machine:

| Folder | What is in it |
|---|---|
| `output/20261219-084705-daa267` | Baby corn recording. `transcript.json` is marked `COMPLETED`. `recipe.json` is titled "Crispy Chilli Baby Corn (Indo-Chinese starter)" and has 23 steps. There is one `step-N.mp3` clip for each step. Several of those steps last longer than 8 seconds. The current recipe schema requires each step to last at most 8 seconds, and ffmpeg keeps each clip between 2 and 8 seconds, so some of these clips cover only the start of the step. |
| `output/20261219-085112-52dffe` | Dragon fruit halwa recording, Kannada. `recipe.json` is titled "Dragon Fruit Halwa" and has 8 steps, with a clip for each step. Each step lasts between 2 and 8 seconds. |
| `output/20261219-085112-bcae25` | Baby corn again. `transcript.json` is the same file as in `20261219-084705-daa267`, including that earlier job name. `recipe.json` has 26 steps, each between 2 and 8 seconds, with a clip for each step. |
| `output/20261219-094557-ee59d8` | Baby corn again, from the same saved transcript. `recipe.json` has 31 steps, each between 2 and 8 seconds, with a clip for each step. Kashmiri chilli powder is listed with no amount, because the cook did not give one. |
| `output/20261219-095213-40b94f` | Baby corn again, from the same saved transcript. `recipe.json` has 39 steps, each between 2 and 8 seconds, with a clip for each step. The don't-stir warning comes before the golden-brown step. |

The page sample in `frontend/sample/` is a copy of the recipe and clips from `output/20261219-095213-40b94f`. The recipe body matches that job, and each `step-N.mp3` file is byte-for-byte the same as the clip in that folder.

The web app is in this repository and starts with `uvicorn backend.app:app`. These saved folders come from the command-line pipeline, which writes under `output/`. The web app keeps finished recipes in S3. One web job, `20261219-094844-a7aa3e`, uploaded the Kannada halwa recording through that API and finished as "Dragon Fruit Halwa" with 10 steps and 10 clips.

## How it works

```
recording → Amazon S3 → Amazon Transcribe → timed segments
                                                  ↓
            recipe page ← voice clips ← Strands Agents recipe agent (Amazon Bedrock)
                 ↑
            video frames → visual cues (Amazon Bedrock vision)
```

The default language setting is a mix of Indian English and Hindi. Kannada is a separate choice, because Amazon Transcribe cannot detect Kannada in a mixed-language recording.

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

If you use a named AWS profile, set `AWS_PROFILE` in `.env`. `.env.example` shows `AWS_PROFILE=andaaz-se-business` as an example. Use the profile name from your own AWS config.

The AWS identity you sign in with needs to list, read and write that bucket, run Transcribe jobs, call the Bedrock model named in `MODEL_ID`, and synthesize speech with Amazon Polly. If `MODEL_ID` is empty, the app uses `global.anthropic.claude-haiku-5-5`. The page uploads the recording straight to S3 and later plays clips from S3, so the bucket needs CORS that allows `PUT` and `GET` from the page origin, for example `http://localhost:8000` or the Vercel site URL.

The site allows 10 AWS requests per day for everyone together. That count covers starting a recipe, asking a question, and hearing an answer. Checking job progress does not count.

`imageio-ffmpeg` brings its own ffmpeg binary, so you do not need a separate ffmpeg install.

## Run it

Start the web app from the repository root, then open http://localhost:8000.

```bash
uvicorn backend.app:app
```

On the page, choose the language the cook is speaking, and whether English is mixed in. Then choose an mp3, m4a, wav, mp4 or webm recording of up to 20 minutes and under 200 MB, and press **Make the recipe**. Or press **Record while they cook**, keep the phone near the stove, and press **Stop and make the recipe** when they finish. The browser records webm (Chrome, Edge, Android), m4a (Safari, iPhone) or ogg (Firefox), and Amazon Transcribe reads all three. The live site on Vercel takes recordings of up to 8 minutes, because Vercel stops a request after 5 minutes and the whole job runs inside one. Until a job finishes, the page shows the baby corn recipe and voice clips in `frontend/sample/`. After a recipe is on the page, open **Chat** and use **Talk to the recipe**. Type a question, tap a suggestion, or tap the mic and ask out loud. While you speak, the browser streams the audio to Amazon Transcribe and shows your words as they are heard. It sends the question after a short pause. If streaming isn't available, the browser sends the recorded question and the server writes it down with a short Transcribe job instead. Answers come only from the recipe and what the cook said. With **Speak answers** on, Amazon Polly's Kajal voice reads each answer in English or Hindi. Kannada answers are read by the phone's own voice, because Polly has no Kannada voice. **Hands-free** listens again after each answer, so the cook's family can keep their hands in the dough. **Hear the cook say step N** plays the cook's own clip for the step an answer is about. Earlier questions in the chat are sent along, so a follow-up such as "and how long?" makes sense. Sample questions use the timed transcript in `backend/sample_transcript.txt`.

You can also run the same pipeline from the command line:

```bash
python -m backend.pipeline recording.m4a
python -m backend.pipeline recording.m4a --languages kn-IN
python -m backend.pipeline --from-transcript output/<job>/transcript.json --recording samples/.../clip.m4a
```

This uploads the recording, transcribes it, writes a recipe, cuts a voice clip for each step, and saves the transcript, recipe and clips under `output/`. If the upload is a video, it also grabs frames from steps across the recording and asks the Bedrock vision model for a visual cue. A long video is capped at 30 frames, so later steps are included instead of only the first ones. Audio-only files skip that. `--from-transcript` rebuilds the recipe and clips from a saved transcript and does not call Transcribe. The raw transcript is left as it is. Pass `--output` to write into an existing folder; otherwise a new folder is created under `output/`.

The local demo recordings, if you have them, are:

- `samples/baby-corn-manchurian/clip.m4a` (about 6 minutes 46 seconds)
- `samples/dragon-fruit-halwa/clip.m4a` (about 6 minutes 5 seconds). Use `--languages kn-IN` for this one.

Run the tests with `pytest`. They don't need AWS.

## AWS services used

| Service | What it does here |
|---|---|
| Amazon S3 | Stores recordings, transcripts, voice clips and recipes |
| Amazon Transcribe | Turns Hindi, English, mixed Hindi-English, or Kannada speech into text with a time for every word. Streaming writes down spoken chat questions live |
| Amazon Bedrock | Runs the recipe agent, and the vision model that describes each video step. The vision model is `VISION_MODEL_ID`, or `global.anthropic.claude-haiku-5-5` when that is empty |
| Amazon Polly | Speaks chat answers in Indian English or Hindi with the Kajal generative voice |
| Strands Agents | AWS open-source agent framework that writes the recipe |

## Credits

Recordings, fonts and libraries, with links and licences, are in [docs/credits.md](docs/credits.md).

## AI tools used

- Claude Code (Claude Opus 5.5)
- Cursor's agent with Grok 4.7 / Grok Build

## Licence

[MIT](LICENSE)
