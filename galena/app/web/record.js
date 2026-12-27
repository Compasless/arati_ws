// The ledger's own writing as a page, and the way of a network to the chip.
import { $, ask, src, BOOK, PUBLIC, to } from "./kit.js";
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
  return $("a", { href: PUBLIC ? BOOK + parts.join("/") : to("ledger", { doc: parts.join("/") }) }, inline(words));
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
export async function guide(box, { alive, query, go }) {
  const h = await ask("hailo"); if (!alive()) return;
  // Opened from a model's page, the commands carry that model's name in place of NAME: the way from this model to the chip.
  const model = query().model || "", runOf = (r) => (model ? r.replace(/NAME/g, model) : r);
  const from = (s) => (s.bar || s.doc ? src(s.bar || s.doc) : "");
  box.append(...head("From YOLO to the Hailo-8", "Every step from a trained network to boxes on the vehicle, with the command, what it was worth, and the trap that cost us time. The chip is new under water: little of this was written down anywhere."),
    ...(model ? [$("p", { class: "note" }, `For ${model}: the commands below have its name in place of NAME. Each one is run from the repository root, on the machine it names.`), $("p", {}, $("a", { href: "/chain", onclick: (e) => { e.preventDefault(); go("chain"); } }, "What the chip measured, and what it costs \u2192"))] : []),
    ...h.steps.map((s, i) => $("section", { class: "step" }, $("span", { class: "num" }, String(i + 1).padStart(2, "0")), $("div", {}, $("b", {}, s.name), s.gain ? $("span", { class: "num soft", style: "margin-left:14px;font-size:13px" }, s.gain) : "", $("p", {}, s.does), s.run ? $("pre", { tabindex: 0 }, runOf(s.run)) : "", s.trap ? $("p", {}, $("span", { style: "color:var(--amber)" }, "Trap. "), s.trap) : "", from(s)))),
    $("h2", { style: "margin-top:34px" }, "While it runs"), $("p", { class: "sub" }, "What the detector does with the chip in the water, and what each habit was worth."),
    $("div", { class: "card scroll", style: "max-width:1300px" }, $("table", {}, $("thead", {}, $("tr", {}, ["", "worth", "why", ""].map((x) => $("th", {}, x)))), $("tbody", {}, h.running.map((r) => $("tr", {}, $("td", { style: "min-width:190px" }, $("b", {}, r.name)), $("td", { class: "num", style: "text-align:left;min-width:200px" }, r.gain), $("td", { class: "soft" }, r.does), $("td", {}, from(r))))))),
    $("h2", {}, "The whole story"), $("p", { class: "sub" }, "The documents behind this page, as they stand in the repository."), $("div", { class: "row" }, h.documents.map((d) => src(d))));
}
