// What a model can see: from how far, how surely, and what it makes up. One slider asks how sure it must be, and every picture on the page answers.
import { $, S, num, pct, fin, hinted, propInk, INK } from "./kit.js";
import { glyph, mark } from "./glyph.js";

// A prop's height, and so how many metres away it stands when it fills a share of our forward camera's picture (858 px in air, a third more in water).
const TALL = { gate: 1.5, flare: 0.8, drum: 0.3 }, LENS = (858.15 * 1.333) / 720;
export const metres = (kind, share) => (TALL[kind] * LENS) / share;
const FAR = 12, WORDS = { gate: "gate", flare: "flare", drum: "drum" };

// Of the props that stood between a and b metres away, how many it found at this bar.
export function reach(s, kind, bar) {
  const cells = Array.from({ length: FAR }, (_, i) => ({ a: i, b: i + 1, n: 0, got: 0 }));
  for (const [h, score] of s.kinds[kind].props) { const m = metres(kind, h), c = cells[Math.floor(m)]; if (c) { c.n++; if (score >= bar) c.got++; } }
  // The longest stretch in which it finds four of five, thin cells taken together with their neighbours. It has a near end too: a prop that fills the
  // picture and is cut by its edges is lost like a far one.
  const parts = []; let n = 0, got = 0, from_ = 0;
  for (const c of cells) { n += c.n; got += c.got; if (n >= 8) { parts.push({ a: from_, b: c.b, good: got / n >= 0.8 }); n = 0; got = 0; from_ = c.b; } else if (!n) from_ = c.b; }
  let best = { a: 0, b: 0 }, run = null;
  for (const p of parts) { run = p.good ? { a: run ? run.a : p.a, b: p.b } : null; if (run && run.b - run.a > best.b - best.a) best = run; }
  const first = parts.length ? parts[0].a : 0;
  return { cells, from: best.a, to: best.b, near: best.b > 0 && best.a > first };        // near: it was tried closer than that, and failed
}
export const span = (r) => (!r.to ? "" : r.near ? `${r.from} to ${r.to} m` : `to ${r.to} m`);
export const share = (s, kind, bar) => { const p = s.kinds[kind].props; return p.length ? p.filter((x) => x[1] >= bar).length / p.length : null; };
export const madeUp = (s, bar) => Object.values(s.kinds).reduce((q, k) => q + k.made.filter((m) => m[0] >= bar).length, 0) / Math.max(1, s.pictures);

// The view from the hull: a lane a prop, bright where it is found, dark where it is not, the prop drawn as large as it looks from there.
export function sight(s, bar, { other = null, w = 1120 } = {}) {
  const kinds = Object.keys(WORDS).filter((k) => s.kinds[k].props.length), H = 92, L = 92, h = kinds.length * H + 34, X = (m) => L + (m / FAR) * (w - L - 20);
  return S("svg", { class: "ch sight", viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": kinds.map((k) => `${k}: found up to ${reach(s, k, bar).to} m`).join("; ") },
    S("defs", {}, S("linearGradient", { id: "deep", x1: 0, x2: 1, y1: 0, y2: 0 }, S("stop", { offset: 0, "stop-color": "#0c2a3f" }), S("stop", { offset: 1, "stop-color": "#04080f" }))),
    S("rect", { x: L, y: 0, width: w - L - 20, height: kinds.length * H, rx: 4, fill: "url(#deep)" }),
    kinds.map((k, j) => {
      const r_ = reach(s, k, bar), { cells, to } = r_, y = j * H, mid = y + H / 2, ink = propInk(k), b = other && reach(other, k, bar);
      return S("g", {}, S("text", { class: "i big", x: 0, y: mid - 2 }, WORDS[k]), S("text", { x: 0, y: mid + 16 }, to ? span(r_) : "not surely"),
        cells.map((c) => (c.n ? S("g", hinted(() => [$("b", {}, `${WORDS[k]}, ${c.a} to ${c.b} m away`), $("div", {}, `found ${c.got} of ${c.n}`), c.n < 8 ? $("div", { class: "note" }, "few pictures: do not lean on it") : ""]),
          S("rect", { x: X(c.a) + 1.5, y: y + 8, width: X(1) - X(0) - 3, height: H - 16, rx: 3, fill: ink, opacity: (0.05 + 0.6 * (c.got / c.n) ** 1.6).toFixed(3) }), mark(k, X(c.a + 0.5), mid - 5, Math.max(13, Math.min(56, 62 / (c.a + 0.9) + 9)), c.got / c.n >= 0.5 ? "#fff" : "#ffffff55"),
          S("text", { x: X(c.a + 0.5), y: y + H - 14, "text-anchor": "middle", class: c.n < 8 ? "few" : "i" }, pct(c.got / c.n).replace(" ", ""))) :
          S("line", { x1: X(c.a) + 12, x2: X(c.b) - 12, y1: mid, y2: mid, stroke: "#ffffff22", "stroke-width": 2, "stroke-dasharray": "3 5" }))),
        to ? S("path", { d: `M${X(to)},${y + 3}v${H - 6}${r_.near ? `M${X(r_.from)},${y + 3}v${H - 6}` : ""}`, stroke: "#fff", "stroke-width": 2 }) : null, b && b.to ? S("path", { d: `M${X(b.to)},${y + 3}v${H - 6}`, stroke: "#fff", "stroke-width": 2, "stroke-dasharray": "3 4", opacity: 0.7 }) : null);
    }),
    [0, 2, 4, 6, 8, 10, 12].map((m) => S("text", { x: X(m), y: h - 12, "text-anchor": m ? "middle" : "start" }, m ? `${m} m` : "the hull")));
}

// A prop inside a ring that is closed as far as it is found.
export function ring(kind, v, { size = 92, words = "" } = {}) {
  const R = 42, C = 2 * Math.PI * R, ink = propInk(kind);
  return $("div", { class: "ring" }, S("svg", { viewBox: "0 0 100 100", width: size, height: size, role: "img", "aria-label": `${kind} ${pct(v)}` }, S("circle", { cx: 50, cy: 50, r: R, fill: "none", stroke: "var(--d3)", "stroke-width": 8 }),
    fin(v) ? S("circle", { cx: 50, cy: 50, r: R, fill: "none", stroke: ink, "stroke-width": 8, "stroke-linecap": "round", "stroke-dasharray": `${Math.max(0.01, C * v)} ${C}`, transform: "rotate(-90 50 50)" }) : null, mark(kind, 50, 50, 42, "var(--ink)")), $("div", {}, $("b", { class: "num" }, pct(v)), $("span", {}, words || kind.replace(/_/g, " "))));
}

// What sureness costs: found against made up, for every bar, and where the slider stands on it.
export function trade(s, bar, { other = null, w = 460, h = 250 } = {}) {
  const L = 48, B = 38, bars_ = Array.from({ length: 46 }, (_, i) => 0.05 + i * 0.02), all = Object.keys(WORDS).filter((k) => s.kinds[k].props.length);
  const at = (q, b) => [madeUp(q, b), all.reduce((t, k) => t + (share(q, k, b) || 0), 0) / all.length], top = 0.6, X = (v) => L + (Math.min(v, top) / top) * (w - L - 14), Y = (v) => 10 + (1 - v) * (h - 10 - B);
  const line = (q) => bars_.map((b, i) => { const [m, f] = at(q, b); return `${i ? "L" : "M"}${X(m).toFixed(1)},${Y(f).toFixed(1)}`; }).join(""), [m0, f0] = at(s, bar);
  return S("svg", { class: "ch", viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": `finds ${pct(f0)} and makes up ${num(m0, 2)} a picture` }, [0, 0.5, 1].map((v) => [S("line", { class: "g", x1: L, x2: w - 14, y1: Y(v), y2: Y(v) }), S("text", { x: L - 8, y: Y(v) + 4, "text-anchor": "end" }, pct(v))]), [0, 0.2, 0.4, 0.6].map((v) => S("text", { x: X(v), y: h - 20, "text-anchor": "middle" }, v)),
    S("text", { x: L, y: h - 4 }, "boxes it makes up, a picture"), other ? S("path", { d: line(other), fill: "none", stroke: "var(--ink3)", "stroke-width": 2, "stroke-dasharray": "5 5" }) : null, S("path", { d: line(s), fill: "none", stroke: "var(--sea)", "stroke-width": 3, "stroke-linejoin": "round" }), S("circle", { cx: X(m0), cy: Y(f0), r: 8, fill: "var(--red)", stroke: "#000", "stroke-width": 2.5 }), S("text", { class: "i", x: X(m0) + 14, y: Y(f0) + 18 }, `finds ${pct(f0)}`));
}

// What a person would say of it, from the numbers alone.
export function verdict(s, bar) {
  const r = Object.keys(WORDS).filter((k) => s.kinds[k].props.length).map((k) => { const q = reach(s, k, bar); return { k, to: q.to, from: q.from, near: q.near }; }), good = r.filter((x) => x.to >= 4).sort((a, b) => b.to - a.to), weak = r.filter((x) => x.to < 4), m = madeUp(s, bar);
  return [good.length ? `Trust it with the ${good.map((x) => `${WORDS[x.k]} ${x.near ? `from ${x.from} to ${x.to} m` : `up to ${x.to} m`}`).join(", the ")}.` : "Trust it with nothing yet.", weak.length ? `Go nearer for the ${weak.map((x) => (x.to ? `${WORDS[x.k]} (${x.to} m)` : WORDS[x.k])).join(" and the ")}.` : "", m < 0.02 ? "It hardly ever makes something up." : `It makes up a box in every ${Math.max(1, Math.round(1 / m))} picture${Math.round(1 / m) > 1 ? "s" : ""}.`].filter(Boolean);
}
// How the slider is asked: not "conf 0.45" but how sure it has to be.
export const sureness = (value, then) => $("label", { class: "sure" }, glyph("ghost", { size: 26, ink: "var(--ink3)" }), $("span", {}, "takes any hint"), $("input", { type: "range", min: 0.05, max: 0.95, step: 0.01, value, "aria-label": "how sure it must be", oninput: (e) => then(+e.target.value) }), $("span", {}, "only when sure"), glyph("target", { size: 26, ink: "var(--ink3)" }), $("b", { class: "num" }, num(value, 2)));

// Does it know when it is right? Of the boxes it gives so much, how many are.
export function trust(two) {
  const w = 460, h = 250, L = 44, B = 30, X = (v) => L + v * (w - L - 12), Y = (v) => 8 + (1 - v) * (h - 8 - B);
  return S("svg", { class: "ch", viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": "how often a box of each score is right" }, [0, .25, .5, .75, 1].map((v) => [S("line", { class: "g", x1: L, x2: w - 12, y1: Y(v), y2: Y(v) }), S("text", { x: L - 6, y: Y(v) + 3.5, "text-anchor": "end" }, pct(v)), S("text", { x: X(v), y: h - 12, "text-anchor": "middle" }, v)]),
    S("line", { x1: X(0), y1: Y(0), x2: X(1), y2: Y(1), stroke: "var(--ink2)", "stroke-width": 1.5, "stroke-dasharray": "6 4" }),
    two.map((m, i) => [S("path", { d: m.sure.map(([s, , r], k) => `${k ? "L" : "M"}${X(s)},${Y(r)}`).join(""), fill: "none", stroke: INK[i], "stroke-width": 2 }), m.sure.map(([s, n, r]) => S("circle", { cx: X(s), cy: Y(r), r: 4.5, fill: INK[i], stroke: "var(--d1)", "stroke-width": 2, ...hinted(() => [$("b", {}, m.name), $("div", {}, `of ${n} boxes about ${num(s, 2)} sure, ${pct(r)} are right`)]) }))]));
}
