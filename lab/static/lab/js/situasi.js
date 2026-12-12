/* Carian ikut situasi: hantar teks bebas ke /api/situasi/ dan paparkan sebab cadangan. */
import { $, $$, api, esc, renderCard, skeletons, toast } from "./app.js";

const form = $("#situasi-form");
const input = $("#sq");
const results = $("#results");
const count = $("#count");

async function search(q) {
  q = q.trim();
  if (q.length < 3) return toast("Taip sekurang-kurangnya 3 huruf.", "error");
  history.replaceState(null, "", "?q=" + encodeURIComponent(q));
  results.innerHTML = skeletons(3);
  count.textContent = "";
  try {
    const data = await api("/situasi/", { params: { q } });
    results.replaceChildren();
    if (!data.count) {
      results.innerHTML = `<div class="empty" style="grid-column:1/-1"><span class="empty-emoji" aria-hidden="true">🤔</span>
        <p class="muted">Tiada padanan untuk “${esc(q)}”. Cuba guna perkataan lain, contoh: <em>malas</em>, <em>sombong</em>, <em>jimat</em>, <em>bergaduh</em>.</p></div>`;
      return;
    }
    count.textContent = `${data.count} cadangan untuk “${q}”`;
    const maxScore = Math.max(...data.results.map((r) => r.score));
    data.results.forEach((p) => {
      const wrap = document.createElement("div");
      wrap.className = "pcard-wrap";
      const pct = Math.round((p.score / maxScore) * 100);
      const why = p.matched.length
        ? `<p class="hint" style="margin:.3rem 0">Sebab dicadangkan: ${p.matched.map((m) => `<span class="chip chip-sm">${esc(m)}</span>`).join(" ")}</p>`
        : `<p class="hint" style="margin:.3rem 0">Sebab dicadangkan: perkataan dalam maksud atau contoh ayat.</p>`;
      wrap.innerHTML = `<div class="bar" style="margin-bottom:.4rem" title="Padanan ${pct}%"><i style="width:${pct}%"></i></div>${why}`;
      wrap.appendChild(renderCard(p));
      results.appendChild(wrap);
    });
  } catch (err) {
    results.innerHTML = "";
    toast(err.message, "error");
  }
}

form.addEventListener("submit", (e) => { e.preventDefault(); search(input.value); });
$$("[data-example]").forEach((b) =>
  b.addEventListener("click", () => { input.value = b.dataset.example; search(b.dataset.example); })
);

const initial = new URLSearchParams(location.search).get("q");
if (initial) { input.value = initial; search(initial); }
