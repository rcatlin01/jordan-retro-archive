const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const $ = (s) => document.querySelector(s);
const els = { q: $("#q"), year: $("#year"), models: $("#models"), rows: $("#rows"), count: $("#count") };

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dateLabel = (r) => (r.month ? `${MONTHS[r.month - 1]} ${r.year}` : String(r.year));
const swatch = (r) => `<span class="sw">${r.colors.map((c) => `<i style="background:${esc(c)}"></i>`).join("")}</span>`;

let releases = [];
const state = { model: "", sort: "date", dir: -1, open: null };

async function init() {
  const res = await fetch("data/releases.json");
  releases = (await res.json()).map((r, i) => ({
    ...r, id: i, key: r.year * 100 + (r.month ?? 0),
    hay: [r.name, r.nickname, r.colorway, r.styleCode, `aj${r.model}`].join(" ").toLowerCase(),
  }));

  const counts = new Map();
  for (const r of releases) counts.set(r.model, (counts.get(r.model) ?? 0) + 1);
  const models = [...counts.keys()].sort((a, b) => a - b);
  els.models.innerHTML =
    `<button data-model="">All<span>${releases.length}</span></button>` +
    models.map((m) => `<button data-model="${m}">Air Jordan ${m}<span>${counts.get(m)}</span></button>`).join("");
  const years = [...new Set(releases.map((r) => r.year))].sort((a, b) => b - a);
  els.year.insertAdjacentHTML("beforeend", years.map((y) => `<option>${y}</option>`).join(""));

  const p = new URLSearchParams(location.search);
  els.q.value = p.get("q") ?? "";
  els.year.value = p.get("year") ?? "";
  state.model = p.get("model") ?? "";
  if (p.get("sort")) state.sort = p.get("sort");
  if (p.get("dir")) state.dir = p.get("dir") === "asc" ? 1 : -1;

  els.q.addEventListener("input", render);
  els.year.addEventListener("input", render);
  els.models.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (b) { state.model = b.dataset.model; render(); }
  });
  document.querySelector("thead").addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    state.dir = state.sort === b.dataset.sort ? -state.dir : b.dataset.sort === "date" ? -1 : 1;
    state.sort = b.dataset.sort;
    render();
  });
  els.rows.addEventListener("click", (e) => {
    const tr = e.target.closest("tr.item");
    if (!tr) return;
    state.open = state.open === +tr.dataset.id ? null : +tr.dataset.id;
    render();
  });
  render();
}

const sorters = {
  date: (a, b) => a.key - b.key,
  model: (a, b) => a.model - b.model || a.key - b.key,
  name: (a, b) => a.nickname.localeCompare(b.nickname) || a.key - b.key,
  code: (a, b) => (a.styleCode ?? "~").localeCompare(b.styleCode ?? "~"),
};

function filtered() {
  const terms = els.q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const year = els.year.value;
  const list = releases.filter(
    (r) => (!state.model || String(r.model) === state.model) && (!year || String(r.year) === year) && terms.every((t) => r.hay.includes(t))
  );
  const f = sorters[state.sort] ?? sorters.date;
  return list.sort((a, b) => f(a, b) * state.dir);
}

function detail(r) {
  const others = releases.filter((x) => x.model === r.model && x.styleCode === r.styleCode && x.id !== r.id && r.styleCode);
  const src = r.source ? `<a href="${esc(r.source)}" target="_blank" rel="noopener">${new URL(r.source).hostname.replace("www.", "")}</a>` : "Unverified (seed data)";
  return `<tr class="detail"><td colspan="5"><dl>
    <dt>Name</dt><dd>${esc(r.name)}${r.notes ? ` (${esc(r.notes)})` : ""}</dd>
    ${r.colorway ? `<dt>Colorway</dt><dd>${esc(r.colorway)}</dd>` : ""}
    <dt>Released</dt><dd>${dateLabel(r)}</dd>
    <dt>Style code</dt><dd class="code">${esc(r.styleCode ?? "—")}</dd>
    ${others.length ? `<dt>Also released</dt><dd>${others.map(dateLabel).join(", ")}</dd>` : ""}
    <dt>Source</dt><dd>${src}</dd>
  </dl></td></tr>`;
}

function render() {
  const list = filtered();

  for (const b of els.models.children) b.setAttribute("aria-pressed", b.dataset.model === state.model);
  for (const b of document.querySelectorAll("thead button")) {
    if (b.dataset.sort === state.sort) b.setAttribute("aria-sort", state.dir > 0 ? "ascending" : "descending");
    else b.removeAttribute("aria-sort");
  }
  els.count.textContent = `${list.length} release${list.length === 1 ? "" : "s"}`;

  els.rows.innerHTML = list.length
    ? list
        .map(
          (r) =>
            `<tr class="item${r.id === state.open ? " open" : ""}" data-id="${r.id}">
              <td>${dateLabel(r)}</td><td>AJ${r.model}</td>
              <td>${esc(r.nickname)}${r.notes ? ` <span class="muted">${esc(r.notes)}</span>` : ""}</td>
              <td class="code">${esc(r.styleCode ?? "")}</td><td>${swatch(r)}</td></tr>` + (r.id === state.open ? detail(r) : "")
        )
        .join("")
    : `<tr><td colspan="5" class="empty">No releases match.</td></tr>`;

  const p = new URLSearchParams();
  if (els.q.value) p.set("q", els.q.value);
  if (state.model) p.set("model", state.model);
  if (els.year.value) p.set("year", els.year.value);
  if (state.sort !== "date") p.set("sort", state.sort);
  if (state.sort !== "date" ? state.dir < 0 : state.dir > 0) p.set("dir", state.dir > 0 ? "asc" : "desc");
  history.replaceState(null, "", p.size ? `?${p}` : location.pathname);
}

init().catch((err) => {
  els.rows.innerHTML = `<tr><td colspan="5" class="empty">Couldn't load release data. Serve this folder over HTTP (see README).</td></tr>`;
  console.error(err);
});
