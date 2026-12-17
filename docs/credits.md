# Credits

## Recordings

The full recordings are not in this repository. Nine voice clips of a few seconds each, cut from the halwa video, are in `frontend/sample/`.

| Clip | By | Licence | Changes |
|---|---|---|---|
| [Restaurant Style Crispy Baby Corn Manchurian Recipe](https://www.youtube.com/watch?v=ujwRuTAPmr4) ([Wikimedia Commons copy](https://commons.wikimedia.org/wiki/File:Restaurant_Style_Crispy_Baby_Corn_Manchurian_Recipe_-_Indo_Chinese_Starter_-_Crispy_Chilli_Baby_Corn.webm)) | [Kitchen ke kisse by Diksha](https://www.youtube.com/@KitchenkekissebyDiksha) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Audio extracted |
| [Delicious Dragon Fruit Halwa Making](https://www.youtube.com/watch?v=2scmyPUvymA) ([Wikimedia Commons copy](https://commons.wikimedia.org/wiki/File:Delicious_Dragon_Fruit_Halwa_Making_-_Halwa_recipe.webm)) | [Bhat 'n' Bhat](https://www.youtube.com/@BhatnBhat) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Audio extracted, short clips cut from it |

The sample recipe in `frontend/sample/recipe.json` is a stand-in until our own pipeline makes one. Claude Code wrote it from the halwa video's [English subtitles](https://commons.wikimedia.org/wiki/TimedText:Delicious_Dragon_Fruit_Halwa_Making_-_Halwa_recipe.webm.en.srt) on Wikimedia Commons.

## Fonts

| Font | By | Licence |
|---|---|---|
| [Anek Latin](https://fonts.google.com/specimen/Anek+Latin) | Ek Type | SIL Open Font License 1.1 |
| [Tiro Devanagari Hindi](https://fonts.google.com/specimen/Tiro+Devanagari+Hindi) | Tiro Typeworks: John Hudson, Fiona Ross, Paul Hanslow | SIL Open Font License 1.1 |

The page loads both from Google Fonts.

## Libraries

| Library | Used for | Licence |
|---|---|---|
| [boto3](https://github.com/boto/boto3) and [awscrt](https://github.com/awslabs/aws-crt-python) | Talking to AWS | Apache-2.0 |
| [Pydantic](https://github.com/pydantic/pydantic) | Recipe schema | MIT |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Loading settings from `.env` | BSD-3-Clause |
| [pytest](https://github.com/pytest-dev/pytest) | Tests | MIT |
