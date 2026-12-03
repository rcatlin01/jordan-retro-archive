const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

const $ = (sel) => document.querySelector(sel);
const els = {
  q: $("#q"), model: $("#model"), year: $("#year"), sort: $("#sort"),
  chips: $("#chips"), grid: $("#grid"), count: $("#count"),
  dialog: $("#detail"), detailBody: $("#detail-body"),
};

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dateLabel = (r) => (r.month ? `${MONTHS[r.month - 1]} ${r.year}` : String(r.year));
const swatch = (r) =>
  `<div class="swatch">${r.colors.map((c) => `<span style="background:${esc(c)}"></span>`).join("")}<b class="num">${r.model}</b></div>`;

let releases = [];

async function init() {
  const res = await fetch("data/releases.json");
  releases = (await res.json()).map((r, i) => ({ ...r, id: i }));

  const models = [...new Set(releases.map((r) => r.model))].sort((a, b) => a - b);
  const years = [...new Set(releases.map((r) => r.year))].sort((a, b) => b - a);
  els.model.insertAdjacentHTML("beforeend", models.map((m) => `<option value="${m}">AJ${m}</option>`).join(""));
  els.year.insertAdjacentHTML("beforeend", years.map((y) => `<option>${y}</option>`).join(""));
  els.chips.innerHTML = ["", ...models]
    .map((m) => `<button class="chip" data-model="${m}" aria-pressed="${m === ""}">${m === "" ? "All" : "AJ" + m}</button>`)
    .join("");

  // Restore state from URL so filtered views are shareable.
  const p = new URLSearchParams(location.search);
  els.q.value = p.get("q") ?? "";
  els.model.value = p.get("model") ?? "";
  els.year.value = p.get("year") ?? "";
  els.sort.value = p.get("sort") ?? "newest";

  for (const el of [els.q, els.model, els.year, els.sort]) el.addEventListener("input", render);
  els.chips.addEventListener("click", (e) => {
    const chip = e.target.closest(".chip");
    if (!chip) return;
    els.model.value = chip.dataset.model;
    render();
  });
  els.grid.addEventListener("click", (e) => {
    const card = e.target.closest(".card");
    if (card) openDetail(releases[card.dataset.id]);
  });

  render();
}

function filtered() {
  const q = els.q.value.trim().toLowerCase();
  const model = els.model.value;
  const year = els.year.value;
  const list = releases.filter(
    (r) =>
      (!model || String(r.model) === model) &&
      (!year || String(r.year) === year) &&
      (!q || [r.name, r.nickname, r.styleCode, `aj${r.model}`].join(" ").toLowerCase().includes(q))
  );
  const key = (r) => r.year * 100 + (r.month ?? 0);
  const sorters = {
    newest: (a, b) => key(b) - key(a),
    oldest: (a, b) => key(a) - key(b),
    model: (a, b) => a.model - b.model || key(a) - key(b),
  };
  return list.sort(sorters[els.sort.value] ?? sorters.newest);
}

function render() {
  const list = filtered();

  for (const chip of els.chips.children) chip.setAttribute("aria-pressed", chip.dataset.model === els.model.value);
  els.count.textContent = `${list.length} release${list.length === 1 ? "" : "s"}`;

  els.grid.innerHTML = list.length
    ? list
        .map(
          (r) => `
      <button class="card" data-id="${r.id}" aria-label="${esc(r.name)} ${esc(r.nickname)}">
        ${swatch(r)}
        <div class="meta">
          <div class="nick">${esc(r.nickname)}</div>
          <div class="line">${esc(r.name)}</div>
          <div class="row"><span>${dateLabel(r)}</span><span class="code">${esc(r.styleCode ?? "")}</span></div>
        </div>
      </button>`
        )
        .join("")
    : `<p class="empty">No releases match those filters.</p>`;

  const p = new URLSearchParams();
  if (els.q.value) p.set("q", els.q.value);
  if (els.model.value) p.set("model", els.model.value);
  if (els.year.value) p.set("year", els.year.value);
  if (els.sort.value !== "newest") p.set("sort", els.sort.value);
  history.replaceState(null, "", p.size ? `?${p}` : location.pathname);
}

function openDetail(r) {
  const others = releases.filter((x) => x.model === r.model && x.nickname === r.nickname && x.id !== r.id);
  els.detailBody.innerHTML = `
    ${swatch(r)}
    <div class="body">
      <h2>${esc(r.nickname)}</h2>
      <div class="line">${esc(r.name)}</div>
      <dl>
        <dt>Released</dt><dd>${dateLabel(r)}</dd>
        <dt>Model</dt><dd>Air Jordan ${r.model}</dd>
        <dt>Style code</dt><dd class="code">${esc(r.styleCode ?? "—")}</dd>
        ${r.colorway ? `<dt>Colorway</dt><dd>${esc(r.colorway)}</dd>` : ""}
        ${r.notes ? `<dt>Notes</dt><dd>${esc(r.notes)}</dd>` : ""}
        <dt>Source</dt><dd>${r.source ? `<a href="${esc(r.source)}" target="_blank" rel="noopener">House of Heat guide</a>` : "Unverified (seed data)"}</dd>
        ${others.length ? `<dt>Other releases</dt><dd>${others.map(dateLabel).join(", ")}</dd>` : ""}
      </dl>
    </div>`;
  els.dialog.showModal();
}

init().catch((err) => {
  els.grid.innerHTML = `<p class="empty">Couldn't load release data. Serve this folder over HTTP (see README).</p>`;
  console.error(err);
});
