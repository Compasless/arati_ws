import { plainName, $, S, ask, tell, pic, num, pct, count, took, ago, fin, INK, hint, unhint, hinted, src, seg, tiles, legend, lines, bars, spark, boxes, picture, propInk, PUBLIC, file, to } from "./kit.js";
import { label } from "./label.js";
import { films } from "./films.js";
import { chain, memory } from "./chain.js";
import { shelf } from "./shelf.js";
import { guide } from "./record.js";
import { home, aFront, all, firmware, defects } from "./ledger.js";
import { glyph, mark } from "./glyph.js";
import { sight, verdict, madeUp, sureness } from "./sight.js";
import { still } from "./films.js";
import { howto } from "./howto.js";
import { scorecard, demo, thanks } from "./public.js";
import { scenes as clickScenes } from "./click_scene.js";

const PAGES = [
  ["", "Overview", home, "route", "Arati"], ["howto", "How to use", howto, "book", "Arati"], ["scorecard", "Models and exam", scorecard, "target", "Arati"], ["demo", "The bench", demo, "frame", "Arati"], ["thanks", "Whose pictures", thanks, "film", "Arati"], ["ledger", "The ledger", all, "book", "Arati"], ["firmware", "Firmware", firmware, "chip", "Arati"], ["defects", "Defects", defects, "spark", "Arati"],
  ["see", "What it sees", now, "eye", "Eyes"], ["films", "Any film", films, "film", "Eyes"], ["memory", "Holding on", memory, "lock", "Eyes"], ["chain", "The chip", chain, "stack", "Eyes"],
  ["pictures", "Pictures", label, "frame", "Workshop"], ["clickscene", "Click a scene", clickScenes, "frame", "Workshop"], ["training", "Training", training, "learn", "Workshop"], ["models", "Models", shelf, "stack", "Workshop"], ["exam", "The exam", exam, "target", "Workshop"], ["guide", "YOLO to Hailo", guide, "route", "Workshop"],
].filter(([path]) => !["demo", "scorecard", "thanks"].includes(path) || PUBLIC).filter(([path]) => !PUBLIC || ["", "howto", "ledger", "firmware", "defects", "guide", "scorecard", "demo", "thanks"].includes(path));
const HIDDEN = [["front", "A front", aFront], ["record", "The ledger", all]];
const page = document.getElementById("page"), rail = document.getElementById("rail");
let turn = 0, live = false;

export const go = (path, q = {}) => { history.pushState(null, "", to(path, q)); open(); };
const where = () => (PUBLIC ? new URLSearchParams(location.search).get("p") || "" : location.pathname.slice(1).split("/")[0]);
export const query = () => { const q = Object.fromEntries(new URLSearchParams(location.search)); if (PUBLIC) delete q.p; return q; };
// Changes the address without opening the page again: what is chosen can be sent to somebody, and the back button leads out.
export const keep = (q) => { const all = { ...query(), ...q }; for (const k in all) if (all[k] === "" || all[k] == null) delete all[k]; history.replaceState(null, "", PUBLIC ? to(where(), all) : `${location.pathname}?${new URLSearchParams(all)}`); };

function drawRail(at) {
  rail.replaceChildren(
    $("a", { class: "mark", href: to(""), onclick: link("") }, $("img", { src: file("/galena.svg"), alt: "" }),
      $("span", {}, "Galena", $("small", {}, "\u0997\u09cd\u09af\u09be\u09b2\u09c7\u09a8\u09be"))),
    $("button", { class: "menu", "aria-expanded": String(rail.classList.contains("open")), onclick: (e) => { rail.classList.toggle("open"); e.currentTarget.setAttribute("aria-expanded", String(rail.classList.contains("open"))); } }, "Pages"),
    ...PAGES.flatMap(([path, name, , g, group], i) => [i && PAGES[i - 1][4] === group ? "" : $("div", { class: "group" }, group), $("a", { class: `go${path === at ? " on" : ""}`, href: to(path), onclick: link(path), "aria-current": path === at ? "page" : null }, glyph(g, { size: 20 }), name,
      path === "training" && live ? $("i", { class: "live", title: "a training is running" }) : "")]),
    $("div", { class: "foot" }, "Named after J. C. Bose's crystal of galena: the first semiconductor that could see, patented as an artificial retina."));
  if (rail.scrollWidth > rail.clientWidth) { const on = rail.querySelector(".on"); if (on) rail.scrollLeft = on.offsetLeft - rail.clientWidth / 2 + on.offsetWidth / 2; }      // on a phone the menu is one row
}
const link = (path) => (ev) => { if (ev.metaKey || ev.ctrlKey) return; ev.preventDefault(); go(path); };

async function open() {
  const mine = ++turn, at = where(), found = [...PAGES, ...HIDDEN].find(([p]) => p === at) || PAGES[0];
  unhint(); drawRail({ front: "", record: "ledger" }[found[0]] ?? found[0]);
  document.title = found[0] ? `${found[1]} \u00b7 Galena` : "Galena";
  const box = $("div");
  const wait = $("p", { class: "note", hidden: true }, "Reading\u2026"); page.replaceChildren(wait, box); setTimeout(() => { if (mine === turn && !box.childNodes.length) wait.hidden = false; }, 250);
  new MutationObserver((_, o) => { wait.remove(); o.disconnect(); }).observe(box, { childList: true });
  scrollTo(0, 0);
  const alive = () => mine === turn;
  try { await found[2](box, { alive, go, query, keep }); }
  catch (e) { if (alive()) box.append($("p", { class: "err" }, `This page could not be read: ${e.message}`)); console.error(e); }
}
export const head = (title, lead) => [$("h1", {}, title), lead ? $("p", { class: "lead" }, lead) : ""];
addEventListener("popstate", open);

// ---------------------------------------------------------------------------------------------------------------- now
async function now(box, { alive }) {
  const [t, d, c] = await Promise.all([ask("training"), ask("cards"), ask("chip")]); if (!alive()) return;
  live = t.runs.some((r) => r.state === "training"); drawRail("see");
  const me = d.cards.find((x) => x.asked) || d.cards[0], run = t.runs.find((r) => r.state === "training"), s = me && me.score && me.score.answers ? await ask("sight", { answers: me.score.answers }) : null; if (!alive()) return;
  let bar = me && me.score ? me.score.bar : .4; const view = $("div"), said = $("div"), film = $("div", { class: "film" });
  const fact = (g, v, unit, words) => $("div", { class: "fact" }, glyph(g, { size: 30, ink: "var(--ink3)" }), $("div", {}, $("b", { class: "num" }, v, $("small", {}, unit)), $("span", {}, words)));
  const draw = () => { said.replaceChildren(...verdict(s, bar).map((l) => $("p", { class: "verdict" }, l)), sureness(bar, (v) => { bar = v; draw(); })); view.replaceChildren($("div", { class: "scroll" }, sight(s, bar))); };
  box.append($("div", { class: "hero" }, s ? $("div", {}, $("h1", { style: "margin-bottom:26px" }, "What Arati sees"), said) : $("p", { class: "note" }, "The model the missions ask for has not sat the exam."), film), view,
    $("div", { class: "facts" }, fact("camera", num(c.photon_to_detection_ms.value, 0), " ms", "from light to box"), fact("chip", num(c.models[1].fps, 0), " a second", "on the chip, YOLOv8 nano"), s ? fact("ghost", num(100 * madeUp(s, bar), 0), "", "false boxes in 100 pictures") : "", fact("frame", me ? count(me.pictures) : "--", "", "pictures it learnt from"), run ? fact("learn", `${Math.round(100 * run.done)}`, " %", `${run.name} is learning, ${took(run.left_s)} left`) : fact("learn", "idle", "", "no training runs")),
    $("h2", {}, glyph("route", { size: 24, ink: "var(--ink3)" }), "From light to thrust"), theChain(c));
  if (s) draw();
  const clip = (await ask("seen")).find((x) => x.state === "done" && x.pictures > 100); if (clip && alive()) still(film, await ask("film", { id: clip.id }), alive); else film.remove();
}
const runLine = (r) => $("div", {}, $("div", { class: "row" }, $("span", { class: "state live" }, r.state), $("b", { title: r.name }, plainName(r.name)), $("span", { class: "soft" }, r.why), $("span", { class: "num", style: "margin-left:auto" }, `pass ${r.epoch ?? "--"} of ${r.epochs ?? "--"}, ${took(r.left_s)} left`)), $("progress", { max: 1, value: r.done, style: "margin-top:12px" }));

// The way of a picture, to scale: a stage is as wide as it lasts. One that has no time in the record is hatched, and says so.
const STAGE = { camera: ["camera", "#5f8fae"], mailbox: ["clock", "#5f7383"], detector: ["chip", "#8fc1e3"], tracker: ["target", "#7d8996"], ladder: ["lock", "#7cc4b5"], place: ["route", "#7d8996"], board: ["spark", "#c4e2f3"] };
export function theChain(c) {
  const st = c.chain, W = 1200, H = 150, least = 78, timed = st.filter((s) => fin(s.ms)), rest = W - st.length * least - 10, all = timed.reduce((q, s) => q + s.ms, 0), says = $("div", { class: "says" }), slow = matchMedia("(prefers-reduced-motion:reduce)").matches;
  let x = 0; const at = st.map((s) => { const w = least + (fin(s.ms) ? (rest * s.ms) / all : 0), o = { s, x, w }; x += w; return o; });
  const show = (i) => { parts.forEach((g, k) => g.classList.toggle("on", k === i)); const s = st[i]; says.replaceChildren(glyph(STAGE[s.name][0], { size: 34, ink: STAGE[s.name][1] }), $("div", {}, $("b", {}, s.name), $("span", { class: "soft" }, `  ${s.says}`), $("p", {}, s.does, " ", src(s.bar || s.doc)))); };
  const parts = at.map(({ s, x, w }, i) => S("g", { class: "stage", tabindex: 0, role: "button", "aria-label": `${s.name}, ${fin(s.ms) ? `${s.ms} ms` : "no time in the record"}`, onclick: () => show(i), onfocus: () => show(i), onpointerenter: () => show(i) },
    S("rect", { x: x + 1.5, y: 34, width: w - 3, height: 66, rx: 4, fill: fin(s.ms) ? STAGE[s.name][1] : "url(#hatch)", "fill-opacity": fin(s.ms) ? 0.28 : 1 }), S("rect", { x: x + 1.5, y: 34, width: w - 3, height: 4, fill: STAGE[s.name][1] }), mark(STAGE[s.name][0], x + w / 2, 69, 30, "#fff"),
    S("text", { class: "i", x: x + w / 2, y: 122, "text-anchor": "middle" }, s.name), S("text", { x: x + w / 2, y: 141, "text-anchor": "middle" }, fin(s.ms) ? `${s.ms} ms` : "no time")));
  const det = at.findIndex((a) => a.s.name === "detector"), to = at[det].x + at[det].w;
  const all_ = $("div", {}, $("div", { class: "scroll" }, S("svg", { class: "ch way", viewBox: `0 0 ${W} ${H}`, style: "min-width:820px" }, S("defs", {}, S("pattern", { id: "hatch", width: 8, height: 8, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, S("rect", { width: 8, height: 8, fill: "#0a0e16" }), S("rect", { width: 2, height: 8, fill: "#2b3448" }))),
    S("path", { d: `M2,24V14H${to - 2}V24`, fill: "none", stroke: "var(--ink3)", "stroke-width": 1.5 }), S("text", { class: "i", x: to / 2, y: 10, "text-anchor": "middle" }, `from light to box: ${c.photon_to_detection_ms.value} ms`), parts,
    slow ? null : S("circle", { r: 5, cy: 36, fill: "#fff" }, S("animate", { attributeName: "cx", from: 4, to: W - 12, dur: "4.5s", repeatCount: "indefinite" })))), says);
  show(det); return all_;
}

// ----------------------------------------------------------------------------------------------------------- training
// The trainer's columns, in words. Its own name stays in brackets where a person may want to look it up.
const SAYS = { mAP50: "how well it finds (mAP50)", "mAP50-95": "how well its boxes fit (mAP50-95)", precision: "how often a box is right (precision)", recall: "how much it finds (recall)", "train/box_loss": "where: learning", "val/box_loss": "where: on pictures it does not learn from", "train/cls_loss": "what: learning", "val/cls_loss": "what: on pictures it does not learn from", "train/dfl_loss": "edges: learning", "val/dfl_loss": "edges: on pictures it does not learn from", "lr/pg0": "how fast it learns (learning rate)" };
function dial(v, name, words, warn) {
  const R = 20, C = Math.PI * R, k = Math.max(0, Math.min(1, v || 0));
  return $("div", { class: "row", style: "gap:9px" }, S("svg", { width: 50, height: 30, viewBox: "0 0 50 30", "aria-hidden": "true" }, S("path", { d: "M5,26a20,20 0 0 1 40,0", fill: "none", stroke: "var(--d3)", "stroke-width": 6, "stroke-linecap": "round" }), S("path", { d: "M5,26a20,20 0 0 1 40,0", fill: "none", stroke: warn ? "var(--amber)" : "var(--sea)", "stroke-width": 6, "stroke-linecap": "round", "stroke-dasharray": `${C * k} ${C}` })), $("div", { style: "line-height:1.25" }, $("b", { class: "num", style: "font-weight:400" }, words), $("div", { class: "note" }, name)));
}
async function training(box, { alive, query, keep }) {
  let d = await ask("training"); if (!alive()) return;
  const picked = new Set((query().runs || "").split(",").filter(Boolean)), side = $("div"), list = $("div"), form = $("div", { class: "card", hidden: true }), mach = $("div", { class: "gauges" });
  const what = { v: query().what || "mAP50" };
  box.append(...head("Training", "Pick up to four runs to lay their curves over each other. A curve flatters its run; the exam decides."),
    $("div", { class: "row", style: "gap:16px 40px;margin-bottom:6px" }, $("button", { class: "main", onclick: () => { form.hidden = !form.hidden; } }, "Train a model"), mach), form, side, $("h2", {}, glyph("stack", { size: 24, ink: "var(--ink3)" }), "Every run"), list, $("h2", {}, glyph("target", { size: 24, ink: "var(--ink3)" }), "Questions we asked"), $("div", { class: "grid" }, d.trials.map((t) => $("div", { class: "card" }, $("b", {}, t.question || t.name), $("p", { class: "soft", style: "margin:8px 0 0" }, t.answer || "no answer yet"), $("div", { class: "note", style: "margin-top:8px" }, t.arms.join(" against "))))));
  drawForm(form, d, refresh, query().pack, ask("can").catch(() => ({ training: true })));       // the form is there at once; the check fills in what it can run
  async function refresh() { d = await ask("training"); if (alive()) draw(); }
  const all = {};
  async function draw() {
    live = d.runs.some((r) => r.state === "training"); drawRail("training");
    const gpu = d.machines.find((m) => m.card), disk = d.machines.find((m) => fin(m.disk_free_gb));
    mach.replaceChildren(...(gpu ? [dial(gpu.busy / 100, "card busy", `${num(gpu.busy, 0)} %`), dial(gpu.used_mb / gpu.whole_mb, "its memory", `${num(gpu.used_mb / 1024, 1)} GB`), dial((gpu.hot - 30) / 60, "its heat", `${num(gpu.hot, 0)} \u00b0C`, gpu.hot > 84)] : []), disk ? dial(1 - Math.min(1, disk.disk_free_gb / 500), "disk free", `${disk.disk_free_gb} GB`, disk.disk_free_gb < 40) : "");
    if (!picked.size) d.runs.slice(0, 1).forEach((r) => picked.add(r.id));
    list.replaceChildren($("div", { class: "scroll card" }, $("table", {}, $("thead", {}, $("tr", {}, ["run", "", "asks", "from", "pack", "passes", "took", "its curve", "exam"].map((h, i) => $("th", { class: i === 8 || i === 5 ? "num" : "" }, h)))),
      $("tbody", {}, d.runs.map((r) => $("tr", { class: `pick${picked.has(r.id) ? " on" : ""}`, onclick: () => { picked.has(r.id) ? picked.delete(r.id) : picked.add(r.id); if (picked.size > 4) picked.delete([...picked][0]); keep({ runs: [...picked].join(",") }); draw(); } },
        $("td", {}, $("b", { title: r.name }, plainName(r.name)), $("div", { class: "note" }, `${r.where}, ${ago(r.at)}`)), $("td", {}, $("span", { class: `state${r.state === "training" ? " live" : r.state === "failed" ? " bad" : ""}` }, r.state), r.state === "training" ? $("progress", { max: 1, value: r.done, style: "margin-top:6px" }) : ""),
        $("td", { class: "soft", style: "max-width:34ch" }, r.why || "--"), $("td", { class: "soft" }, r.weights || "--"), $("td", { class: "soft" }, r.pack || "--"), $("td", { class: "num" }, `${r.epoch ?? "--"} / ${r.epochs ?? "--"}`), $("td", { class: "soft" }, r.state === "training" ? `${took(r.left_s)} left` : took(r.spent_s)),
        $("td", {}, spark(r.curve)), $("td", { class: "num" }, r.score ? num(r.score.ap, 3) : "--")))))));
    const ids = [...picked];
    for (const id of ids) if (!all[id] || all[id].state === "training") try { all[id] = await ask("run", { id }); } catch { picked.delete(id); }
    if (!alive()) return;
    const runs = ids.map((i) => all[i]).filter(Boolean);
    const cols = [...new Set(runs.flatMap((r) => Object.keys(r.table || {})))].filter((k) => !["epoch", "time"].includes(k));
    const keys = [...new Set(runs.flatMap((r) => Object.keys(r.settings)))].filter((k) => new Set(runs.map((r) => JSON.stringify(r.settings[k]))).size > 1);
    side.replaceChildren($("div", { class: "card" }, $("div", { class: "row", style: "justify-content:space-between;margin-bottom:10px" }, legend(runs.map((r, i) => [plainName(r.name), INK[i]])), $("select", { "aria-label": "what the curves show", onchange: (e) => { what.v = e.target.value; keep({ what: what.v }); draw(); } }, cols.map((c) => $("option", { value: c, selected: c === what.v }, SAYS[c] || c)))),
      lines(runs.map((r, i) => ({ name: r.name, ink: INK[i], y: (r.table || {})[what.v] || [] })), { fmt: (v) => num(v, 3), h: 280, w: 980 }),
      runs.some((r) => (r.table.mAP50 || []).length) ? "" : $("p", { class: "note" }, "A pass has to end before there is a curve.")),
      runs.length > 1 ? $("div", { class: "card scroll", style: "margin-top:12px" }, $("div", { class: "lab" }, "what is different between them"), keys.length ? $("table", {}, $("tbody", {}, keys.map((k) => $("tr", {}, $("td", { class: "soft" }, k), runs.map((r) => $("td", { class: "num" }, String(r.settings[k] ?? "--"))))))) : $("p", { class: "note" }, "Nothing but the start or the pack."),
        keys.length > 1 ? $("p", { class: "err note" }, `${keys.length} settings differ: no answer about any one of them. A fair comparison changes one (trial.py).`) : "") : "",
      runs.length === 1 ? oneRun(runs[0], refresh) : "");
  }
  await draw();
  const tick = setInterval(() => { if (!alive()) return clearInterval(tick); if (!document.hidden) refresh().catch(() => {}); }, 5000);
}

// A stop takes two presses within four seconds. The state lives here, not on the button: the run list is redrawn every few seconds.
const armed = new Map();
async function pressStop(r, refresh, say) {
  if (!(armed.get(r.name) > Date.now())) { armed.set(r.name, Date.now() + 4000); say.textContent = "press again to stop it"; refresh(); setTimeout(refresh, 4100); return; }
  armed.delete(r.name);
  try { const s = await tell("stop", { name: r.name }); say.textContent = s.was || "asked to stop; its last weights stay"; refresh(); }
  catch (x) { say.textContent = x.message; }
}

function oneRun(r, refresh) {
  const say = $("span", { class: "note" });
  return $("div", { class: "grid", style: "margin-top:12px" }, $("details", { class: "card", style: "margin-top:0" }, $("summary", {}, "Every setting of it"), $("dl", { class: "kv", style: "margin:10px 0 0" }, Object.entries(r.settings).flatMap(([k, v]) => [$("dt", {}, k), $("dd", {}, String(v))]))),
    $("div", { class: "card" }, $("div", { class: "lab" }, "what it cost"), $("dl", { class: "kv", style: "margin:10px 0 14px" }, [["time", took(r.spent_s)], ["a pass", r.epoch ? took(r.spent_s / Math.max(1, r.epoch)) : "--"], ["weights", r.size_mb ? `${r.size_mb} MB` : "--"], ["started from", r.weights || "--"], ["exam", r.score ? `${num(r.score.ap, 3)}${r.score.range ? `, ${num(r.score.range[0], 3)} to ${num(r.score.range[1], 3)}` : ""}` : "not judged"], ...(r.why_failed ? [["failed", r.why_failed]] : [])].flatMap(([a, b]) => [$("dt", {}, a), $("dd", {}, b)])),
      r.stoppable ? $("div", { class: "row" }, $("button", { class: "warn", onclick: () => pressStop(r, refresh, say) }, armed.get(r.name) > Date.now() ? "Press again to stop it" : "Stop"), say) : ""),
    (r.sheets || []).length ? $("div", { class: "card", style: "grid-column:1/-1" }, $("div", { class: "lab", style: "margin-bottom:10px" }, "what it was shown, and what it said"), $("div", { class: "pics", style: "--w:200px;--ar:1" }, r.sheets.map((s) => $("a", { class: "pic", href: pic(s), target: "_blank", rel: "noopener" }, $("img", { loading: "lazy", alt: "", src: pic(s, 420) }), $("div", { class: "cap" }, s.split("/").pop().replace(/\.\w+$/, "").replace(/_/g, " ")))))) : "");
}

function drawForm(form, d, refresh, want, canP) {
  if (want) form.hidden = false;
  const names = Object.keys(d.recipes), set = {}, say = $("p", { class: "note" }), changed = $("div", { class: "row" });
  const who = $("input", { value: localStorage.getItem("galena.who") || "", placeholder: "your name", spellcheck: false, "aria-label": "your name", onchange: (e) => localStorage.setItem("galena.who", e.target.value.trim()) });
  const recipe = $("select", { onchange: () => { why.textContent = d.recipes[recipe.value].why || ""; fields(); } }, names.map((n) => $("option", {}, n))), why = $("span", { class: "soft" }, d.recipes[names[0]].why || "");
  const pack = $("select", {}, d.packs.filter((p) => p.pictures).reverse().map((p) => $("option", { value: p.name, selected: p.name === want }, `${p.name}, ${count(p.pictures)} pictures${p.kind === "pack" ? "" : ", labelled here"}`))), name = $("input", { placeholder: "a name of its own", spellcheck: false }), grid = $("div", { class: "grid", style: "--min:150px;margin:14px 0" });
  const fields = () => { for (const k in set) delete set[k]; const now = { ...d.base, ...d.recipes[recipe.value] }; delete now.why;
    grid.replaceChildren(...Object.entries(now).map(([k, v]) => $("label", { class: "f" }, k, (k === "weights" ? (attrs) => $("select", attrs, [...new Set([String(v), ...d.beginnings])].map((w) => $("option", { value: w, selected: w === String(v) }, w))) : (attrs) => $("input", attrs))({ value: String(v), style: "width:100%", onchange: (e) => { if (e.target.value === String(v)) delete set[k]; else set[k] = e.target.value; const n = Object.keys(set); changed.replaceChildren(n.length ? $("span", { class: n.length > 1 ? "err" : "soft" }, `changed: ${n.map((x) => `${x} = ${set[x]}`).join(", ")}${n.length > 1 ? ". Two changes at once answer no question" : ""}`) : ""); } })))); };
  fields();
  const noteBox = $("div", {});
  form.append(noteBox);
  canP.then((can) => {
    noteBox.replaceChildren(!can.training ? $("p", { class: "err" }, can.why) : can.card === false ? $("p", { class: "note" }, "This app has no graphics card: the training runs on the processor, which is slow, and does not wait for the card.") : "");
    const go = form.querySelector("button.main");
    if (go) go.disabled = !can.training;
  });
  form.append($("div", { class: "row" }, $("label", { class: "f" }, "recipe", recipe), $("label", { class: "f" }, "pictures", pack), $("label", { class: "f" }, "name", name), $("label", { class: "f" }, "you are", who), why), grid, changed, $("div", { class: "row", style: "margin-top:12px" },
    $("button", { class: "main", onclick: async () => { say.className = "note"; say.textContent = "starting"; try { const s = await tell("train", { recipe: recipe.value, pack: pack.value, name: name.value.trim(), who: who.value.trim(), set }); form.hidden = true; document.querySelector("h2")?.scrollIntoView({ block: "start" }); say.textContent = `started: ${s.command}`; setTimeout(refresh, 1500); } catch (e) { say.className = "err"; say.textContent = e.message; } } }, "Start on this machine"), say));
}

// --------------------------------------------------------------------------------------------------------------- exam
async function exam(box, { alive, query, keep }) {
  const m = await ask("models"); if (!alive()) return;
  // The one that flies first, then by score; a model that has seen the exam last, and it says so.
  const seen_ = Object.fromEntries((await ask("cards")).cards.filter((x) => x.score && x.score.answers).map((x) => [x.score.answers, x])); if (!alive()) return;
  const rank = (x) => { const c = seen_[x.answers]; return (x.now ? 10 : 0) + (c && c.asked ? 5 : 0) - (c && c.saw ? 3 : 0) + (x.ap || 0); }, can = m.models.filter((x) => x.answers).sort((a, b) => rank(b) - rank(a)), called = (x) => { const c = seen_[x.answers]; return `${plainName(c ? c.run : x.name)}${x.size === 640 ? "" : `, ${x.size} px`}${c && c.saw ? ", has seen the exam" : ""}`; }, q = { what: "missed", kind: "", far: "", set: "", offset: 0, ...query() };
  if (!q.answers) Object.assign(q, { exam: can[0].exam, answers: can[0].answers, bar: can[0].bar, name: can[0].name });
  const top = $("div"), grid = $("div", { class: "pics", style: "--w:290px" }), more = $("div", { class: "row bar" }); let n = 0;
  box.append(...head("The exam", "Real pools no model has learnt from. Red: a prop it missed. Press a picture to ask any model."), top, grid, more);
  const sel = (name, k, opts) => $("label", { class: "f" }, name, $("select", { onchange: (e) => { q[k] = e.target.value; start(); } }, opts.map(([v, w]) => $("option", { value: v, selected: String(q[k]) === String(v) }, w))));
  async function start() { q.offset = 0; grid.replaceChildren(); keep({ exam: q.exam, answers: q.answers, bar: q.bar, name: q.name, what: q.what, kind: q.kind, far: q.far, set: q.set }); await load(); }
  async function load() {
    const mine = ++n, d = await ask("exam", { exam: q.exam, answers: q.answers, bar: q.bar, kind: q.kind, what: q.what, set: q.set, far: q.far, offset: q.offset, limit: 48 });
    if (!alive() || mine !== n) return;
    const props = d.counts.found + d.counts.missed, sets = Object.keys((can.find((x) => x.answers === q.answers && x.exam === q.exam) || { sets: {} }).sets);
    top.replaceChildren($("div", { class: "row bar" }, $("label", { class: "f" }, "model", $("select", { onchange: (e) => { const x = can[+e.target.value]; Object.assign(q, { exam: x.exam, answers: x.answers, bar: x.bar, name: x.name }); start(); } }, can.map((x, i) => $("option", { value: i, selected: x.answers === q.answers && x.exam === q.exam }, `${called(x)}${x.now ? "" : `, old exam ${x.exam}`}`)))),
      seg([["missed", "Missed"], ["false", "Made up"], ["found", "Found"], ["all", "All"]], q.what, (v) => { q.what = v; start(); }), sel("prop", "kind", [["", "all"], ["gate", "gate"], ["flare", "flare"], ["drum", "drum"]]), sel("size", "far", [["", "any"], ["far", "far"], ["middle", "middle"], ["near", "near"]]), sel("pool", "set", [["", "all"], ...sets.map((s) => [s, s.replace(/_/g, " ")])]),
      $("label", { class: "f" }, `kept above ${num(+q.bar, 2)}`, $("input", { type: "range", min: .05, max: .9, step: .01, value: q.bar, onchange: (e) => { q.bar = e.target.value; start(); } }))),
      tiles(["props found", pct(props ? d.counts.found / props : NaN)], ["missed", count(d.counts.missed)], ["made up", count(d.counts.false)], ["pictures that show it", count(d.total), `of ${count(d.counts.pictures)}`]));
    grid.append(...d.pictures.map((p) => picture(p.at, p.truth.map(([name, x0, y0, x1, y1, lost]) => ({ x0, y0, x1, y1, ink: lost ? "#ff2a14" : propInk(name), bold: lost, dash: lost })), { cap: [p.missed.length ? `missed ${p.missed.map(([k, t]) => `${k} ${Math.round(100 * t)} %`).join(", ")}` : "", p.false.length ? `made up ${p.false.map(([k, , s]) => `${k} ${num(s, 2)}`).join(", ")}` : ""].filter(Boolean).join("; ") || p.set, onclick: () => lookAt(p, (can.find((x) => x.answers === q.answers && x.exam === q.exam) || {}).path) })));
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
