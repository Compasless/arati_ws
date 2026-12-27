---
name: where
description: Where we are - what the owner asked for and is still open, what is not merged in any repository, what runs on which machine now, what waits for the owner. Use when the owner asks what was done, what is left, what is the status, what lies ahead, or comes back from being away, and before saying that something is finished.
---

# Where we are

Nothing from memory: a context is cut about seven times a day. Read it off the machines, in this order:

1. `python3 .claude/hooks/asks.py`: asks not sorted, and tasks asked for that are open.
2. `python3 tools/ci/landing.py`: every branch and pull request of every repository that is not on main. `.agent/LANDING.md` says what each still needs.
3. What runs now: background tasks, `.agent/HANDOFF.md`, the cards (`nvidia-smi` here and on the other PC), helpers at work.
4. What was merged since the owner last wrote: `git log origin/main --since=...` in each repository.

Then tell the owner, in plain words and in this order: what is new and works (with the number that shows it, and whether simulated, on films or in water);
what was tried and does not work; what is not merged, with the one thing each waits for; what runs and when it ends; what only the owner can do. No row is
"done" without a merged pull request or a ledger entry behind it. If something the owner asked for has no task, say that first and make it.
