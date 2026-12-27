// The three pages only the public copy has: the scorecard (numbers, no pictures), the bench on simulated pictures, and whose pictures taught the models.
// The team's own copy reads the same numbers from its server, and does not show these pages.
import { $, ask, num, pct, count, file, S, plainName, propInk } from "./kit.js";
import { head } from "./app.js";
import { glyph } from "./glyph.js";

const when = (s) => (s && /^\d{4}-\d{2}-\d{2}/.test(s) ? s.slice(0, 10) : "");

// One scale from 0.5 to 1 for every model, drawn once at the top of the card: the range as a bar, the score as a dot, the flying model lit.
const SCALE = { lo: 0.5, hi: 1, width: 600 };
const at = (v) => 14 + ((v - SCALE.lo) / (SCALE.hi - SCALE.lo)) * (SCALE.width - 28);
const INK3 = "#7b8598";
function axis() {
  return S("svg", { viewBox: `0 0 ${SCALE.width} 34`, style: "width:100%;height:auto;display:block", "aria-hidden": "true" },
    [0.5, 0.6, 0.7, 0.8, 0.9, 1].map((v) => S("g", {}, S("line", { x1: at(v), x2: at(v), y1: 2, y2: 10, stroke: INK3 }), S("text", { x: at(v), y: 30, "text-anchor": "middle", style: `fill:${INK3};font-size:21px` }, v.toFixed(1)))));
}
function lane(r) {
  const lit = r.shipped ? "#ff2a14" : "#5a8dff";
  return S("svg", { viewBox: `0 0 ${SCALE.width} 30`, style: "width:100%;height:auto;display:block", role: "img", "aria-label": `score ${num(r.ap, 3)}, range ${num(r.range[0], 3)} to ${num(r.range[1], 3)}` },
    S("line", { x1: at(0.5), x2: at(1), y1: 15, y2: 15, stroke: "#1a2030", "stroke-width": 1 }),
    S("rect", { x: at(r.range[0]), y: 8, width: Math.max(2, at(r.range[1]) - at(r.range[0])), height: 14, rx: 7, fill: lit, "fill-opacity": 0.45 }),
    S("circle", { cx: at(r.ap), cy: 15, r: 7, fill: lit, stroke: "#05070c", "stroke-width": 2 }));
}
const near = (v) => (v == null ? "--" : pct(v));
// The flying model first and lit, then by score.
const order = (rows) => [...rows].sort((a, b) => (b.shipped - a.shipped) || (b.ap - a.ap));

export async function scorecard(box) {
  const e = await ask("exam"), all = await ask("models");
  const rows = order(e.rows || []), flying = rows.find((r) => r.shipped);
  box.append(...head("Models and exam", "How well each model finds Arati's props on the exam: real pools no model learnt from."),
    $("p", { style: "max-width:70ch;line-height:1.6" }, `The exam is ${count(e.pictures || 0)} pictures from real pools. A model that learnt from exam pictures is set aside; each row says what was checked about its training, and 'not known' means it was not checked yet. Each model finds the gates, flares and drums, and its boxes are scored as average precision: 1 is perfect. The bar is the range when the scenes are drawn again, the dot is the score. Far, middle and near are the distances the props were at.`),
    $("p", { class: "note" }, flying ? "The flying model is lit in red, first." : "The flying model is not on this exam: its score is on an older one, under every score."),
    $("div", { class: "card", style: "margin-top:14px" }, axis(), ...rows.map((r) => $("div", { style: `display:grid;grid-template-columns:minmax(0,1fr);gap:4px;padding:12px 0;border-bottom:1px solid var(--rule)${r.shipped ? ";box-shadow:inset 3px 0 0 #ff2a14;margin-left:-12px;padding-left:12px" : ""}` },
      $("div", { class: "row", style: "justify-content:space-between;gap:8px" }, $("b", { style: "overflow-wrap:anywhere" }, r.words), $("span", { class: "num" }, num(r.ap, 3))),
      $("div", { class: "note" }, [`model ${r.id}`, r.net, r.date, r.pictures != null ? `${count(r.pictures)} pictures learnt from` : "", r.learnt, r.shipped ? "flies now" : ""].filter(Boolean).join(", ")),
      $("div", { class: "note" }, `Training: ${r.checked}.`),
      lane(r),
      $("div", { class: "note num" }, `far ${near(r.far)} · middle ${near(r.middle)} · near ${near(r.near)}`)))),
    rows.length ? "" : $("p", { class: "note" }, "No model has sat this exam yet."),
    $("details", { class: "card", style: "margin-top:16px" }, $("summary", { style: "cursor:pointer" }, "every score"),
      $("p", { class: "note" }, "Every model's result on every exam, as the numbers were written. Older exams are not compared with this one."),
      (e.set_aside || []).length ? $("div", { class: "card", style: "margin:0 0 12px" }, $("b", {}, "Out of the ranking: learnt from exam pictures"), (e.set_aside || []).map((r) => $("p", { class: "note", style: "margin:6px 0 0" }, `${plainName(r.name)}: ${r.why}. Score ${num(r.ap, 3)}.`))) : "",
      $("div", { class: "scroll" }, $("table", {}, $("thead", {}, $("tr", {}, ["model", "exam", "average precision", "range"].map((h, i) => $("th", { class: i >= 2 ? "num" : "" }, h)))),
        $("tbody", {}, all.models.map((r) => $("tr", {}, $("td", { style: "overflow-wrap:anywhere", title: r.name }, plainName(r.name)), $("td", { class: "soft" }, r.exam || "--"), $("td", { class: "num" }, num(r.ap, 3)),
          $("td", { class: "num soft" }, Array.isArray(r.range) ? `${num(r.range[0], 3)} to ${num(r.range[1], 3)}` : "--"))))))));
}

export async function demo(box) {
  const d = await ask("demo");
  const cv = $("canvas", { style: "width:100%;max-width:640px;height:auto;border:1px solid var(--rule);border-radius:6px" }), say = $("p", { class: "note", style: "min-height:3em" }), btns = $("div", { class: "row" });
  let at = 0, timer = null; const img = new Image();
  const stop = () => { if (timer) { clearInterval(timer); timer = null; } };
  const paint = () => { const s = d.steps[at], g = cv.getContext("2d"); img.onload = () => { cv.width = img.naturalWidth; cv.height = img.naturalHeight; g.drawImage(img, 0, 0);
      for (const [c, x0, y0, x1, y1] of s.boxes) { g.setLineDash(s.carried ? [10, 7] : []); g.lineWidth = 4; g.strokeStyle = propInk(d.names[c]); g.strokeRect(x0 * cv.width, y0 * cv.height, (x1 - x0) * cv.width, (y1 - y0) * cv.height); } };
    img.src = file(`/demo/${s.picture}`); say.textContent = `${at + 1} of ${d.steps.length}: ${s.title.toLowerCase()}. ${s.text}`;
    btns.replaceChildren(...d.steps.map((x, i) => $("button", { class: i === at ? "main" : "", "aria-pressed": String(i === at), onclick: () => { stop(); at = i; paint(); } }, x.title))); };
  // It runs by itself, one step after another, so the idea shows without reading. A tap on a step takes over.
  timer = setInterval(() => { at = (at + 1) % d.steps.length; paint(); }, 3400);
  box.append(...head("The bench", "How a set of pictures gets its boxes, on simulated pictures. The team's copy does this on real films, with a second person's check and an export."),
    btns, cv, say,
    $("div", { class: "row", style: "gap:14px" }, [...new Set(d.steps.flatMap((x) => x.boxes.map((b) => b[0])))].map((c) => $("span", { class: "row", style: "gap:6px" }, $("i", { style: `display:inline-block;width:14px;height:14px;border-radius:3px;background:${propInk(d.names[c])}` }), d.names[c]))),
    $("h2", {}, "What the team's copy has more"),
    $("p", { style: "max-width:70ch;line-height:1.6" }, "Jobs given to named people with progress, a second person's check of every picture, a log of who labelled, trained and checked what, an export into a training pack that records both names, and training from the same bench. This page shows none of the team's films or pictures."));
  paint();
}

// Whose pictures: every set by others that a model learnt from or was tested on, by the account that published it, each with its own page.
export async function thanks(box) {
  const sets = await ask("credits"), by = new Map();
  for (const s of sets) by.set(s.team, [...(by.get(s.team) || []), s]);
  const rows = [...by].sort((a, b) => a[0].localeCompare(b[0], "en", { sensitivity: "base" }));
  box.append(...head("Whose pictures", "Other teams filmed pools before us and gave their pictures away. Arati's eyes learnt from them, or were tested on them."),
    $("p", { style: "max-width:70ch;line-height:1.6" }, `${sets.length} sets from ${rows.length} accounts, each under the licence its own page states. We put some boxes right and left some pictures out; the pictures themselves stay on their owners' pages. Thank you.`),
    $("div", { style: "display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:12px;margin-top:16px" },
      rows.map(([team, own]) => $("div", { class: "card", style: "padding:14px 16px" }, $("b", { style: "overflow-wrap:anywhere" }, team), $("div", { class: "note", style: "margin:2px 0 8px" }, own[0].on),
        own.map((s) => $("div", { class: "row", style: "justify-content:space-between;gap:10px;padding:6px 0;border-top:1px solid var(--rule)" },
          $("a", { href: s.link, target: "_blank", rel: "noopener noreferrer", style: "color:#5a8dff;overflow-wrap:anywhere;min-width:0" }, s.name), $("span", { class: "note", style: "white-space:nowrap" }, s.licence)))))),
    $("p", { class: "note", style: "margin-top:16px" }, "Yours, and something is wrong or you want it out? Open an issue on ", $("a", { href: "https://github.com/Compasless/arati_ws/issues", target: "_blank", rel: "noopener noreferrer" }, "our repository"), "."));
}
