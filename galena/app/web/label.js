// Pictures and their labels: every collection in one place, and a bench to put boxes right with a mouse and one key a class.
import { $, ask, tell, pic, count, picture, propInk } from "./kit.js";
import { head } from "./app.js";

export async function label(box, { alive, query, keep }) {
  const sets = await ask("collections"); if (!alive()) return;
  const q = { at: sets[0] && sets[0].at, kind: "", order: "", offset: 0, ...query() }, side = $("div", { style: "max-height:72vh;overflow:auto" }), top = $("div"), grid = $("div", { class: "pics", style: "--w:230px" }), more = $("div", { class: "row bar" });
  let pictures = [], names = {}, n = 0;
  box.append(...head("Pictures and labels", "Everything a model can learn from or be judged on. Open a picture to move, add or take away boxes. What was there before is kept, dated. The exam's own labels are locked."),
    $("div", { style: "display:grid;grid-template-columns:minmax(200px,270px) 1fr;gap:18px" }, side, $("div", { style: "min-width:0" }, top, grid, more)));
  const groups = [...new Set(sets.map((s) => s.group))];
  const drawSide = () => side.replaceChildren(...groups.map((g) => $("div", { style: "margin-bottom:16px" }, $("div", { class: "lab", style: "margin-bottom:6px" }, g), sets.filter((s) => s.group === g).map((s) => $("div", { class: `card pick${s.at === q.at ? " on" : ""}`, style: "padding:8px 12px;margin-bottom:4px", tabindex: 0, onclick: () => { q.at = s.at; q.kind = ""; start(); }, onkeydown: (e) => { if (e.key === "Enter") e.target.click(); } }, $("div", { style: "overflow-wrap:anywhere" }, s.name.replace(/_/g, " ")), $("div", { class: "note num" }, `${count(s.pictures)}${s.locked ? ", locked" : ""}`))))));
  async function start() { q.offset = 0; pictures = []; grid.replaceChildren(); keep({ at: q.at, kind: q.kind, order: q.order }); drawSide(); await load(); }
  async function load() {
    const mine = ++n; more.replaceChildren($("span", { class: "note" }, "reading"));
    const d = await ask("pictures", { at: q.at, kind: q.kind, order: q.order, offset: q.offset, limit: 60 });
    if (!alive() || mine !== n) return;
    names = d.names; const from = pictures.length; pictures.push(...d.pictures);
    const kinds = [["", "every picture"], ...Object.entries(names).filter(([, v]) => v && v !== "None").map(([k, v]) => [k, v]), ["empty", "labelled empty"], ["unlabelled", "no label yet"]];
    top.replaceChildren($("div", { class: "row bar", style: "margin-top:0" }, $("select", { "aria-label": "what is in the picture", onchange: (e) => { q.kind = e.target.value; start(); } }, kinds.map(([v, w]) => $("option", { value: v, selected: v === String(q.kind) }, w))),
      $("button", { onclick: () => { q.order = q.order ? "" : "mixed"; start(); } }, q.order ? "In order" : "Mixed"), $("span", { class: "note" }, "Mixed shows another corner of a film with each picture: the quickest way to see what a set is worth.")));
    grid.append(...d.pictures.map((p, i) => picture(p.at, shown(p.boxes), { cap: p.labelled ? p.boxes.map((b) => names[b[0]] || b[0]).join(", ") || "empty" : "no label", onclick: () => bench(from + i) })));
    more.replaceChildren(d.more ? $("button", { onclick: () => { q.offset += 60; load(); } }, "More") : d.pictures.length ? "" : $("p", { class: "note" }, "No picture like that here."));
  }
  const shown = (b) => b.map(([c, x0, y0, x1, y1]) => ({ x0, y0, x1, y1, ink: propInk(names[c]) }));

  function bench(i) {
    let k = i, list = [], on = -1, cls = 0, grip = null, dirty = false, back = []; const img = new Image(), cv = $("canvas", { style: "cursor:crosshair;touch-action:none;height:calc(100vh - 150px);width:auto;max-width:100%" }), say = $("span", { class: "note" }), bar = $("div", { class: "row" });
    const classes = Object.entries(names).filter(([, v]) => v && v !== "None").map(([c, v]) => [+c, v]), locked = (sets.find((s) => s.at === q.at) || {}).locked;
    const P = (e) => { const b = cv.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height]; }, u = () => cv.width / cv.getBoundingClientRect().width;
    const draw = () => { const g = cv.getContext("2d"); cv.width = img.naturalWidth; cv.height = img.naturalHeight; g.drawImage(img, 0, 0); const s = u(); list.forEach(([c, x0, y0, x1, y1], j) => { const x = x0 * cv.width, y = y0 * cv.height, w = (x1 - x0) * cv.width, h = (y1 - y0) * cv.height, ink = propInk(names[c]);
      g.strokeStyle = ink; g.lineWidth = (j === on ? 3 : 2) * s; g.strokeRect(x, y, w, h); if (j === on) { g.fillStyle = ink + "22"; g.fillRect(x, y, w, h); g.fillStyle = "#e4e8ef"; for (const [px, py] of [[x, y], [x + w, y], [x, y + h], [x + w, y + h]]) g.fillRect(px - 4 * s, py - 4 * s, 8 * s, 8 * s); } g.font = `${12 * s}px "Zed Mono",monospace`; g.fillStyle = "#e4e8ef"; g.fillText(names[c] ?? c, x + 3 * s, y - 5 * s > 12 * s ? y - 5 * s : y + 14 * s); }); };
    const keepBack = () => { back.push(JSON.stringify(list)); if (back.length > 60) back.shift(); dirty = true; };
    const drawBar = () => bar.replaceChildren(...classes.map(([c, v], j) => $("button", { style: c === cls ? `border-color:${propInk(v)}` : "", onclick: () => pickClass(c) }, j < 9 ? $("kbd", {}, String(j + 1)) : "", " ", v)));
    const pickClass = (c) => { cls = c; if (on >= 0 && list[on][0] !== c) { keepBack(); list[on][0] = c; draw(); } drawBar(); };
    const open = async (to) => { if (dirty && !locked) await save(); k = Math.max(0, Math.min(pictures.length - 1, to)); list = pictures[k].boxes.map((b) => [...b]); on = -1; back = []; dirty = false; img.onload = draw; img.src = pic(pictures[k].at); say.textContent = `${k + 1} of ${pictures.length}  ${pictures[k].at.split("/").slice(-2).join("/")}`; if (pictures.length - k < 6 && more.querySelector("button")) more.querySelector("button").click(); };
    const save = async () => { try { await tell("labels", { at: pictures[k].at, boxes: list }); pictures[k].boxes = list.map((b) => [...b]); pictures[k].labelled = true; dirty = false; say.textContent = "saved"; const old = grid.children[k]; if (old) old.replaceWith(picture(pictures[k].at, shown(list), { cap: list.map((b) => names[b[0]] || b[0]).join(", ") || "empty", onclick: ((j) => () => bench(j))(k) })); } catch (e) { say.textContent = `not saved: ${e.message}`; throw e; } };
    cv.onpointerdown = (e) => { if (locked) return; cv.setPointerCapture(e.pointerId); const [x, y] = P(e), r = 9 / cv.getBoundingClientRect().width, r2 = 9 / cv.getBoundingClientRect().height;
      if (on >= 0) { const b = list[on], cx = Math.abs(x - b[1]) < r ? 1 : Math.abs(x - b[3]) < r ? 3 : 0, cy = Math.abs(y - b[2]) < r2 ? 2 : Math.abs(y - b[4]) < r2 ? 4 : 0; if (cx && cy) { keepBack(); grip = { cx, cy }; return; } }
      const hit = list.map((b, j) => [j, (b[3] - b[1]) * (b[4] - b[2])]).filter(([j]) => { const b = list[j]; return x > b[1] && x < b[3] && y > b[2] && y < b[4]; }).sort((a, b) => a[1] - b[1])[0];
      if (hit && !e.shiftKey) { on = hit[0]; cls = list[on][0]; grip = { move: [x, y], was: [...list[on]], moved: false }; drawBar(); draw(); return; }
      keepBack(); list.push([cls, x, y, x, y]); on = list.length - 1; grip = { cx: 3, cy: 4, fresh: true }; };
    cv.onpointermove = (e) => { if (!grip) return; const [x, y] = P(e).map((v) => Math.max(0, Math.min(1, v))), b = list[on]; if (grip.move) { const dx = x - grip.move[0], dy = y - grip.move[1]; if (!grip.moved) { if (Math.hypot(dx, dy) < .004) return; keepBack(); grip.moved = true; } for (const j of [1, 3]) b[j] = grip.was[j] + dx; for (const j of [2, 4]) b[j] = grip.was[j] + dy; } else { b[grip.cx] = x; b[grip.cy] = y; } draw(); };
    cv.onpointerup = () => { if (!grip) return; const b = list[on]; if (b) { const [x0, x1] = [b[1], b[3]].sort((a, c) => a - c), [y0, y1] = [b[2], b[4]].sort((a, c) => a - c); list[on] = [b[0], x0, y0, x1, y1]; if (x1 - x0 < .004 || y1 - y0 < .004) { list.splice(on, 1); on = -1; back.pop(); } } grip = null; draw(); };
    const keys = (e) => { if (e.target.matches("input,select")) return; const c = classes[+e.key - 1];
      if (e.key === "Escape") close(); else if (c) pickClass(c[0]); else if (["ArrowRight", "d", " "].includes(e.key)) open(k + 1).catch(() => {}); else if (["ArrowLeft", "a"].includes(e.key)) open(k - 1).catch(() => {});
      else if (["Delete", "Backspace", "x"].includes(e.key) && on >= 0 && !locked) { keepBack(); list.splice(on, 1); on = -1; draw(); } else if (e.key === "Tab" && list.length) { on = (on + 1) % list.length; cls = list[on][0]; drawBar(); draw(); } else if (e.key === "z" && back.length) { list = JSON.parse(back.pop()); on = -1; draw(); } else if (e.key === "s" && !locked) save().catch(() => {}); else return; e.preventDefault(); };
    const close = async () => { if (dirty && !locked) try { await save(); } catch { return; } over.remove(); removeEventListener("keydown", keys); };
    const over = $("div", { class: "over", role: "dialog", "aria-label": "put boxes right" }, $("div", { class: "row" }, bar, say, $("button", { style: "margin-left:auto", onclick: close }, locked ? "Close" : "Save and close")), $("div", { class: "stage" }, cv),
      $("div", { class: "row note" }, locked ? "An exam picture: its labels are settled in audit.py and locked." : [$("kbd", {}, "drag"), "a new box", $("kbd", {}, "1-9"), "its class", $("kbd", {}, "x"), "take away", $("kbd", {}, "z"), "back", $("kbd", {}, "Tab"), "next box", $("kbd", {}, "\u2190 \u2192"), "next picture, saved on the way", $("kbd", {}, "Shift"), "draw inside another"]));
    document.body.append(over); addEventListener("keydown", keys); cls = (classes[0] || [0])[0]; drawBar(); open(i);
  }
  await start();
}
