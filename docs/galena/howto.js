// How to use Galena: what each page is for, and the ten things somebody really wants. Plain words, one step a line.
import { $, PUBLIC } from "./kit.js";
import { head } from "./app.js";

const PAGES_HELP = [
  ["Overview", "Where Arati is, in the order a run uses it. Start here."],
  ["The ledger", "Every measured number, with its entry. Search any word."],
  ["Firmware", "What each revision of the board's firmware taught it."],
  ["Defects", "What was wrong in the code, and what put it right."],
  ["What it sees", "The vehicle's model: how far it sees each prop, and how often it makes one up."],
  ["Any film", "Any film of the library through a model, and a set of its different moments."],
  ["Holding on", "The lock and the trackers: what each rung holds for how long."],
  ["The chip", "The Hailo-8: rates, what 8 bits cost, whether it fits."],
  ["Pictures", "Every set of pictures, and the bench where boxes are put right. Also the jobs."],
  ["Training", "Start, follow and stop a training. Compare runs side by side."],
  ["Models", "One card per model: its props, its water, its exam result."],
  ["The exam", "Real pools no model learnt from, picture by picture: what was missed, what was made up."],
  ["YOLO to Hailo", "Every step from a trained model to the chip, with its command and its trap."],
];

const TASKS = [
  ["See how a model does", ["Models: open its card. Each prop has a row; lit cells are how far it is seen, a metre a cell.", "The exam: pick the model in the first list, then Missed or Made up."]],
  ["Compare two models", ["Models: the same prop, two cards, the same exam. Only models judged on the same exam compare.", "Training: tick up to four runs, the curves lie over each other. The exam decides, not the curve."]],
  ["Find the pictures it gets wrong", ["The exam: choose Missed (a prop it did not see), or Made up (a box with nothing under it).", "Narrow by prop, by how far, or by pool. Press a picture to ask any model about it."]],
  ["Label a film", ["Any film: choose the film and a model, then Look at it. Wait for it to finish.", "Then Make pictures of it. The set appears in Pictures with the model's boxes as proposals."]],
  ["Give a labelling job to a person, and check it", ["Pictures: open the set. Type your name at the top, then a person's name under jobs, then Give this set.", "Another person opens the job and presses I checked it. The same person cannot check their own work."]],
  ["Start and follow a training", ["Training: Train a model. Choose the recipe and the pictures, give it a name, and write your name in You are.", "Follow the curve. To stop, press Stop twice. The last weights stay."]],
  ["Check a set, as a second person", ["Pictures: type your name in you are, open the set and press Check this set.", "Every picture is in a strip with its boxes: arrows move, o is right, w is wrong. Each verdict is kept with your name."]],
  ["Export a set as a pack", ["Pictures: open the set, type a name for the pack, press Export as a pack.", "The pack is a folder of links, the labels and manifest.csv: who labelled each picture, who checked it, the verdict."]],
  ["Look up a measurement", ["The ledger: type a few words, for example exposure or caustics. Press an entry to read its whole text."]],
  ["Add one", ["In the repository: galena/ledger.py new FRONT 'the sentence'. FRONT is one of light, eyes, hold, chip, speed, place, mission, link, board, push, hull, water, show, method.", "Fill in its header and its text, then run ledger.py --check. A number needs a reference."]],
  ["Run a model on a clip", ["Any film: pick the model and the clip, then Look at it. The boxes come back as the clip is read."]],
  ["See what the chip does", ["The chip: the measured frame rates and what the 8-bit version costs in accuracy. Each number says where it is written down."]],
];

const PROTECTED = [
  "Only this machine, the local network and the owner's Tailscale network get an answer. Anything else is refused before it is read.",
  "Changing something needs the page's own key, which a page from another site cannot read.",
  "Starting a training needs a person's name, and the start is logged under it in who.jsonl.",
  "Every label saved, every job given and every check made is logged with a name. The log is local.",
  "Not protected: a person on the network who is allowed in can still label, start a training that takes the card for hours, or stop one. Deleting is not offered by the app at all.",
];

export async function howto(box) {
  const tile = (src, alt) => $("figure", { style: "margin:0" }, $("img", { src, alt, loading: "lazy", style: "width:100%;height:auto;border:1px solid var(--rule);border-radius:6px" }), $("figcaption", { class: "note", style: "margin-top:6px" }, alt));
  box.append(...head("How to use Galena", "Galena is the place where Arati's measurements and its pictures are kept, and where its detectors are judged. This page says what each page is for."),
    $("h2", {}, "The pages"), $("div", { class: "grid", style: "--min:260px" }, PAGES_HELP.map(([name, what]) => $("div", { class: "card" }, $("b", {}, name), $("p", { class: "soft", style: "margin:6px 0 0" }, what)))),
    $("h2", {}, "Twelve things people want to do"), $("ol", { class: "steps", style: "max-width:80ch;line-height:1.6" }, TASKS.map(([task, steps]) => $("li", { style: "margin-bottom:14px" }, $("b", {}, task), $("ul", { class: "soft" }, steps.map((s) => $("li", {}, s)))))),
    $("h2", {}, "What protects it, and what does not"), $("ul", { style: "max-width:80ch;line-height:1.6" }, PROTECTED.map((t) => $("li", {}, t))),
    $("h2", {}, "The pages in pictures"), $("div", { class: "grid", style: "--min:300px" }, tile("guide/overview.png", "Overview: the fronts in the order of a run"), tile("guide/ledger.png", "The ledger: every number with its entry"), tile("guide/models.png", "Models: one card per model"), tile("guide/chip.png", "The chip: what the Hailo-8 does")),
    $("p", { class: "note", style: "margin-top:18px" }, PUBLIC ? "The team's own copy has the labelling bench, jobs, training and the full exam. This copy is the public one." : "Press the page names on the left to go to each one."));
}
