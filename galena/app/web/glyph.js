// Galena's drawings: one line weight, one box of 24. A prop looks like itself, so a page can be read before it is read.
import { S } from "./kit.js";

const P = {                                  // [what it is drawn of, what of it is filled]
  gate: ["M5 21V5h14v16M5 9.5h0M3.4 5h17.2"], qual_gate: ["M4 3h16M6 3v13M18 3v13", "M5 8h2v3H5zM17 8h2v3h-2z"], flare: ["M12 7v13M9 21h6", "M12 2.6a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4z"],
  orange_flare: ["M9.5 21V4.5Q12 2.5 14.5 4.5V21M8 21h8", "M9.5 5v15h5V5z"], drum: ["M4.5 8v9c0 1.8 3.4 3 7.5 3s7.5-1.2 7.5-3V8M12 5c4.1 0 7.5 1.3 7.5 3s-3.4 3-7.5 3-7.5-1.3-7.5-3S7.9 5 12 5z"],
  drum_set: ["M2 18h20M3.5 11v5M8 11v5M9.5 11v5M14 11v5M15.5 11v5M20 11v5M3.5 11h4.500M9.5 11h4.500M15.5 11h4.5"], ball: ["M12 6a6 6 0 1 1 0 12 6 6 0 0 1 0-12z", "M10 9.500a1 1 0 1 1 0 2 1 1 0 0 1 0-2zM14 11a1 1 0 1 1 0 2 1 1 0 0 1 0-2zM11 14a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"],
  torpedo: ["M4 4h16v16H4z", "M9 7.500a2 2 0 1 1 0 4 2 2 0 0 1 0-4zM15.5 13a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5z"], bin: ["M3 7h18l-2.5 12h-13zM3 7l2-3h14l2 3"], buoy: ["M12 4a6 6 0 1 1 0 12 6 6 0 0 1 0-12zM12 16v6"],
  shark: ["M2 14q8-6 18-1l2-3v8l-2-3q-9 5-18-1zM10 10.500l3-5 2 5"], sawfish: ["M2 13h6q7-5 14 0-7 5-14 0M3 11v4M5.5 11v4"], octagon: ["M8 3h8l5 5v8l-5 5H8l-5-5V8z"], path: ["M8 21l-1-8 6-4 2-7M13 21l-1-6 6-4 2-7"], pipe: ["M10 3h4v18h-4zM10 7h4M10 17h4"], fire: ["M12 21c-4 0-6-2.6-6-6 0-4 4-5 4-11 4 2 8 6 8 11 0 3.4-2 6-6 6z"], blood: ["M12 3c4 5.5 6 8.5 6 11.500a6 6 0 0 1-12 0C6 11.5 8 8.5 12 3z"], thing: ["M12 4l8 8-8 8-8-8z"],
  eye: ["M2 12q10-13 20 0-10 13-20 0z", "M12 9a3 3 0 1 1 0 6 3 3 0 0 1 0-6z"], learn: ["M3 20l5-8 4 4 8-12M15 4h5v5"], stack: ["M12 3l9 5-9 5-9-5zM3 12l9 5 9-5M3 16l9 5 9-5"], scale: ["M12 4v16M6 20h12M4 8h16M4 8l-2 6h5zM20 8l-3 6h5z"], target: ["M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18zM12 7.500a4.5 4.5 0 1 1 0 9 4.5 4.5 0 0 1 0-9z", "M12 11a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"],
  frame: ["M3 7V3h4M17 3h4v4M21 17v4h-4M7 21H3v-4M8 9h8v6H8z"], film: ["M3 5h18v14H3zM7 5v14M17 5v14M3 9.500h4M3 14.500h4M17 9.500h4M17 14.500h4"], chip: ["M7 7h10v10H7zM9.5 3v4M14.5 3v4M9.5 17v4M14.5 17v4M3 9.500h4M3 14.500h4M17 9.500h4M17 14.500h4"], lock: ["M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3", "M12 14.300a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.400z"], route: ["M6 19a2 2 0 1 1 0-4 2 2 0 0 1 0 4zM18 9a2 2 0 1 1 0-4 2 2 0 0 1 0 4zM8 17h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"], book: ["M4 4h6q2 0 2 2v14q0-2-2-2H4zM20 4h-6q-2 0-2 2v14q0-2 2-2h6z"],
  wave: ["M2 8q2.5-3 5 0t5 0 5 0 5 0M2 14q2.5-3 5 0t5 0 5 0 5 0"], ghost: ["M6 20V10a6 6 0 0 1 12 0v10l-2-2-2 2-2-2-2 2-2-2z", "M9.5 9.500h1.200v2H9.500zM13.3 9.500h1.200v2h-1.200z"], clock: ["M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18zM12 7v5l3.5 2"], hand: ["M7 12V6.500a1.5 1.5 0 0 1 3 0V11M10 10V4.500a1.5 1.5 0 0 1 3 0V11M13 10.500V6a1.5 1.5 0 0 1 3 0v8q0 7-6 7-4 0-6-5l-1.5-3a1.4 1.4 0 0 1 2.5-1.300L7 14"], spark: ["M12 3v5M12 16v5M3 12h5M16 12h5M6 6l3 3M15 15l3 3M18 6l-3 3M9 15l-3 3"], camera: ["M3 8h4l2-3h6l2 3h4v11H3zM12 10a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7z"],
};
const LIKE = [[/qual/, "qual_gate"], [/hole|torpedo|map/, "torpedo"], [/orange_?flare|flare_?orange/, "orange_flare"], [/drum_set|mat$/, "drum_set"], [/gate|post|divider|sleeve/, "gate"], [/flare/, "flare"], [/drum|bucket/, "drum"], [/ball/, "ball"], [/sawfish|swordfish/, "sawfish"], [/shark/, "shark"], [/bin|box|spoon|bottle/, "bin"], [/buoy/, "buoy"], [/octagon|table|sos|repair|rescue|survey/, "octagon"], [/path|marker/, "path"], [/pipe|slalom/, "pipe"], [/fire/, "fire"], [/blood/, "blood"]];
export const shape = (name) => (P[name] ? name : (LIKE.find(([r]) => r.test(String(name).toLowerCase().replace(/ /g, "_"))) || [0, "thing"])[1]);
export function glyph(name, { size = 24, ink = "currentColor", wide = 1.7, title = "" } = {}) {
  const [line, fill] = P[shape(name)];
  return S("svg", { viewBox: "0 0 24 24", width: size, height: size, class: "gl", "aria-hidden": title ? null : "true", role: title ? "img" : null, "aria-label": title || null }, fill ? S("path", { d: fill, fill: ink, stroke: "none" }) : null, S("path", { d: line, fill: "none", stroke: ink, "stroke-width": wide, "stroke-linecap": "round", "stroke-linejoin": "round" }));
}
// The same drawing inside another picture, its middle at x, y.
export function mark(name, x, y, size, ink) {
  const [line, fill] = P[shape(name)], k = size / 24;
  return S("g", { transform: `translate(${x - size / 2} ${y - size / 2}) scale(${k})` }, fill ? S("path", { d: fill, fill: ink }) : null, S("path", { d: line, fill: "none", stroke: ink, "stroke-width": 1.7, "stroke-linecap": "round", "stroke-linejoin": "round" }));
}
