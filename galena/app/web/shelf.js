// Every model there is, under a name made of what it finds, and what each learnt that from (galena/card.py counts it).
import { $, S, ask, num, pct, count, fin, INK, hinted, seg, tiles, legend, bars, propInk } from "./kit.js";
import { head } from "./app.js";

const words = (p) => p.replace(/_/g, " ").replace("flare orange", "orange flare");
const chip = (p, on, onclick) => $(onclick ? "button" : "span", { class: `prop${on ? " on" : ""}`, style: `--k:${propInk(p)}`, onclick, "aria-pressed": onclick ? String(!!on) : null }, $("i"), words(p));
const NET = { yolov8n: "YOLOv8 nano", yolov8s: "YOLOv8 small", yolo11n: "YOLO11 nano", yolo11s: "YOLO11 small", yolo26n: "YOLO26 nano", yolo26s: "YOLO26 small", yolo12n: "YOLO12 nano" };
const net = (n) => NET[n] || n || "network not recorded";
const day = (d) => (d ? new Date(`${d}T12:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "--");
const water = (w) => (w ? `rgb(${w.rgb.join(",")})` : null);

// The water it learnt in: a strip, each source as wide as its share of the pictures, in the colour measured in it.
function strip(waters, h = 10) {
  const all = waters.reduce((s, w) => s + w.n, 0); let x = 0;
  if (!all) return "";
  return S("svg", { viewBox: `0 0 1000 ${h}`, preserveAspectRatio: "none", style: `width:100%;height:${h}px;display:block;border-radius:2px`, role: "img", "aria-label": "the colours of the water it learnt in" },
    waters.map((w) => { const wide = (1000 * w.n) / all, r = S("rect", { x, y: 0, width: Math.max(0.5, wide - 1), height: h, fill: `rgb(${w.rgb.join(",")})`, ...hinted(() => [$("b", {}, w.name), $("div", { class: "note" }, `${count(w.n)} pictures, contrast ${num(w.contrast, 2)}`)]) }); x += wide; return r; }));
}

export async function shelf(box, { alive, query, keep, go }) {
  if (query().id) return one(box, { alive, query, go });
  const d = await ask("cards"); if (!alive()) return;
  const want = { prop: query().prop || "", whose: query().whose || "", find: query().find || "" }, list = $("div"), pickers = $("div");
  const all = d.cards, kinds = {};
  all.forEach((c) => c.props.forEach((p) => { kinds[p] = (kinds[p] || 0) + 1; }));
  const often = Object.keys(kinds).sort((a, b) => kinds[b] - kinds[a]).slice(0, 14), ship = all.filter((c) => c.whose === "on the vehicle");
  box.append(...head("Models", "Every model there is, since 2023. A name says what it finds, with which network, from which day. Open one to see what it learnt from."),
    all.length ? "" : $("p", { class: "note" }, "No cards yet: galena/card.py makes them."),
    tiles(["models", all.length], ["on the vehicle", ship.length], ["with their pictures counted", all.filter((c) => fin(c.pictures)).length], ["that sat the exam", all.filter((c) => c.score).length]),
    $("h2", {}, "On the vehicle"), $("p", { class: "sub" }, "The first is the one the missions ask for."),
    $("div", { class: "grid", style: "--min:360px" }, ship.map((c) => $("a", { class: `card pick${c.asked ? " on" : ""}`, href: `/models?id=${c.id}`, onclick: (e) => { e.preventDefault(); go("models", { id: c.id }); } },
      $("div", { class: "row", style: "gap:6px" }, c.props.map((p) => chip(p))),
      $("div", { style: "margin:12px 0 10px" }, $("b", {}, net(c.net)), $("span", { class: "soft" }, `, ${day(c.date)}`), $("div", { class: "note num" }, c.run)),
      strip(c.waters), $("div", { class: "row", style: "justify-content:space-between;margin-top:10px" }, $("span", { class: "soft" }, fin(c.pictures) ? `${count(c.pictures)} pictures` : "its pictures are not here"), $("span", { class: "num" }, c.score ? `${num(c.score.ap, 3)} AP` : ""))))),
    $("h2", {}, "All of them"), pickers, list);
  const draw = () => {
    pickers.replaceChildren($("div", { class: "row bar", style: "gap:6px" }, often.map((p) => chip(p, want.prop === p, () => { want.prop = want.prop === p ? "" : p; keep(want); draw(); }))),
      $("div", { class: "row", style: "margin-bottom:14px" }, seg([["", "Everyone's"], ["on the vehicle", "On the vehicle"], ["trained here", "Trained here"], ["an earlier trial", "Earlier trials"], ["the library", "The library"], ["another team's", "Other teams'"]], want.whose, (v) => { want.whose = v; keep(want); draw(); }),
        $("input", { placeholder: "part of a name", value: want.find, "aria-label": "find", oninput: (e) => { want.find = e.target.value.toLowerCase(); keep(want); rows(); } })));
    rows();
  };
  const rows = () => {
    const got = all.filter((c) => (!want.prop || c.props.includes(want.prop)) && (!want.whose || c.whose === want.whose) && (!want.find || `${c.slug} ${c.run} ${c.from}`.toLowerCase().includes(want.find)));
    list.replaceChildren($("div", { class: "card scroll" }, $("table", {}, $("thead", {}, $("tr", {}, ["finds", "network", "day", "passes", "pictures", "learnt from", "exam"].map((h, i) => $("th", { class: [3, 4, 6].includes(i) ? "num" : "" }, h)))), $("tbody", {}, got.map((c) => $("tr", { class: "pick", tabindex: 0, onclick: () => go("models", { id: c.id }), onkeydown: (e) => { if (e.key === "Enter") go("models", { id: c.id }); } },
      $("td", {}, $("b", {}, c.words), $("div", { class: "note num" }, `${c.run}${c.also ? `, and ${c.also} the same` : ""}`)), $("td", { class: "soft" }, net(c.net)), $("td", { class: "soft", style: "white-space:nowrap" }, day(c.date)), $("td", { class: "num" }, c.passes ?? "--"), $("td", { class: "num" }, fin(c.pictures) ? count(c.pictures) : "--"),
      $("td", { class: "soft", style: "min-width:150px" }, c.from || "--", c.waters.length ? $("div", { style: "margin-top:5px" }, strip(c.waters, 5)) : ""), $("td", { class: "num" }, c.score ? num(c.score.ap, 3) : "--")))))), got.length ? "" : $("p", { class: "note" }, "None finds that."));
  };
  draw();
}

async function one(box, { alive, query, go }) {
  const c = await ask("card", { id: query().id }); if (!alive()) return;
  const l = c.learnt || {}, props = Object.entries(l.props || {}).sort((a, b) => b[1].boxes - a[1].boxes), real = fin(l.pictures) ? l.pictures - (l.drawn || 0) : null;
  document.title = `${c.words} \u00b7 Galena`;
  const theirs = l.boxes - (l.by_model || 0) - (l.exact || 0);
  box.append($("p", { style: "margin:0 0 10px" }, $("a", { class: "soft", href: "/models", onclick: (e) => { e.preventDefault(); go("models"); } }, "\u2190 all models")),
    $("h1", {}, c.words[0].toUpperCase() + c.words.slice(1)), $("p", { class: "lead" }, `${net(c.net)}, ${day(c.date)}. `, $("span", { class: "num" }, c.slug)),
    tiles(["pictures", fin(l.pictures) ? count(l.pictures) : "--"], fin(real) && l.kind === "ours" ? ["from a real camera", pct(real / l.pictures)] : null, ["boxes", l.boxes ? count(l.boxes) : "--"], ["passes", c.passes ?? "--"], ["on the exam", c.score ? num(c.score.ap, 3) : "--", c.score ? "AP" : ""], ["its weight", num(c.mb, 1), "MB"]),
    l.kind === "gone" ? $("p", { class: "card" }, "The pictures it learnt from are not on these computers under the path it names, so nothing is counted: ", $("span", { class: "num soft" }, l.said)) : "",
    $("div", { class: "grid", style: "--min:420px" },
      props.length ? $("div", { class: "card" }, $("div", { class: "lab" }, "boxes of each prop"), bars(props.map(([p, v]) => ({ name: words(p), v: v.boxes, more: fin(v.pictures) ? `in ${count(v.pictures)} pictures` : "" })), { fmt: (v) => count(v), left: 150, w: 520 }),
        props.some(([, v]) => fin(v.pictures)) ? $("table", { style: "margin-top:10px" }, $("thead", {}, $("tr", {}, ["prop", "pictures with it", "boxes"].map((h, i) => $("th", { class: i ? "num" : "" }, h)))), $("tbody", {}, props.map(([p, v]) => $("tr", {}, $("td", {}, words(p)), $("td", { class: "num" }, fin(v.pictures) ? count(v.pictures) : "--"), $("td", { class: "num" }, count(v.boxes)))))) : "") : "",
      l.boxes && l.kind === "ours" ? $("div", { class: "card" }, $("div", { class: "lab" }, "who made the boxes"), bars([{ name: "who published them", v: theirs, more: "by hand or not, they do not say" }, { name: "a model of ours", v: l.by_model, ink: INK[1], more: "props a set had left unmarked, found by fill.py" }, { name: "the simulator, exact", v: l.exact, ink: INK[2] }], { fmt: (v) => count(v), left: 180, w: 520 }), $("p", { class: "note" }, "A public set seldom says whether a person or a program drew its boxes. It is not guessed here.")) : "",
      $("div", { class: "card" }, $("div", { class: "lab" }, "how it was made"), $("dl", { class: "kv", style: "margin:12px 0 0" }, [["called", c.run], ["began as", c.began], ["picture size", c.size && `${c.size} px`], ["its classes", c.classes.join(", ")], ["set", l.name], ["learnt from, watched on", l.halves ? `${count(l.halves.train)}, ${count(l.halves.val)}` : null], ["kept above", c.conf], ["files", c.files.join(", ")], ["library", c.library && `Ultralytics ${c.library}`], ["stands at", c.at]].filter(([, v]) => v).map(([k, v]) => [$("dt", {}, k), $("dd", {}, String(v))])))),
    ...((l.sources || []).length > 1 ? [$("h2", {}, `The ${l.sources.length} places its pictures come from`), $("p", { class: "sub" }, "The colour is the water's, measured in the pictures; contrast is how much of it is left there: murky water has little. What is not known is left open."),
      $("div", { style: "margin-bottom:12px" }, strip(l.sources.filter((s) => s.water).map((s) => ({ name: s.name, n: s.pictures, ...s.water })), 16)),
      $("div", { class: "card scroll" }, $("table", {}, $("thead", {}, $("tr", {}, ["", "set", "where", "taken by", "pictures", "props", "boxes by a model", "contrast"].map((h, i) => $("th", { class: [4, 6, 7].includes(i) ? "num" : "" }, h)))), $("tbody", {}, l.sources.map((s) => $("tr", {},
        $("td", {}, $("i", { style: `display:block;width:22px;height:22px;border-radius:2px;background:${water(s.water) || "var(--d3)"}` })), $("td", {}, $("b", {}, s.name.replace(/_/g, " ")), $("div", { class: "note" }, (s.from_ || "").split("/").pop().replace(/__/g, " / "))), $("td", { class: "soft" }, s.where || "--"),
        $("td", { class: "soft" }, s.drawn === true ? "drawn, no camera" : s.drawn ? "mostly drawn" : "a camera"), $("td", { class: "num" }, count(s.pictures)), $("td", { class: "soft" }, Object.entries(s.props).sort((a, b) => b[1][1] - a[1][1]).map(([p, v]) => `${words(p)} ${count(v[1])}`).join(", ") || "none"), $("td", { class: "num" }, s.by_model ? count(s.by_model) : "--"), $("td", { class: "num" }, s.water ? num(s.water.contrast, 2) : "--"))))))] : []));
}
