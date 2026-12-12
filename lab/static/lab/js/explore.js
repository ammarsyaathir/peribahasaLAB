/* Halaman Jelajah & Simpanan: carian langsung (debounce), tapis tema/jenis/tahap, muat lagi. */
import { $, $$, api, renderCard, skeletons, toast } from "./app.js";

const root = $("#explore");
const results = $("#results");
const count = $("#count");
const moreBtn = $("#more");
const fixed = root.dataset.bookmarked ? { bookmarked: "1" } : {};

const url = new URLSearchParams(location.search);
const state = {
  q: url.get("q") || "",
  theme: url.get("theme") || "",
  type: url.get("type") || "",
  difficulty: url.get("difficulty") || "",
  page: 1,
};

const qInput = $("#q");
const typeSel = $("#type");
const diffSel = $("#difficulty");
if (qInput) qInput.value = state.q;
if (typeSel) typeSel.value = state.type;
if (diffSel) diffSel.value = state.difficulty;
syncChips();

let controller = null;
let timer = null;

function syncChips() {
  $$("#theme-chips .chip").forEach((c) => c.classList.toggle("is-active", c.dataset.theme === state.theme));
}

function syncUrl() {
  const qs = new URLSearchParams();
  ["q", "theme", "type", "difficulty"].forEach((k) => state[k] && qs.set(k, state[k]));
  history.replaceState(null, "", qs.toString() ? "?" + qs : location.pathname);
}

async function load(reset = true) {
  if (reset) {
    state.page = 1;
    results.innerHTML = skeletons(6);
    moreBtn.hidden = true;
  }
  controller?.abort();
  controller = new AbortController();
  try {
    const data = await api("/peribahasa/", {
      params: { ...fixed, q: state.q, theme: state.theme, type: state.type, difficulty: state.difficulty, page: state.page },
      signal: controller.signal,
    });
    if (reset) results.replaceChildren();
    data.results.forEach((p) => results.appendChild(renderCard(p)));
    count.textContent = data.count
      ? `${data.count} peribahasa ditemui`
      : "";
    if (!data.count) {
      results.innerHTML = `<div class="empty" style="grid-column:1/-1"><span class="empty-emoji" aria-hidden="true">${
        root.dataset.bookmarked ? "⭐" : "🔍"
      }</span><p class="muted">${
        root.dataset.bookmarked
          ? "Belum ada simpanan. Ketik ☆ pada mana-mana kad untuk menyimpannya."
          : "Tiada peribahasa sepadan. Cuba kata kunci atau tema lain."
      }</p></div>`;
    }
    moreBtn.hidden = !data.next;
  } catch (err) {
    if (err.name === "AbortError") return;
    results.innerHTML = "";
    toast(err.message, "error");
  }
}

qInput?.addEventListener("input", () => {
  clearTimeout(timer);
  timer = setTimeout(() => { state.q = qInput.value.trim(); syncUrl(); load(); }, 280);
});
typeSel?.addEventListener("change", () => { state.type = typeSel.value; syncUrl(); load(); });
diffSel?.addEventListener("change", () => { state.difficulty = diffSel.value; syncUrl(); load(); });
$("#theme-chips")?.addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if (!chip) return;
  state.theme = chip.dataset.theme;
  syncChips(); syncUrl(); load();
});
moreBtn.addEventListener("click", () => { state.page += 1; load(false); });

load();
