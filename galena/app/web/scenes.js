// The moving pictures of Galena: what happens between a ray of light and pushed water, each drawn from measured numbers. A scene runs only while it is seen.
import { $, ask, PUBLIC, file } from "./kit.js";
import { still } from "./films.js";

const RED = "#ff2a14", SEA = "#5a8dff", AMBER = "#f88701", TEAL = "#22d3c5", INK = "#e4e8ef", INK2 = "#98a2b4", INK3 = "#7b8598", RULE = "#1a2030";
const mono = (px, bold) => `${bold ? "bold " : ""}${px}px "Zed Mono",monospace`, sans = (px, w = 600) => `${w} ${px}px Manrope,sans-serif`;
const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;

// A canvas of W x H of its own units, as sharp as the screen; `draw(g, t, W, H)` with t in seconds since it was first seen.
function stage(W, H, draw, label, { rest = 2.5 } = {}) {
  const cv = $("canvas", { role: "img", "aria-label": label }), g = cv.getContext("2d"); let on = false, t0 = 0, spent = 0, raf = 0;
  cv.style.aspectRatio = `${W}/${H}`;
  const size = () => { const r = cv.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); if (r.width) { cv.width = Math.round(r.width * d); cv.height = Math.round((r.width * d * H) / W); } };
  const once = (t) => { const k = cv.width / W; g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, W, H); g.lineCap = "round"; g.lineJoin = "round"; g.textAlign = "left"; g.globalAlpha = 1; g.setLineDash([]); draw(g, t, W, H); };
  const loop = (now) => { if (!on) return; if (!cv.isConnected) { on = false; seen.disconnect(); return; } once(spent + (now - t0) / 1000); raf = requestAnimationFrame(loop); };
  const seen = new IntersectionObserver(([e]) => { if (calm) return; if (e.isIntersecting && !on) { on = true; t0 = performance.now(); raf = requestAnimationFrame(loop); } else if (!e.isIntersecting && on) { on = false; spent += (performance.now() - t0) / 1000; cancelAnimationFrame(raf); } }, { rootMargin: "80px" });
  new ResizeObserver(() => { size(); if (!on) once(calm ? rest : spent); }).observe(cv); seen.observe(cv);
  document.fonts?.ready.then(() => { if (!on) once(calm ? rest : spent); });
  return cv;
}
const line = (g, pts, ink, w = 2, dash) => { g.strokeStyle = ink; g.lineWidth = w; g.setLineDash(dash || []); g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); g.setLineDash([]); };
const say = (g, words, x, y, ink = INK2, font = sans(15, 500), align = "left") => { g.fillStyle = ink; g.font = font; g.textAlign = align; g.fillText(words, x, y); };
const ease = (v) => { v = Math.max(0, Math.min(1, v)); return v * v * (3 - 2 * v); };

// Light: a ray from a flare bends at the flat window (Snell, n = 1.333). The camera thinks it came straight.
const light = () => stage(900, 520, (g, t, W, H) => {
  const win = 610, eye = [760, 270], n = 1.333, off = 9 + 12 * (0.5 + 0.5 * Math.sin(t * 0.5)), wet = (off * Math.PI) / 180, dry = Math.asin(n * Math.sin(wet)), hit = [win, eye[1] - Math.tan(dry) * (eye[0] - win)], far = 470, flare = [win - far, hit[1] - Math.tan(wet) * far], seems = [win - far, hit[1] - Math.tan(dry) * far];
  const sea = g.createLinearGradient(0, 0, win, 0); sea.addColorStop(0, "#001a55"); sea.addColorStop(1, "#0038b8"); g.fillStyle = sea; g.fillRect(0, 0, win, H);
  for (let i = 0; i < 9; i++) { const y = 26 + i * 60, d = 10 * Math.sin(t * 0.8 + i); line(g, [[0, y + d], [win * 0.33, y - d], [win * 0.66, y + d], [win, y - d]], "#5a8dff1c", 2); }
  g.fillStyle = "#c4e2f3"; g.globalAlpha = 0.5; g.fillRect(win, 0, 10, H); g.globalAlpha = 1;
  line(g, [eye, [win, seems[1] + (Math.tan(dry) * far)], seems], "#ffffff66", 2, [7, 8]); g.globalAlpha = 0.3; pole(g, seems[0], seems[1], INK); g.globalAlpha = 1;
  pole(g, flare[0], flare[1], RED); line(g, [flare, hit, eye], "#ffb3a8", 3);
  for (let k = 0; k < 4; k++) { const p = (t * 0.55 + k / 4) % 1, L1 = far / Math.cos(wet), L2 = (eye[0] - win) / Math.cos(dry), s = p * (L1 + L2), a = s < L1 ? [flare, hit, s / L1] : [hit, eye, (s - L1) / L2], x = a[0][0] + (a[1][0] - a[0][0]) * a[2], y = a[0][1] + (a[1][1] - a[0][1]) * a[2]; g.fillStyle = RED; g.shadowColor = RED; g.shadowBlur = 14; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); g.shadowBlur = 0; }
  g.fillStyle = "#0c1119"; g.strokeStyle = INK2; g.lineWidth = 2; g.beginPath(); g.roundRect(eye[0], eye[1] - 46, 96, 92, 8); g.fill(); g.stroke(); g.fillStyle = "#1a2030"; g.beginPath(); g.arc(eye[0], eye[1], 24, 0, 7); g.fill(); g.stroke();
  say(g, "it stands here", flare[0], flare[1] + 104, "#ffb3a8", sans(16), "center"); if (Math.abs(seems[1] - flare[1]) > 34) say(g, "it seems to stand here", seems[0], seems[1] - 34, INK2, sans(16), "center");
  say(g, `${off.toFixed(0)}\u00b0`, win - 74, hit[1] + 26, INK, mono(20)); say(g, `${((dry * 180) / Math.PI).toFixed(0)}\u00b0`, win + 26, hit[1] + 32, INK, mono(20)); say(g, "water", 24, H - 22, "#9db9ff"); say(g, "air", win + 28, H - 22);
}, "A ray of light bends at the camera's flat window, so a flare seems to stand further aside than it does", { rest: 3 });
const pole = (g, x, y, ink, s = 1) => { g.strokeStyle = ink; g.lineWidth = 7 * s; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 74 * s); g.stroke(); g.fillStyle = ink; g.beginPath(); g.arc(x, y - 6 * s, 10 * s, 0, 7); g.fill(); g.lineWidth = 5 * s; g.beginPath(); g.moveTo(x - 20 * s, y + 76 * s); g.lineTo(x + 20 * s, y + 76 * s); g.stroke(); };

// Knowing a prop: a real pool film with the boxes of the model that flies.
function eyes() {
  const box = $("div", { class: "film" });
  if (PUBLIC) { box.style.cssText = "background:none;border:0"; box.append($("img", { src: "./eyes.webp", alt: "A gate and a flare under water, each in the box the detector drew round it", style: "width:100%;display:block;border-radius:8px" }), $("p", { class: "note", style: "margin:10px 0 0" }, "A simulated picture with the network's own boxes. The films of real pools stay with the teams that made them.")); return box; }
  ask("seen").then(async (all) => { const f = all.find((x) => x.state === "done" && x.pictures > 100); if (f) still(box, await ask("film", { id: f.id }), () => box.isConnected); });
  return box;
}

// Not losing it: the detector blinks for 0.65 s, as long as nine gaps in ten; the points it was made of carry the box over.
const RUNGS = [["detected", 0, 1.6], ["followed", 1.6, 2.25], ["detected", 2.25, 4.2]];
const hold = () => stage(900, 520, (g, t, W, H) => {
  const T = 4.2, u = t % T, fx = 250 + 330 * (u / T) + 8 * Math.sin(t * 2.2), fy = 128 + 12 * Math.sin(t * 1.3), s = 2.1, now = RUNGS.find(([, a, b]) => u >= a && u < b) || RUNGS[2], lost = now[0] === "followed";
  const sea = g.createLinearGradient(0, 0, 0, 400); sea.addColorStop(0, "#0044c8"); sea.addColorStop(1, "#001447"); g.fillStyle = sea; g.beginPath(); g.roundRect(0, 0, W, 392, 8); g.fill();
  if (lost) { g.fillStyle = "#cfe0ff"; g.globalAlpha = 0.5 * Math.sin(((u - 1.6) / 0.65) * Math.PI); g.beginPath(); g.ellipse(fx, fy + 70, 150, 105, 0.3, 0, 7); g.fill(); g.globalAlpha = 1; }
  pole(g, fx, fy, "#ffd23f", s);
  for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 6 + (i % 5) * 5, x = fx + Math.cos(a) * r, y = fy + (i / 26) * 170 - 14; g.fillStyle = lost ? TEAL : "#22d3c566"; g.beginPath(); g.arc(x, y, lost ? 4 : 2.6, 0, 7); g.fill(); }
  g.strokeStyle = "#000c"; g.lineWidth = 9; g.setLineDash(lost ? [14, 10] : []); g.strokeRect(fx - 56, fy - 34, 112, 216); g.strokeStyle = lost ? TEAL : "#ffe600"; g.lineWidth = 4.5; g.strokeRect(fx - 56, fy - 34, 112, 216); g.setLineDash([]);
  say(g, lost ? "no detection: 26 points hold it" : "yellow flare", fx - 58, fy - 48, lost ? TEAL : "#ffe600", sans(19));
  const X = (v) => 20 + (v / T) * (W - 40); for (const [w, a, b] of RUNGS) { g.fillStyle = w === "followed" ? TEAL : "#ffe600"; g.globalAlpha = 0.28; g.fillRect(X(a), 436, X(b) - X(a) - 3, 26); g.globalAlpha = 1; if (u > a) g.fillRect(X(a), 436, X(Math.min(b, u)) - X(a) - 3, 26); say(g, w === "followed" ? "0.65 s" : "seen", (X(a) + X(b)) / 2, 490, INK2, w === "followed" ? mono(16) : sans(15, 500), "center"); }
  line(g, [[X(u), 426], [X(u), 472]], INK, 2);
}, "For two thirds of a second the detector sees nothing, and followed points keep the box on the flare");

// The computer: both networks side by side, a twentieth of their speed. 98 and 319 pictures a second on the chip.
const chip = () => stage(900, 520, (g, t, W, H) => {
  const lane = (y, name, rate, ink) => {
    const v = rate / 20, cx = 560, gap = 90; say(g, name, 0, y - 74, INK, sans(20)); say(g, String(Math.round(rate)), W, y - 70, ink, mono(40, true), "right"); say(g, "pictures a second", W, y - 46, INK3, sans(14, 500), "right");
    g.save(); g.beginPath(); g.rect(0, y - 40, cx - 4, 90); g.clip(); for (let i = 0; i < 9; i++) { const x = ((i * gap + t * v * gap) % (9 * gap)) - gap, h = g.createLinearGradient(0, y - 26, 0, y + 34); h.addColorStop(0, "#1a5dff"); h.addColorStop(1, "#00226b"); g.fillStyle = h; g.fillRect(x, y - 26, 74, 52); pole(g, x + 24 + ((i * 17) % 30), y - 12, "#ffd23f", 0.38); } g.restore();
    g.fillStyle = "#0c1119"; g.strokeStyle = ink; g.lineWidth = 3; g.beginPath(); g.roundRect(cx, y - 44, 88, 88, 8); g.fill(); g.stroke(); const p = (t * v) % 1; g.globalAlpha = 0.25 + 0.75 * (1 - p); g.fillStyle = ink; g.beginPath(); g.roundRect(cx + 24, y - 20, 40, 40, 4); g.fill(); g.globalAlpha = 1; for (let k = 0; k < 4; k++) { line(g, [[cx + 16 + k * 19, y - 44], [cx + 16 + k * 19, y - 54]], INK3, 3); line(g, [[cx + 16 + k * 19, y + 44], [cx + 16 + k * 19, y + 54]], INK3, 3); }
    for (let i = 0; i < 4; i++) { const x = cx + 98 + ((i * gap + t * v * gap) % (4 * gap)); if (x < W - 40) { g.globalAlpha = 1 - (x - cx - 98) / 260; g.strokeStyle = "#ffe600"; g.lineWidth = 3; g.strokeRect(x, y - 18, 16, 36); g.globalAlpha = 1; } }
  };
  lane(150, "YOLO11 nano, in three pieces", 97.8, INK2); lane(380, "YOLOv8 nano, in one piece", 319.3, SEA); say(g, "shown 20 times slower", 0, H - 8, INK3, sans(14, 500));
}, "Pictures flow through the chip: 98 a second with one network, 319 with the other");

// Its own speed: the floor passes under the hull; points on the joints of the tiles become arrows, and arrows metres.
const speed = () => stage(900, 520, (g, t, W, H) => {
  const v = 0.55 + 0.35 * Math.sin(t * 0.5), way = 0.55 * t - 0.7 * Math.cos(t * 0.5), px = 150, h0 = 26, off = ((way % 1) + 1) % 1; g.save(); g.beginPath(); g.roundRect(0, 0, W, 420, 8); g.clip(); const f = g.createLinearGradient(0, 0, 0, 420); f.addColorStop(0, "#7f98a6"); f.addColorStop(1, "#4b6272"); g.fillStyle = f; g.fillRect(0, 0, W, 420);
  g.fillStyle = "#17233fcc"; g.fillRect(((-way * px) % 1500 + 1500) % 1500 - 300, 0, 150, 420);
  for (let x = -off * px; x < W + px; x += px) line(g, [[x, 0], [x, 420]], "#26343f", 5); for (let y = h0; y < 420; y += px) line(g, [[0, y], [W, y]], "#26343f", 5);
  for (let i = 0; i < 4; i++) { g.strokeStyle = "#ffffff30"; g.lineWidth = 7; g.beginPath(); for (let x = 0; x <= W; x += 24) { const y = 60 + i * 110 + 26 * Math.sin(x / 70 + t * 1.6 + i * 2) + 12 * Math.sin(x / 31 - t * 2.1); x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
  for (let x = -off * px + px * 0.5; x < W; x += px / 2) for (let y = h0; y < 420; y += px / 2) { const L = v * 62; if (x < L) continue; line(g, [[x, y], [x - L, y]], RED, 4); g.fillStyle = "#fff"; g.beginPath(); g.arc(x, y, 5.5, 0, 7); g.fill(); g.fillStyle = RED; g.beginPath(); g.moveTo(x - L - 9, y); g.lineTo(x - L + 5, y - 7); g.lineTo(x - L + 5, y + 7); g.fill(); }
  g.restore(); say(g, "the floor, seen from below the hull", 0, 452, INK3, sans(15, 500)); say(g, `${(v * 0.5).toFixed(2)} m/s`, W, 470, INK, mono(34, true), "right"); g.fillStyle = RULE; g.fillRect(0, 480, 600, 8); g.fillStyle = RED; g.fillRect(0, 480, 600 * (v / 0.95), 8);
}, "Tiles pass under the bottom camera; every point that moves is an arrow, and the arrows are the hull's speed");

// A whole final, as it was swum in the simulator on 27 December (arena 101, no radio, no dropper, a map as seen from the deck): the true track, and the points as they came.
let data = null; const theData = async () => (data ||= await (await fetch(file("/scenes.json"))).json());
function final() {
  let f = null; theData().then((d) => { f = d.final; });
  return stage(1200, 640, (g, t, W, H) => {
    if (!f) return; const pad = 26, k = (W - 2 * pad) / (f.east[1] - f.east[0]), X = (e) => pad + (e - f.east[0]) * k, Y = (n) => H - 62 - (n - f.north[0]) * k * 0.88, all = f.path.length * f.every, run = 34, u = Math.min(1, (t % (run + 5)) / run) * all, i = Math.min(f.path.length - 1, Math.floor(u / f.every));
    const sea = g.createRadialGradient(W * 0.6, H * 0.35, 60, W * 0.6, H * 0.4, W * 0.75); sea.addColorStop(0, "#0040c4"); sea.addColorStop(1, "#000d30"); g.fillStyle = sea; g.beginPath(); g.roundRect(0, 0, W, H, 10); g.fill();
    g.save(); g.beginPath(); g.roundRect(0, 0, W, H, 10); g.clip(); for (let e = Math.ceil(f.east[0]); e < f.east[1]; e += 2.5) line(g, [[X(e), 0], [X(e), H]], "#ffffff0b", 1.5); for (let n = 0; n < 26; n += 2.5) line(g, [[0, Y(n)], [W, Y(n)]], "#ffffff0b", 1.5);
    for (const p of f.props) { const [n, e] = p.at, x = X(e), y = Y(n), hue = /red/.test(p.name) ? RED : /yellow/.test(p.name) ? "#ffd23f" : /blue/.test(p.name) ? "#6ea0ff" : AMBER;
      if (p.kind === "gate") { line(g, [[x - 0.75 * k, y], [x + 0.75 * k, y]], INK, 3); for (const q of [-0.75, 0.75]) { g.fillStyle = q < 0 ? RED : "#35d07f"; g.beginPath(); g.arc(x + q * k, y, 6, 0, 7); g.fill(); } } else if (p.kind === "mat") { g.fillStyle = "#1f8f4e55"; g.fillRect(x - 4 * k, y - k * 0.88, 8 * k, 2 * k * 0.88); }
      else if (p.kind === "drum") { g.strokeStyle = "#ffffff99"; g.lineWidth = 2.5; g.beginPath(); g.arc(x, y, 0.3 * k + 2, 0, 7); g.stroke(); } else if (p.kind === "surfacing_square") { g.strokeStyle = AMBER; g.lineWidth = 3; g.setLineDash([9, 7]); g.strokeRect(x - 0.8 * k, y - 0.8 * k, 1.6 * k, 1.6 * k); g.setLineDash([]); } else if (p.kind === "flare" || p.kind === "sleeve") { g.fillStyle = hue; g.shadowColor = hue; g.shadowBlur = 16; g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); g.shadowBlur = 0; } }
    const pts = f.path.slice(0, i + 1).map(([n, e]) => [X(e), Y(n)]); g.shadowColor = SEA; g.shadowBlur = 12; line(g, pts, "#9dbbff", 3.5); g.shadowBlur = 0;
    const [n, e, , yaw] = f.path[i], x = X(e), y = Y(n), a = (yaw * Math.PI) / 180; g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = "#fff"; g.beginPath(); g.moveTo(0, -20); g.quadraticCurveTo(9, -8, 7, 16); g.lineTo(-7, 16); g.quadraticCurveTo(-9, -8, 0, -20); g.fill(); g.fillStyle = RED; g.fillRect(-7, 6, 14, 5); g.restore();
    let sum = 0; f.events.forEach(([at, words, pts_], j) => { if (u < at) return; sum += pts_; const age = u - at, near = f.path[Math.min(f.path.length - 1, Math.floor(at / f.every))]; if (words !== "in the right order" && words !== "time left") { const lift = Math.min(1, age / 9), ex = X(near[1]), ey = Y(near[0]); g.globalAlpha = Math.max(0.0, 1 - Math.max(0, age - 22) / 10); say(g, `+${pts_}`, ex + 16, ey - 14 - 16 * lift, "#fff", mono(24, true)); say(g, words, ex + 16 + 14.4 * String(pts_).length + 24, ey - 15 - 16 * lift, "#dbe6ff", sans(16)); g.globalAlpha = 1; } });
    g.restore(); g.fillStyle = "#000a"; g.beginPath(); g.roundRect(18, 18, 196, 96, 8); g.fill(); say(g, sum.toFixed(sum % 1 ? 1 : 0), 34, 72, "#fff", mono(44, true)); say(g, "points", 36, 98, INK2, sans(15, 500)); say(g, `${Math.floor(u / 60)}:${String(Math.floor(u % 60)).padStart(2, "0")}`, 196, 98, INK2, mono(15), "right");
    say(g, "start", X(0) + 14, Y(0) + 6, INK2, sans(15, 500)); say(g, "5 m", W - 40, H - 20, INK2, sans(14, 500), "right"); line(g, [[W - 34 - 5 * k, H - 12], [W - 34, H - 12]], INK2, 2);
  }, "A whole simulated final from above, with nothing Arati does not have: the gate, two of three flares, and up: 77.6 points", { rest: 33 });
}

// The board: the depth as the hull really held it on its first swim without a cable, a second a step.
function board() {
  let d = null; theData().then((x) => { d = x.depth.below; });
  return stage(900, 520, (g, t, W, H) => {
    if (!d) return; const L = 74, X = (i) => L + (i / (d.length - 1)) * (W - L - 14), Y = (m) => 60 + m * 1050, u = Math.min(d.length - 1, (t % (d.length / 6 + 2.5)) * 6); const sea = g.createLinearGradient(0, Y(0), 0, H); sea.addColorStop(0, "#0044c8"); sea.addColorStop(1, "#000b2a"); g.fillStyle = sea; g.fillRect(L, Y(0), W - L, H - Y(0) - 40);
    g.strokeStyle = "#9dbbff"; g.lineWidth = 3; g.beginPath(); for (let x = L; x <= W; x += 10) g.lineTo(x, Y(0) + 4 * Math.sin(x / 34 + t * 2) + 2 * Math.sin(x / 13 - t * 3)); g.stroke(); g.fillStyle = "#ffffff16"; g.fillRect(L, Y(0.2) - 0.027 * 1050, W - L, 0.054 * 1050); line(g, [[L, Y(0.2)], [W, Y(0.2)]], "#ffffff55", 1.5, [6, 7]);
    for (const m of [0, 0.1, 0.2, 0.3, 0.4]) say(g, `${m.toFixed(1)} m`, L - 12, Y(m) + 6, m === 0.2 ? INK : INK3, mono(15), "right"); const upto = d.slice(0, Math.floor(u) + 1).map((m, i) => [X(i), Y(m)]); const last = Math.floor(u), next = Math.min(last + 1, d.length - 1), q = u - last, tipp = [X(last) + (X(next) - X(last)) * q, Y(d[last] + (d[next] - d[last]) * q)]; g.shadowColor = RED; g.shadowBlur = 14; line(g, [...upto, tipp], RED, 4); g.shadowBlur = 0; g.fillStyle = "#fff"; g.beginPath(); g.arc(...tipp, 6, 0, 7); g.fill();
    say(g, "asked: 0.2 m", W - 14, Y(0.2) - 36, INK2, sans(15, 500), "right"); say(g, `${Math.floor(u)} s`, tipp[0], H - 14, INK2, mono(15), "center");
  }, "The depth of the hull over 43 seconds on 15 December 2026, held at 0.2 m within a few centimetres", { rest: 7 });
}

// Thrusters: two propellers told to start at once. As sold it takes 1.13 s in one try of ten; set by us, 0.30.
const push = () => stage(900, 520, (g, t, W, H) => {
  const T = 3.2, u = t % T; [["as it is sold", 1.13, INK2], ["set by us", 0.3, RED]].forEach(([words, start, ink], j) => {
    const cx = 235 + j * 430, cy = 210, R = 150, v = ease((u - start * 0.55) / (start * 0.45)), turns = u > start * 0.55 ? (u - start * 0.55) * 9 * v : 0; g.strokeStyle = RULE; g.lineWidth = 16; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.stroke(); g.strokeStyle = ink; g.lineWidth = 16; g.beginPath(); g.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * v); if (v > 0) g.stroke();
    g.save(); g.translate(cx, cy); g.rotate(turns); for (let b = 0; b < 3; b++) { g.rotate((2 * Math.PI) / 3); g.fillStyle = v > 0.5 ? "#c9d3e4" : "#8c98ad"; g.beginPath(); g.moveTo(8, -8); g.bezierCurveTo(48, -64, 108, -58, 126, -18); g.bezierCurveTo(106, 6, 48, 10, 8, 8); g.fill(); } g.restore(); g.fillStyle = "#0c1119"; g.beginPath(); g.arc(cx, cy, 24, 0, 7); g.fill(); g.strokeStyle = INK2; g.lineWidth = 3; g.stroke();
    const shown = Math.min(u, start); say(g, `${shown.toFixed(2)} s`, cx, 432, u >= start ? INK : INK2, mono(38, true), "center"); say(g, words, cx, 468, INK2, sans(17, 500), "center"); }); line(g, [[0, 512], [W * (u / T), 512]], RULE, 4);
}, "Two propellers start: 1.13 seconds as sold, 0.30 with our setting");

// The wire: what the computer had to write each second to keep the hull still.
const wire = () => stage(900, 520, (g, t, W, H) => {
  [["then", 80, "a bought controller, steered over the wire", INK2], ["now", 2, "our own board holds itself", RED]].forEach(([when, rate, words, ink], j) => { const y = 150 + j * 220; say(g, when, 0, y - 66, INK, sans(22)); say(g, words, 0, y - 40, INK3, sans(15, 500)); say(g, String(rate), W, y - 46, ink, mono(46, true), "right"); line(g, [[0, y + 14], [W, y + 14]], RULE, 3); const span = 4, off = (t * 0.6) % (1 / rate); for (let k = 0; k <= span * rate; k++) { const x = W - ((k / rate - off + 1 / rate) / span) * W; if (x < 0) break; line(g, [[x, y - 14], [x, y + 42]], ink, rate > 10 ? 2 : 5); } }); say(g, "writes a second, four seconds shown", 0, H - 14, INK3, sans(14, 500));
}, "80 writes a second then, 2 now");

export const SCENES = { light, eyes, hold, chip, speed, place: final, mission: final, board, push, link: wire };

