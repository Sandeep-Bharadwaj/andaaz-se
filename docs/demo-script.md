# Demo video outline (under 3 minutes)

This file is a filming outline. This repository does not contain a demo video.

Film the real page at http://localhost:8000 after `uvicorn backend.app:app`. Do not invent AWS screenshots.

Saved command-line jobs already exist on this machine under `output/`. `samples/` and `output/` are gitignored.

Until a job finishes, the page shows the baby corn sample in `frontend/sample/`. That sample is pipeline output: the recipe matches `output/20261219-095213-40b94f`, and the 39 clips are the same files. You can tap a step, switch **Plain English** / **Cook's words**, point out a wavy vague amount, and ask a question about the recipe. Say that the sample came from the command-line pipeline.

A finished browser-path job already exists: `http://localhost:8000/#job=20261219-094844-a7aa3e`. That job uploaded the Kannada halwa recording through the same API the page uses and finished as "Dragon Fruit Halwa" with 10 steps and 10 clips.

Demo audio, if the local files are present:

- `samples/baby-corn-manchurian/clip.m4a`, with **Hindi, English or both**
- `samples/dragon-fruit-halwa/clip.m4a`, with **Kannada**

| Time | Show |
|---|---|
| 0:00 to 0:20 | The problem: family recipes arrive as speech, with amounts like "thoda sa" and cues like how the food should look. Play a short clip from one of the CC BY 3.0 sample recordings if you have it locally. |
| 0:20 to 0:40 | The idea: upload that recording and get steps a first-timer can follow. On the page, show the language choice: **Hindi, English or both**, or **Kannada**. Mention that Kannada is a separate option. |
| 0:40 to 1:50 | Show the upload controls, then open the finished job `http://localhost:8000/#job=20261219-094844-a7aa3e` rather than waiting through Transcribe on camera. Show **Dragon Fruit Halwa**, tap a step and hear the cook, point out the wavy `swalpa` salt, **Things to ask the cook**, and the **Plain English** / **Cook's words** switch. You can also show the baby corn sample, **Ask about this recipe**, and **Hear the answer** in the Polly voice. |
| 1:50 to 2:30 | AWS on screen (required), only from a real console or terminal: S3 objects for the upload, transcript, recipe and clips; the Transcribe job and its language setting; the Strands agent code; one architecture slide. TODO: capture these from a real run. Local `output/` folders show transcript, recipe and clips, but they are not AWS console screenshots. |
| 2:30 to 2:55 | What's next: recording in the browser, photos for cues, other spoken how-tos. |
| End card | Repo link and name |

Saved jobs you can open while filming, after reading the recipe in each folder:

- `output/20261219-084705-daa267`: baby corn, 23 steps. Several steps last longer than 8 seconds, and the clips are capped at 8 seconds.
- `output/20261219-085112-52dffe`: Dragon Fruit Halwa, 8 steps, Kannada.
- `output/20261219-085112-bcae25`: baby corn, 26 steps, rebuilt from the earlier baby corn transcript.
- `output/20261219-095213-40b94f`: baby corn, 39 steps, rebuilt from the same transcript. This is the recipe now shown as the page sample.
- Web job `20261219-094844-a7aa3e`: Dragon Fruit Halwa, 10 steps, opened at `http://localhost:8000/#job=20261219-094844-a7aa3e`.
