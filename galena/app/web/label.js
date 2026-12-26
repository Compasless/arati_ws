// Pictures and their labels: every collection in one place, and a bench to put boxes right with a mouse and one key a class.
import { $, ask, tell, pic, count, picture, propInk } from "./kit.js";
import { glyph, shape } from "./glyph.js";
import { head } from "./app.js";

// What is in a picture, as drawings: the same prop once, with how many.
const inside = (boxes, names) => { const n = {}; boxes.forEach((b) => { const k = names[b[0]] ?? b[0]; n[k] = (n[k] || 0) + 1; }); return Object.keys(n).length ? $("span", { class: "row", style: "gap:4px 10px" }, Object.entries(n).map(([k, v]) => $("span", { class: "key2", title: String(k).replace(/_/g, " ") }, glyph(k, { size: 19, ink: propInk(k) }), v > 1 ? v : ""))) : $("span", { class: "note" }, "nothing in it"); };

export async function label(box, { alive, query, keep, go }) {
  const sets = await ask("collections"); if (!alive()) return;
  const q = { at: sets[0] && sets[0].at, kind: "", order: "", offset: 0, ...query() }, side = $("div", { style: "max-height:72vh;overflow:auto" }), top = $("div"), grid = $("div", { class: "pics", style: "--w:230px" }), more = $("div", { class: "row bar" });
  let pictures = [], names = {}, n = 0;
  const over = $("div", { class: "over", role: "dialog", "aria-label": "train on this set" });
  box.append(...head("Pictures", "Open one to put its boxes right. A new set comes from a film: Any film, then Make pictures of it."),
    $("div", { style: "display:grid;grid-template-columns:minmax(200px,270px) 1fr;gap:18px" }, side, $("div", { style: "min-width:0" }, top, grid, more)));
  const groups = [...new Set(sets.map((s) => s.group))];
  const drawSide = () => side.replaceChildren(...groups.map((g) => $("div", { style: "margin-bottom:16px" }, $("div", { class: "lab", style: "margin-bottom:6px" }, g), sets.filter((s) => s.group === g).map((s) => $("div", { class: `card pick${s.at === q.at ? " on" : ""}`, style: "padding:8px 12px;margin-bottom:4px", tabindex: 0, onclick: () => { q.at = s.at; q.kind = ""; start(); }, onkeydown: (e) => { if (e.key === "Enter") e.target.click(); } }, $("div", { style: "overflow-wrap:anywhere" }, s.name.replace(/_/g, " ")), $("div", { class: "note num" }, `${count(s.pictures)}${s.locked ? ", locked" : ""}`))))));
  async function start() { q.offset = 0; pictures = []; grid.replaceChildren(); keep({ at: q.at, kind: q.kind, order: q.order }); drawSide(); await load(); }
  async function load() {
    const mine = ++n; more.replaceChildren($("span", { class: "note" }, "reading"));
    const d = await ask("pictures", { at: q.at, kind: q.kind, order: q.order, offset: q.offset, limit: 60 });
    if (!alive() || mine !== n) return;
    names = d.names; const from = pictures.length; pictures.push(...d.pictures);
    const kinds = [["", "every picture"], ...Object.entries(names).filter(([, v]) => v && v !== "None").map(([k, v]) => [k, v]), ["empty", "nothing in it"], ["unlabelled", "no label yet"], ...(d.waiting ? [["proposed", `not looked at yet, ${d.waiting}`]] : [])];
    top.replaceChildren($("div", { class: "row bar", style: "margin-top:0" }, $("select", { "aria-label": "what is in the picture", onchange: (e) => { q.kind = e.target.value; start(); } }, kinds.map(([v, w]) => $("option", { value: v, selected: v === String(q.kind) }, w))),
      $("button", { onclick: () => { q.order = q.order ? "" : "mixed"; start(); } }, q.order === "mixed" ? "In order" : "Mixed"), $("button", { class: q.order === "useful" ? "on" : "", "aria-pressed": String(q.order === "useful"), title: "no label yet first, then the proposals no one has checked", onclick: () => { q.order = q.order === "useful" ? "" : "useful"; start(); } }, "Most useful first"), (sets.find((s) => s.at === q.at) || {}).group === "films labelled" ? $("button", { class: "main", onclick: () => trainSet(sets.find((s) => s.at === q.at), d.waiting || 0) }, "Train on this set") : ""),
      d.waiting ? $("p", { class: "note", style: "margin:6px 0 0" }, `${count(Math.max(0, (sets.find((s) => s.at === q.at) || {}).pictures - d.waiting))} checked, ${count(d.waiting)} waiting for a person to check: the waiting ones are left out of training until they are checked.`) : "");
    grid.append(...d.pictures.map((p, i) => picture(p.at, shown(p.boxes), { cap: $("span", { class: "row", style: "justify-content:space-between" }, p.labelled ? inside(p.boxes, names) : $("span", { class: "note" }, "no label"), p.proposed ? $("span", { class: "state bad" }, "check") : ""), onclick: () => bench(from + i) })));
    more.replaceChildren(d.more ? $("button", { onclick: () => { q.offset += 60; load(); } }, "More") : d.pictures.length ? "" : $("p", { class: "note" }, "No picture like that here."));
  }
  // Training on a set made here: the checked pictures only, unless asked; a share of the main pack too, so it is not forgotten. Judged by the exam, not the curve.
  async function trainSet(s, waiting) {
    const [t] = await Promise.all([ask("training")]);
    const main = t.packs.filter((p) => p.kind === "pack").sort((a, b) => b.pictures - a.pictures)[0];
    const checked = Math.max(0, (s.pictures || 0) - waiting), say = $("span", { class: "note" }), go_ = $("input", { type: "checkbox", checked: true }), with_ = $("input", { type: "checkbox", checked: false }), recipe = $("select", {}, t.recipes.map((r) => $("option", { value: r, selected: r === "v8n" }, r))),
      name = $("input", { value: `${s.name}_${Date.now().toString(36).slice(-4)}`.replace(/[^A-Za-z0-9_-]/g, "_"), spellcheck: false });
    const start = async () => { say.className = "note"; say.textContent = "starting";
      try { const r = await tell("train", { recipe: recipe.value, pack: s.name, name: name.value.trim(), mix: go_.checked && !!main, unchecked: with_.checked }); say.textContent = `started: ${r.counts ? r.counts.text : ""}`; } catch (e) { say.className = "err"; say.textContent = e.message; } };
    over.replaceChildren($("div", { class: "row" }, $("b", {}, s.name.replace(/_/g, " ")), $("span", { class: "note" }, `${count(checked)} checked, ${count(waiting)} waiting`), $("button", { style: "margin-left:auto", onclick: () => over.remove() }, "Close")),
      $("div", { style: "padding:16px 0;max-width:70ch", class: "grid", }, 
        $("label", { class: "row" }, go_, main ? `Mix in the main pack, ${main.name} (${count(main.pictures)} pictures), so that what it knows is not forgotten` : "No main pack to mix in"),
        $("label", { class: "row" }, with_, `Also train on the ${count(waiting)} pictures no person has checked: a model's guess taught as the truth. Off by default`),
        $("div", { class: "row" }, $("label", { class: "f" }, "recipe", recipe), $("label", { class: "f" }, "name", name)),
        $("p", { class: "note" }, "Judge the run by the exam on the Models page, not by its curve: the curve is measured on the pictures it learnt from, and is always higher."),
        $("div", { class: "row" }, $("button", { class: "main", onclick: start }, "Start on this machine"), say)));
    if (!over.isConnected) document.body.append(over);
  }
  const shown = (b) => b.map(([c, x0, y0, x1, y1]) => ({ x0, y0, x1, y1, ink: propInk(names[c]) }));

  function bench(i) {
    let k = i, list = [], on = -1, cls = 0, grip = null, dirty = false, back = [], way = localStorage.getItem("galena.way") || "touch", busy = 0; const img = new Image(), cv = $("canvas", { style: "cursor:crosshair;touch-action:none;height:calc(100vh - 150px);width:auto;max-width:100%" }), say = $("span", { class: "note" }), bar = $("div", { class: "row" });
    const classes = Object.entries(names).filter(([, v]) => v && v !== "None").map(([c, v]) => [+c, v]), locked = (sets.find((s) => s.at === q.at) || {}).locked;
    const P = (e) => { const b = cv.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height]; }, u = () => cv.width / cv.getBoundingClientRect().width;
    const draw = () => { const g = cv.getContext("2d"); cv.width = img.naturalWidth; cv.height = img.naturalHeight; g.drawImage(img, 0, 0); const s = u(); list.forEach(([c, x0, y0, x1, y1], j) => { const x = x0 * cv.width, y = y0 * cv.height, w = (x1 - x0) * cv.width, h = (y1 - y0) * cv.height, ink = propInk(names[c]);
      for (const [c_, wide] of [["#000d", j === on ? 7 : 5.5], [ink, j === on ? 3.4 : 2.4]]) { g.strokeStyle = c_; g.lineWidth = wide * s; g.strokeRect(x, y, w, h); } if (j === on) { g.fillStyle = ink + "22"; g.fillRect(x, y, w, h); g.fillStyle = "#e4e8ef"; for (const [px, py] of [[x, y], [x + w, y], [x, y + h], [x + w, y + h]]) g.fillRect(px - 4 * s, py - 4 * s, 8 * s, 8 * s); } g.font = `bold ${12 * s}px "Zed Mono",monospace`; const t = String(names[c] ?? c).replace(/_/g, " "), tw = g.measureText(t).width + 8 * s, ty = y - 19 * s > 0 ? y - 19 * s : y; g.fillStyle = ink; g.fillRect(x - s, ty, tw, 18 * s); g.fillStyle = "#000"; g.fillText(t, x + 3 * s, ty + 13 * s); }); };
    const keepBack = () => { back.push(JSON.stringify(list)); if (back.length > 60) back.shift(); dirty = true; };
    const drawBar = () => { bar.replaceChildren(...classes.map(([c, v], j) => $("button", { class: `prop${c === cls ? " on" : ""}`, onclick: () => pickClass(c) }, glyph(v, { size: 22, ink: propInk(v) }), v.replace(/_/g, " "), j < 9 ? $("kbd", {}, String(j + 1)) : "")));
      ways.replaceChildren(...(locked ? [] : [["touch", "hand", "Touch", "t", () => setWay("touch")], ["draw", "frame", "Draw", "b", () => setWay("draw")], ["", "eye", "Ask our model", "q", suggest], ["", "stack", "As the one before", "c", before]].map(([w, g, words, k_, f]) => $("button", { class: w && w === way ? "on" : "", "aria-pressed": w ? String(w === way) : null, onclick: f }, glyph(g, { size: 20 }), words, $("kbd", {}, k_))))); };
    const setWay = (w) => { way = w; localStorage.setItem("galena.way", w); drawBar(); };
    const work = async (words, f) => { const at = k; busy++; say.textContent = words; try { const n_ = await f(() => at === k); if (at === k) say.textContent = n_; } catch (e) { say.textContent = e.message; } busy--; draw(); };
    // A touch asks SAM what stands there. Good for a drum and a flare (7 of 10 right, measured); a gate's middle is water, so touch its bar or draw it.
    const touch = (x, y) => work("looking", async (same) => { const r = await tell("touch", { at: pictures[k].at, touch: [x, y] }); if (!same()) return ""; if (!r.box) return "nothing there it could take hold of"; keepBack(); list.push([cls, ...r.box]); on = list.length - 1; return `${Math.round(r.ms)} ms`; });
    const like = (n) => { const s_ = shape(n), exact = classes.find(([, v]) => v === n); return (exact || classes.find(([, v]) => shape(v) === s_) || [null])[0]; };
    const suggest = () => work("our model is looking", async (same) => { model = model || (await ask("beginnings"))[0]; const r = await ask("look", { model, at: pictures[k].at, size: 640, mix: 1 }); if (!same()) return ""; const got = r.boxes.filter((b) => b[1] >= .35).map((b) => [like(b[0]), ...b.slice(2)]).filter((b) => b[0] !== null && !list.some((o) => over_(o, b) > .5)); if (!got.length) return "it sees nothing new"; keepBack(); list.push(...got); return `${got.length} new: our model, each box tightened by SAM 2.1`; });
    const over_ = (a, b) => { const w = Math.min(a[3], b[3]) - Math.max(a[1], b[1]), h = Math.min(a[4], b[4]) - Math.max(a[2], b[2]); if (w <= 0 || h <= 0) return 0; const i_ = w * h; return i_ / ((a[3] - a[1]) * (a[4] - a[2]) + (b[3] - b[1]) * (b[4] - b[2]) - i_); };
    const before = () => { const p = pictures[k - 1]; if (!p || !p.boxes.length) { say.textContent = "the one before has none"; return; } keepBack(); list.push(...p.boxes.filter((b) => !list.some((o) => over_(o, b) > .5)).map((b) => [...b])); draw(); say.textContent = "carried over: move what moved"; };
    let model = null; const ways = $("div", { class: "seg ways" });
    const pickClass = (c) => { cls = c; if (on >= 0 && list[on][0] !== c) { keepBack(); list[on][0] = c; draw(); } drawBar(); };
    const open = async (to) => { if (dirty && !locked) await save(); k = Math.max(0, Math.min(pictures.length - 1, to)); list = pictures[k].boxes.map((b) => [...b]); on = -1; back = []; dirty = false; img.onload = draw; img.src = pic(pictures[k].at); say.textContent = `${k + 1} of ${pictures.length}  ${pictures[k].at.split("/").slice(-2).join("/")}`; if (pictures.length - k < 6 && more.querySelector("button")) more.querySelector("button").click(); };
    const save = async () => { try { await tell("labels", { at: pictures[k].at, boxes: list }); pictures[k].boxes = list.map((b) => [...b]); pictures[k].labelled = true; dirty = false; say.textContent = "saved"; const old = grid.children[k]; if (old) old.replaceWith(picture(pictures[k].at, shown(list), { cap: inside(list, names), onclick: ((j) => () => bench(j))(k) })); } catch (e) { say.textContent = `not saved: ${e.message}`; throw e; } };
    cv.onpointerdown = (e) => { if (locked) return; cv.setPointerCapture(e.pointerId); const [x, y] = P(e), r = 9 / cv.getBoundingClientRect().width, r2 = 9 / cv.getBoundingClientRect().height;
      if (on >= 0) { const b = list[on], cx = Math.abs(x - b[1]) < r ? 1 : Math.abs(x - b[3]) < r ? 3 : 0, cy = Math.abs(y - b[2]) < r2 ? 2 : Math.abs(y - b[4]) < r2 ? 4 : 0; if (cx && cy) { keepBack(); grip = { cx, cy }; return; } }
      const hit = list.map((b, j) => [j, (b[3] - b[1]) * (b[4] - b[2])]).filter(([j]) => { const b = list[j]; return x > b[1] && x < b[3] && y > b[2] && y < b[4]; }).sort((a, b) => a[1] - b[1])[0];
      if (hit && !e.shiftKey) { on = hit[0]; cls = list[on][0]; grip = { move: [x, y], was: [...list[on]], moved: false }; drawBar(); draw(); return; }
      keepBack(); list.push([cls, x, y, x, y]); on = list.length - 1; grip = { cx: 3, cy: 4, fresh: true, at: [x, y] }; };
    cv.onpointermove = (e) => { if (!grip) return; const [x, y] = P(e).map((v) => Math.max(0, Math.min(1, v))), b = list[on]; if (grip.move) { const dx = x - grip.move[0], dy = y - grip.move[1]; if (!grip.moved) { if (Math.hypot(dx, dy) < .004) return; keepBack(); grip.moved = true; } for (const j of [1, 3]) b[j] = grip.was[j] + dx; for (const j of [2, 4]) b[j] = grip.was[j] + dy; } else { b[grip.cx] = x; b[grip.cy] = y; } draw(); };
    cv.onpointerup = () => { if (!grip) return; const b = list[on]; if (b) { const [x0, x1] = [b[1], b[3]].sort((a, c) => a - c), [y0, y1] = [b[2], b[4]].sort((a, c) => a - c); list[on] = [b[0], x0, y0, x1, y1]; if (x1 - x0 < .004 || y1 - y0 < .004) { list.splice(on, 1); on = -1; back.pop(); if (grip.fresh && way === "touch") touch(...grip.at); } } grip = null; draw(); };
    const keys = (e) => { if (e.target.matches("input,select")) return; const c = classes[+e.key - 1];
      if (e.key === "Escape") close(); else if (c) pickClass(c[0]); else if (["ArrowRight", "d", " "].includes(e.key)) open(k + 1).catch(() => {}); else if (["ArrowLeft", "a"].includes(e.key)) open(k - 1).catch(() => {});
      else if (["Delete", "Backspace", "x"].includes(e.key) && on >= 0 && !locked) { keepBack(); list.splice(on, 1); on = -1; draw(); } else if (e.key === "Tab" && list.length) { on = (on + 1) % list.length; cls = list[on][0]; drawBar(); draw(); } else if (e.key === "z" && back.length) { list = JSON.parse(back.pop()); on = -1; draw(); } else if (e.key === "s" && !locked) save().catch(() => {}); else if (e.key === "t") setWay("touch"); else if (e.key === "b") setWay("draw"); else if (e.key === "q" && !locked) suggest(); else if (e.key === "c" && !locked) before(); else return; e.preventDefault(); };
    const close = async () => { if (dirty && !locked) try { await save(); } catch { return; } over.remove(); removeEventListener("keydown", keys); };
    const over = $("div", { class: "over", role: "dialog", "aria-label": "put boxes right" }, $("div", { class: "row" }, ways, bar, say, $("button", { style: "margin-left:auto", onclick: close }, locked ? "Close" : "Save and close")), $("div", { class: "stage" }, cv),
      $("div", { class: "row note" }, locked ? "An exam picture: its labels are settled in audit.py and locked." : [$("kbd", {}, "drag"), "always draws", $("kbd", {}, "x"), "take away", $("kbd", {}, "z"), "back", $("kbd", {}, "Tab"), "next box", $("kbd", {}, "\u2190 \u2192"), "next picture, saved on the way", $("kbd", {}, "Shift"), "draw inside another"]));
    document.body.append(over); addEventListener("keydown", keys); cls = (classes[0] || [0])[0]; drawBar(); open(i);
  }
  await start();
  // Who made the pictures: each source, its team or account, its page, and the licence its own page states (galena/credit.py).
  const credits = await ask("credits").catch(() => ({})); if (!alive()) return;
  box.append($("div", { class: "card", style: "margin-top:18px;padding:12px 16px", "aria-label": "where the pictures come from" },
    $("div", { class: "lab", style: "margin-bottom:8px" }, `Where the pictures come from: ${Object.keys(credits).length} sources`),
    $("table", {}, $("thead", {}, $("tr", {}, ["source", "team or account", "page", "licence"].map((h) => $("th", {}, h)))),
      $("tbody", {}, Object.entries(credits).map(([name, c]) => $("tr", {}, $("td", { class: "soft" }, name.replace(/_/g, " ")), $("td", {}, c.team),
        $("td", {}, c.link ? $("a", { href: c.link, target: "_blank", rel: "noopener noreferrer" }, c.link.replace(/^https:\/\//, "")) : "--"), $("td", { class: "soft" }, c.licence)))))));
}
