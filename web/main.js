import { loadPyodide } from "pyodide";

const term = document.getElementById("term");
const cmd = document.getElementById("cmd");
const sendBtn = document.getElementById("send");
const statusbar = document.getElementById("statusbar");

let pyodide;
let pyGame;

function printLine(text = "") {
  const div = document.createElement("div");
  div.className = "line";
  div.innerHTML = render(text);
  term.appendChild(div);
  term.scrollTop = term.scrollHeight;
}

function printPrompt(text) {
  const div = document.createElement("div");
  div.className = "line prompt";
  div.textContent = text;
  term.appendChild(div);
  term.scrollTop = term.scrollHeight;
}

function setStatus(texts = []) {
  statusbar.innerHTML = "";
  texts.forEach(t => {
    const span = document.createElement("span");
    span.textContent = t;
    statusbar.appendChild(span);
  });
}

function localSave(key, dataObj) {
  try {
    localStorage.setItem(key, JSON.stringify(dataObj));
    return true;
  } catch (e) {
    return false;
  }
}

function localLoad(key) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : null;
  } catch (e) {
    return null;
  }
}

function render(text) {
  const esc = (s) => s.replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
  let t = esc(text || "");
  t = t.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  if (t.startsWith("::")) t = `<em style="display:block;padding-left:12px;">${t.slice(2)}</em>`;
  return t;
}

async function init() {
  printLine("Загрузка ядра алхимии...");
  pyodide = await loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v0.25.1/full/" });

  // Mount our python files into FS
  await loadPythonSources();

  // Expose JS bridge
  pyodide.globals.set("js_save", (key, json_str) => {
    try {
      localStorage.setItem(key, json_str);
      return true;
    } catch {
      return false;
    }
  });
  pyodide.globals.set("js_load", (key) => {
    try {
      return localStorage.getItem(key) || "";
    } catch {
      return "";
    }
  });

  await pyodide.runPythonAsync(`
from game.engine import GameEngine
ENGINE = GameEngine()
  `);

  pyGame = pyodide.globals.get("ENGINE");

  const intro = pyGame.start();
  printLine(intro);
  setStatus(getStatus());

  printPrompt("Вводите команды. Пример: осмотреть стол, инвентарь, состояние, сохранить, загрузить.");

}

function getStatus() {
  const s = pyGame.status();
  return [ `Локация: ${s.location}`, `Смесь: P${s.mixture.potential}/S${s.mixture.stability}/C${s.mixture.purity}` ];
}

async function handleCommand(raw) {
  const input = (raw || "").trim();
  if (!input) return;
  printLine("› " + input);

  // Quick client-side helpers for save/load keywords, but Python also handles them.
  if (input.toLowerCase() === "очистить") {
    term.innerHTML = "";
    return;
  }

  const out = pyGame.handle(input);
  if (out) printLine(out);

  setStatus(getStatus());
}

sendBtn.addEventListener("click", () => {
  handleCommand(cmd.value);
  cmd.value = "";
  cmd.focus();
});
cmd.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    handleCommand(cmd.value);
    cmd.value = "";
  }
});

init().then(() => {
  printLine("Готово.");
}).catch(err => {
  console.error(err);
  printLine("Ошибка инициализации: " + err.message);
});

// New: load Python sources from separate files and write to Pyodide FS
async function loadPythonSources() {
  const paths = [
    "game/engine.py",
    "game/models.py",
    "game/environment.py",
    "game/serialization.py",
    "game/__init__.py",
    "game/world.py",
    "game/world/state.py",
    "game/world/actions_basic.py",
    "game/world/actions_cauldron.py",
    "game/world/actions_transmute.py",
    "game/world/journal.py"
  ];
  const dirSet = new Set();
  function ensureDir(path) {
    const parts = path.split("/").slice(0, -1);
    let accum = "";
    for (const d of parts) {
      accum += (accum ? "/" : "") + d;
      if (!dirSet.has(accum)) {
        try { pyodide.FS.mkdir(accum); } catch {}
        dirSet.add(accum);
      }
    }
  }
  for (const path of paths) {
    ensureDir(path);
    const res = await fetch(path);
    if (!res.ok) throw new Error("Не удалось загрузить " + path);
    const content = await res.text();
    pyodide.FS.writeFile(path, content);
  }
}