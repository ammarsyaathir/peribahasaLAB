import { $, $$, api, esc, toast } from "./app.js";

const form = $("#suggest-form");
const list = $("#my-suggestions");

async function loadList() {
  try {
    const items = await api("/suggestions/");
    list.innerHTML = items.length
      ? items.map((s) => `<li><span class="status ${esc(s.status)}">${esc(s.status_label)}</span>
          <b>${esc(s.text)}</b><br><small class="muted">${esc(s.meaning)}</small>
          ${s.admin_note ? `<br><small>Nota admin: ${esc(s.admin_note)}</small>` : ""}</li>`).join("")
      : '<li class="muted">Belum ada cadangan.</li>';
  } catch (err) {
    list.innerHTML = "";
    toast(err.message, "error");
  }
}

function showErrors(data) {
  $$(".error", form).forEach((e) => (e.textContent = ""));
  Object.entries(data || {}).forEach(([field, msgs]) => {
    const slot = $(`.error[data-for="${field}"]`, form) || $('.error[data-for="non_field_errors"]', form);
    if (slot) slot.textContent = [].concat(msgs).join(" ");
  });
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  showErrors(null);
  const btn = $("button[type=submit]", form);
  btn.disabled = true;
  try {
    await api("/suggestions/", {
      method: "POST",
      body: { text: form.text.value, meaning: form.meaning.value, example: form.example.value },
    });
    form.reset();
    toast("Cadangan dihantar. Terima kasih! 🙏", "ok");
    loadList();
  } catch (err) {
    if (err.status === 400) showErrors(err.data);
    else toast(err.message, "error");
  } finally {
    btn.disabled = false;
  }
});

loadList();
