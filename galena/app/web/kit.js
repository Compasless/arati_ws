// The few things every page of Galena is made of: elements, asking the server, the tooltip, and the charts. No library.
export const $ = (tag, props = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "style") e.style.cssText = v;
    else if (k in e && k !== "list" && typeof v !== "string") e[k] = v;
    else e.setAttribute(k === "className" ? "class" : k, v === true ? "" : v);
  }
  e.append(...kids.flat(9).filter((c) => c != null && c !== false));
  return e;
};
export const S = (tag, props = {}, ...kids) => {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(props)) if (v != null) (k.startsWith("on") ? e.addEventListener(k.slice(2), v) : e.setAttribute(k, v));
  e.append(...kids.flat(9).filter((c) => c != null && c !== false));
  return e;
};
export const fin = (v) => typeof v === "number" && Number.isFinite(v);
export const num = (v, d = 1, unit = "") => (fin(v) ? v.toFixed(d) + unit : "--");
export const pct = (v, d = 0) => (fin(v) ? (100 * v).toFixed(d) + " %" : "--");
export const count = (n) => (fin(n) ? n.toLocaleString("en").replace(/,/g, "\u202f") : "--");
export const took = (s) => (!fin(s) ? "--" : s < 90 ? `${Math.round(s)} s` : s < 5400 ? `${Math.round(s / 60)} min` : `${(s / 3600).toFixed(1)} h`);
export const ago = (t) => { if (typeof t === "string") t = Date.parse(t) / 1000; if (!fin(t)) return "--"; const s = Date.now() / 1000 - t; return s < 90 ? "just now" : s < 86400 ? `${took(s)} ago` : new Date(t * 1000).toLocaleDateString("en-GB", { day: "numeric", month: "short" }); };
export const INK = ["var(--c1)", "var(--c2)", "var(--c3)", "var(--c4)"];

const key = document.querySelector("meta[name=galena]").content;
// The public copy (galena/publish.py) has no server: its pages are ?p=ledger, its answers are files, and it holds only what is in the repository.
export const PUBLIC = key === "public", BOOK = "https://github.com/Compasless/arati_ws/blob/main/.claude/context/";
export const to = (path, q = {}) => { const all = new URLSearchParams(PUBLIC && path ? { p: path, ...q } : q).toString(); return (PUBLIC ? "./" : `/${path}`) + (all ? `?${all}` : ""); };
export const file = (path) => (PUBLIC ? { "/hull/hull-viewer.js": "../assets/hull-viewer.js", "/hull/hull.arti": "../assets/cad/hull.arti" }[path] || `.${path}` : path);
const finds = async (find) => { const all = await (await fetch("./data/words.json")).json(), said = find.toLowerCase().split(/\s+/).filter(Boolean), out = {};
  for (const [k, text] of Object.entries(all)) if (said.length && said.every((w) => text.toLowerCase().includes(w))) { const at = text.toLowerCase().indexOf(said[0]); out[k] = text.slice(Math.max(0, at - 70), at + 120).replace(/\*+|`/g, ""); } return out; };
export async function ask(path, q) {
  if (PUBLIC && path === "words") return finds(q.find);
  const r = await fetch(PUBLIC ? `./data/${path}${q ? "-" + Object.values(q).join("-") : ""}.json` : `/api/${path}${q ? "?" + new URLSearchParams(q) : ""}`);
  const d = await r.json();
  if (!r.ok) throw new Error(d.error || r.status);
  return d;
}
export async function tell(path, body) {
  const r = await fetch(`/api/${path}`, { method: "POST", headers: { "X-Galena": key, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const d = await r.json();
  if (!r.ok) throw new Error(d.error || r.status);
  return d;
}
export const pic = (at, w = 0) => `/pic?at=${encodeURIComponent(at)}${w ? `&w=${w}` : ""}`;

const tip = document.getElementById("tip");
export function hint(ev, ...what) {
  tip.replaceChildren(...what.flat());
  tip.classList.add("on");
  const b = tip.getBoundingClientRect();
  tip.style.left = `${Math.min(innerWidth - b.width - 8, ev.clientX + 14)}px`;
  tip.style.top = `${ev.clientY + b.height + 24 > innerHeight ? ev.clientY - b.height - 12 : ev.clientY + 16}px`;
}
export const unhint = () => tip.classList.remove("on");
export const hinted = (what) => ({ onpointermove: (ev) => hint(ev, ...[what()].flat()), onpointerleave: unhint });
// Where a number comes from: press it to read the method.
export const src = (n) => { const page = String(n).replace(/, \d+$/, ""); return $("a", { class: "src", href: /^\d+[a-z]?$/.test(page) ? to("ledger", { n: page }) : PUBLIC ? BOOK + page : to("ledger", { doc: page }), title: "read how it was measured" }, /^\d+[a-z]?$/.test(page) ? `entry ${page}` : "source"); };
export const seg = (options, on, pick) => $("span", { class: "seg", role: "group" }, options.map(([v, words]) =>
  $("button", { class: v === on ? "on" : "", "aria-pressed": String(v === on), onclick: () => pick(v) }, words)));
export const tiles = (...t) => $("div", { class: "tiles" }, t.filter(Boolean).map(([name, value, unit]) => $("div", { class: "tile" }, $("span", { class: "lab" }, name), $("span", { class: "v" }, value, unit ? $("small", {}, " " + unit) : ""))));
export const legend = (items, square) => $("div", { class: "row" }, items.map(([name, ink]) => $("span", { class: "key", style: `--k:${ink}` }, $("i", { class: square ? "sq" : "" }), name)));

function clean(lo, hi, n = 4) {
  const raw = (hi - lo) / n || 1, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map((m) => m * p).find((s) => s >= raw), out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) out.push(+v.toPrecision(10));
  return out;
}

// Lines over a common x. series: [{name, ink, y: [..], x?: [..]}]. One axis, a crosshair, the name at the end of each line.
export function lines(series, { w = 760, h = 240, fmt = (v) => num(v, 2), xname = "pass", lo = null, hi = null, x0 = 1, mark = null } = {}) {
  series = series.filter((s) => s.y.some(fin));
  if (!series.length) return $("p", { class: "note" }, "Nothing measured yet.");
  const all = series.flatMap((s) => s.y.filter(fin)), n = Math.max(...series.map((s) => s.y.length));
  lo = lo ?? Math.min(...all); hi = hi ?? Math.max(...all);
  if (hi - lo < 1e-9) { const d = Math.max(1e-6, Math.abs(hi) * 0.05); hi += d; lo -= d; }
  const pad = (hi - lo) * 0.06, L = 48, R = 128, T = 10, B = 26;
  lo -= pad; hi += pad;
  const X = (i) => L + (n < 2 ? 0.5 : i / (n - 1)) * (w - L - R), Y = (v) => T + (1 - (v - lo) / (hi - lo)) * (h - T - B);
  const cross = S("line", { y1: T, y2: h - B, stroke: "var(--ink3)", "stroke-width": 1, visibility: "hidden" });
  const ends = series.map((s) => { const i = s.y.findLastIndex(fin); return { s, i, y: Y(s.y[i]) }; }).sort((a, b) => a.y - b.y);
  ends.forEach((e, i) => { if (i && e.y - ends[i - 1].at < 14) e.at = ends[i - 1].at + 14; else e.at = e.y; });
  // On a phone the chart keeps its size and scrolls sideways, instead of shrinking its words to nothing.
  return $("div", { class: "scroll" }, S("svg", { class: "ch", style: `max-width:${Math.round(1.5 * w)}px;min-width:780px;display:block`, viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": series.map((s) => `${s.name} ends at ${fmt(s.y[s.y.findLastIndex(fin)])}`).join("; ") },
    clean(lo, hi).map((v) => [S("line", { class: "g", x1: L, x2: w - R, y1: Y(v), y2: Y(v) }), S("text", { x: L - 8, y: Y(v) + 3.5, "text-anchor": "end" }, fmt(v))]),
    clean(x0, x0 + n - 1, 6).filter((v) => Number.isInteger(v)).map((v) => S("text", { x: X(v - x0), y: h - 8, "text-anchor": "middle" }, String(v))),
    S("text", { x: w - R + 8, y: h - 8 }, xname),
    mark && fin(mark.at) ? [S("line", { x1: L, x2: w - R, y1: Y(mark.at), y2: Y(mark.at), stroke: "var(--ink2)", "stroke-width": 1.5, "stroke-dasharray": "6 4" }), S("text", { x: L + 4, y: Y(mark.at) - 5 }, mark.name)] : null,
    series.map((s) => S("path", { d: s.y.map((v, i) => (fin(v) ? `${i && fin(s.y[i - 1]) ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}` : "")).join(""), fill: "none", stroke: s.ink, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" })),
    ends.map(({ s, i, y, at }) => [S("circle", { cx: X(i), cy: y, r: 4, fill: s.ink, stroke: "var(--d1)", "stroke-width": 2 }), S("text", { class: "i", x: w - R + 8, y: at + 3.5 }, s.name.length > 17 ? s.name.slice(0, 16) + "\u2026" : s.name)]),
    cross,
    S("rect", { class: "hit", x: L, y: T, width: w - L - R, height: h - T - B, onpointerleave: () => { cross.setAttribute("visibility", "hidden"); unhint(); },
      onpointermove: (ev) => {
        const b = ev.target.getBoundingClientRect(), i = Math.round(((ev.clientX - b.left) / b.width) * (n - 1));
        cross.setAttribute("x1", X(i)); cross.setAttribute("x2", X(i)); cross.setAttribute("visibility", "visible");
        hint(ev, $("div", { class: "lab" }, `${xname} ${i + x0}`), series.map((s) => $("div", {}, $("span", { class: "key", style: `--k:${s.ink}` }, $("i"), s.name), " ", $("b", { class: "num" }, fmt(s.y[i])))));
      } })));
}

// Bars that lie, one baseline. rows: [{name, v, ink?, range?: [lo, hi], more?}]
export function bars(rows, { w = 640, fmt = (v) => pct(v), max = null, left = 190, mark = null, more = null } = {}) {
  const H = 30, top = mark ? 18 : 4, h = rows.length * H + top + 4, hi = max ?? Math.max(...rows.map((r) => (r.range ? r.range[1] : r.v) || 0), 1e-9), X = (v) => left + (Math.min(v, hi) / hi) * (w - left - 78);
  return S("svg", { class: "ch", style: `max-width:${Math.round(1.25 * w)}px`, viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": rows.map((r) => `${r.name} ${fmt(r.v)}`).join("; ") },
    S("line", { class: "g", x1: left, x2: left, y1: top, y2: h - 4 }),
    rows.map((r, i) => {
      const y = top + i * H, ink = r.ink || "var(--c1)", x = fin(r.v) ? X(r.v) : left, wide = Math.max(0, x - left);
      return S("g", { ...hinted(() => [$("b", {}, r.name), $("div", { class: "num" }, fmt(r.v)), r.range ? $("div", { class: "note" }, `95 % range ${fmt(r.range[0])} to ${fmt(r.range[1])}`) : "", r.more ? $("div", { class: "note" }, r.more) : ""]) , onclick: more ? () => more(r) : null, style: more ? "cursor:pointer" : null },
        S("rect", { class: "hit", x: 0, y, width: w, height: H }),
        S("text", { class: "i", x: left - 10, y: y + 19, "text-anchor": "end" }, r.name.length > 27 ? r.name.slice(0, 26) + "\u2026" : r.name),
        wide > 0 ? S("path", { d: `M${left},${y + 8}h${Math.max(0, wide - 4)}q4,0 4,4v6q0,4 -4,4h-${Math.max(0, wide - 4)}z`, fill: ink }) : null,
        r.range ? S("line", { x1: X(r.range[0]), x2: X(r.range[1]), y1: y + 15, y2: y + 15, stroke: "var(--ink)", "stroke-width": 1.5 }) : null,
        S("text", { class: "i", x: (r.range ? X(r.range[1]) : x) + 8, y: y + 19 }, fmt(r.v)));
    }),
    mark ? [S("line", { x1: X(mark.at), x2: X(mark.at), y1: top - 4, y2: h - 4, stroke: "var(--ink2)", "stroke-width": 1.5, "stroke-dasharray": "6 4" }), S("text", { x: X(mark.at) + 6, y: 10 }, mark.name)] : null);
}

export const spark = (y, w = 120, h = 30) => {
  const v = y.filter(fin); if (v.length < 2) return $("span", { class: "dim" }, "--");
  const lo = Math.min(...v), hi = Math.max(...v), X = (i) => 3 + (i / (y.length - 1)) * (w - 6), Y = (q) => 3 + (1 - (q - lo) / (hi - lo || 1)) * (h - 6);
  return S("svg", { width: w, height: h, "aria-hidden": "true" }, S("path", { d: y.map((q, i) => `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(q || 0).toFixed(1)}`).join(""), fill: "none", stroke: "var(--c1)", "stroke-width": 2, "stroke-linejoin": "round" }));
};

// Boxes over a picture that is shown whole: [{x0,y0,x1,y1,name,ink,dash}] in shares of it.
export const boxes = (list, aspect) => S("svg", { viewBox: `0 0 ${1000 * aspect} 1000`, preserveAspectRatio: "xMidYMid meet" }, list.map((b) => [
  S("rect", { x: 1000 * aspect * b.x0, y: 1000 * b.y0, width: 1000 * aspect * (b.x1 - b.x0), height: 1000 * (b.y1 - b.y0), fill: "none", stroke: "#000", "stroke-width": b.bold ? 22 : 15, opacity: .75 }),
  S("rect", { x: 1000 * aspect * b.x0, y: 1000 * b.y0, width: 1000 * aspect * (b.x1 - b.x0), height: 1000 * (b.y1 - b.y0), fill: "none", stroke: b.ink, "stroke-width": b.bold ? 12 : 8, "stroke-dasharray": b.dash ? "22 14" : null })]));
export function picture(at, list, { w = 420, cap = "", onclick = null } = {}) {
  const holder = $("div", { class: "pic", onclick, tabindex: onclick ? 0 : null, onkeydown: (e) => { if (e.key === "Enter" && onclick) onclick(); } });
  const img = $("img", { loading: "lazy", alt: "", src: pic(at, w), onload: () => { holder.querySelector("svg")?.remove(); holder.insertBefore(boxes(list, img.naturalWidth / img.naturalHeight), holder.children[1] || null); },
    onerror: () => holder.replaceChildren($("div", { class: "cap" }, "this picture is not reachable now")) });
  holder.append(img, cap ? $("div", { class: "cap" }, cap) : "");
  return holder;
}
// The colours of boxes were chosen by measure: how far each stands from the water of 48 sources (OKLab). These keep 18 or more in the worst of them;
// the teal and pale blue they replace had 3 and 11. A black edge does the rest (boxes, and the film's canvas).
const HUES = [[/orange/, "#ff8a00"], [/red/, "#ff4d3d"], [/yellow/, "#ffe600"], [/blue/, "#4d8dff"], [/gate|post|sleeve/, "#ff3df0"], [/flare/, "#ffe600"], [/drum|bucket/, "#b6ff1a"], [/square/, "#c08bff"]];
export const propInk = (name) => (HUES.find(([r]) => r.test(String(name))) || [0, "#ffffff"])[1];

// On pages and in charts a prop is told by its drawing and its name. Only the ones that truly have a colour show it, and quietly.
const TRUE_INK = [[/orange/, "#f88701"], [/red/, "#ff5a47"], [/yellow/, "#ffd23f"], [/blue/, "#6ea0ff"]];
export const thingInk = (name) => (TRUE_INK.find(([r]) => r.test(String(name))) || [0, "var(--ink)"])[1];
// How much of something, 0 to 1, as one hue: the sea, from deep to lit.
export const deep = (v) => `color-mix(in oklab, #5a8dff ${Math.round(6 + 90 * Math.max(0, Math.min(1, v)))}%, #0a0f1c)`;

// A run's name in words: the props it finds and its network with its size, from the name alone. The raw name stays a tooltip.
const NET = [["yolov8", "YOLOv8"], ["yolo11", "YOLO11"], ["yolo26", "YOLO26"], ["v26", "YOLO26"], ["v8", "YOLOv8"], ["v5", "YOLOv5"]];
const SIZE = { n: "nano", s: "small", m: "medium", l: "large", x: "extra large" };
const PROP = ["gate", "flare", "drum", "ball", "shark", "sawfish", "bin", "pipe", "square"];
export const plainName = (run) => {
  const low = String(run).toLowerCase(), net = NET.find(([k]) => low.includes(k)), size = low.match(/(?:v8|v26|yolo11|yolov8|v5)([nsmlx])\b/);
  const props = PROP.filter((p) => low.includes(p)), n = net && size ? `${net[1]} ${SIZE[size[1]]}` : net ? net[1] : "";
  return [props.join(", ") || String(run).replace(/_/g, " "), n].filter(Boolean).join(" · ");
};
