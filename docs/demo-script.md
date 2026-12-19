# Demo video outline (under 3 minutes)

This file is a filming outline. This repository does not contain a demo video.

Film the live site, https://andaaz-se-amber.vercel.app, or the local page after `uvicorn backend.app:app`. AWS has to be visible on screen, so film the real AWS console or terminal for the AWS part. Do not use mock screenshots.

The best recording for the video is a real one: a family member making a winter dish (gajar ka halwa, ellu bella, til ladoo), recorded with **Record while they cook** on a phone. Get their permission to show it. Keep it under 8 minutes for the live site. If you can't record one, use a sample recording from `docs/credits.md`, with its credit on screen.

| Time | Show |
|---|---|
| 0:00 to 0:20 | The problem: every winter there is a dish only one person in the family can make, and they measure by feel ("thoda sa", "jab tak rang badal jaaye"). |
| 0:20 to 0:50 | On a phone, open the site, press **Record while they cook**, show the timer and the cook talking, then **Stop and make the recipe**. Show the progress steps: uploading, writing down what the cook says, turning it into steps, cutting voice clips. |
| 0:50 to 1:50 | The finished recipe: tap a step to hear the cook say it, switch **Read in** to Hindi or Kannada, point out a vague amount kept in the cook's words, then open **Chat**. Tap the mic and ask out loud, for example "kitna namak daalna hai?". Show the words appearing live (Transcribe streaming) and the answer read aloud (Amazon Polly). Ask a follow-up ("and how long?") to show it remembers the chat. Then press **Send these questions on WhatsApp** under **Ask the cook**. |
| 1:50 to 2:35 | AWS on screen, from the real console: the S3 bucket with the upload, transcript, recipe and clips for this job; the Amazon Transcribe job with its language setting; the Bedrock model in the code (`backend/agent.py`, Strands Agents); Polly. Mention that Vercel reaches AWS as an IAM user that can only touch this bucket and these services, and that the site has a daily request limit. |
| 2:35 to 2:55 | What's next: the cook answers the questions by voice note, and longer recordings run as a queued job. |
| End card | Repo link, live link and the name |

If a job is slow on camera, cut to the finished recipe instead of waiting. A job from a 1-minute recording took under a minute on the live site; a 6-minute one took about 3 minutes 15 seconds.
