/* PeribahasaLab · modul teras: API, kad peribahasa, toast, suara, mod gelap, PWA. */

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
export const isAuth = document.body.dataset.auth === "1";

export const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function cookie(name) {
  const m = document.cookie.match("(?:^|; )" + name + "=([^;]*)");
  return m ? decodeURIComponent(m[1]) : "";
}
// Token dibaca dari cookie supaya sentiasa terkini selepas log masuk/keluar.
export const csrf = () => cookie("csrftoken") || $('meta[name="csrf-token"]')?.content || "";

/** Pembalut fetch untuk API JSON. Lontar Error (dengan .status, .data) jika respons bukan 2xx. */
export async function api(path, { method = "GET", body, params, signal } = {}) {
  let url = "/api" + path;
  if (params) {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== "" && v != null) qs.set(k, v);
    });
    if ([...qs].length) url += "?" + qs;
  }
  const headers = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (method !== "GET") headers["X-CSRFToken"] = csrf();
  const res = await fetch(url, {
    method, headers, signal, credentials: "same-origin",
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  let data = null;
  try { data = await res.json(); } catch (_) { /* tiada badan JSON */ }
  if (!res.ok) {
    const err = new Error((data && (data.detail || data.error)) || "Ralat semasa menghubungi pelayan.");
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

export function toast(message, type = "info", ms = 3400) {
  const box = $("#toasts");
  if (!box) return;
  const el = document.createElement("div");
  el.className = "toast " + type;
  el.setAttribute("role", type === "error" ? "alert" : "status");
  el.innerHTML = message;
  box.appendChild(el);
  setTimeout(() => el.remove(), ms);
}

export function needLogin() {
  const next = encodeURIComponent(location.pathname + location.search);
  toast(`Sila <a href="${document.body.dataset.loginUrl}?next=${next}">log masuk</a> dahulu.`, "error", 5000);
}

let noMalayVoiceWarned = false;
let currentAudio = null;

// Mesti sama dengan slug() dalam scripts/generate_audio.py
const slug = (t) => t.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");

/** Suara yang boleh dipilih. "peranti" = suara dalam peranti (Web Speech API). */
export const VOICES = [
  { id: "yasmin", label: "Yasmin (perempuan)" },
  { id: "osman", label: "Osman (lelaki)" },
  { id: "husein", label: "Husein (lelaki, AI)" },
  { id: "shafiqah", label: "Shafiqah (perempuan, AI)" },
  { id: "elevenlabs", label: "ElevenLabs (AI)" },
  { id: "google", label: "Google (perempuan)" },
  { id: "peranti", label: "Suara peranti" },
];

let availableIds = null; // diisi selepas semakan fail audio

export function getVoice() {
  try {
    const v = localStorage.getItem("pl-voice");
    if (VOICES.some((x) => x.id === v)) return v;
  } catch (_) { /* abaikan */ }
  return "yasmin";
}

/** Mainkan audio Melayu pilihan pengguna; jika fail tiada, guna suara peranti. */
export function speak(text) {
  if (currentAudio) { currentAudio.pause(); currentAudio = null; }
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  let voice = getVoice();
  // Jika suara pilihan tiada fail audio, guna suara AI pertama yang ada.
  if (availableIds && voice !== "peranti" && !availableIds.includes(voice)) {
    voice = availableIds.find((x) => x !== "peranti") || "peranti";
  }
  if (voice === "peranti") return speakDevice(text);
  const base = document.body.dataset.audioBase || "/static/lab/audio/";
  const a = new Audio(`${base}${voice}/${slug(text)}.mp3`);
  currentAudio = a;
  a.addEventListener("error", () => speakDevice(text), { once: true });
  a.play().catch(() => {});
}

function speakDevice(text) {
  if (!("speechSynthesis" in window)) {
    toast("Pelayar anda tidak menyokong suara.", "error");
    return;
  }
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  // Hanya suara Bahasa Melayu (ms-MY / ms). Tiada penggantian ke suara Indonesia.
  const voices = speechSynthesis.getVoices();
  const v = voices.find((x) => /^ms[-_]MY$/i.test(x.lang)) || voices.find((x) => /^ms/i.test(x.lang));
  u.lang = "ms-MY";
  if (v) {
    u.voice = v;
  } else if (!noMalayVoiceWarned) {
    noMalayVoiceWarned = true;
    toast("Peranti ini tiada suara Bahasa Melayu. Pasang suara Melayu dalam tetapan Text-to-speech peranti (Bahasa: Melayu).", "error", 7000);
  }
  u.rate = 0.9;
  speechSynthesis.speak(u);
}

/** Bina kad peribahasa yang boleh diterbalikkan (flip). */
export function renderCard(p) {
  const el = document.createElement("article");
  el.className = "pcard";
  el.dataset.id = p.id;
  const chips = (p.themes || [])
    .map((t) => `<a class="chip chip-sm" href="/jelajah/?theme=${esc(t.slug)}">${esc(t.emoji)} ${esc(t.name)}</a>`)
    .join("");
  const dots = "●".repeat(p.difficulty) + "○".repeat(3 - p.difficulty);
  el.innerHTML = `
    <div class="flip" role="button" tabindex="0" aria-pressed="false" aria-label="${esc(p.text)}. Ketik untuk lihat maksud">
      <div class="flip-inner">
        <div class="face front">
          <div class="face-top"><span class="emoji" aria-hidden="true">${esc(p.emoji)}</span><span class="badge">${esc(p.type_label)}</span></div>
          <h3 class="ptext">${esc(p.text)}</h3>
          <p class="hint">Ketik untuk lihat maksud ↻</p>
        </div>
        <div class="face back">
          <div class="face-top"><span class="label">Maksud</span><span class="level" title="Tahap kesukaran">${dots}</span></div>
          <p class="meaning">${esc(p.meaning)}</p>
          ${p.literal ? `<p class="literal"><strong>Gambaran:</strong> ${esc(p.literal)}</p>` : ""}
          ${p.example ? `<blockquote class="example">${esc(p.example)}</blockquote>` : ""}
        </div>
      </div>
    </div>
    <div class="pactions">
      <div class="chips">${chips}</div>
      <div class="btn-row">
        <button class="icon-btn speak-btn" type="button" data-text="${esc(p.text)}" aria-label="Sebut peribahasa">🔊</button>
        <button class="icon-btn bm-btn" type="button" data-id="${p.id}" aria-pressed="${!!p.is_bookmarked}" aria-label="Simpan peribahasa">${p.is_bookmarked ? "★" : "☆"}</button>
        <a class="icon-btn" href="/p/${p.id}/" aria-label="Lihat butiran">↗</a>
      </div>
    </div>`;
  return el;
}

export function skeletons(n = 6) {
  return Array.from({ length: n }, () => '<div class="skeleton skeleton-card" aria-hidden="true"></div>').join("");
}

/* ---------------- pengendali global (delegasi acara) ---------------- */
document.addEventListener("click", async (e) => {
  const flip = e.target.closest(".flip");
  if (flip) {
    const on = flip.classList.toggle("is-flipped");
    flip.setAttribute("aria-pressed", on);
    return;
  }
  const sp = e.target.closest(".speak-btn");
  if (sp) return speak(sp.dataset.text);

  const cp = e.target.closest(".copy-btn");
  if (cp) {
    try { await navigator.clipboard.writeText(cp.dataset.text); toast("Disalin ke papan klip.", "ok"); }
    catch (_) { toast("Tidak dapat menyalin.", "error"); }
    return;
  }
  const bm = e.target.closest(".bm-btn");
  if (bm) {
    if (!isAuth) return needLogin();
    bm.disabled = true;
    try {
      const r = await api("/bookmarks/toggle/", { method: "POST", body: { id: Number(bm.dataset.id) } });
      $$(`.bm-btn[data-id="${r.id}"]`).forEach((b) => {
        b.setAttribute("aria-pressed", r.bookmarked);
        b.textContent = r.bookmarked ? "★" : "☆";
      });
      toast(r.bookmarked ? "Disimpan ★" : "Dikeluarkan daripada simpanan", "ok", 1800);
      if (!r.bookmarked && $("#explore[data-bookmarked]")) {
        const card = bm.closest(".pcard");
        card?.classList.add("card-fade-out");
        setTimeout(() => card?.remove(), 300);
      }
    } catch (err) {
      err.status === 403 ? needLogin() : toast(err.message, "error");
    } finally {
      bm.disabled = false;
    }
  }
});

document.addEventListener("keydown", (e) => {
  const flip = e.target.closest?.(".flip");
  if (flip && (e.key === "Enter" || e.key === " ")) {
    e.preventDefault();
    flip.click();
  }
});

/* ---------------- mod gelap ---------------- */
$("#theme-toggle")?.addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("pl-theme", next); } catch (_) { /* abaikan */ }
});

/* ---------------- PWA ---------------- */
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}
let deferredInstall = null;
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  deferredInstall = e;
  const btn = $("#install-btn");
  if (btn) btn.hidden = false;
});
$("#install-btn")?.addEventListener("click", async () => {
  if (!deferredInstall) return;
  deferredInstall.prompt();
  await deferredInstall.userChoice;
  deferredInstall = null;
  $("#install-btn").hidden = true;
});

/* Pemilih suara: hanya papar suara yang fail audionya wujud */
const voiceSel = $("#voice-select");
if (voiceSel) {
  const base = document.body.dataset.audioBase || "/static/lab/audio/";
  const probe = slug("Bagai aur dengan tebing");
  const has = async (id) => {
    if (id === "peranti") return true;
    try { return (await fetch(`${base}${id}/${probe}.mp3`, { method: "HEAD" })).ok; } catch (_) { return false; }
  };
  Promise.all(VOICES.map(async (v) => ((await has(v.id)) ? v : null))).then((list) => {
    const ok = list.filter(Boolean);
    availableIds = ok.map((v) => v.id);
    voiceSel.innerHTML = ok.map((v) => `<option value="${v.id}">${v.label}</option>`).join("");
    if (!ok.some((v) => v.id === getVoice())) { try { localStorage.setItem("pl-voice", ok[0].id); } catch (_) { /* abaikan */ } }
    voiceSel.value = getVoice();
    voiceSel.hidden = ok.length < 2;
  });
  voiceSel.addEventListener("change", () => {
    try { localStorage.setItem("pl-voice", voiceSel.value); } catch (_) { /* abaikan */ }
    speak("Bagai aur dengan tebing");
    toast(`Suara: ${VOICES.find((v) => v.id === voiceSel.value).label}`, "ok");
  });
}
