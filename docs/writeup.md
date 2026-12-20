# Andaaz Se: writeup

## Problem

Family recipes often live in speech. Someone cooks, talks through what they are doing, and measures by feel. A written recipe made later tends to drop the cues that matter, like how the carrots should look before the milk goes in, or it turns "thoda sa" into a fake exact amount.

The Winter Hacks card for this problem:

> Record your dadi making gajar ka halwa and turn her running commentary into a recipe a first-timer can follow. Keep the cues that matter, like how the carrots should look before the milk goes in.

Winter makes this urgent. The festive dishes come round once a year: gajar ka halwa when the red carrots arrive, ellu bella and sakkare acchu for Sankranti, plum cake for Christmas, til ladoo for Lohri. Often one person in the family makes them, and everyone else only eats them. The season is when that person is in the kitchen and the family is home, so it is the one time a year to record them.

Andaaz Se is for the person who has that recording, or who can stand in the kitchen with a phone and make one, and then has to cook from it next year.

## What it does

You record the cook on a phone while they cook, with **Record while they cook**, or you add a recording you already have. The page accepts mp3, m4a, wav, mp4 or webm files of up to 20 minutes and under 200 MB, plus the webm, m4a or ogg recording the browser makes. The live site on Vercel takes up to 8 minutes, because Vercel stops a request after 5 minutes and the whole job runs inside one. While recording, the page keeps the screen awake and shows a timer. You choose **Hindi, English or both**, or **Kannada**.

The app then:

- stores the recording in Amazon S3
- transcribes it with Amazon Transcribe, with a time for every word
- asks a Strands Agents recipe agent on Amazon Bedrock to write steps a first-timer can follow
- cuts a short voice clip from the original recording for each step
- shows the recipe in the browser

On the recipe page you can tap a step to hear the cook say it. **Read in** shows the recipe in English, Hindi or Kannada, and **Sheet** or **Steps** switches between a printable sheet and one step at a time. Vague amounts stay in the cook's words and may carry a highlighted estimate. An amount the cook never said reads "amount not said", or is marked "assumed" when the recipe needs a guess. Missing or unclear amounts become questions under **Ask the cook**. **Send these questions on WhatsApp** opens WhatsApp with the questions and a link to the recipe, so the cook can answer from their own phone. Cues the cook gave, such as look, heat or time, appear on the step when they were said. The **Chat** tab opens with **Talk to the recipe**, a conversation with the recipe. You can type, tap a suggestion, or tap the mic and ask out loud in Hindi, English or Kannada. Your words appear while you speak, because the browser streams the audio to Amazon Transcribe. The question is sent after a short pause. Each answer comes back in the question's language and stays inside what the cook said. Amazon Polly's Kajal voice reads it aloud in English or Hindi. Polly has no Kannada voice, so the phone's own voice reads Kannada. With **Hands-free** on, the mic opens again after each answer, so someone with dough on their hands can keep asking. When an answer is about one step, **Hear the cook say step N** plays the cook's own clip. Sample questions use the timed transcript in `backend/sample_transcript.txt`.

Until a job finishes, the page shows the recipe and clips in `frontend/sample/`. That sample is the baby corn pipeline output from `output/20261219-095213-40b94f`: the same 39-step recipe, and the same 39 clip files.

## Saved runs

The command-line pipeline has written live jobs under `output/`. `samples/` and `output/` are gitignored.

`output/20261219-084705-daa267` holds a completed Transcribe file, a recipe titled "Crispy Chilli Baby Corn (Indo-Chinese starter)" with 23 steps, and 23 step clips. The transcript language times are `hi-IN` for 369.55 seconds. The recipe keeps spoken amounts such as "thoda sa" and "thode se paani", marks those ingredients as vague, and lists seven questions for the cook. Several steps in this recipe last longer than 8 seconds. The current schema asks the agent to keep each step within 8 seconds, and the clip cutter never writes a clip longer than 8 seconds, so some of these clips stop before the step's end time.

`output/20261219-085112-52dffe` holds a Kannada transcript, a recipe titled "Dragon Fruit Halwa" with 8 steps, and 8 clips. The recipe language mix is `kn-IN`. Salt is marked vague, with the spoken words "ruchige takka uppu swalpa". The recipe lists 16.5 kg of pulp. Each step lasts between 2 and 8 seconds.

`output/20261219-085112-bcae25` reuses the baby corn transcript from `20261219-084705-daa267`. The transcript file still carries that earlier job name. The new recipe has 26 steps, each between 2 and 8 seconds, and 26 clips.

`output/20261219-094557-ee59d8` reuses that same baby corn transcript again. The recipe has 31 steps, each between 2 and 8 seconds, and 31 clips. Kashmiri chilli powder is listed with no amount.

`output/20261219-095213-40b94f` reuses that transcript once more. The recipe has 39 steps, each between 2 and 8 seconds, and 39 clips. The don't-stir warning is written before the golden-brown step. The page sample is a copy of this recipe and these clips.

A later web job, `20261219-094844-a7aa3e`, uploaded the Kannada halwa recording through the same API the page uses. The finished page showed "Dragon Fruit Halwa", 10 steps, 10 clips, and salt marked vague as "ruchige takka uppu swalpa". That job lives in S3. It is not saved under `output/`.

These notes describe the saved files and that web job. They are not a tasting test.

## How it's built

The live site runs on Vercel. It reaches AWS as a dedicated IAM user whose access key is stored as an encrypted Vercel environment variable. The user's policy (`deploy/vercel-iam-policy.json`) allows only the demo bucket, Transcribe, the Bedrock models and Polly. The whole site shares a daily limit on AWS requests (`RATE_LIMIT_PER_DAY`), so a stranger can't run up the bill. A job that outlives Vercel's 5-minute limit is reported as failed with a message to try a shorter recording, instead of showing "writing" for ever.

The browser talks to a FastAPI app (`uvicorn backend.app:app`). The page asks for a presigned S3 upload URL, puts the file in the bucket, then starts a job. The server reports progress as transcribing, writing, clipping, then looking. When the job is done, the page loads the recipe, short-lived links to the voice clips, and a frame from each video step that was looked at.

The same pipeline can run from the command line with `python -m backend.pipeline`. `--from-transcript` rebuilds the recipe and clips from a saved transcript and does not call Transcribe.

| Piece | Role |
|---|---|
| Amazon S3 | Holds the upload, the Transcribe JSON, the recipe JSON and the mp3 clips |
| Amazon Transcribe | Batch transcription. Two or more language codes use mixed-language identification. A single code, such as `kn-IN`, starts a single-language job |
| Timed segments | Words from Transcribe are grouped into short lines, split on sentence ends, long pauses, or length, so each line can fit a voice clip |
| Strands Agents on Amazon Bedrock | Reads the timed transcript and returns a structured recipe. Pydantic checks the recipe. If a rule fails, the agent can correct itself, up to three attempts |
| ffmpeg, via imageio-ffmpeg | Cuts a 2 to 8 second clip around each step, and grabs video frames for the visual cues |
| Amazon Bedrock vision | Looks at those frames and writes a visual cue for the step. The model is `VISION_MODEL_ID`, or Claude Haiku 5.5 when that is empty |
| Amazon Transcribe streaming | Writes down a spoken chat question while it is asked. The server signs a 5-minute WebSocket link, and the browser sends 16 kHz audio in AWS's event-stream format. When streaming isn't available, the recorded question goes to the server and a short batch job reads it |
| Strands Agents on Amazon Bedrock, for chat | Answers a question from the recipe and the timed transcript, in the question's language, with the last few turns as context. It never gives an exact amount the cook didn't say |
| Amazon Polly | Speaks a chat answer in Indian English or Hindi. Kajal's generative voice is used first, then the neural voice if generative is unavailable |
| FastAPI and the static page in `frontend/` | Upload, progress and the recipe view |

The recipe schema keeps the cook's spoken quantity, an optional estimate, and a `vague` flag. The agent prompt tells the model never to invent an exact amount the cook did not say. Step start and end times must be copied from the transcript lines. Each step must last at most 8 seconds.

Kannada is offered on its own. Transcribe cannot pick Kannada out of a mixed-language recording, so the page and the command line both treat `kn-IN` as a single-language job.

## The hard part

Three things are easy to get wrong.

**Timing.** A voice clip only helps if it starts when the cook is actually saying that step. Transcribe gives word times. The app turns those words into short lines, and the agent must copy start and end times from those lines. ffmpeg then adds a little air around the words and keeps the clip between 2 and 8 seconds. The first saved baby corn recipe still has steps longer than that clip window. The later saved baby corn recipe and the Kannada halwa recipe keep each step inside 2 to 8 seconds.

**Vague amounts.** Home cooks say "thoda sa", "a little", or "andaaz se". The useful recipe keeps those words, marks them as guesses, and asks the cook when the amount could spoil the dish. The hard part is refusing to fill the gap with a confident number. The saved baby corn recipes keep "thoda sa" on the extra salt and give an estimate marked as such. The saved Kannada halwa recipe does the same with "swalpa" salt.

**Hindi, English and Kannada.** Kitchen talk is often mixed. The default Transcribe job listens for Indian English and Hindi together. Kannada needs its own job. The saved baby corn transcript still labels the speech as Hindi. The transcript can also mishear dish names, so the agent gets a short kitchen glossary and is told to ask the cook when it still cannot tell.

The Winter Hacks brief also names a harder cue: lining up what the cook says with what they do, including gestures the microphone cannot capture. For a video upload, this version grabs frames from steps across the recording and asks a Bedrock vision model for a visual cue. It does not read gestures, and an audio-only recording works from speech and timing alone.

## What I'd do next

- Let the cook answer the WhatsApp questions by voice note, and fold the answers back into the recipe.
- Run long recordings as a queued job, so the live site can take recordings longer than 8 minutes.
- Add photos for visual cues the microphone cannot capture.
- Support other spoken how-tos, not only recipes.
- Handle mixed Kannada if Transcribe later supports detecting it with other languages.

## Credits

See [credits.md](credits.md).

## AI tools used

- Claude Code (Claude Opus 5.5)
- Cursor's agent with Grok 4.7 / Grok Build
