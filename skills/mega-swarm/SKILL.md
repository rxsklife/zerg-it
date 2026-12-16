---
name: mega-swarm
description: Tier 3. The lead agent dispatches 15 foreground builder agents that edit code live, each owning its own files, organized in 3 crews of 5 with a crew lead each. Crew leads merge their crews, then the lead merges the crews, runs the checks and shows proof. Trigger words: mega swarm, mega-swarm, mega swarming.
---

# mega-swarm (Tier 3: 15 builders working live)

## In one sentence
Like fifteen builders working on different parts of the same house at once, in three crews of five, while you watch, and then the boss checks that all the parts fit together.

## Dispatch spec

| Item | Value |
|---|---|
| Lead agent (the boss) | 1, coordinates the crew leads, merges, tests. The lead is the coordinator and is not one of the 15 |
| Builder agents | **15**, foreground, live, each editing only its own files |
| Crews | 3 crews of 5. Each crew has 1 crew lead and 4 builders |
| Input | a rage-prompt brief, or a super-swarm research report |
| Output | one merged change plus proof |

### The 3 crews (15 builders)

| Crew | Crew lead | 4 builders | Owns |
|---|---|---|---|
| **A: Structure** | splits the crew's work, merges the crew's output | layout, pages, core modules, shared pieces | main files, e.g. `src/` pages and modules |
| **B: Systems** | splits the crew's work, merges the crew's output | rules, data, math, integrations | logic modules, data files, game rules |
| **C: Polish and check** | splits the crew's work, merges the crew's output | styles, assets, accessibility, tests and the checklist | styles, assets, `tests/` or a checklist file |

15 = 3 crew leads + 12 builders. If a project splits differently, the lead renames the crews but keeps 15 or fewer builders.

## Steps

1. **Checkpoint.** Lead saves a git commit or folder copy before big changes, so the work can be rolled back. Check `git status` first; if there are uncommitted changes that aren't yours, ask the user or save a folder copy instead of committing them.
2. **Split the job** into 3 crew areas, then each crew lead splits its area into up to 4 builder pieces. No two builders share a file. If two crews need the same file, one crew owns it (a file ownership lock), and the waiting crew is told when it is free and re-reads it before starting.
3. **Brief each crew lead**, who briefs its builders, with this card:

```text
MEGA-SWARM CARD
You are:        Crew <A|B|C> <lead|builder n>, <job name>
Goal:           <what your piece must do>
You own:        <files/folders you may edit>
Do not touch:   <files owned by others>
Context:        <the brief, plus anything from the research report>
Done when:      <check that proves your piece works>
Report back:    files changed, what you tested, what failed, what's left
```

4. **Builders build live** in the foreground. Crew leads watch their builders. If a builder stalls, its crew lead gives it a clearer card instead of adding more builders.
5. **Aggregate (the merge).**
   1. Each crew lead collects its 4 builder reports, merges them inside the crew, runs the crew's checks, and sends one crew report up.
   2. The lead reads the 3 crew reports.
   3. The lead merges crews in a fixed order: A (structure), then B (systems), then C (polish and tests), unless a dependency needs a different order.
   4. The lead runs the project's checks on the whole thing.
   5. If something breaks, the lead sends it back to the crew that owns that file. If two crews disagree about shared behavior, the lead decides based on the brief and records the decision.
   6. The lead writes the final report with proof.
6. **Show proof** to the user: what each crew did, what was merged, what was tested, what is still open.

## Aggregation report format

```text
MEGA-SWARM REPORT
Builders:                          <n>/15
Crew A Structure (lead + 4):       <files changed> | <crew checks> | <status>
Crew B Systems   (lead + 4):       <files changed> | <crew checks> | <status>
Crew C Polish    (lead + 4):       <files changed> | <crew checks> | <status>
Merge:                             <order, conflicts, how they were fixed>
Checks:                            <commands/tests and real results>
Open items:                        <not done or not verified>
```

## Guardrails
- Never more than 15 builders.
- No two agents edit the same file.
- Builders don't start side projects. If a builder finds extra work, it lists it under "what's left".
- If the computer or usage limit struggles, drop to swarm (5 agents) or rage-prompt, or run the builders in waves.

## Rules for every task

**Start of session.** Read the project file first (`PROJECT.md`, template in [templates/PROJECT.md](../../templates/PROJECT.md)) so you know the goal, the spec, how to run and check the project, and what was decided before.

**Security**
- Never print, paste, log or commit API keys, passwords, tokens or other secrets in your output.
- Never show secrets in reports, screenshots, diffs or error messages. If a secret shows up, hide it and tell the user.

**Code quality**
- Read the nearby code first and match the existing codebase style (naming, formatting, file layout).
- Before declaring done, run the project's own test and lint checks.
- Don't add new packages or libraries without asking the user.

**Checkpoints**
- Before big changes, commit or snapshot (a git commit or a copy of the folder) so the work can be rolled back.
- Check `git status` first. If there are uncommitted changes that aren't yours, ask the user or save a folder copy instead of committing them.

**Done checklist.** Tick every item before marking a task complete:
- [ ] The requested behavior works, and it was tried
- [ ] Tests pass
- [ ] Style matches the existing code
- [ ] No leftover debug code (console logs, commented-out code, temporary files)
- [ ] The project's own test and lint checks were run
- [ ] Anything not checked is listed as unverified

**If a fix fails.** A worker gets 2 tries on its own, then the manager agent gets 3 tries, then it escalates to the user. Before escalating, roll back to the checkpoint if the files are in a bad state, and say what was tried.

**When agents conflict.** Give each file one owner (a file ownership lock). If two agents want to edit the same file, the second one waits. The owner, or the lead, tells the waiting agent when the file is free, and the waiting agent re-reads it before starting. If two agents still disagree about the same file or behavior, the lead agent arbitrates: it compares both versions against the brief and the checks, keeps the one that passes, and records the decision in the report.

## Optional: visualizer state
If the visualizer is in use, the lead can write the team's state to `.zerg-it/state.json` (see [visualizer/README.md](../../visualizer/README.md)). This is optional.

## Example (illustrative, not a real session)

**You:** mega swarm: build the full site for my cookie shop, with home, menu, cart and contact pages.

**Lead:** checkpoint saved. 15 builders in 3 crews.
- Crew A Structure: home, menu, cart and contact pages, shared header and footer.
- Crew B Systems: cart add and remove, totals, saving the cart, contact form sending, menu data.
- Crew C Polish: colors and fonts, mobile layout, images, accessibility, test checklist.

**Crew reports (made up for the example):**
- A: all pages built, crew checks pass.
- B: cart works, one builder found a missing price on one cookie, used 0 and listed it.
- C: styled, mobile view OK, checklist 11 of 12 passing (price missing).

**Lead merge:** A, then B, then C. Sent the missing price back to Crew B. Re-ran checklist: 12 of 12.

**To you:** "Done. Proof: checklist 12/12, screenshots of desktop and phone view. Open: no checkout page yet."
