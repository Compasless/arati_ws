// Click once a scene: a film cut into scenes, one big picture per scene to click the props on, the clicks carried through the film by
// SAM 2.1 as a job, then the result made into a set. Keys first: 1 to 5 choose the prop, Enter saves the scene and goes on, n says
// there is no prop in it, Backspace takes the last box away, Left and Right move between scenes.
import { $, ask, tell, pic, num, count, took } from "./kit.js";
import { head } from "./app.js";

const KEYS = ["gate", "flare", "drum", "ball", "square"];
const COL = { gate: "#ff2a14", flare: "#ffb020", drum: "#5a8dff", ball: "#4fd1c5", square: "#c58bff" };

export async function scenes(box, { alive, query, keep, go }) {
  const times = { cut: null, clicks: null, follow: null, make: null };
  let job = null, at = 0, cls = "gate", drawn = null, list = [], saved = new Map(), sceneInfo = [], firstSave = null, keysOn = null;
  // The film list is read only when a film is to be chosen: an open job does not wait for it.
  const films = query().job ? { films: [] } : await ask("films"); if (!alive()) return;
  const pick = $("select", { "aria-label": "the film to click" }, films.films.map((f) => $("option", { value: f.at }, `${f.name}, ${num(f.mb, 0)} MB`)));
  const say = $("p", { class: "note" }), stage = $("div"), steps = $("div", { class: "row", style: "gap:10px;margin:8px 0 16px" });
  box.append(...head("Click once a scene", "One click on each prop in one picture of each scene. SAM 2.1 carries it through the scene; you check what it got."), steps, stage, say);
  const bar = () => steps.replaceChildren(...[["1 cut", times.cut], ["2 click", times.clicks], ["3 follow", times.follow], ["4 make", times.make]].map(([n, t]) => $("span", { class: "state" }, n, t != null ? ` ${took(t)}` : "")));

  async function cut() {
    say.textContent = "cutting the film into scenes: a minute of film takes seconds";
    const t0 = performance.now();
    try { const s = await tell("scene/start", { film: pick.value }); times.cut = (performance.now() - t0) / 1000; job = s.id; keep({ job }); bar(); await load(); }
    catch (e) { say.textContent = e.message; }
  }
  async function load() {
    const s = await ask("scene", { id: job }); if (!alive()) return;
    sceneInfo = s.scenes; list = s.scenes.map((x) => x.boxes ? x.boxes.map((b) => b.slice()) : []); saved = new Map(s.scenes.map((x, i) => [i, !!x.boxes]));
    if (s.state === "running" || s.state === "done" || s.state === "failed") { followPanel(s); return; }      // a stopped follow goes back to the clicks
    view();
  }
  function view() {
    const s = sceneInfo[at];
    const img = new Image(), cv = $("canvas", { style: "width:100%;max-width:960px;height:auto;cursor:crosshair;touch-action:none;border:1px solid var(--rule);border-radius:6px" });
    const draw = () => { const g = cv.getContext("2d"); cv.width = img.naturalWidth; cv.height = img.naturalHeight; g.drawImage(img, 0, 0);
      for (const b of [...list[at], ...(drawn ? [drawn] : [])]) { g.lineWidth = 4; g.strokeStyle = COL[b[4]] || "#fff"; g.strokeRect(b[0], b[1], b[2] - b[0], b[3] - b[1]); } };
    img.onload = draw; img.src = pic(s.at, 960);
    const at_ = (e) => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * cv.width, (e.clientY - r.top) / r.height * cv.height]; };
    let start = null;
    cv.onpointerdown = (e) => { cv.setPointerCapture(e.pointerId); start = at_(e); };
    cv.onpointermove = (e) => { if (start) { const [x, y] = at_(e); drawn = [Math.min(start[0], x), Math.min(start[1], y), Math.max(start[0], x), Math.max(start[1], y), cls]; draw(); } };
    cv.onpointerup = () => { if (drawn && drawn[2] - drawn[0] > 4 && drawn[3] - drawn[1] > 4) list[at].push(drawn); drawn = null; start = null; draw(); mark(); };
    const keys = (e) => {
      if (e.target.matches("input,select,button")) return;
      if (/^[1-5]$/.test(e.key)) { cls = KEYS[+e.key - 1]; say.textContent = `drawing: ${cls}`; chips(); }
      else if (e.key === "Enter") save(true);
      else if (e.key === "n") save(true, true);
      else if (e.key === "Backspace") { list[at].pop(); draw(); mark(); }
      else if (e.key === "ArrowRight") go_(at + 1);
      else if (e.key === "ArrowLeft") go_(at - 1);
      else return;
      e.preventDefault();
    };
    if (keysOn) removeEventListener("keydown", keysOn); keysOn = keys; addEventListener("keydown", keys);
    const chips = () => { chipRow.replaceChildren(...KEYS.map((k, i) => $("button", { class: k === cls ? "main" : "", onclick: () => { cls = k; chips(); say.textContent = `drawing: ${k}`; } }, `${i + 1} ${k}`, " ", $("span", { style: `color:${COL[k]}` }, "\u25a0")))); };
    const chipRow = $("div", { class: "row", style: "gap:6px" });
    const counter = $("span", { class: "note num" }, `scene ${at + 1} of ${sceneInfo.length}, picture ${s.picture}, ${list[at].length} boxes${saved.get(at) ? ", saved" : ""}`);
    stage.replaceChildren(
      $("div", { class: "row", style: "justify-content:space-between;gap:10px" }, counter, $("div", { class: "row" }, $("button", { onclick: () => go_(at - 1) }, "\u2190 scene"), $("button", { onclick: () => go_(at + 1) }, "scene \u2192"))),
      chipRow, cv,
      $("div", { class: "row", style: "margin-top:10px;gap:10px" }, $("button", { class: "main", onclick: () => save(true) }, "Save and next (Enter)"), $("button", { onclick: () => save(true, true) }, "No prop here (n)"), $("button", { onclick: () => { list[at].pop(); draw(); mark(); } }, "Take last away (Backspace)"),
        $("button", { class: "main", onclick: () => follow() }, "Follow the clicks through the film (3)")),
      $("p", { class: "note" }, "Flares: draw each one by hand; the tracker found 1 of 8 thin flares on a real clip, so it is not trusted for them."));
    chips();
  }
  function mark() { saved.set(at, false); }
  async function save(next, none = false) {
    const boxes = none ? [] : list[at];
    try {
      await tell("scene/click", { id: job, scene: at, picture: sceneInfo[at].picture, boxes });
      saved.set(at, true); const now = performance.now(); firstSave = firstSave ?? now; times.clicks = (now - firstSave) / 1000; bar();
      say.textContent = `scene ${at + 1} saved: ${boxes.length} boxes`;
      if (next) go_(at + 1); else view();
    } catch (e) { say.textContent = e.message; }
  }
  function go_(to) { if (to < 0 || to >= sceneInfo.length) return; at = to; drawn = null; view(); }
  async function follow() {
    const clicked = [...saved.values()].filter(Boolean).length;
    if (!clicked) { say.textContent = "save at least one scene first"; return; }
    try { const s = await tell("scene/follow", { id: job }); say.textContent = s.follow.where ? `following on ${s.follow.where}` : "following"; followPanel(s); }
    catch (e) { say.textContent = e.message; }
  }
  // Follow: a job in the background; the page polls; Stop ends it. On the processor it says so, and roughly how long.
  function followPanel(s) {
    const info = $("p", { class: "note" }), out = $("div", { class: "row", style: "gap:10px;margin-top:12px" }), tick = { t: null };
    stage.replaceChildren($("h2", {}, "Follow"), info, out);
    const show = (x) => {
      const f = x.follow || {};
      if (x.state === "running") {
        const el = Math.round(Date.now() / 1000 - (f.started || Date.now() / 1000));
        info.textContent = `following on ${f.where || "the card"}, ${took(el)} so far${f.where === "the processor" ? ": the card is training, so this runs on the processor; a minute of film is about this many minutes (measured on the laptop, POOL_DAY.md)" : ""}`;
        out.replaceChildren($("button", { class: "warn", onclick: async () => { await tell("scene/stop", { id: job }); load(); } }, "Stop"));
      } else if (x.state === "done") {
        times.follow = f.took_s; bar();
        info.textContent = `${count(f.boxes)} boxes carried through the scenes, in ${took(f.took_s)}. Make them a set to check them.`;
        out.replaceChildren(makeBox(), $("button", { onclick: () => { times.follow = null; view(); } }, "Back to the clicks"));
      } else {
        info.textContent = `the follow ${x.state}: ${f.error || "see follow.log in the job's folder"}`;
        out.replaceChildren($("button", { onclick: () => load() }, "Back to the clicks"));
      }
    };
    show(s);
    clearInterval(tick.t);
    if (s.state === "running") tick.t = setInterval(async () => { if (!alive() || !stage.isConnected) return clearInterval(tick.t); const x = await ask("scene", { id: job }); show(x); if (x.state !== "running") clearInterval(tick.t); }, 3000);
  }
  function makeBox() {
    const name = $("input", { value: pick.options[pick.selectedIndex]?.textContent.split(",")[0].replace(/[^A-Za-z0-9_-]+/g, "_").slice(0, 40) || "scene_set", "aria-label": "name of the set" });
    const made = $("span", { class: "note" });
    return $("div", { class: "row", style: "gap:8px" }, name, $("button", { class: "main", onclick: async () => {
      const t0 = performance.now(); made.textContent = "making the set";
      try { const r = await tell("scene/make", { id: job, name: name.value.trim(), who: localStorage.getItem("galena.who") || "" }); times.make = (performance.now() - t0) / 1000; bar();
        made.textContent = `${r.pictures} pictures, ${r.with_proposals} with proposals, ${r.flares_left_out} flares left out`; go("pictures", { at: r.at }); }
      catch (e) { made.textContent = e.message; } } }, "Make pictures of it"), made);
  }
  bar();
  if (query().job) { job = query().job; await load(); }
  else stage.replaceChildren($("div", { class: "row", style: "gap:10px" }, pick, $("button", { class: "main", onclick: cut }, "Cut into scenes")));
}
