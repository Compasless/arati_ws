// The models. A model is read through what it can see: from how far, how surely, in which water, and what it gets wrong. Then what it learnt from.
import { plainName, $, S, ask, pic, num, pct, count, fin, INK, hinted, seg, bars, propInk, thingInk, deep } from "./kit.js";
import { glyph, shape } from "./glyph.js";
import { sight, reach, share, madeUp, ring, trade, verdict, sureness, trust } from "./sight.js";
import { head } from "./app.js";

const words = (p) => p.replace(/_/g, " ").replace("flare orange", "orange flare");
const chip = (p, on, onclick) => $(onclick ? "button" : "span", { class: `prop${on ? " on" : ""}`, onclick, "aria-pressed": onclick ? String(!!on) : null }, glyph(p, { size: 20, ink: thingInk(p) }), words(p));
const NET = { yolov8n: "YOLOv8 nano", yolov8s: "YOLOv8 small", yolo11n: "YOLO11 nano", yolo11s: "YOLO11 small", yolo26n: "YOLO26 nano", yolo26s: "YOLO26 small", yolo12n: "YOLO12 nano" };
const net = (n) => NET[n] || n || "network unknown";
const day = (d) => (d ? new Date(`${d}T12:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "--");
// Models of one set of props differ in what they learnt from and how long: that is their name for a person, the props are drawn beside it.
const set_ = (c) => { const has = (...p) => p.every((x) => c.props.includes(x)); return has("gate", "flare", "drum") ? `SAUVC's props${/by colour/.test(c.words) ? ", by colour" : ""}` : words(c.props.slice(0, 3).join(", ")).replace(/^./, (x) => x.toUpperCase()) + (c.props.length > 3 ? ` and ${c.props.length - 3} more` : ""); };
const short = (n) => (fin(n) ? (n >= 1000 ? `${Math.round(n / 1000)} thousand pictures` : `${n} pictures`) : "");
const traits = (c, n) => [short(n), c.passes ? `${c.passes} passes` : ""].filter(Boolean).join(", ");
export const WHERE = { arena: "SAUVC's own pool", another_team: "Another team's pool", nhq_gate_flare: "Our pool, May 2025", practice_2026: "Our practice, 2026", empty_water: "Empty water", mirpur_gate: "Mirpur, murky" };

function strip(waters, h = 10) {
  const all = waters.reduce((s, w) => s + w.n, 0); let x = 0;
  if (!all) return "";
  return S("svg", { viewBox: `0 0 1000 ${h}`, preserveAspectRatio: "none", style: `width:100%;height:${h}px;display:block;border-radius:2px`, role: "img", "aria-label": "the colours of the water it learnt in" },
    waters.map((w) => { const wide = (1000 * w.n) / all, r = S("rect", { x, y: 0, width: Math.max(0.5, wide - 1), height: h, fill: `rgb(${w.rgb.join(",")})`, ...hinted(() => [$("b", {}, words(w.name)), $("div", { class: "note" }, `${count(w.n)} pictures`)]) }); x += wide; return r; }));
}
const seen = {};
const sightOf = (answers) => (seen[answers] = seen[answers] || ask("sight", { answers }));

// One model on the shelf: its props, and how far each is seen, as lit cells of a metre.
function tile(c, go) {
  const lanes = $("div", { class: "lanes" }), kinds = c.props.slice(0, 6);
  if (c.score && c.score.answers) sightOf(c.score.answers).then((s) => lanes.replaceChildren(...["gate", "flare", "drum"].filter((k) => s.kinds[k].props.length && share(s, k, 0.05) > 0).map((k) => { const r_ = reach(s, k, c.score.bar), { cells, to } = r_; return $("div", { class: "lane" }, glyph(k, { size: 22, ink: "var(--ink2)" }), $("div", { class: "cells" }, cells.map((q) => $("i", { style: `background:${q.n ? deep((q.got / q.n) ** 1.6) : "var(--d2)"}` }))), $("b", { class: "num" }, to ? (r_.near ? `${r_.from}\u2013${to}` : `${to}`) + " m" : "--")); })));
  else lanes.replaceChildren($("div", { class: "note" }, "never sat the exam"));
  return $("a", { class: `card pick model${c.asked ? " on" : ""}`, href: `/models?id=${c.id}`, onclick: (e) => { if (e.ctrlKey || e.metaKey) return; e.preventDefault(); go("models", { id: c.id }); } },
    $("div", { class: "faces" }, kinds.map((p) => $("span", { title: words(p) }, glyph(p, { size: 26, ink: thingInk(p) })))),
    $("div", { class: "row", style: "justify-content:space-between;flex-wrap:nowrap;align-items:flex-start" }, $("b", {}, `${net(c.net)}${fin(c.pictures) ? `, ${c.pictures < 1000 ? c.pictures : `${Math.round(c.pictures / 1000)} thousand`} pictures` : ""}`), c.asked ? $("span", { class: "state live" }, "flies now") : c.saw && c.score ? $("span", { class: "state bad", title: `${c.saw} pictures of the exam were in what it learnt from` }, "saw the exam") : ""),
    $("div", { class: "note" }, [set_(c), fin(c.passes) ? `${c.passes} passes` : "", day(c.date)].filter(Boolean).join(", ")), lanes, strip(c.waters, 7), $("div", { class: "row foot" }, $("span", { class: "note num", title: c.run }, plainName(c.run))));
}

export async function shelf(box, { alive, query, keep, go }) {
  if (query().id) return one(box, { alive, query, keep, go });
  const d = await ask("cards"); if (!alive()) return;
  const want = { prop: query().prop || "", whose: query().whose || "", find: query().find || "", all: query().all || "" }, list = $("div"), pickers = $("div"), all = d.cards, kinds = {};
  all.forEach((c) => c.props.forEach((p) => { kinds[p] = (kinds[p] || 0) + 1; }));
  const often = Object.keys(kinds).sort((a, b) => kinds[b] - kinds[a]).slice(0, 16), best = (c) => (c.asked ? 2 : 0) + (c.score ? (c.saw ? 0.2 : c.score.ap) : 0) + (c.whose === "on the vehicle" ? 0.3 : 0);
  box.append(...head("Models", "Lit cells: how far each prop is seen, a metre a cell."), pickers, list);
  const draw = () => {
    pickers.replaceChildren($("div", { class: "row", style: "gap:6px;margin-bottom:10px" }, often.map((p) => chip(p, want.prop === p, () => { want.prop = want.prop === p ? "" : p; keep(want); draw(); }))),
      $("div", { class: "row", style: "margin-bottom:18px" }, seg([["", "All"], ["on the vehicle", "On the vehicle"], ["trained here", "Trained here"], ["an earlier trial", "Earlier trials"], ["the library", "2023 to 2026"], ["another team's", "Other teams"]], want.whose, (v) => { want.whose = v; keep(want); draw(); }), $("input", { placeholder: "find", value: want.find, "aria-label": "find a model", oninput: (e) => { want.find = e.target.value.toLowerCase(); keep(want); rows(); } })));
    rows();
  };
  const rows = () => {
    const got = all.filter((c) => (!want.prop || c.props.includes(want.prop)) && (!want.whose || c.whose === want.whose) && (!want.find || `${c.slug} ${c.run} ${c.from}`.toLowerCase().includes(want.find))).sort((a, b) => best(b) - best(a)), few = want.all ? got : got.slice(0, 18);
    list.replaceChildren($("div", { class: "grid models" }, few.map((c) => tile(c, go))), got.length > few.length ? $("div", { class: "row bar" }, $("button", { onclick: () => { want.all = "1"; keep(want); rows(); } }, `${got.length - few.length} more`)) : "", got.length ? "" : $("p", { class: "note" }, "None finds that."));
  };
  draw();
}

const section = (g, title, ...kids) => $("section", { class: "part" }, $("h2", {}, glyph(g, { size: 24, ink: "var(--ink3)" }), title), ...kids);

async function one(box, { alive, query, keep, go }) {
  const [c, shelf_] = await Promise.all([ask("card", { id: query().id }), ask("cards")]); if (!alive()) return;
  const l = c.learnt || {}, title = set_(c), s = c.score && c.score.answers ? await sightOf(c.score.answers) : null; if (!alive()) return;
  document.title = `${title} \u00b7 Galena`;
  box.append($("p", { style: "margin:0 0 14px" }, $("a", { class: "soft", href: "/models", onclick: (e) => { e.preventDefault(); go("models"); } }, "\u2190 all models"), " \u00b7 ", $("a", { class: "soft", href: `/guide?model=${encodeURIComponent(c.run)}`, onclick: (e) => { e.preventDefault(); go("guide", { model: c.run }); } }, "how it goes onto the chip \u2192")),
    $("div", { class: "who" }, $("div", { class: "faces big" }, c.props.slice(0, 7).map((p) => $("span", { title: words(p) }, glyph(p, { size: 54, ink: thingInk(p) })))), $("div", {}, $("h1", {}, title), $("p", { class: "soft", style: "margin:0" }, [traits(c, l.pictures), net(c.net), day(c.date)].filter(Boolean).join(", ")))));
  if (s && l.saw) box.append($("div", { class: "card never" }, glyph("ghost", { size: 40, ink: "var(--amber)" }), $("div", {}, $("b", {}, "It has seen the exam: do not trust what follows."), $("p", { class: "soft", style: "margin:4px 0 0" }, `${count(l.saw)} pictures it learnt from are named like the exam's. It was trained before there was one.`))));
  if (s) {
    let bar = +(query().bar || c.score.bar || 0.4), rival = query().vs || "", other = null; const live = $("div"), wrong = $("div", { class: "wrongs" }), bay = $("div", { class: "sticky" });
    const rivals = shelf_.cards.filter((x) => x.score && x.score.answers && x.id !== c.id);
    const draw = () => {
      bay.replaceChildren(sureness(bar, (v) => { bar = v; keep({ bar: v.toFixed(2) }); draw(); clearTimeout(late); late = setTimeout(misses, 260); }), $("select", { "aria-label": "beside another model", onchange: async (e) => { rival = e.target.value; keep({ vs: rival }); const r = rivals.find((x) => x.id === rival); other = r ? await sightOf(r.score.answers) : null; draw(); } }, $("option", { value: "" }, "beside no other"), rivals.map((r) => $("option", { value: r.id, selected: r.id === rival }, `beside ${r.run}, ${day(r.date)}`))));
      const sets = s.sets.map((q, i) => ({ ...q, i })), ghosts = madeUp(s, bar);
      live.replaceChildren($("p", { class: "verdict" }, verdict(s, bar).join(" ")),
        section("eye", "What it sees from the hull", $("div", { class: "scroll" }, sight(s, bar, { other })), $("p", { class: "note" }, `Brighter: found more often. White lines: between them four of five are found${other ? "; dashed, the other model" : ""}. Metres as our forward camera would see them, under water.`)),
        $("div", { class: "grid", style: "--min:330px" },
          section("target", "Of all the props in the exam", $("div", { class: "rings" }, ["gate", "flare", "drum"].filter((k) => s.kinds[k].props.length).map((k) => ring(k, share(s, k, bar)))), other ? $("p", { class: "note" }, `the other: ${["gate", "flare", "drum"].map((k) => `${k} ${pct(share(other, k, bar))}`).join(", ")}`) : ""),
          section("ghost", "What it makes up", $("div", { class: "ghosts" }, Array.from({ length: 40 }, (_, i) => glyph("ghost", { size: 22, ink: i < Math.round(ghosts * 40) ? "var(--red)" : "var(--d3)" }))), $("p", { class: "note" }, `${Math.round(ghosts * 40)} false boxes in 40 pictures`)),
          section("scale", "What sureness costs", trade(s, bar, { other })), c.score.sure ? section("spark", "Does it know when it is right?", trust([{ name: set_(c), sure: c.score.sure }]), $("p", { class: "note" }, "On the dashed line it is as right as it says. Above it, it is too modest.")) : ""),
        section("wave", "In which water", $("div", { class: "waters" }, sets.filter((q) => q.name !== "practice_2026").map((q) => { const each = ["gate", "flare", "drum"].map((k) => [k, s.kinds[k].props.filter((p) => p[2] === q.i)]).filter(([, p]) => p.length), made = Object.values(s.kinds).reduce((t, k) => t + k.made.filter((m) => m[2] === q.i && m[0] >= bar).length, 0);
          return $("figure", { class: "pool" }, q.at ? $("img", { src: pic(q.at, 520), alt: "", loading: "lazy" }) : "", $("figcaption", {}, $("b", {}, WHERE[q.name] || q.name), each.length ? each.map(([k, p]) => { const f = p.filter((x) => x[1] >= bar).length / p.length; return $("div", { class: "lane" }, glyph(k, { size: 20, ink: "var(--ink2)" }), $("div", { class: "meter" }, $("i", { style: `width:${100 * f}%;background:var(--c1)` })), $("b", { class: "num" }, pct(f))); }) : "", $("div", { class: "note" }, `${made} false in ${q.pictures} pictures`))); }))),
      );
    };
    let late; const misses = async () => { const w = await ask("worst", { answers: c.score.answers, bar }); if (!alive()) return;
      wrong.replaceChildren(...w.map((m) => { const [name, x0, y0, x1, y1] = m.box, px = Math.max(0.06, (x1 - x0) * 0.35), py = Math.max(0.06, (y1 - y0) * 0.2), cut = [x0 - px, y0 - py, x1 + px, y1 + py].map((v) => Math.min(1, Math.max(0, v)).toFixed(4)).join(","); return $("figure", {}, $("img", { src: `${pic(m.at, 300)}&cut=${cut}`, alt: `a ${words(name)} it did not find`, loading: "lazy" }), $("figcaption", {}, glyph(name, { size: 18, ink: propInk(name) }), words(name))); }), w.length ? "" : $("p", { class: "note" }, "It missed nothing at this bar.")); };
    box.append(bay, live, section("hand", "What it did not find, the plainest first", wrong));
    if (rival) { const r = rivals.find((x) => x.id === rival); other = r ? await sightOf(r.score.answers) : null; }
    draw(); misses();
  } else box.append($("div", { class: "card never" }, glyph("target", { size: 40, ink: "var(--ink3)" }), $("div", {}, $("b", {}, "It never sat the exam, so nobody knows how good it is."), $("p", { class: "soft", style: "margin:4px 0 0" }, c.props.some((p) => /gate|flare|drum/.test(p)) ? "It finds SAUVC's props: galena/judge.py gives it the exam in half a minute." : "The exam has SAUVC's props, and this one finds others."))));
  const props = Object.entries(l.props || {}).sort((a, b) => b[1].boxes - a[1].boxes), most = props.length ? props[0][1].boxes : 1, src_ = l.sources || [];
  box.append(section("learn", fin(l.pictures) ? `Learnt from ${count(l.pictures)} pictures` : "What it learnt from is not here",
    l.kind === "gone" ? $("p", { class: "note" }, `Its record names ${l.said}, which is on none of these computers.`) : "",
    props.length ? $("div", { class: "learnt" }, props.map(([p, v]) => $("div", {}, glyph(p, { size: 40, ink: thingInk(p) }), $("div", { class: "pile" }, $("i", { style: `height:${Math.max(3, (100 * v.boxes) / most)}%;background:var(--c1)` })), $("b", { class: "num" }, count(v.boxes)), $("span", { class: "soft" }, words(p)), fin(v.pictures) ? $("span", { class: "note" }, `${count(v.pictures)} pictures`) : ""))) : "",
    src_.length > 1 ? [$("div", { style: "margin:22px 0 14px" }, strip(src_.filter((x) => x.water).map((x) => ({ name: x.name, n: x.pictures, ...x.water })), 26)), $("p", { class: "note" }, `The water of its ${src_.length} sets of pictures, in their own colours. ${pct((l.drawn || 0) / l.pictures)} at least were drawn, not filmed: a public set does not always say.`),
      $("div", { class: "sources" }, src_.slice().sort((a, b) => b.pictures - a.pictures).map((x) => $("div", { class: "source", style: `--w:${x.water ? `rgb(${x.water.rgb.join(",")})` : "var(--d3)"}`, title: x.from_ || "" }, $("b", {}, words(x.name)), $("span", { class: "num" }, count(x.pictures)), $("span", { class: "row", style: "gap:3px" }, Object.keys(x.props).map((p) => glyph(p, { size: 17, ink: "#fff" }))), x.where ? $("span", { class: "note" }, x.where) : "", x.drawn ? $("span", { class: "note" }, x.drawn === true ? "drawn" : `${x.drawn} drawn`) : "", x.by_model ? $("span", { class: "note" }, `${count(x.by_model)} boxes by a model`) : "")))] : ""),
    $("details", { class: "card" }, $("summary", {}, "Everything recorded about it"), $("dl", { class: "kv", style: "margin:14px 0 4px" }, [["file name", c.slug], ["called", c.run], ["began as", c.began], ["passes", c.passes], ["picture size", c.size && `${c.size} px`], ["its classes", c.classes.join(", ")], ["set", l.name], ["learnt from, watched on", l.halves ? `${count(l.halves.train)}, ${count(l.halves.val)}` : null], ["average precision", c.score ? `${num(c.score.ap, 3)}, range ${(c.score.range || []).map((v) => num(v, 3)).join(" to ")}` : null], ["kept above", c.conf], ["files", c.files.join(", ")], ["weight", `${num(c.mb, 1)} MB`], ["boxes made by a model of ours", l.by_model ? count(l.by_model) : null], ["library", c.library && `Ultralytics ${c.library}`], ["stands at", c.at]].filter(([, v]) => v).map(([k, v]) => [$("dt", {}, k), $("dd", {}, String(v))]))));
}
