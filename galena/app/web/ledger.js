// The ledger: what was measured on every front of Arati, from the light in a camera to the water behind a thruster, and what was made of it.
import { $, S, ask, seg, src, fin } from "./kit.js";
import { go, keep, query } from "./app.js";
import { glyph } from "./glyph.js";
import { text } from "./record.js";

const BANDS = [["See", "What reaches the cameras, and what is made of it", ["light", "eyes", "hold", "chip"]], ["Know", "Where it is, how fast it swims, what comes next", ["speed", "place", "mission", "link"]],
  ["Move", "From a wish to pushed water", ["board", "push", "hull", "water"]], ["Prove", "How it is seen, and why it can be believed", ["show", "method"]]];
let book = null;
export const theBook = async () => (book ||= await ask("ledger"));
const day = (d) => (d ? new Date(d).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "");
const at = (path, q) => ({ href: `/${path}${q ? "?" + new URLSearchParams(q) : ""}`, onclick: (e) => { if (e.metaKey || e.ctrlKey) return; e.preventDefault(); go(path, q || {}); } });
const show = (v) => (typeof v === "number" ? String(v).replace("-", "\u2212") : v);
const st = (b, s) => $("span", { class: `st ${s}` }, b.states[s]);
const mix = (b, c) => $("div", { class: "mix", role: "img", "aria-label": Object.entries(c).filter(([, n]) => n).map(([s, n]) => `${n} ${b.states[s]}`).join(", "), title: Object.entries(c).filter(([, n]) => n).map(([s, n]) => `${n} ${b.states[s]}`).join(", ") },
  Object.entries(c).filter(([, n]) => n).map(([s, n]) => $("i", { class: s, style: `flex:${n}` })));
const row = (b, e, near, here) => $("a", { class: "rowe", ...at("ledger", { n: e.key }) }, $("span", { class: "num" }, e.key.replace(/^x\d+/, "\u2013")), $("span", {}, e.says, near ? $("small", {}, `\u2026${near}\u2026`) : ""),
  $("span", { class: "f" }, here ? b.where[e.where] : b.fronts.find((f) => f.key === e.front).name), st(b, e.state), $("time", {}, e.day ? new Date(e.day).toLocaleDateString("en-GB", { day: "numeric", month: "short" }) : ""));

// How something moved: a bar a step, the last one lit, the mark as a dashed line. `sim` says it swam in the simulator only.
export function moved(m) {
  const top = Math.max(...m.points.map((p) => p[1]), m.bar || 0) || 1, end = m.points.length - 1;
  return $("div", { class: "move" }, $("h3", {}, m.title, $("small", {}, `${m.unit}${m.compare ? "" : m.better === "lower" ? ", less is better" : ", more is better"}`)),
    $("div", { style: "display:grid;gap:9px" }, m.points.map(([name, v], i) => { const w = (72 * v) / top; return $("div", { class: "pt" }, $("span", {}, name), $("div", { class: "t", style: `--k:${m.compare || i === end ? "var(--c1)" : "var(--lit)"}` }, $("i", { style: `width:${Math.max(w, 0.4)}%` }), m.bar ? $("u", { style: `left:${(72 * m.bar) / top}%`, title: `the mark: ${m.bar}` }) : "", $("b", { style: `left:calc(${Math.max(w, m.bar && v <= m.bar ? (72 * m.bar) / top : 0)}% + 9px)` }, show(v)))); })),
    $("footer", {}, m.bar ? $("span", {}, `dashed: the mark, ${m.bar}`) : "", m.sim ? $("span", {}, "simulated") : "", $("span", { style: "margin-left:auto" }, src(m.ref ?? m.doc))));
}
const head = (h) => [$("div", { class: "big" }, show(h.value), h.unit ? $("small", {}, ` ${h.unit}`) : "")];
const front = (b, f) => $("a", { class: "front", ...at("front", { is: f.key }) }, $("header", {}, glyph(f.glyph, { size: 22 }), f.name), $("p", {}, f.asks), $("div", {}, head(f.head), $("span", { class: "says" }, f.head.says)), mix(b, f.counts));

const versus = (s) => { const n = typeof s.now === "number", top = n ? Math.max(s.then, s.now) : 1, bar = (v, ink) => (n ? $("div", { class: "pt", style: "grid-template-columns:1fr" }, $("div", { class: "t", style: `--k:${ink}` }, $("i", { style: `width:${Math.max(0.6, (74 * v) / top)}%` }), $("b", { style: `left:calc(${(74 * v) / top}% + 9px)` }, show(v)))) : v);
  return $("div", { class: "vsr" }, $("h3", {}, s.title, s.unit ? $("small", {}, s.unit) : ""), $("dl", {}, $("dt", {}, "then"), $("dd", {}, bar(s.then, "var(--lit)")), $("dt", {}, "now"), $("dd", {}, bar(s.now, "var(--c1)"))), $("p", {}, s.means, " ", src(s.doc))); };

export async function home(box, { alive }) {
  const b = await theBook(); if (!alive()) return;
  const f = Object.fromEntries(b.fronts.map((x) => [x.key, x])), back = b.entries.filter((e) => e.state === "back").length, fixed = b.defects.filter((d) => d.fixed).length;
  box.append($("h1", {}, "From light to thrust"), $("p", { class: "lead" }, "Arati is a robot that swims alone. This is what we measured while building it: what works, what did not, and what we still do not know."),
    $("div", { class: "sum" }, $("a", at("ledger"), $("b", {}, b.entries.length), "things measured"), $("a", at("ledger", { state: "back" }), $("b", {}, back), "taken back"), $("a", at("defects"), $("b", {}, b.defects.length), `defects found, ${fixed} put right`), $("a", at("firmware"), $("b", {}, b.revisions.at(-1).n), "revisions of our firmware")),
    ...BANDS.map(([name, words, keys]) => $("section", { class: "band" }, $("div", {}, $("b", {}, name), $("span", {}, words)), $("div", { class: "fronts" }, keys.map((k) => front(b, f[k])), keys.length < 4 ? $("div", { style: "grid-column:span 2;align-self:center" }, $("div", { class: "row", style: "gap:8px 22px" }, Object.keys(b.states).map((s) => st(b, s))), $("p", { class: "note", style: "margin:10px 0 0" }, "The thin bar on each card is its entries, by what became of them.")) : ""))),
    $("h2", {}, "The stack before, and this one"), $("p", { class: "sub" }, b.stacks.about), $("div", { class: "vs" }, b.stacks.rows.map(versus)),
    $("h2", {}, "Newest"), $("div", { class: "rows" }, b.entries.slice(-7).reverse().map((e) => row(b, e))));
}

export async function aFront(box, { alive }) {
  const b = await theBook(), f = b.fronts.find((x) => x.key === query().is) || b.fronts[0]; if (!alive()) return;
  document.title = `${f.name} \u00b7 Galena`;
  const mine = b.entries.filter((e) => e.front === f.key).reverse(), list = $("div", { class: "rows" }), bar = $("div", { class: "filters" }), i = b.fronts.indexOf(f), next = b.fronts[(i + 1) % b.fronts.length], more = mine.filter((e) => e.moved.length).flatMap((e) => e.moved.map((m) => ({ ...m, ref: e.key, sim: e.where === "sim" }))).filter((m) => !f.moved.some((x) => x.title === m.title)); let state = "";
  const draw = () => { bar.replaceChildren(seg([["", `All ${mine.length}`], ...Object.entries(b.states).filter(([s]) => f.counts[s]).map(([s, w]) => [s, `${w[0].toUpperCase()}${w.slice(1)} ${f.counts[s]}`])], state, (v) => { state = v; draw(); })); list.replaceChildren(...mine.filter((e) => !state || e.state === state).map((e) => row(b, e, "", true))); };
  box.append(...[$("div", { class: "fhead" }, $("div", {}, $("div", { class: "kick" }, glyph(f.glyph, { size: 26 }), f.name), $("h1", {}, f.asks)), $("div", { class: "r" }, head(f.head), $("span", {}, f.head.says, " ", f.head.ref || f.head.doc ? src(f.head.ref ?? f.head.doc) : ""))),
    $("div", { class: "cols" }, $("div", {}, $("h3", {}, "How it works now"), $("p", {}, f.now)), $("div", {}, $("h3", {}, "Why this way"), $("p", {}, f.why))),
    f.moved.length + more.length ? [$("h2", {}, "How it moved"), $("div", { class: "moves", style: `--in:${(f.moved.length + more.length) % 3 ? 2 : 3}` }, [...f.moved, ...more].map(moved))] : "",
    f.key === "board" ? [$("h2", {}, "Hengla, revision by revision"), $("p", { class: "sub" }, "Our firmware since August. Press one to read all of it."), firmwareList(b, 8), $("p", {}, $("a", { class: "src", ...at("firmware") }, "all of them"))] : "",
    f.open.length ? [$("h2", {}, "What we do not know yet"), $("div", { class: "cols" }, $("ul", {}, f.open.map((o) => $("li", {}, o))))] : "",
    $("h2", {}, "Everything measured here"), bar, list, $("p", { style: "margin-top:36px" }, $("a", { class: "src", style: "font-size:14px", ...at("front", { is: next.key }) }, `next: ${next.name.toLowerCase()}`))].flat(3));
  draw();
}

export async function all(box, { alive }) {
  const q = query(); if (q.doc) return aPage(box, q.doc, alive); if (q.n) return entry(box, q.n, alive);
  const b = await theBook(); if (!alive()) return;
  const want = { front: q.front || "", state: q.state || "", where: q.where || "", find: q.find || "" }, bar = $("div", { class: "filters" }), list = $("div", { class: "rows" }), say = $("p", { class: "note", role: "status" }); let near = null, later;
  const pickOne = (name, label, options) => $("select", { "aria-label": label, onchange: (e) => { want[name] = e.target.value; keep({ [name]: want[name] }); draw(); } }, $("option", { value: "" }, label), options.map(([v, w]) => $("option", { value: v, selected: want[name] === v }, w)));
  const draw = () => { const got = b.entries.filter((e) => (!want.front || e.front === want.front) && (!want.state || e.state === want.state) && (!want.where || e.where === want.where) && (!near || e.key in near)).reverse();
    list.replaceChildren(...got.map((e) => row(b, e, near && near[e.key]))); say.textContent = got.length === b.entries.length ? `${got.length} entries, the newest first` : `${got.length} of ${b.entries.length} entries`; };
  const look = async () => { near = want.find.trim() ? await ask("words", { find: want.find }) : null; if (alive()) draw(); };
  bar.append($("input", { placeholder: "any words: exposure, 2.8 GHz, caustics", value: want.find, "aria-label": "search the ledger", oninput: (e) => { want.find = e.target.value; clearTimeout(later); later = setTimeout(() => { keep({ find: want.find }); look(); }, 220); } }),
    pickOne("front", "Every front", b.fronts.map((f) => [f.key, f.name])), pickOne("state", "Whatever became of it", Object.entries(b.states)), pickOne("where", "Measured anywhere", Object.entries(b.where)));
  box.append($("h1", {}, "The ledger"), $("p", { class: "lead" }, "Every number that Arati leans on, with what measured it. What turned out wrong stays, and says so."), bar, say, list);
  if (want.find) look(); else draw();
}

async function entry(box, n, alive) {
  const [b, e] = await Promise.all([theBook(), ask("entry", { n })]); if (!alive()) return;
  const f = b.fronts.find((x) => x.key === e.front), same = b.entries.filter((x) => x.front === e.front), i = same.findIndex((x) => x.key === e.key), to = (x, words) => (x ? $("a", { ...at("ledger", { n: x.key }), class: "src", style: "font-family:var(--sans);font-size:13.5px" }, words, x.says) : "");
  document.title = `${e.says.slice(0, 50)} \u00b7 Galena`;
  box.append($("p", { class: "crumb" }, $("a", at("ledger"), "The ledger"), "/", $("a", at("front", { is: f.key }), f.name)), $("div", { class: "read" }, $("div", {}, $("h1", {}, e.says), e.moved.length ? $("div", { class: "moves", style: "margin-bottom:32px" }, e.moved.map((m) => moved({ ...m, ref: e.key }))) : "", $("div", { class: "text" }, text(e.body, e.file))),
    $("aside", {}, $("div", {}, $("span", {}, "Entry"), e.key.replace(/^x\d+/, "without a number")), $("div", {}, $("span", {}, "What became of it"), $("div", {}, st(b, e.state))), $("div", {}, $("span", {}, "Measured"), b.where[e.where]), e.day ? $("div", {}, $("span", {}, "On"), day(e.day)) : "", $("div", {}, $("span", {}, "Written in"), $("code", { style: "font:12px var(--mono);overflow-wrap:anywhere" }, e.file)),
      same[i + 1] ? $("div", {}, $("span", {}, "Next on this front"), to(same[i + 1], "")) : "", same[i - 1] ? $("div", {}, $("span", {}, "Before it"), to(same[i - 1], "")) : "")));
}
async function aPage(box, path, alive) {
  const d = await ask("document", { path }); if (!alive()) return;
  box.append($("p", { class: "crumb" }, $("a", at("ledger"), "The ledger"), "/", path), $("div", { class: "text" }, text(d.text, path)));
}

const KIND = { moves: "moves", senses: "senses", safety: "safety", tunes: "tuning", wire: "the wire" };
function firmwareList(b, most = 99) {
  return $("div", { class: "rows" }, [...b.revisions].reverse().slice(0, most).map((r) => { const body = $("div", { class: "text", style: "grid-column:1/-1;padding:8px 0 12px", hidden: true });
    const open = async () => { if (!body.childNodes.length) { const d = await ask("revision", { n: r.n }); body.append(...(d.body ? text(d.body, "platform/firmware-revisions.md") : [$("p", {}, "Nothing more is written of it yet.")])); } body.hidden = !body.hidden; };
    return $("div", { class: "rev", tabindex: 0, role: "button", "aria-label": `revision ${r.n}`, onclick: (e) => { if (!body.contains(e.target)) open(); }, onkeydown: (e) => { if (e.key === "Enter") open(); } }, $("span", { class: "num" }, r.n), $("time", {}, r.day ? new Date(r.day).toLocaleDateString("en-GB", { day: "numeric", month: "short" }) : ""), $("span", { class: "k" }, KIND[r.kind]), $("span", {}, r.says), body); }));
}
export async function firmware(box, { alive }) {
  const b = await theBook(); if (!alive()) return;
  const n = {}; b.revisions.forEach((r) => { n[r.kind] = (n[r.kind] || 0) + 1; });
  box.append($("h1", {}, "Hengla, our firmware"), $("p", { class: "lead" }, "What each revision taught the board, newest first. The vehicle's computer asks for the revision before it arms the thrusters, and refuses one it does not know."),
    $("div", { class: "sum" }, Object.entries(n).map(([k, v]) => $("div", {}, $("b", {}, v), KIND[k]))), firmwareList(b));
}

export async function defects(box, { alive }) {
  const b = await theBook(); if (!alive()) return; const q = query();
  let only = q.only || "", find = "", near = null, later; const bar = $("div", { class: "filters" }), list = $("div", { class: "rows" }), open = b.defects.filter((d) => !d.fixed).length;
  const draw = () => { const got = b.defects.filter((d) => (!only || !d.fixed) && (!near || d.key in near)).sort((x, y) => +y.key.replace(/\D/g, "") - +x.key.replace(/\D/g, ""));
    list.replaceChildren(...got.map((d) => { const body = $("div", { class: "text", style: "grid-column:1/-1;padding:10px 0 12px", hidden: true }), more = async () => { if (!body.childNodes.length) body.append(...text((await ask("defect", { n: d.key })).body, "BUGS.md")); body.hidden = !body.hidden; };
      return $("div", { class: "rev", style: "grid-template-columns:64px 88px 110px minmax(0,1fr)", tabindex: 0, role: "button", onclick: (e) => { if (!body.contains(e.target)) more(); }, onkeydown: (e) => { if (e.key === "Enter") more(); } }, $("span", { class: "num", style: "font-size:12.5px" }, d.key), $("time", {}, d.day ? new Date(d.day).toLocaleDateString("en-GB", { day: "numeric", month: "short" }) : ""), $("span", { class: `st ${d.fixed ? "kept" : "back"}` }, d.fixed ? "put right" : "open"), $("span", {}, d.says.replace(/`/g, "")), body); })); };
  const drawBar = () => bar.replaceChildren($("input", { placeholder: "any words", value: find, "aria-label": "search the defects", oninput: (e) => { find = e.target.value; clearTimeout(later); later = setTimeout(async () => { near = find.trim() ? await ask("words", { find }) : null; if (alive()) draw(); }, 220); } }), seg([["", `All ${b.defects.length}`], ["open", `Open ${open}`]], only, (v) => { only = v; keep({ only: v }); drawBar(); draw(); }));
  box.append($("h1", {}, "What was wrong"), $("p", { class: "lead" }, "Every defect found in Arati's own code, how it was found, and what put it right. Each has a test that fails without the repair."), bar, list); drawBar(); draw();
}
