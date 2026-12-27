// Any film through any model: the boxes are laid over the film in the browser, so the bar can be moved while it plays.
import { $, S, ask, tell, num, count, took, ago, propInk, hint, unhint } from "./kit.js";
import { glyph } from "./glyph.js";
import { head } from "./app.js";

// The boxes of one picture, a black edge under each so that no water hides them.
export function paint(cv, s, rows, bar, off = new Set()) {
  cv.width = s.boxes.width; cv.height = s.boxes.height; const g = cv.getContext("2d"), u = cv.width / 900; g.font = `bold ${15 * u}px "Zed Mono",monospace`;
  for (const [n, c, x0, y0, x1, y1] of rows || []) {
    if (c < bar || off.has(n)) continue; const X = x0 * cv.width, Y = y0 * cv.height, w = (x1 - x0) * cv.width, h = (y1 - y0) * cv.height;
    for (const [ink, wide] of [["#000d", 7], [propInk(n), 3.4]]) { g.strokeStyle = ink; g.lineWidth = wide * u; g.strokeRect(X, Y, w, h); }
    const t = `${n.replace(/_/g, " ")} ${Math.round(100 * c)}`, tw = g.measureText(t).width + 12 * u, ty = Y > 26 * u ? Y - 25 * u : Y + 2 * u; g.fillStyle = propInk(n); g.fillRect(X - 1.7 * u, ty, tw, 23 * u); g.fillStyle = "#000"; g.fillText(t, X + 4 * u, ty + 16.5 * u);
  }
}
// A film that plays by itself with its boxes, for the first page.
export function still(box, s, alive, bar = .4) {
  const v = $("video", { src: s.view, loop: true, muted: true, playsinline: true, autoplay: true }), cv = $("canvas"), rows = s.boxes.rows;
  const tick = () => { if (!alive() || !v.isConnected) return; paint(cv, s, rows[Math.min(rows.length - 1, Math.floor(v.currentTime * s.boxes.fps + 1e-3))], bar); v.requestVideoFrameCallback ? v.requestVideoFrameCallback(tick) : requestAnimationFrame(tick); };
  box.append(v, cv); v.muted = true; v.addEventListener("loadeddata", () => { tick(); if (!matchMedia("(prefers-reduced-motion:reduce)").matches) v.play().catch(() => {}); });
}

export async function films(box, { alive, query, keep, go }) {
  let d = await ask("films"), can = await ask("can"); if (!alive()) return;
  const say = $("span", { class: "note" }), out = $("div"), past = $("div", { class: "grid", style: "--min:260px" }), find = $("input", { placeholder: "part of a name", oninput: () => fill() }), film = $("select", { style: "max-width:420px" }), model = $("select", {}, d.models.map((m) => $("option", { value: m.path }, m.name)));
  const size = $("select", {}, [640, 960, 1280].map((s) => $("option", { value: s }, `${s} px`))), every = $("select", {}, [[1, "every picture"], [2, "every 2nd"], [5, "every 5th"]].map(([v, w]) => $("option", { value: v }, w))), most = $("select", {}, [[20, "20 s"], [60, "1 min"], [300, "5 min"], [1800, "30 min"]].map(([v, w]) => $("option", { value: v }, w)));
  const fill = () => film.replaceChildren(...[...new Set(d.films.map((f) => f.folder))].map((g) => $("optgroup", { label: g }, d.films.filter((f) => f.folder === g && (f.name + g).toLowerCase().includes(find.value.toLowerCase())).map((f) => $("option", { value: f.at }, `${f.name}, ${num(f.mb, 0)} MB`)))).filter((g) => g.children.length));
  fill();
  box.append(...head("Any film, any model", `${count(d.films.length)} films, every model on this machine.`),
    $("div", { class: "card" }, $("div", { class: "row" }, $("label", { class: "f" }, "find", find), $("label", { class: "f" }, "film", film), $("label", { class: "f" }, "model", model), $("label", { class: "f" }, "size", size), $("label", { class: "f" }, "look at", every), $("label", { class: "f" }, "so much of it", most),
      $("button", { class: "main", style: "align-self:end", onclick: async () => { say.textContent = "starting"; try { const s = await tell("film", { at: film.value, model: model.value, size: +size.value, every: +every.value, most: +most.value }); say.textContent = ""; watch(s.id); } catch (e) { say.textContent = e.message; } } }, "Look at it"), say)), can.models ? "" : $("p", { class: "err", style: "margin-top:12px" }, can.why), out, $("h2", {}, "Looked at before"), past);
  const drawPast = () => past.replaceChildren(...(d.seen.length ? d.seen.map((s) => $("div", { class: "card pick", tabindex: 0, onclick: () => watch(s.id), onkeydown: (e) => { if (e.key === "Enter") watch(s.id); } }, $("b", { style: "overflow-wrap:anywhere" }, s.film), $("div", { class: "soft" }, s.model), $("div", { class: "note" }, s.state === "done" ? `${count(s.pictures)} pictures, ${num(s.ms, 0)} ms each, ${ago(s.when)}` : s.state === "failed" ? $("span", { class: "err" }, s.why || "failed") : `${Math.round(100 * (s.done || 0))} %`))) : [$("p", { class: "note" }, "None yet.")]));
  drawPast();
  async function watch(id) {
    keep({ id });
    const p = $("progress", { max: 1, value: 0 }), words = $("p", { class: "note" }, "loading the model");
    out.replaceChildren($("div", { class: "card", style: "margin-top:14px" }, p, words));
    for (;;) {
      const s = await ask("film", { id }); if (!alive() || !out.isConnected) return;
      if (s.state === "done") { play(s); d = await ask("films"); drawPast(); return; }
      if (s.state === "failed") { out.replaceChildren($("p", { class: "err" }, s.why || "it failed")); return; }
      p.value = s.done || 0; if (s.pictures) words.textContent = `${count(s.pictures)} pictures, ${num(s.ms, 1)} ms each, ${took(s.took_s)}`;
      await new Promise((r) => setTimeout(r, 900));
    }
  }
  function play(s) {
    const rows = s.boxes.rows, fps = s.boxes.fps, names = [...new Set(rows.flat().map((b) => b[0]))].sort(), off = new Set(); let bar = .35;
    const v = $("video", { src: s.view, controls: true, loop: true, muted: true, playsinline: true }), cv = $("canvas"), line = $("div"), words = $("span", { class: "note" }), keys = $("div", { class: "row" });
    const at = () => Math.min(rows.length - 1, Math.max(0, Math.floor(v.currentTime * fps + 1e-3)));
    const draw = () => paint(cv, s, rows[at()], bar, off);
    const tick = () => { if (!v.isConnected) return; draw(); cursor && cursor.setAttribute("x1", X(at())); cursor && cursor.setAttribute("x2", X(at())); (v.requestVideoFrameCallback ? v.requestVideoFrameCallback(tick) : requestAnimationFrame(tick)); };
    const W = 980, L = 130, X = (i) => L + (i / Math.max(1, rows.length - 1)) * (W - L - 8); let cursor = null;
    // Where each thing was seen: one row a name, one mark a stretch, so a gap is a gap in the line.
    const strip = () => { const H = 24, h = names.length * H + 22; cursor = S("line", { y1: 0, y2: h - 20, x1: X(at()), x2: X(at()), stroke: "var(--red)", "stroke-width": 1.5 }); let seen = 0;
      const marks = names.map((n, j) => { const hit = rows.map((r) => r.some((b) => b[0] === n && b[1] >= bar)); const runs = []; hit.forEach((h_, i) => { if (h_) { if (i && hit[i - 1]) runs[runs.length - 1][1] = i; else runs.push([i, i]); } }); seen += runs.length;
        return [S("text", { x: L - 10, y: j * H + 16, "text-anchor": "end", class: off.has(n) ? "" : "i" }, n), S("line", { class: "g", x1: L, x2: W - 8, y1: j * H + 12, y2: j * H + 12 }), runs.map(([a, b]) => S("rect", { x: X(a), y: j * H + 7, width: Math.max(2, X(b + 1) - X(a)), height: 10, rx: 2, fill: propInk(n), opacity: off.has(n) ? .25 : 1 }))]; });
      line.replaceChildren(S("svg", { class: "ch", viewBox: `0 0 ${W} ${h}`, style: "cursor:pointer", onpointerleave: unhint, onpointermove: (e) => { const b = e.currentTarget.getBoundingClientRect(), i = Math.round(((((e.clientX - b.left) / b.width) * W - L) / (W - L - 8)) * (rows.length - 1)); if (i >= 0 && i < rows.length) hint(e, $("div", { class: "lab" }, `${num(i / fps, 1)} s`), ...rows[i].filter((x) => x[1] >= bar).map((x) => $("div", {}, `${x[0]} ${x[1].toFixed(2)}`))); }, onclick: (e) => { const b = e.currentTarget.getBoundingClientRect(); v.currentTime = Math.max(0, ((((e.clientX - b.left) / b.width) * W - L) / (W - L - 8)) * (rows.length - 1)) / fps; } }, marks, cursor, [0, .25, .5, .75, 1].map((f) => S("text", { x: X(f * (rows.length - 1)), y: h - 6, "text-anchor": f === 1 ? "end" : f ? "middle" : "start" }, `${num((f * rows.length) / fps, 0)} s`))));
      const any = rows.filter((r) => r.some((b) => b[1] >= bar && !off.has(b[0]))).length; words.textContent = `something in ${Math.round((100 * any) / Math.max(1, rows.length))} % of the pictures, ${seen} stretches`; };
    const redraw = () => { draw(); strip(); keys.replaceChildren(...names.map((n) => $("button", { style: `border-color:${off.has(n) ? "var(--rule)" : propInk(n)}`, "aria-pressed": String(!off.has(n)), onclick: () => { off.has(n) ? off.delete(n) : off.add(n); redraw(); } }, n))); };
    const called = $("input", { placeholder: "name of the set", spellcheck: false, value: s.film.replace(/\.[^.]+$/, "").replace(/[^A-Za-z0-9]+/g, "_").slice(0, 40) }), told = $("span", { class: "note" });
    const make = $("div", { class: "row" }, glyph("frame", { size: 22, ink: "var(--ink3)" }), called, $("button", { class: "main", onclick: async (e) => { e.target.disabled = true; told.textContent = "taking every different moment"; try { const r = await tell("harvest", { id: s.id, name: called.value.trim(), bar, most: 300 }); told.textContent = `${r.pictures} pictures`; go("pictures", { at: r.at, kind: "proposed" }); } catch (x) { told.textContent = x.message; e.target.disabled = false; } } }, "Make pictures of it"), told);
    out.replaceChildren($("div", { style: "display:grid;grid-template-columns:minmax(0,1fr);gap:12px;margin-top:14px" }, $("div", { class: "row" }, $("b", {}, s.film), $("span", { class: "soft" }, `${s.model}, ${s.size} px, ${num(s.ms, 1)} ms a picture on this card`)),
      $("div", { class: "film", style: `width:min(100%, calc(64vh * ${(s.boxes.width / s.boxes.height).toFixed(3)}))` }, v, cv), $("div", { class: "row" }, $("label", { class: "row note" }, "kept above ", $("input", { type: "range", min: .1, max: .95, step: .01, value: bar, style: "width:220px", oninput: (e) => { bar = +e.target.value; b2.textContent = bar.toFixed(2); redraw(); } })), words), keys, make, $("div", { class: "card" }, line)));
    const b2 = $("b", { class: "num" }, bar.toFixed(2)); out.querySelector("label.row").append(b2);
    v.addEventListener("seeked", draw); v.addEventListener("loadeddata", () => { redraw(); tick(); v.play().catch(() => {}); });
  }
  if (query().id) watch(query().id);
}
