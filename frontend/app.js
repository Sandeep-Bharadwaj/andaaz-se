// Uploads a recording, follows its progress and shows the recipe.
// The API it talks to is described in backend/app.py.

const FORMATS = ["mp3", "m4a", "wav", "mp4"];
const MAX_MINUTES = 15;
const MAX_BYTES = 200 * 1024 * 1024;
const STAGES = [
  { id: "uploading", label: "Uploading the recording", service: "Amazon S3" },
  { id: "transcribing", label: "Writing down what the cook says", service: "Amazon Transcribe" },
  { id: "writing", label: "Turning it into steps", service: "Strands Agents" },
  { id: "clipping", label: "Cutting a voice clip for each step", service: "ffmpeg" },
];

const $ = (id) => document.getElementById(id);
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

// Builds elements from text only, so nothing a model wrote can become markup.
function el(tag, props, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.filter((child) => child != null));
  return node;
}

// ---------- The wave in the header ----------

// Loudness of 22 seconds of the sample recording
const LOUDNESS = [
  0.63, 0.81, 0.56, 0.74, 0.46, 0.28, 0.41, 0.46, 0.56, 0.31, 0.21, 0.16, 0.64, 0.37, 0.57, 0.24, 0.27, 0.25,
  0.53, 0.42, 0.16, 0.54, 1.0, 0.97, 0.94, 0.75, 0.54, 0.59, 0.73, 0.65, 0.86, 0.58, 0.81, 0.77, 0.72, 0.31,
  0.3, 0.31, 0.44, 0.74, 0.85, 0.65, 0.5, 0.58, 0.8, 0.79, 0.64, 0.75, 0.62, 0.82, 0.77, 0.56, 0.23, 0.38,
  0.83, 0.87, 0.82, 0.32, 0.13, 0.13, 0.62, 0.79, 0.85, 0.6, 0.23, 0.7, 0.79, 0.36, 0.63, 0.29, 0.12, 0.24,
];
const EVEN = 0.14;
const ramp = (x, from, to) => Math.min(1, Math.max(0, (x - from) / (to - from)));

// `evenness(x)` says how settled the bar at x (0 to 1) is: 0 is raw voice, 1 is even.
function drawWave(evenness, shift = 0) {
  [...$("wave").children].forEach((bar, i) => {
    const loud = LOUDNESS[(i + shift) % LOUDNESS.length];
    const settled = evenness(i / (LOUDNESS.length - 1));
    bar.style.transform = `scaleY(${loud + (EVEN - loud) * settled})`;
  });
}

const drawRestingWave = () => drawWave((x) => ramp(x, 0.4, 0.7));

// While a recipe is being made, the voice keeps moving and settles from the left.
let stageIndex = 0;
let waveTimer;
function startWave() {
  let shift = 0;
  const step = () => drawWave((x) => 1 - ramp(x, stageIndex / STAGES.length, stageIndex / STAGES.length + 0.1), shift++);
  step();
  if (!reducedMotion) waveTimer = setInterval(step, 500);
}
function stopWave() {
  clearInterval(waveTimer);
}

// ---------- Playing the cook's voice ----------

const voice = new Audio();
let current = null; // the step whose clip is loaded

function toggleVoice(step, url) {
  if (current !== step) {
    current?.classList.remove("playing");
    current?.style.removeProperty("--played");
    current = step;
    voice.src = url;
  }
  if (voice.paused) voice.play().catch(() => step.classList.remove("playing"));
  else voice.pause();
}

voice.onplay = () => {
  current.classList.add("playing");
  const follow = () => {
    current.style.setProperty("--played", voice.currentTime / voice.duration || 0);
    if (!voice.paused) requestAnimationFrame(follow);
  };
  follow();
};
voice.onpause = () => current.classList.remove("playing");
voice.onended = () => current.style.removeProperty("--played");
voice.onerror = () => (current.querySelector("time").textContent = "Can't play. Reload the page.");

// Shapes the progress bar like the clip itself and returns the clip's length.
// If the clip can't be read, the bar stays a plain line.
async function drawVoice(bar, url) {
  const bytes = await (await fetch(url)).arrayBuffer();
  const sound = await new OfflineAudioContext(1, 1, 22050).decodeAudioData(bytes);
  const samples = sound.getChannelData(0);
  const count = 44;
  const size = Math.floor(samples.length / count);
  const loudness = Array.from({ length: count }, (_, i) =>
    Math.sqrt(samples.subarray(i * size, (i + 1) * size).reduce((sum, sample) => sum + sample * sample, 0) / size)
  );
  const loudest = Math.max(...loudness, 0.01);
  const rects = loudness.map((loud, i) => {
    const height = Math.max(8, (loud / loudest) * 100);
    return `<rect x="${i * 10 + 2}" y="${(100 - height) / 2}" width="6" height="${height}"/>`;
  });
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${count * 10} 100" preserveAspectRatio="none">${rects.join("")}</svg>`;
  bar.style.mask = `url("data:image/svg+xml,${encodeURIComponent(svg)}") center / 100% 100% no-repeat`;
  return sound.duration;
}

// ---------- Showing a recipe ----------

const languageName = new Intl.DisplayNames("en", { type: "language" });

function describeFacts({ servings, language_mix }) {
  const languages = Object.entries(language_mix).sort((a, b) => b[1] - a[1]);
  const spoken = languages.map(([code, share]) => {
    const name = languageName.of(code.split("-")[0]);
    return languages.length > 1 ? `${Math.round(share * 100)}% ${name}` : name;
  });
  return [servings && `Serves ${servings}.`, spoken.length && `Spoken in ${spoken.join(", ")}.`].filter(Boolean).join(" ");
}

function ingredientRow({ name, spoken_quantity: spoken, estimate, vague }) {
  const row = el("li", {}, el("b", { textContent: name }));
  if (vague) {
    if (spoken) row.append(el("q", { className: "vague", textContent: spoken }));
    if (estimate) row.append(el("mark", { textContent: estimate }));
  } else {
    if (spoken && estimate) row.append(el("q", { textContent: spoken }));
    if (spoken || estimate) row.append(el("span", { textContent: estimate || spoken }));
  }
  if (!spoken && !estimate) row.append(el("span", { className: "none", textContent: "amount not said" }));
  return row;
}

function stepRow(step, clipUrl, spokenLang) {
  const detail = (label, text) => text && el("p", { className: "detail" }, el("b", { textContent: `${label}: ` }), text);
  const body = el(
    "div",
    {},
    el("p", { className: "instruction", textContent: step.instruction }),
    step.original_words ? el("p", { className: "said" }, el("q", { lang: spokenLang, textContent: step.original_words })) : null
  );
  const row = el("li", {}, el("span", { className: "n", textContent: step.n }), body);
  row.classList.toggle("has-words", Boolean(step.original_words));

  if (clipUrl) {
    const wave = el("span", { className: "voice-wave" });
    const length = el("time");
    const button = el("button", { type: "button", className: "play" });
    button.setAttribute("aria-label", `Play or pause the cook's voice for step ${step.n}`);
    body.append(el("div", { className: "voice" }, button, wave, length));
    row.classList.add("has-voice");
    row.onclick = (event) => {
      const selectingText = event.target !== button && getSelection().toString();
      if (!selectingText) toggleVoice(row, clipUrl);
    };
    drawVoice(wave, clipUrl)
      .then((seconds) => (length.textContent = `${Math.round(seconds)} s`))
      .catch(() => {});
  }

  const heat = step.heat && step.heat[0].toUpperCase() + step.heat.slice(1);
  body.append(
    ...[detail("Ready when", step.cue), detail("Heat", heat), detail("Time", step.time_hint)].filter(Boolean),
    ...step.vague_notes.map((note) => el("p", { className: "note", textContent: note }))
  );
  return row;
}

let currentJob = null; // null means the sample recipe
let currentClips = {};
let answerStep = null;

function showRecipe({ recipe, clips = {}, job_id = null }, source = "") {
  voice.pause();
  speechSynthesis.cancel();
  currentJob = job_id;
  currentClips = clips;
  answerStep = null;
  const mainLanguage = Object.entries(recipe.language_mix).sort((a, b) => b[1] - a[1])[0]?.[0].split("-")[0];
  const spokenLang = mainLanguage ? `${mainLanguage}-Latn` : "";

  $("source").textContent = source;
  $("name").textContent = recipe.title;
  $("facts").textContent = describeFacts(recipe);
  $("ingredients").replaceChildren(...recipe.ingredients.map(ingredientRow));
  $("vague-key").hidden = !recipe.ingredients.some((ingredient) => ingredient.vague);
  $("questions").replaceChildren(...recipe.questions_for_cook.map((question) => el("li", { textContent: question })));
  $("ask").hidden = !recipe.questions_for_cook.length;
  $("steps").replaceChildren(...recipe.steps.map((step) => stepRow(step, clips[step.n], spokenLang)));
  $("hint").hidden = !Object.keys(clips).length;
  $("view").hidden = !recipe.steps.some((step) => step.original_words);
  $("answer").hidden = true;
  $("answer-actions").hidden = true;
  $("recipe").hidden = false;
}

async function showSample() {
  const sample = await (await fetch("sample/recipe.json", { cache: "no-store" })).json();
  showRecipe(sample, sample.source);
}

$("view").onchange = (event) => ($("steps").dataset.view = event.target.value);

// ---------- Making a recipe ----------

function showPanel(id) {
  for (const panel of ["upload", "progress", "done"]) $(panel).hidden = panel !== id;
}

// Tells screen readers what changed, once per change.
function announce(text) {
  if ($("status").textContent !== text) $("status").textContent = text;
}

const stageRows = STAGES.map(({ label, service }) =>
  el("li", {}, el("span", { textContent: label }), el("small", { textContent: service }))
);
$("stages").append(...stageRows);

function showStage(id, note = "") {
  stageIndex = STAGES.findIndex((stage) => stage.id === id);
  stageRows.forEach((row, i) => {
    const isCurrent = i === stageIndex;
    row.className = isCurrent ? "current" : i < stageIndex ? "finished" : "";
    row.setAttribute("aria-current", isCurrent ? "step" : "false");
    row.firstChild.textContent = STAGES[i].label + (isCurrent ? note : "");
    if (isCurrent) announce(STAGES[i].label);
  });
  $("waiting").textContent =
    id === "uploading"
      ? "Keep this page open until the upload finishes."
      : "You can close this page now. Its link brings you back to the recipe.";
}

function showProblem(message) {
  $("problem").textContent = message;
  $("problem").hidden = !message;
}

// The server is out of reach or having trouble. The same request may work in a moment.
class TryAgain extends Error {}

async function api(path, body) {
  const options = body && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
  const response = await fetch(path, options).catch(() => {
    throw new TryAgain("Can't reach the server. Check your connection and try again.");
  });
  const payload = await response.json().catch(() => ({}));
  if (response.status === 404 && !body) throw new Error("We couldn't find that recipe. The link may be wrong.");
  if (!response.ok) {
    const detail = typeof payload.detail === "string" ? payload.detail : "";
    if (response.status < 500 && detail) throw new Error(detail);
    throw new TryAgain("Something went wrong on our side. Try again in a minute.");
  }
  return payload;
}

// fetch() can't report upload progress, so this uses XMLHttpRequest.
function upload(url, file, contentType) {
  return new Promise((resolve, reject) => {
    const fail = () => reject(new Error("The upload didn't finish. Check your connection and try again."));
    const request = new XMLHttpRequest();
    request.open("PUT", url);
    request.setRequestHeader("Content-Type", contentType);
    request.upload.onprogress = ({ loaded, total }) => showStage("uploading", `, ${Math.round((loaded / total) * 100)}%`);
    request.onload = () => (request.status < 300 ? resolve() : fail());
    request.onerror = fail;
    request.send(file);
  });
}

async function followJob(jobId) {
  for (;;) {
    try {
      const job = await api(`jobs/${encodeURIComponent(jobId)}`);
      if (job.status === "done") return job;
      if (job.status === "failed") throw new Error(job.error);
      showStage(job.status);
    } catch (error) {
      if (!(error instanceof TryAgain)) throw error;
      // The job carries on without this page, so keep its link and keep asking.
      $("waiting").textContent = "Can't reach the server. Still trying…";
    }
    await new Promise((resolve) => setTimeout(resolve, 3000));
  }
}

async function run(getJobId) {
  showProblem("");
  showPanel("progress");
  startWave();
  try {
    const jobId = await getJobId();
    history.replaceState(null, "", `#job=${encodeURIComponent(jobId)}`);
    showStage("transcribing");
    showRecipe(await followJob(jobId));
    drawWave(() => 1);
    showPanel("done");
    announce("Your recipe is ready");
    seeRecipe();
  } catch (error) {
    history.replaceState(null, "", location.pathname);
    showPanel("upload");
    showProblem(error.message);
    drawRestingWave();
    showSample();
  } finally {
    stopWave();
  }
}

const seeRecipe = () => $("recipe").scrollIntoView({ behavior: reducedMotion ? "auto" : "smooth" });
$("see").onclick = seeRecipe;

// ---------- Choosing a file ----------

let file = null;

const canDrop = matchMedia("(hover: hover)").matches; // phones have nothing to drag
const FILE_HINT = `${canDrop ? "or drop one here. " : ""}mp3, m4a, wav or mp4, up to ${MAX_MINUTES} minutes.`;

function setFile(recording) {
  file = recording;
  $("chosen").textContent = file ? file.name : FILE_HINT;
  $("choose").textContent = file ? "Choose another" : "Choose a recording";
  $("choose").classList.toggle("quiet", Boolean(file));
  $("start").hidden = !file;
}

function minutesLong(recording) {
  return new Promise((resolve) => {
    const probe = new Audio(URL.createObjectURL(recording));
    probe.onloadedmetadata = () => resolve(Number.isFinite(probe.duration) ? probe.duration / 60 : null);
    // Some browsers can't read a format Transcribe accepts, or never answer.
    probe.onerror = () => resolve(null);
    setTimeout(resolve, 4000, null);
  });
}

let picked = null; // the latest choice, even if it turns out to be unusable

async function choose(recording) {
  if (!recording) return;
  picked = recording;
  setFile(null);
  $("chosen").textContent = recording.name;
  showProblem("");

  const format = recording.name.split(".").pop().toLowerCase();
  if (!FORMATS.includes(format)) return showProblem(`That's a .${format} file. Use an mp3, m4a, wav or mp4.`);
  if (recording.size > MAX_BYTES) return showProblem("That recording is too large. Use a file under 200 MB.");
  const minutes = await minutesLong(recording);
  if (recording !== picked) return;
  if (minutes > MAX_MINUTES)
    return showProblem(`That recording is over ${Math.floor(minutes)} minutes long. Trim it to ${MAX_MINUTES} minutes or less.`);

  setFile(recording);
}

$("file").onchange = (event) => choose(event.target.files[0]);

$("drop").ondragover = (event) => {
  event.preventDefault();
  $("drop").classList.add("over");
};
$("drop").ondragleave = () => $("drop").classList.remove("over");
$("drop").ondrop = (event) => {
  event.preventDefault();
  $("drop").classList.remove("over");
  choose(event.dataTransfer.files[0]);
};

$("upload").onsubmit = (event) => {
  event.preventDefault();
  const languages = new FormData(event.target).get("languages").split(",");
  run(async () => {
    showStage("uploading");
    const { job_id, upload_url, content_type } = await api("upload-url", { filename: file.name });
    await upload(upload_url, file, content_type);
    await api("jobs", { job_id, languages });
    return job_id;
  });
};

$("again").onclick = () => {
  history.replaceState(null, "", location.pathname);
  location.reload();
};

function speakAnswer(text) {
  speechSynthesis.cancel();
  const spoken = new SpeechSynthesisUtterance(text);
  spoken.lang = "en-IN";
  speechSynthesis.speak(spoken);
}

$("question").onsubmit = async (event) => {
  event.preventDefault();
  const question = $("ask-text").value.trim();
  if (!question) return;
  $("answer").hidden = false;
  $("answer").textContent = "Looking through the recipe…";
  $("answer-actions").hidden = true;
  try {
    const path = currentJob ? `jobs/${encodeURIComponent(currentJob)}/ask` : "sample/ask";
    const result = await api(path, { question });
    answerStep = result.step;
    $("answer").textContent = result.answer;
    $("answer-actions").hidden = false;
    $("hear-step").hidden = !(answerStep && currentClips[answerStep]);
    speakAnswer(result.answer);
  } catch (error) {
    $("answer").textContent = error.message;
  }
};

$("speak").onclick = () => speakAnswer($("answer").textContent);
$("hear-step").onclick = () => {
  const row = $("steps").children[answerStep - 1];
  if (row && currentClips[answerStep]) toggleVoice(row, currentClips[answerStep]);
};

// ---------- Start ----------

setFile(null);
$("wave").append(...LOUDNESS.map(() => el("i")));
drawRestingWave();

window.onhashchange = () => location.reload(); // someone opened a recipe's link in this tab
const jobInLink = new URLSearchParams(location.hash.slice(1)).get("job");
if (jobInLink) run(async () => jobInLink);
else showSample();
