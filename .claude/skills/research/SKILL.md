---
name: research
description: Wide and deep research by default - at least 20 searches over code, papers, winning teams, official documents and communities, read in full, judged against our own measurements, with something built or measured out of it. Use whenever the owner asks to research, find the best way, a breakthrough or the state of the art, and by yourself whenever our own way failed twice or a design is about to be chosen.
---

# Research, wide and deep by default

The owner had to name a number of searches 54 times and a list of places again and again. This is the default now. It does not wait to be asked.

## When
Asked for in any words; or our own way failed twice; or a design with more than one real candidate is about to be chosen; or a number we ship rests on a guess.
Not for a syntax question or a bug that a test shows: fix those.

## Before searching
1. Write the question in one line, and what result would change what we do.
2. Look at home first: `python3 galena/ledger.py`, `.claude/context/sota/`, BUGS.md, the memory folder. What was tried and failed is there.

## The search
At least **20 searches**, 30 and more when it decides how we compete, over **all five places**:

| place | where |
|---|---|
| `github` | GitHub and GitLab code and issues, Hugging Face, Roboflow Universe |
| `papers` | arXiv, IEEE, OpenAlex, Semantic Scholar; follow citations back and forward |
| `teams` | SAUVC and RoboSub winners and rivals: Bumblebee (NUS), Mecatron (NTU), Duke, Cornell CUAUV, SDSU Mechatronics, Caltech, NCTU, BengalSub and who won lately: design reports, repositories, films, talks. Also winners of neighbouring contests (drones, RoboCup, MBZIRC) |
| `docs` | data sheets, official documentation, standards |
| `community` | ROS Discourse, the Blue Robotics forum and those of other vehicles, Reddit, blogs, videos |

Ask the same thing in different words: the field's term, the plain word, the failure ("drifts when ..."), the name of a rival method. Send several searches at once.
Open what looks good and read it **in full**, not the snippet; read the code, not its README.

## The note
`.agent/research/ask-N-what.md` (kept on this machine; `asks.py sort N --research FILE` counts it):

```
# The question
- github: "the words searched" -> what was opened, in a few words
- papers: ...                      (one line a search, 20 or more, every place)
## What is out there
the three to six best candidates: how each works, what it needs, its own numbers and on what, who uses it, link and date
## Against ours
what we measured (ledger numbers), where each would be better or worse for us, and why the others are rejected
## What came of it
what was built, measured or proposed, with its ledger entry, pull request or task. Something always comes of it: at the least a tried entry that says no.
```

Findings worth keeping for good go into `.claude/context/sota/`. Links in every claim. A paper's number is its own, not ours, until we have measured it.
