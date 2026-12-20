# Credits

## Recordings

The full recordings are not in this repository. Local copies, when present, live under `samples/` and are gitignored. Thirty-nine voice clips, one per step of the baby corn sample recipe, are in `frontend/sample/`. Those clip files match the clips saved in `output/20261219-095213-40b94f`.

| Clip | By | Licence | Changes |
|---|---|---|---|
| [Restaurant Style Crispy Baby Corn Manchurian Recipe](https://www.youtube.com/watch?v=ujwRuTAPmr4) ([Wikimedia Commons copy](https://commons.wikimedia.org/wiki/File:Restaurant_Style_Crispy_Baby_Corn_Manchurian_Recipe_-_Indo_Chinese_Starter_-_Crispy_Chilli_Baby_Corn.webm)) | [Kitchen ke kisse by Diksha](https://www.youtube.com/@KitchenkekissebyDiksha) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Audio extracted. Local files: `samples/baby-corn-manchurian/source.webm` and `samples/baby-corn-manchurian/clip.m4a`. Short step clips from a pipeline run are in `frontend/sample/`. |
| [Delicious Dragon Fruit Halwa Making](https://www.youtube.com/watch?v=2scmyPUvymA) ([Wikimedia Commons copy](https://commons.wikimedia.org/wiki/File:Delicious_Dragon_Fruit_Halwa_Making_-_Halwa_recipe.webm)) | [Bhat 'n' Bhat](https://www.youtube.com/@BhatnBhat) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Audio extracted. Local files: `samples/dragon-fruit-halwa/source.webm`, `samples/dragon-fruit-halwa/clip.m4a` and `samples/dragon-fruit-halwa/subtitles.en.srt`. |
| [Bisi Bele Bath Recipe](https://www.youtube.com/watch?v=jD_pWKP6EhU) | [Bhat 'n' Bhat](https://www.youtube.com/@BhatnBhat) | Creative Commons Attribution | Website demo one, Kannada. Local file: `samples/demo-kn/bisi-bele.webm`. Finished job `20261219-205348-cea4b1`. |
| [Gajar Ka Halwa Recipe](https://www.youtube.com/watch?v=1yFn_cyDDr0) | [Kitchen ke kisse by Diksha](https://www.youtube.com/@KitchenkekissebyDiksha) | Creative Commons Attribution | Website demo two, Hindi. Local file: `samples/demo-gajar-halwa/source.webm`. Finished job `20261219-201631-0ca7d6`. |
| [Easy and Yummy Egg Macaroni Pasta Recipe](https://www.youtube.com/watch?v=Pe09rx3rih4) | Shiuly Gaikwad India | Creative Commons Attribution | Website demo three, English. Local file: `test-assets/Pe09rx3rih4 - Easy and Yummy Egg Macaroni Pasta Recipe.mp4`. Finished job `20261219-152029-d18d5c`. |

The sample recipe in `frontend/sample/recipe.json` is pipeline output from the baby corn recording. Its recipe body matches `output/20261219-095213-40b94f/recipe.json`. The dragon fruit halwa recording remains a Kannada test clip. A pipeline recipe from that recording is saved locally in `output/20261219-085112-52dffe`.

The website demos are the three finished jobs above: Kannada bisi bele bath, Hindi gajar ka halwa, and English egg pasta. They replace the long baby corn job `20261219-152203-8ad98c`.

Live pipeline output from these recordings is saved locally under `output/` and is gitignored. That output includes transcripts, recipes and step clips cut from the same CC BY 3.0 audio.

## Fonts

| Font | By | Licence |
|---|---|---|
| [Anek Latin](https://fonts.google.com/specimen/Anek+Latin) | Ek Type | SIL Open Font License 1.1 |
| [Tiro Devanagari Hindi](https://fonts.google.com/specimen/Tiro+Devanagari+Hindi) | Tiro Typeworks: John Hudson, Fiona Ross, Paul Hanslow | SIL Open Font License 1.1 |

The page loads both from Google Fonts.

## Libraries

| Library | Used for | Licence |
|---|---|---|
| [boto3](https://github.com/boto/boto3), [botocore](https://github.com/boto/botocore) and [awscrt](https://github.com/awslabs/aws-crt-python) | Talking to AWS | Apache-2.0 |
| [FastAPI](https://github.com/fastapi/fastapi) | Web API and serving the recipe page | MIT |
| [Starlette](https://github.com/Kludex/starlette) | Static files and HTTP, via FastAPI | BSD-3-Clause |
| [Uvicorn](https://github.com/Kludex/uvicorn) | Running the web app | BSD-3-Clause |
| [Strands Agents](https://github.com/strands-agents/harness-sdk) | Recipe agent | Apache-2.0 |
| [Pydantic](https://github.com/pydantic/pydantic) | Recipe schema | MIT |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Loading settings from `.env` | BSD-3-Clause |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Local speech-to-text for the recipe pipeline | MIT |
| [CTranslate2](https://github.com/OpenNMT/CTranslate2) | Running the Whisper model on this machine | MIT |
| [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) | Providing the ffmpeg binary used to cut clips | BSD-2-Clause |
| [FFmpeg](https://ffmpeg.org/) | Cutting a voice clip for each step and reading recording length | GPL-3.0-or-later for the Windows build bundled here (`ffmpeg -L` reports GPL version 3 or later) |
| [pytest](https://github.com/pytest-dev/pytest) | Tests | MIT |
| [HTTPX](https://github.com/encode/httpx) | FastAPI TestClient in tests | BSD-3-Clause |
| Amazon Polly | Speaking recipe answers | AWS service |

TODO: confirm the FFmpeg licence on macOS and Linux. imageio-ffmpeg downloads a platform-specific binary, and only the Windows build in this workspace was checked.
