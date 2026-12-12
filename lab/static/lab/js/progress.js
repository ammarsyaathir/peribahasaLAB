import { $, api, esc, toast } from "./app.js";

const root = $("#progress-root");

function bar(label, value, total) {
  const pct = total ? Math.round((value / total) * 100) : 0;
  return `<div class="bar-row"><span>${label}</span>
    <div class="bar" role="img" aria-label="${value} daripada ${total}"><i style="width:${pct}%"></i></div>
    <b>${value}/${total}</b></div>`;
}

(async () => {
  let d;
  try { d = await api("/progress/"); }
  catch (err) {
    if (err.status === 403) return (location.href = document.body.dataset.loginUrl + "?next=/kemajuan/");
    root.innerHTML = "";
    return toast(err.message, "error");
  }
  const acc = d.accuracy ?? 0;
  const maxBox = Math.max(1, ...Object.values(d.boxes));
  const boxNames = { 1: "Baharu / Lupa", 2: "Mula ingat", 3: "Hampir", 4: "Kuat", 5: "Dikuasai" };

  root.innerHTML = `
    <div class="kpis">
      <div class="kpi"><b>${d.streak}🔥</b><span>hari berturut-turut</span></div>
      <div class="kpi"><b>${d.mastered}</b><span>dikuasai (kotak 4-5)</span></div>
      <div class="kpi"><b>${d.seen}/${d.total}</b><span>telah dipelajari</span></div>
      <div class="kpi"><b>${d.due}</b><span>perlu diulang kaji</span></div>
    </div>

    <div class="two-col" style="margin-top:1rem">
      <section class="panel">
        <h2 class="section-title" style="margin-top:0">Ketepatan</h2>
        <div class="ring" style="--pct:${acc}" role="img" aria-label="Ketepatan ${d.accuracy === null ? "belum ada" : acc + " peratus"}"><span>${d.accuracy === null ? "–" : acc + "%"}</span></div>
        <p class="muted center">${d.accuracy === null ? "Mulakan latihan untuk lihat ketepatan anda." : "Jawapan betul daripada semua percubaan."}</p>
        <div class="btn-row center"><a class="btn" href="/latihan/">Berlatih sekarang</a></div>
      </section>

      <section class="panel">
        <h2 class="section-title" style="margin-top:0">14 hari lepas</h2>
        <div class="days" role="img" aria-label="Aktiviti belajar 14 hari">${d.days.map((x) =>
          `<span class="day ${x.active ? "on" : ""}" title="${x.date}${x.active ? " · belajar" : ""}"></span>`).join("")}</div>
        <h2 class="section-title">Kotak Leitner</h2>
        <div class="bars">${[1, 2, 3, 4, 5].map((b) => bar(boxNames[b], d.boxes[b], maxBox)).join("")}</div>
      </section>
    </div>

    <section class="panel">
      <h2 class="section-title" style="margin-top:0">Penguasaan ikut tema</h2>
      <div class="bars">${d.themes.map((t) => bar(`${esc(t.emoji)} ${esc(t.name)}`, t.mastered, t.total)).join("")}</div>
    </section>`;
})();
