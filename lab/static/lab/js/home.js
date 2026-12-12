import { $, renderCard } from "./app.js";

const raw = $("#daily-data")?.textContent;
const slot = $("#daily-card");
if (slot) {
  try {
    const p = raw ? JSON.parse(raw) : null;
    slot.replaceChildren(
      p ? renderCard(p) : Object.assign(document.createElement("p"), { textContent: "Belum ada peribahasa." })
    );
  } catch (_) {
    slot.textContent = "Tidak dapat memaparkan peribahasa hari ini.";
  }
}
