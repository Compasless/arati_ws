// The record: every number that ships, with what measured it, and what was taken back. And the way of a network to the chip.
import { $, ask, seg, src, tiles } from "./kit.js";
import { head } from "./app.js";

// --- the record's own writing, as a page. Nodes only: nothing in a text becomes markup of ours --------------------------------------
function inline(text, at = "") {
  const out = [], re = /`([^`]+)`|\*\*(.+?)\*\*|\*([^*\s][^*]*?)\*|\[([^\]]+)\]\(([^)\s]+)\)/g; let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(text.slice(last, m.index));
    if (m[1]) out.push($("code", {}, m[1])); else if (m[2]) out.push($("b", {}, inline(m[2], at))); else if (m[3]) out.push($("em", {}, inline(m[3], at)));
    else out.push(link(m[4], m[5], at));
    last = re.lastIndex;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}
function link(words, to, at) {
  if (/^https?:/.test(to)) return $("a", { href: to, target: "_blank", rel: "noreferrer" }, inline(words));
  const path = to.split("#")[0]; if (!path.endsWith(".md")) return $("span", {}, inline(words));
  const parts = at.split("/").slice(0, -1); path.split("/").forEach((p) => { if (p === "..") parts.pop(); else if (p !== ".") parts.push(p); });
  return $("a", { href: `/record?doc=${encodeURIComponent(parts.join("/"))}` }, inline(words));
}
const cells = (l) => l.trim().replace(/^\||\|$/g, "").split(/(?<!\\)\|/).map((c) => c.trim().replace(/\\\|/g, "|"));
export function text(md, at = "") {
  const L = md.split("\n"), out = []; let i = 0;
  const starts = (l) => /^(#{1,5} |```|\s*[-*] |\s*\d+\. |> |\||---+$)/.test(l);
  while (i < L.length) {
    const l = L[i];
    if (!l.trim() || /^---+$/.test(l)) { i++; continue; }
    if (l.startsWith("<!--")) { while (i < L.length && !L[i].includes("-->")) i++; i++; continue; }
    if (l.startsWith("```")) { const b = []; i++; while (i < L.length && !L[i].startsWith("```")) b.push(L[i++]); i++; out.push($("pre", { tabindex: 0 }, $("code", {}, b.join("\n")))); continue; }
    const h = /^(#{1,5}) (.*)/.exec(l); if (h) { out.push($(h[1].length < 3 ? "h2" : "h3", {}, inline(h[2], at))); i++; continue; }
    if (l.trim().startsWith("|")) { const rows = []; while (i < L.length && L[i].trim().startsWith("|")) rows.push(cells(L[i++]));
      const body = rows.filter((r, k) => k && !r.every((c) => /^:?-*:?$/.test(c))); out.push($("div", { class: "scroll" }, $("table", {}, $("thead", {}, $("tr", {}, rows[0].map((c) => $("th", {}, inline(c, at))))), $("tbody", {}, body.map((r) => $("tr", {}, r.map((c) => $("td", {}, inline(c, at))))))))); continue; }
    if (l.startsWith(">")) { const q = []; while (i < L.length && L[i].startsWith(">")) q.push(L[i++].replace(/^> ?/, "")); out.push($("blockquote", {}, text(q.join("\n"), at))); continue; }
    const li = /^\s*([-*]|\d+\.) /.exec(l);
    if (li) { const items = []; while (i < L.length && L[i].trim()) { const m = /^\s*([-*]|\d+\.) (.*)/.exec(L[i]); if (m) items.push(m[2]); else if (items.length && !L[i].startsWith("```")) items[items.length - 1] += " " + L[i].trim(); else break; i++; }
      out.push($(/\d/.test(li[1]) ? "ol" : "ul", {}, items.map((t) => $("li", {}, inline(t, at))))); continue; }
    const p = [l]; i++; while (i < L.length && L[i].trim() && !starts(L[i])) p.push(L[i++]); out.push($("p", {}, inline(p.join(" "), at)));
  }
  return out;
}
const mood = (s) => (s ? $("span", { class: `state${/taken/.test(s) ? " bad" : ""}` }, s) : "");
const calm = (t) => (t.length > 12 && t === t.toUpperCase() ? t[0] + t.slice(1).toLowerCase() : t);

export async function record(box, { alive, query, keep, go }) {
  const q = query();
  if (q.doc) { const d = await ask("document", { path: q.doc }); if (alive()) box.append($("p", { style: "margin:0 0 14px" }, $("a", { class: "soft", href: "/record", onclick: (e) => { e.preventDefault(); go("record"); } }, "\u2190 the record"), $("span", { class: "note num" }, `   ${d.path}`)), $("div", { class: "text" }, text(d.text, d.path))); return; }
  let d = await ask("record", { find: q.find || "" }); if (!alive()) return;
  const want = { find: q.find || "", about: q.about || "", state: q.state || "", n: q.n || "" }, index = $("nav", { class: "index", "aria-label": "entries" }), read = $("div", { class: "text" }), bar = $("div");
  const key = (e) => String(e.n ?? `x${e.id}`), whole = d.entries.length === d.all ? d.entries : (await ask("record", {})).entries;
  box.append(...head("The record", "Every number Arati ships, what measured it, and under which conditions. What turned out wrong stays, and says so."),
    tiles(["entries", d.all], ["taken back, whole or in part", whole.filter((e) => /taken/.test(e.state)).length], ["measured, not adopted", whole.filter((e) => /not adopted/.test(e.state)).length], ["simulated", whole.filter((e) => e.simulated).length]), bar, $("div", { class: "two" }, index, read));
  let later;
  const controls = () => bar.replaceChildren($("div", { class: "row bar" }, $("input", { placeholder: "any word in it: fine-tune, exposure, 0.45", value: want.find, style: "width:300px", "aria-label": "search the record", oninput: (e) => { want.find = e.target.value; clearTimeout(later); later = setTimeout(async () => { keep({ find: want.find }); d = await ask("record", { find: want.find }); if (alive()) list(); }, 220); } }),
    seg([["", "All"], ...[...new Set(whole.map((e) => e.about))].map((a) => [a, a])], want.about, (v) => { want.about = v; keep({ about: v }); controls(); list(); }),
    seg([["", "Any"], ["taken", "Taken back"], ["not adopted", "Not adopted"]], want.state, (v) => { want.state = v; keep({ state: v }); controls(); list(); })));
  const list = () => {
    const got = d.entries.filter((e) => (!want.about || e.about === want.about) && (!want.state || e.state.includes(want.state))).reverse();
    index.replaceChildren(...got.map((e) => $("a", { href: `/record?n=${key(e)}`, class: key(e) === want.n ? "on" : "", onclick: (ev) => { if (ev.ctrlKey || ev.metaKey) return; ev.preventDefault(); want.n = key(e); keep({ n: want.n }); list(); show(); } }, $("span", { class: "num" }, e.n ?? "\u2013"),
      $("span", {}, calm(e.title), e.near && want.find ? $("div", { class: "note" }, `\u2026${e.near}\u2026`) : "", $("div", { class: "note", style: "margin-top:3px;display:flex;gap:8px;align-items:center" }, e.day || "", mood(e.state))))));
    if (!got.length) index.replaceChildren($("p", { class: "note", style: "padding:0 14px" }, "Nothing in the record has these words."));
    if (!want.n && got.length) { want.n = key(got[0]); show(); list(); }
  };
  const show = async () => { const e = await ask("record", { n: want.n }); if (!alive()) return; read.replaceChildren($("div", { class: "note num", style: "margin-bottom:6px" }, `${e.n ? `section ${e.n}, ` : ""}${e.day || "no date"}${e.simulated ? ", simulated" : ""}`), $("h2", {}, calm(e.title)), e.state ? $("p", {}, mood(e.state)) : "", ...text(e.body, "measured-bars.md")); read.scrollIntoView({ block: "nearest" }); };
  controls(); if (want.n) show(); list();
}

export async function guide(box, { alive }) {
  const h = await ask("hailo"); if (!alive()) return;
  const from = (s) => (s.bar || s.doc ? src(s.bar || s.doc) : "");
  box.append(...head("From YOLO to the Hailo-8", "Every step from a trained network to boxes on the vehicle, with the command, what it was worth, and the trap that cost us time. The chip is new under water: little of this was written down anywhere."),
    ...h.steps.map((s, i) => $("section", { class: "step" }, $("span", { class: "num" }, String(i + 1).padStart(2, "0")), $("div", {}, $("b", {}, s.name), s.gain ? $("span", { class: "num soft", style: "margin-left:14px;font-size:13px" }, s.gain) : "", $("p", {}, s.does), s.run ? $("pre", { tabindex: 0 }, s.run) : "", s.trap ? $("p", {}, $("span", { style: "color:var(--amber)" }, "Trap. "), s.trap) : "", from(s)))),
    $("h2", { style: "margin-top:34px" }, "While it runs"), $("p", { class: "sub" }, "What the detector does with the chip in the water, and what each habit was worth."),
    $("div", { class: "card scroll", style: "max-width:1300px" }, $("table", {}, $("thead", {}, $("tr", {}, ["", "worth", "why", ""].map((x) => $("th", {}, x)))), $("tbody", {}, h.running.map((r) => $("tr", {}, $("td", { style: "min-width:190px" }, $("b", {}, r.name)), $("td", { class: "num", style: "text-align:left;min-width:200px" }, r.gain), $("td", { class: "soft" }, r.does), $("td", {}, from(r))))))),
    $("h2", {}, "The whole story"), $("p", { class: "sub" }, "The documents behind this page, as they stand in the repository."), $("div", { class: "row" }, h.documents.map((d) => src(d))));
}
