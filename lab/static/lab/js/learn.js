/* Halaman Latihan: 4 mod (kad Leitner, padankan, lengkapkan, dalam ayat). */
import { $, $$, api, esc, isAuth, renderCard, toast } from "./app.js";

const stage = $("#stage");
const tabs = $$(".tab");
const MODES = { kad: flashMode, padan: matchMode, lengkap: fillMode, ayat: contextMode };
let runId = 0; // elak keadaan lumba apabila pengguna menukar tab pantas

const loader = () => '<div class="skeleton skeleton-card" aria-hidden="true"></div>';
const sendAnswer = (id, correct, mode) =>
  api("/practice/answer/", { method: "POST", body: { id, correct, mode } }).catch(() => null);

function setMode(mode, replaceUrl = true) {
  if (!MODES[mode]) mode = "kad";
  tabs.forEach((t) => t.setAttribute("aria-selected", t.dataset.mode === mode));
  if (replaceUrl) history.replaceState(null, "", "?mode=" + mode);
  const id = ++runId;
  MODES[mode](() => id === runId);
}

function summary({ title, score, total, again, streak }) {
  const pct = total ? Math.round((score / total) * 100) : 0;
  const msg = pct === 100 ? "Sempurna! 🎉" : pct >= 60 ? "Bagus, teruskan! 👏" : "Jangan putus asa, ulang lagi 💪";
  stage.innerHTML = `
    <div class="summary">
      <p class="muted">${esc(title)}</p>
      <div class="score">${score}/${total}</div>
      <p>${msg}</p>
      ${streak ? `<p class="muted">Streak anda: ${streak} hari 🔥</p>` : ""}
      ${!isAuth ? '<p class="muted">Log masuk untuk menyimpan kemajuan dan streak.</p>' : ""}
      <div class="btn-row">
        <button class="btn" id="again" type="button">Ulang lagi</button>
        ${isAuth ? '<a class="btn btn-ghost" href="/kemajuan/">Lihat kemajuan</a>' : ""}
      </div>
    </div>`;
  $("#again").addEventListener("click", again);
}

/* ------------------------------------------------ 1. Kad ulang kaji */
async function flashMode(alive) {
  stage.innerHTML = loader();
  let data;
  try { data = await api("/flashcards/", { params: { n: 10 } }); }
  catch (err) { return toast(err.message, "error"); }
  if (!alive()) return;
  const cards = data.cards;
  if (!cards.length) {
    stage.innerHTML = '<div class="empty"><span class="empty-emoji">🎉</span><p class="muted">Tiada kad untuk diulang kaji. Cuba mod lain atau kembali esok.</p></div>';
    return;
  }
  let i = 0, known = 0, streak = 0;
  const total = cards.length;

  const show = () => {
    if (!alive()) return;
    if (i >= total) return summary({ title: "Kad ulang kaji", score: known, total, streak, again: () => setMode("kad", false) });
    const p = cards[i];
    const boxLabel = p.box === 0 ? "Kad baharu" : `Kotak ${p.box}/5`;
    stage.innerHTML = `
      <div class="progressbar" aria-hidden="true"><span style="width:${(i / total) * 100}%"></span></div>
      <p class="muted center">Kad ${i + 1} daripada ${total} · ${boxLabel}${data.due_count ? ` · ${data.due_count} perlu diulang` : ""}</p>
      <div id="slot"></div>
      <p class="hint center">Cuba ingat maksudnya dahulu, kemudian ketik kad untuk semak.</p>
      <div class="btn-row">
        <button class="btn btn-ghost" id="no" type="button">Belum tahu</button>
        <button class="btn" id="yes" type="button">Tahu ✓</button>
      </div>`;
    $("#slot").appendChild(renderCard(p));
    const answer = async (ok) => {
      $("#no").disabled = $("#yes").disabled = true;
      if (ok) known++;
      try {
        const r = await api("/flashcards/review/", { method: "POST", body: { id: p.id, known: ok } });
        if (r.saved) streak = r.streak;
      } catch (_) { /* teruskan walaupun gagal simpan */ }
      i++;
      show();
    };
    $("#no").addEventListener("click", () => answer(false));
    $("#yes").addEventListener("click", () => answer(true));
  };
  show();
}

/* ------------------------------------------------ 2. Padankan */
async function matchMode(alive) {
  stage.innerHTML = loader();
  let d;
  try { d = await api("/practice/padan/", { params: { n: 5 } }); }
  catch (err) { return toast(err.message, "error"); }
  if (!alive()) return;
  const n = d.pairs.length;
  let selected = null, solved = 0, firstTry = 0;
  const tried = new Set();

  stage.innerHTML = `
    <div class="progressbar" aria-hidden="true"><span id="mbar" style="width:0"></span></div>
    <p class="muted">Seret peribahasa ke maksudnya, atau ketik satu peribahasa kemudian ketik maksudnya.</p>
    <div class="match">
      <div class="col" id="left">${d.pairs.map((p) =>
        `<button type="button" class="mitem" draggable="true" data-id="${p.id}">${esc(p.emoji)} ${esc(p.text)}</button>`).join("")}</div>
      <div class="col" id="right">${d.meanings.map((m) =>
        `<button type="button" class="mdrop" data-id="${m.id}">${esc(m.meaning)}</button>`).join("")}</div>
    </div>`;
  const left = $("#left"), right = $("#right");

  const attempt = (pid, mid) => {
    const a = $(`.mitem[data-id="${pid}"]`, left);
    const b = $(`.mdrop[data-id="${mid}"]`, right);
    if (!a || !b || a.classList.contains("is-done") || b.classList.contains("is-done")) return;
    const ok = pid === mid;
    const first = !tried.has(pid);
    tried.add(pid);
    if (ok) {
      a.classList.remove("is-selected");
      a.classList.add("is-done"); b.classList.add("is-done");
      a.disabled = b.disabled = true;
      solved++;
      if (first) firstTry++;
      $("#mbar").style.width = (solved / n) * 100 + "%";
      if (first) sendAnswer(pid, true, "padan");
      if (solved === n) setTimeout(() => alive() && summary({ title: "Padankan (betul kali pertama)", score: firstTry, total: n, again: () => setMode("padan", false) }), 500);
    } else {
      [a, b].forEach((x) => { x.classList.add("is-wrong"); setTimeout(() => x.classList.remove("is-wrong"), 400); });
      if (first) sendAnswer(pid, false, "padan");
    }
    selected = null;
    $$(".mitem", left).forEach((x) => x.classList.remove("is-selected"));
  };

  left.addEventListener("click", (e) => {
    const it = e.target.closest(".mitem");
    if (!it || it.classList.contains("is-done")) return;
    $$(".mitem", left).forEach((x) => x.classList.remove("is-selected"));
    if (selected === it.dataset.id) { selected = null; return; }
    selected = it.dataset.id;
    it.classList.add("is-selected");
  });
  right.addEventListener("click", (e) => {
    const dr = e.target.closest(".mdrop");
    if (dr && selected) attempt(Number(selected), Number(dr.dataset.id));
  });
  left.addEventListener("dragstart", (e) => {
    const it = e.target.closest(".mitem");
    if (it) e.dataTransfer.setData("text/plain", it.dataset.id);
  });
  right.addEventListener("dragover", (e) => {
    const dr = e.target.closest(".mdrop");
    if (dr) { e.preventDefault(); dr.classList.add("is-over"); }
  });
  right.addEventListener("dragleave", (e) => e.target.closest(".mdrop")?.classList.remove("is-over"));
  right.addEventListener("drop", (e) => {
    e.preventDefault();
    const dr = e.target.closest(".mdrop");
    if (!dr) return;
    dr.classList.remove("is-over");
    const pid = Number(e.dataTransfer.getData("text/plain"));
    if (pid) attempt(pid, Number(dr.dataset.id));
  });
}

/* ------------------------------------------- 3 & 4. Kuiz pilihan jawapan */
function runQuiz({ questions, mode, title, renderPrompt, options, isCorrect, again, alive }) {
  let i = 0, score = 0, streak = 0;
  const total = questions.length;

  const show = () => {
    if (!alive()) return;
    if (i >= total) return summary({ title, score, total, streak, again });
    const q = questions[i];
    const opts = options(q);
    stage.innerHTML = `
      <div class="progressbar" aria-hidden="true"><span style="width:${(i / total) * 100}%"></span></div>
      <p class="muted center">Soalan ${i + 1} daripada ${total}</p>
      <div class="quiz-q">${renderPrompt(q)}</div>
      <div class="options ${mode === "lengkap" ? "two" : ""}" role="group" aria-label="Pilihan jawapan">
        ${opts.map((o) => `<button type="button" class="opt" data-value="${esc(o.value)}">${esc(o.label)}</button>`).join("")}
      </div>
      <div id="fb"></div>`;
    $$(".opt").forEach((btn) =>
      btn.addEventListener("click", async () => {
        const ok = isCorrect(q, btn.dataset.value);
        $$(".opt").forEach((b) => {
          b.disabled = true;
          if (isCorrect(q, b.dataset.value)) b.classList.add("is-right");
        });
        if (!ok) btn.classList.add("is-wrong");
        if (ok) score++;
        $("#fb").innerHTML = `
          <div class="feedback ${ok ? "ok" : "no"}" role="status">
            <strong>${ok ? "Betul! ✅" : "Belum tepat ❌"}</strong>
            <p class="ptext" style="margin:.4rem 0;font-size:1.1rem">${esc(q.text)}</p>
            <p style="margin:0">${esc(q.meaning)}</p>
          </div>
          <div class="btn-row"><button class="btn" id="next" type="button">${i + 1 === total ? "Lihat keputusan" : "Seterusnya →"}</button></div>`;
        $("#next").focus();
        $("#next").addEventListener("click", () => { i++; show(); });
        const r = await sendAnswer(q.id, ok, mode);
        if (r?.saved) streak = r.streak;
      })
    );
  };
  show();
}

const withBlank = (s) => esc(s).replace(/_____/g, '<span class="blank">&nbsp;&nbsp;&nbsp;&nbsp;</span>');

async function fillMode(alive) {
  stage.innerHTML = loader();
  let d;
  try { d = await api("/practice/lengkap/", { params: { n: 6 } }); }
  catch (err) { return toast(err.message, "error"); }
  if (!alive()) return;
  if (!d.questions.length) { stage.innerHTML = '<p class="muted center">Tiada soalan tersedia.</p>'; return; }
  runQuiz({
    questions: d.questions, mode: "lengkap", title: "Lengkapkan peribahasa", alive,
    renderPrompt: (q) => `<p class="label">Lengkapkan peribahasa</p><p class="ptext big">${withBlank(q.masked)}</p>`,
    options: (q) => q.options.map((o) => ({ value: o, label: o })),
    isCorrect: (q, v) => v === q.answer,
    again: () => setMode("lengkap", false),
  });
}

async function contextMode(alive) {
  stage.innerHTML = loader();
  let d;
  try { d = await api("/practice/ayat/", { params: { n: 6 } }); }
  catch (err) { return toast(err.message, "error"); }
  if (!alive()) return;
  if (!d.questions.length) { stage.innerHTML = '<p class="muted center">Tiada soalan tersedia.</p>'; return; }
  runQuiz({
    questions: d.questions, mode: "ayat", title: "Peribahasa dalam ayat", alive,
    renderPrompt: (q) => `<p class="label">Pilih peribahasa yang sesuai</p><blockquote class="example" style="font-size:1.05rem">${withBlank(q.sentence)}</blockquote>`,
    options: (q) => q.options.map((o) => ({ value: String(o.id), label: o.text })),
    isCorrect: (q, v) => String(q.answer) === String(v),
    again: () => setMode("ayat", false),
  });
}

/* ------------------------------------------------ mula */
tabs.forEach((t) => t.addEventListener("click", () => setMode(t.dataset.mode)));
setMode($("#tabs").dataset.initial, false);
