import { $, S, ask, tell, pic, num, pct, count, took, ago, fin, INK, hint, unhint, hinted, src, seg, tiles, legend, lines, bars, spark, boxes, picture, propInk } from "./kit.js";
import { label } from "./label.js";
import { films } from "./films.js";
import { chain, memory } from "./chain.js";

const PAGES = [
  ["", "Now", now], ["training", "Training", training], ["models", "Models", models], ["exam", "The exam", exam], ["pictures", "Pictures, labels", label],
  ["films", "Any film", films], ["chain", "Chip, live chain", chain], ["memory", "XFeat, flow, lock", memory],
];
const page = document.getElementById("page"), rail = document.getElementById("rail");
let turn = 0, live = false;

export const go = (path, q = {}) => { history.pushState(null, "", `/${path}${Object.keys(q).length ? "?" + new URLSearchParams(q) : ""}`); open(); };
export const query = () => Object.fromEntries(new URLSearchParams(location.search));
// Changes the address without opening the page again: what is chosen can be sent to somebody, and the back button leads out.
export const keep = (q) => { const all = { ...query(), ...q }; for (const k in all) if (all[k] === "" || all[k] == null) delete all[k]; history.replaceState(null, "", `${location.pathname}?${new URLSearchParams(all)}`); };

function drawRail(at) {
  rail.replaceChildren(
    $("a", { class: "mark", href: "/", onclick: link("") }, S("svg", { viewBox: "0 0 32 32", "aria-hidden": "true" }, S("path", { d: "M16 5 27 11v10l-11 6-11-6V11zM5 11l11 6 11-6M16 17v10", fill: "none", stroke: "var(--ink2)", "stroke-width": 1.5 }), S("circle", { cx: 16, cy: 17, r: 2.6, fill: "var(--red)" })),
      $("span", {}, "Galena", $("small", {}, "\u0997\u09cd\u09af\u09be\u09b2\u09c7\u09a8\u09be"))),
    ...PAGES.map(([path, name], i) => $("a", { class: `go${path === at ? " on" : ""}`, href: `/${path}`, onclick: link(path), "aria-current": path === at ? "page" : null }, $("b", {}, String(i).padStart(2, "0")), name,
      path === "training" && live ? $("i", { class: "live", title: "a training is running" }) : "")),
    $("div", { class: "foot" }, "Bose's galena crystal, patented 1901 as an artificial retina, was the first semiconductor to see. This is where Arati's eyes are made."));
}
const link = (path) => (ev) => { if (ev.metaKey || ev.ctrlKey) return; ev.preventDefault(); go(path); };

async function open() {
  const mine = ++turn, at = location.pathname.slice(1).split("/")[0], found = PAGES.find(([p]) => p === at) || PAGES[0];
  unhint(); drawRail(found[0]);
  document.title = found[0] ? `${found[1]} \u00b7 Galena` : "Galena";
  const box = $("div");
  page.replaceChildren(box);
  scrollTo(0, 0);
  const alive = () => mine === turn;
  try { await found[2](box, { alive, go, query, keep }); }
  catch (e) { if (alive()) box.append($("p", { class: "err" }, `This page could not be read: ${e.message}`)); console.error(e); }
}
export const head = (title, lead) => [$("h1", {}, title), lead ? $("p", { class: "lead" }, lead) : ""];
addEventListener("popstate", open);

// ---------------------------------------------------------------------------------------------------------------- now
async function now(box, { alive }) {
  const [t, m, c] = await Promise.all([ask("training"), ask("models"), ask("chip")]);
  if (!alive()) return;
  live = t.runs.some((r) => r.state === "training"); drawRail("");
  const best = m.models.filter((x) => x.now)[0], ship = c.vehicle.find((v) => /exam/i.test(v.says || "") ) || c.vehicle[0], run = t.runs.find((r) => r.state === "training");
  const card = t.machines.find((x) => x.card);
  box.append(...head("What Arati sees with", "From a film of the pool to boxes on the chip: what is learning now, which model is best and by how much, and what the vehicle carries."),
    tiles(["best on the exam", num(best && best.ap, 3), "AP"], ["its range", best && best.range ? `${num(best.range[0], 2)} to ${num(best.range[1], 2)}` : "--"], ["photon to detection", num(c.photon_to_detection_ms.value, 0), "ms"],
      ["pictures learnt from", count(Math.max(...t.packs.map((p) => p.pictures)))], card ? ["this card", num(card.busy, 0), `% busy, ${num(card.hot, 0)} \u00b0C`] : null),
    run ? $("div", { class: "card hot", style: "margin-bottom:14px" }, runLine(run)) : $("p", { class: "note" }, "Nothing is training now."),
    $("h2", {}, "The way of a picture"), $("p", { class: "sub" }, "Press a stage. Times are from the vehicle's own computer. Two stages have none in the record, and say so."), theChain(c),
    $("h2", {}, "The five best models"), $("p", { class: "sub" }, `On exam ${m.exam}: real pools no model has learnt from. The thin line is the range of a score when the scenes are drawn again; two that overlap much are not told apart.`),
    $("div", { class: "card" }, bars(m.models.filter((x) => x.now).slice(0, 5).map((x) => ({ name: `${x.name}, ${x.size}`, v: x.ap, range: x.range })), { fmt: (v) => num(v, 3), max: 1, more: (r) => go("models") })));
}
const runLine = (r) => $("div", {}, $("div", { class: "row" }, $("span", { class: "state live" }, r.state), $("b", {}, r.name), $("span", { class: "soft" }, r.why), $("span", { class: "num", style: "margin-left:auto" }, `pass ${r.epoch ?? "--"} of ${r.epochs ?? "--"}, ${took(r.left_s)} left`)), $("progress", { max: 1, value: r.done, style: "margin-top:12px" }));

export function theChain(c) {
  const stages = c.chain, says = $("div", { class: "card", style: "margin-top:12px;min-height:104px" }), W = 1000, n = stages.length;
  const show = (i) => { bs.forEach((b, k) => b.classList.toggle("on", k === i)); const s = stages[i];
    says.replaceChildren($("b", {}, s.name), $("span", { class: "soft" }, `  ${s.says}`), $("p", { style: "margin:8px 0 6px;max-width:84ch" }, s.does), src(s.bar || s.doc)); };
  const bs = stages.map((s, i) => $("button", { class: "stage-b", onclick: () => show(i), onfocus: () => show(i) }, $("b", {}, s.name), $("span", { class: "num" }, fin(s.ms) ? `${s.ms} ms` : "no time")));
  const x = (i) => (i / n) * W + 8, still = matchMedia("(prefers-reduced-motion:reduce)").matches;
  const track = S("svg", { viewBox: `0 0 ${W} 30`, class: "ch", style: "grid-column:1/-1", "aria-hidden": "true" }, S("line", { x1: 8, x2: W, y1: 15, y2: 15, stroke: "var(--lit)", "stroke-width": 1.5 }),
    stages.map((_, i) => S("circle", { cx: x(i), cy: 15, r: 5, fill: "var(--d0)", stroke: "var(--ink3)", "stroke-width": 1.5 })),
    still ? null : [0, 1, 2].map((k) => S("circle", { r: 3.5, cy: 15, fill: "var(--red)" }, S("animate", { attributeName: "cx", from: 8, to: W, dur: "4.2s", begin: `${-1.4 * k}s`, repeatCount: "indefinite" }))));
  const all = $("div", {}, $("div", { class: "chain", style: `--n:${n}` }, track, bs), says);
  show(0);
  return all;
}

// ----------------------------------------------------------------------------------------------------------- training
async function training(box, { alive, query, keep }) {
  let d = await ask("training"); if (!alive()) return;
  const picked = new Set((query().runs || "").split(",").filter(Boolean)), side = $("div"), list = $("div"), form = $("div", { class: "card", hidden: true }), mach = $("div");
  const what = { v: query().what || "mAP50" };
  box.append(...head("Training", "Every run on this machine and on Homie. Pick runs to lay their curves over each other. A curve is measured on pictures like the ones a run learnt from and flatters it: only the exam compares."),
    $("div", { class: "row bar" }, $("button", { class: "main", onclick: () => { form.hidden = !form.hidden; } }, "Train a model"), mach), form, side, $("h2", {}, "Runs"), list);
  drawForm(form, d, refresh);
  async function refresh() { d = await ask("training"); if (alive()) draw(); }
  const all = {};
  async function draw() {
    live = d.runs.some((r) => r.state === "training"); drawRail("training");
    mach.replaceChildren($("span", { class: "note" }, d.machines.filter((m) => m.card).map((m) => `${m.card}: ${num(m.busy, 0)} % busy, ${num(m.used_mb / 1024, 1)} of ${num(m.whole_mb / 1024, 0)} GB, ${num(m.hot, 0)} \u00b0C`).join("  ")));
    if (!picked.size) d.runs.slice(0, 1).forEach((r) => picked.add(r.id));
    list.replaceChildren($("div", { class: "scroll card" }, $("table", {}, $("thead", {}, $("tr", {}, ["run", "", "asks", "from", "pack", "passes", "took", "its curve", "exam"].map((h, i) => $("th", { class: i === 8 || i === 5 ? "num" : "" }, h)))),
      $("tbody", {}, d.runs.map((r) => $("tr", { class: `pick${picked.has(r.id) ? " on" : ""}`, onclick: () => { picked.has(r.id) ? picked.delete(r.id) : picked.add(r.id); if (picked.size > 4) picked.delete([...picked][0]); keep({ runs: [...picked].join(",") }); draw(); } },
        $("td", {}, $("b", {}, r.name), $("div", { class: "note" }, `${r.where}, ${ago(r.at)}`)), $("td", {}, $("span", { class: `state${r.state === "training" ? " live" : r.state === "failed" ? " bad" : ""}` }, r.state), r.state === "training" ? $("progress", { max: 1, value: r.done, style: "margin-top:6px" }) : ""),
        $("td", { class: "soft", style: "max-width:34ch" }, r.why || "--"), $("td", { class: "soft" }, r.weights || "--"), $("td", { class: "soft" }, r.pack || "--"), $("td", { class: "num" }, `${r.epoch ?? "--"} / ${r.epochs ?? "--"}`), $("td", { class: "soft" }, r.state === "training" ? `${took(r.left_s)} left` : took(r.spent_s)),
        $("td", {}, spark(r.curve)), $("td", { class: "num" }, r.score ? num(r.score.ap, 3) : "--")))))));
    const ids = [...picked];
    for (const id of ids) if (!all[id] || all[id].state === "training") try { all[id] = await ask("run", { id }); } catch { picked.delete(id); }
    if (!alive()) return;
    const runs = ids.map((i) => all[i]).filter(Boolean);
    const cols = [...new Set(runs.flatMap((r) => Object.keys(r.table || {})))].filter((k) => !["epoch", "time"].includes(k));
    const keys = [...new Set(runs.flatMap((r) => Object.keys(r.settings)))].filter((k) => new Set(runs.map((r) => JSON.stringify(r.settings[k]))).size > 1);
    side.replaceChildren($("div", { class: "card" }, $("div", { class: "row", style: "justify-content:space-between;margin-bottom:10px" }, legend(runs.map((r, i) => [r.name, INK[i]])), $("select", { "aria-label": "what the curves show", onchange: (e) => { what.v = e.target.value; keep({ what: what.v }); draw(); } }, cols.map((c) => $("option", { value: c, selected: c === what.v }, c)))),
      lines(runs.map((r, i) => ({ name: r.name, ink: INK[i], y: (r.table || {})[what.v] || [] })), { fmt: (v) => num(v, 3), h: 280, w: 980 }),
      runs.some((r) => (r.table.mAP50 || []).length) ? "" : $("p", { class: "note" }, "A pass has to end before there is a curve.")),
      runs.length > 1 ? $("div", { class: "card scroll", style: "margin-top:12px" }, $("div", { class: "lab" }, "what is different between them"), keys.length ? $("table", {}, $("tbody", {}, keys.map((k) => $("tr", {}, $("td", { class: "soft" }, k), runs.map((r) => $("td", { class: "num" }, String(r.settings[k] ?? "--"))))))) : $("p", { class: "note" }, "Nothing but the start or the pack."),
        keys.length > 1 ? $("p", { class: "err note" }, `${keys.length} settings differ: no answer about any one of them. A fair comparison changes one (trial.py).`) : "") : "",
      runs.length === 1 ? oneRun(runs[0], refresh) : "");
  }
  await draw();
  const tick = setInterval(() => { if (!alive()) return clearInterval(tick); if (!document.hidden) refresh().catch(() => {}); }, 5000);
}

function oneRun(r, refresh) {
  const say = $("span", { class: "note" });
  return $("div", { class: "grid", style: "margin-top:12px" }, $("div", { class: "card" }, $("div", { class: "lab" }, "settings"), $("dl", { class: "kv", style: "margin:10px 0 0" }, Object.entries(r.settings).flatMap(([k, v]) => [$("dt", {}, k), $("dd", {}, String(v))]))),
    $("div", { class: "card" }, $("div", { class: "lab" }, "what it cost"), $("dl", { class: "kv", style: "margin:10px 0 14px" }, [["time", took(r.spent_s)], ["a pass", r.epoch ? took(r.spent_s / Math.max(1, r.epoch)) : "--"], ["weights", r.size_mb ? `${r.size_mb} MB` : "--"], ["started from", r.weights || "--"], ["exam", r.score ? `${num(r.score.ap, 3)}${r.score.range ? `, ${num(r.score.range[0], 3)} to ${num(r.score.range[1], 3)}` : ""}` : "not judged"], ...(r.why_failed ? [["failed", r.why_failed]] : [])].flatMap(([a, b]) => [$("dt", {}, a), $("dd", {}, b)])),
      r.state === "training" && r.id.startsWith("here/") ? $("div", { class: "row" }, $("button", { class: "warn", onclick: async (e) => { if (e.target.dataset.sure !== "1") { e.target.dataset.sure = "1"; e.target.textContent = "Press again to stop it"; setTimeout(() => { e.target.dataset.sure = ""; e.target.textContent = "Stop"; }, 4000); return; } try { const s = await tell("stop", { name: r.name }); say.textContent = s.was || "asked to stop; its last weights stay"; refresh(); } catch (x) { say.textContent = x.message; } } }, "Stop"), say) : ""),
    (r.sheets || []).length ? $("div", { class: "card", style: "grid-column:1/-1" }, $("div", { class: "lab", style: "margin-bottom:10px" }, "what it was shown, and what it said"), $("div", { class: "pics", style: "--w:200px;--ar:1" }, r.sheets.map((s) => $("a", { class: "pic", href: pic(s), target: "_blank", rel: "noopener" }, $("img", { loading: "lazy", alt: "", src: pic(s, 420) }), $("div", { class: "cap" }, s.split("/").pop().replace(/\.\w+$/, "").replace(/_/g, " ")))))) : "");
}

function drawForm(form, d, refresh) {
  const names = Object.keys(d.recipes), set = {}, say = $("p", { class: "note" }), changed = $("div", { class: "row" });
  const recipe = $("select", { onchange: () => { why.textContent = d.recipes[recipe.value].why || ""; fields(); } }, names.map((n) => $("option", {}, n))), why = $("span", { class: "soft" }, d.recipes[names[0]].why || "");
  const pack = $("select", {}, d.packs.filter((p) => p.pictures).reverse().map((p) => $("option", { value: p.name }, `${p.name}, ${count(p.pictures)} pictures`))), name = $("input", { placeholder: "a name of its own", spellcheck: false }), grid = $("div", { class: "grid", style: "--min:150px;margin:14px 0" });
  const fields = () => { for (const k in set) delete set[k]; const now = { ...d.base, ...d.recipes[recipe.value] }; delete now.why;
    grid.replaceChildren(...Object.entries(now).map(([k, v]) => $("label", { class: "f" }, k, (k === "weights" ? (attrs) => $("select", attrs, [...new Set([String(v), ...d.beginnings])].map((w) => $("option", { value: w, selected: w === String(v) }, w))) : (attrs) => $("input", attrs))({ value: String(v), style: "width:100%", onchange: (e) => { if (e.target.value === String(v)) delete set[k]; else set[k] = e.target.value; const n = Object.keys(set); changed.replaceChildren(n.length ? $("span", { class: n.length > 1 ? "err" : "soft" }, `changed: ${n.map((x) => `${x} = ${set[x]}`).join(", ")}${n.length > 1 ? ". Two changes at once answer no question" : ""}`) : ""); } })))); };
  fields();
  form.append($("div", { class: "row" }, $("label", { class: "f" }, "recipe", recipe), $("label", { class: "f" }, "pictures", pack), $("label", { class: "f" }, "name", name), why), grid, changed, $("div", { class: "row", style: "margin-top:12px" },
    $("button", { class: "main", onclick: async () => { say.className = "note"; say.textContent = "starting"; try { const s = await tell("train", { recipe: recipe.value, pack: pack.value, name: name.value.trim(), set }); say.textContent = `started: ${s.command}`; setTimeout(refresh, 1500); } catch (e) { say.className = "err"; say.textContent = e.message; } } }, "Start on this machine"), say));
}

// ------------------------------------------------------------------------------------------------------------- models
async function models(box, { alive, query, keep }) {
  const d = await ask("models"); if (!alive()) return;
  let exam_ = query().exam || d.exam, a = query().a, b = query().b; const out = $("div"), pickers = $("div", { class: "row bar" });
  box.append(...head("Models", "Every model that sat the exam: five sets of real pools, none of which any of them learnt from. Pick two to see where one is better."), pickers, out);
  const draw = () => {
    const rows = d.models.filter((m) => m.exam === exam_), id = (m) => `${m.name}@${m.size}`;
    const A = rows.find((m) => id(m) === a) || rows[0], B = rows.find((m) => id(m) === b);
    pickers.replaceChildren($("label", { class: "f" }, "exam", $("select", { onchange: (e) => { exam_ = e.target.value; a = b = ""; keep({ exam: exam_, a, b }); draw(); } }, d.exams.map((e) => $("option", { value: e.id, selected: e.id === exam_ }, `${e.id}${e.id === d.exam ? ", the one that counts" : ""}, ${e.pictures} pictures`)))),
      $("span", { class: "note" }, "Scores of different exams are never set side by side."));
    if (!A) { out.replaceChildren($("p", { class: "note" }, "No model has sat this one.")); return; }
    const two = [A, B].filter(Boolean), kinds = d.kinds, sizes = ["far", "middle", "near"];
    const groups = (title, sub, keys, value, names = {}) => $("div", { class: "card" }, $("div", { class: "lab" }, title), $("p", { class: "note", style: "margin:4px 0 8px" }, sub), keys.map((k) => bars(two.map((m, i) => ({ name: two.length > 1 ? `${names[k] || k}, ${i ? "B" : "A"}` : names[k] || k, v: value(m, k), ink: INK[i], more: m.name })), { max: 1, w: 460, left: 150 })));
    out.replaceChildren(
      $("div", { class: "card scroll" }, $("table", {}, $("thead", {}, $("tr", {}, ["", "model", "size", "AP", "range", "far", "gate", "flare", "drum", "false boxes", "colour right", "judged"].map((h, i) => $("th", { class: i > 1 && i < 11 ? "num" : "" }, h)))), $("tbody", {}, rows.map((m) => $("tr", { class: `pick${m === A || m === B ? " on" : ""}`, onclick: () => { if (m === A && B) { a = id(B); b = ""; } else if (m === B) b = ""; else if (m !== A) b = id(m); keep({ a, b }); draw(); } },
        $("td", { class: "num" }, m === A ? "A" : m === B ? "B" : ""), $("td", {}, $("b", {}, m.name)), $("td", { class: "num" }, m.size), $("td", { class: "num" }, num(m.ap, 3)), $("td", { class: "num dim" }, m.range ? `${num(m.range[0], 2)}\u2013${num(m.range[1], 2)}` : "--"), $("td", { class: "num" }, pct((m.by_size.far || {}).found)), kinds.map((k) => $("td", { class: "num" }, pct(m.found[k]))), $("td", { class: "num" }, num(m.quiet, 2)), $("td", { class: "num" }, pct(m.colour)), $("td", { class: "dim" }, m.at ? ago(m.at) : "--")))))),
      two.length > 1 ? verdict(A, B) : $("p", { class: "note", style: "margin-top:10px" }, "Press a second row to lay it beside this one."),
      two.length > 1 ? $("div", { style: "margin:14px 0 0" }, legend([[`A  ${A.name}`, INK[0]], [`B  ${B.name}`, INK[1]]], true)) : "",
      $("div", { class: "grid", style: "margin-top:12px;--min:400px" }, groups("found, by how large the prop is", "Of all props in the pictures, at the bar where a model gives one false box in ten pictures. Far: under 15 % of the picture's height.", sizes, (m, k) => (m.by_size[k] || {}).found), groups("found, by kind", "The drum is flat and red under water: it is lost first.", kinds, (m, k) => m.found[k]),
        groups("by pool", "AP over the props of each set.", Object.keys(A.sets).filter((s) => s !== "empty_water"), (m, s) => { const v = Object.values((m.sets[s] || {}).kinds || {}).filter((x) => x.truths); return v.length ? v.reduce((q, x) => q + x.ap, 0) / v.length : null; }, { nhq_gate_flare: "our pool, 2025", practice_2026: "practice 2026", arena: "SAUVC's own pool", another_team: "another team's pool", mirpur_gate: "Mirpur, murky" }),
        $("div", { class: "card" }, $("div", { class: "lab" }, "how far its word can be taken"), $("p", { class: "note", style: "margin:4px 0 8px" }, "Of the boxes it gives so much, how many are right. On the dashed line it says what it knows; under it it boasts."), trust(two))),
      $("div", { class: "row bar" }, A.answers ? $("button", { onclick: () => go("exam", { exam: exam_, answers: A.answers, bar: A.bar, name: A.name }) }, `See the pictures ${A.name} got wrong`) : ""),
      $("h2", {}, "On the vehicle"), $("div", { class: "grid" }, d.vehicle.map((v) => $("div", { class: "card" }, $("b", {}, v.name), $("p", { class: "soft", style: "margin:6px 0" }, v.says || "--"), $("div", { class: "note" }, `${v.files.join(", ") || "no weights in git"}; kept above ${v.conf ?? "--"}`)))),
      $("h2", {}, "Questions that were tried"), $("p", { class: "sub" }, "One difference an arm, the same start, two seeds, the arms taking turns. A better answer is a new trial, not a feeling."),
      $("div", { class: "grid" }, d.trials.map((t) => $("div", { class: "card" }, $("b", {}, t.question || t.name), $("p", { class: "note" }, `${t.name}: ${t.arms.join(" against ")}`), $("p", { class: "soft", style: "margin:0" }, t.answer || "")))));
  };
  draw();
}
function verdict(A, B) {
  const [hi, lo] = A.ap >= B.ap ? [A, B] : [B, A], apart = hi.range && lo.range && hi.range[0] > lo.range[1];
  return $("p", { class: "card", style: "margin:12px 0 0" }, apart ? $("span", {}, $("b", {}, hi.name), ` is better by ${num(hi.ap - lo.ap, 3)} AP, and their ranges do not meet.`) : $("span", {}, `${hi.name} scored ${num(hi.ap - lo.ap, 3)} more, and the ranges overlap: this does not tell them apart. A trial on the same scenes can.`));
}
function trust(two) {
  const w = 460, h = 250, L = 44, B = 30, X = (v) => L + v * (w - L - 12), Y = (v) => 8 + (1 - v) * (h - 8 - B);
  return S("svg", { class: "ch", viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": "how often a box of each score is right" }, [0, .25, .5, .75, 1].map((v) => [S("line", { class: "g", x1: L, x2: w - 12, y1: Y(v), y2: Y(v) }), S("text", { x: L - 6, y: Y(v) + 3.5, "text-anchor": "end" }, pct(v)), S("text", { x: X(v), y: h - 12, "text-anchor": "middle" }, v)]),
    S("line", { x1: X(0), y1: Y(0), x2: X(1), y2: Y(1), stroke: "var(--ink2)", "stroke-width": 1.5, "stroke-dasharray": "6 4" }),
    two.map((m, i) => [S("path", { d: m.sure.map(([s, , r], k) => `${k ? "L" : "M"}${X(s)},${Y(r)}`).join(""), fill: "none", stroke: INK[i], "stroke-width": 2 }), m.sure.map(([s, n, r]) => S("circle", { cx: X(s), cy: Y(r), r: 4.5, fill: INK[i], stroke: "var(--d1)", "stroke-width": 2, ...hinted(() => [$("b", {}, m.name), $("div", {}, `of ${n} boxes about ${num(s, 2)} sure, ${pct(r)} are right`)]) }))]));
}

// --------------------------------------------------------------------------------------------------------------- exam
async function exam(box, { alive, query, keep }) {
  const m = await ask("models"); if (!alive()) return;
  const can = m.models.filter((x) => x.answers).sort((a, b) => b.now - a.now), q = { what: "missed", kind: "", far: "", set: "", offset: 0, ...query() };
  if (!q.answers) Object.assign(q, { exam: can[0].exam, answers: can[0].answers, bar: can[0].bar, name: can[0].name });
  const top = $("div"), grid = $("div", { class: "pics", style: "--w:290px" }), more = $("div", { class: "row bar" }); let n = 0;
  box.append(...head("The exam, picture by picture", "Every prop a model missed, in red, and every box it made up. Press a picture to see what any model says of it now."), top, grid, more);
  const sel = (name, k, opts) => $("label", { class: "f" }, name, $("select", { onchange: (e) => { q[k] = e.target.value; start(); } }, opts.map(([v, w]) => $("option", { value: v, selected: String(q[k]) === String(v) }, w))));
  async function start() { q.offset = 0; grid.replaceChildren(); keep({ exam: q.exam, answers: q.answers, bar: q.bar, name: q.name, what: q.what, kind: q.kind, far: q.far, set: q.set }); await load(); }
  async function load() {
    const mine = ++n, d = await ask("exam", { exam: q.exam, answers: q.answers, bar: q.bar, kind: q.kind, what: q.what, set: q.set, far: q.far, offset: q.offset, limit: 48 });
    if (!alive() || mine !== n) return;
    const props = d.counts.found + d.counts.missed, sets = Object.keys((can.find((x) => x.answers === q.answers && x.exam === q.exam) || { sets: {} }).sets);
    top.replaceChildren($("div", { class: "row bar" }, $("label", { class: "f" }, "model", $("select", { onchange: (e) => { const x = can[+e.target.value]; Object.assign(q, { exam: x.exam, answers: x.answers, bar: x.bar, name: x.name }); start(); } }, can.map((x, i) => $("option", { value: i, selected: x.answers === q.answers && x.exam === q.exam }, `${x.name}, ${x.size}${x.now ? "" : `, exam ${x.exam}`}`)))),
      seg([["missed", "Missed"], ["false", "Made up"], ["found", "Found"], ["all", "All"]], q.what, (v) => { q.what = v; start(); }), sel("prop", "kind", [["", "all"], ["gate", "gate"], ["flare", "flare"], ["drum", "drum"]]), sel("size", "far", [["", "any"], ["far", "far"], ["middle", "middle"], ["near", "near"]]), sel("pool", "set", [["", "all"], ...sets.map((s) => [s, s.replace(/_/g, " ")])]),
      $("label", { class: "f" }, `kept above ${num(+q.bar, 2)}`, $("input", { type: "range", min: .05, max: .9, step: .01, value: q.bar, onchange: (e) => { q.bar = e.target.value; start(); } }))),
      tiles(["props found", pct(props ? d.counts.found / props : NaN)], ["missed", count(d.counts.missed)], ["made up", count(d.counts.false)], ["pictures that show it", count(d.total), `of ${count(d.counts.pictures)}`]));
    grid.append(...d.pictures.map((p) => picture(p.at, p.truth.map(([name, x0, y0, x1, y1, lost]) => ({ x0, y0, x1, y1, ink: lost ? "#ff2a14" : "#e4e8ef88", bold: lost })), { cap: [p.missed.length ? `missed ${p.missed.map(([k, t]) => `${k} ${Math.round(100 * t)} %`).join(", ")}` : "", p.false.length ? `made up ${p.false.map(([k, , s]) => `${k} ${num(s, 2)}`).join(", ")}` : ""].filter(Boolean).join("; ") || p.set, onclick: () => lookAt(p, (can.find((x) => x.answers === q.answers && x.exam === q.exam) || {}).path) })));
    more.replaceChildren(d.total > q.offset + 48 ? $("button", { onclick: () => { q.offset += 48; load(); } }, `${count(d.total - q.offset - 48)} more`) : d.total ? "" : $("p", { class: "note" }, "None. Lower the bar, or look at another prop."));
  }
  await load();
}

// One picture whole: the truth, and what a model says of it this moment.
export async function lookAt(p, first) {
  const can = (await ask("films")).models, stage = $("div", { class: "stage" }), say = $("span", { class: "note" }), img = new Image(), cv = $("canvas", { style: "width:100%;height:calc(100vh - 130px);object-fit:contain" }); let said = [], bar = .25;
  const close = () => { over.remove(); removeEventListener("keydown", esc); }, esc = (e) => { if (e.key === "Escape") close(); };
  const draw = () => { const g = cv.getContext("2d"); cv.width = img.naturalWidth; cv.height = img.naturalHeight; g.drawImage(img, 0, 0); const u = cv.width / 900; g.font = `${15 * u}px "Zed Mono",monospace`;
    for (const [name, x0, y0, x1, y1] of p.truth || []) { g.setLineDash([8 * u, 6 * u]); g.lineWidth = 2 * u; g.strokeStyle = "#e4e8ef"; g.strokeRect(x0 * cv.width, y0 * cv.height, (x1 - x0) * cv.width, (y1 - y0) * cv.height); }
    g.setLineDash([]);
    for (const [name, s, x0, y0, x1, y1] of said) if (s >= bar) { g.lineWidth = 2.5 * u; g.strokeStyle = propInk(name); g.strokeRect(x0 * cv.width, y0 * cv.height, (x1 - x0) * cv.width, (y1 - y0) * cv.height); const t = `${name} ${s.toFixed(2)}`, w = g.measureText(t).width + 8 * u; g.fillStyle = "#000c"; g.fillRect(x0 * cv.width, Math.max(0, y0 * cv.height - 20 * u), w, 20 * u); g.fillStyle = "#e4e8ef"; g.fillText(t, x0 * cv.width + 4 * u, Math.max(15 * u, y0 * cv.height - 5 * u)); } };
  const run = async () => { say.textContent = "the model is loaded the first time: some seconds"; try { const d = await ask("look", { model: which.value, at: p.at, size: size.value }); if (d.error) throw new Error(d.error); said = d.boxes; say.textContent = `${said.filter((b) => b[1] >= bar).length} boxes in ${d.ms} ms on this card`; draw(); } catch (e) { say.textContent = e.message; } };
  const which = $("select", { onchange: run }, can.map((c) => $("option", { value: c.path, selected: c.path === first }, c.name))), size = $("select", { onchange: run }, [640, 960, 1280].map((s) => $("option", { value: s }, `${s} px`)));
  const over = $("div", { class: "over", role: "dialog", "aria-label": "one picture" }, $("div", { class: "row" }, which, size, $("label", { class: "row note" }, "kept above", $("input", { type: "range", min: .05, max: .95, step: .01, value: bar, oninput: (e) => { bar = +e.target.value; draw(); } })), say, $("button", { style: "margin-left:auto", onclick: close }, "Close")), stage,
    $("div", { class: "note" }, "dashed: the truth. ", p.at.split("/").slice(-3).join("/")));
  document.body.append(over); addEventListener("keydown", esc); stage.append(cv);
  img.onload = () => { draw(); run(); }; img.src = pic(p.at);
}
open();
