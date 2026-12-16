---
name: zerg-it
description: The umbrella skill. Reads the request, picks the right tier (rage-prompt 1 agent, swarm 5 agents, mega-swarm 15 builders or super-swarm 25 researchers), and can run the full zerg-it ceiling of 50 agents (25 researchers, 15 builders, 10 checkers). Enforces agent counts, file ownership, checkpoints and proof, and merges everything into one final report. Trigger words: zerg it, zerg.
---

# zerg-it (the boss skill, ceiling of 50 agents)

**What the name means.** zerg-it is the name of the whole system. Swarm is 5 agents, and zerg-it is ten times that, so the ceiling for the full run is 50 agents.

## In one sentence
You say what you want, and zerg-it decides whether one agent, a team of five, fifteen builders, twenty-five researchers, or the full fifty should handle it, then brings back one clean answer.

## Tier ladder

| Tier | Who works | Agents | Runs | Edits code? | Use it when |
|---|---|---|---|---|---|
| **rage-prompt** | 1 agent, working alone | **1** | foreground | yes | The task is small, unclear, or touches one file |
| **swarm** | the lead plus 4 helpers | **5** | foreground | yes, each in its own files | One medium job that splits into a few pieces |
| **mega-swarm** | builder agents in 3 crews of 5 | **15** builders (+ lead coordinator) | foreground, live | yes, each in its own files | A big build job with many separate pieces |
| **super-swarm** | research agents in 5 squads of 5 | **25** researchers (+ lead coordinator) | background | no, read only | You need to find out a lot first: references, options, bugs, risks, tests |
| **zerg-it (full)** | researchers, builders and checkers | **50** (+ lead coordinator) | research in background, building live | builders and checkers yes, researchers no | The biggest jobs: research everything, build it, and check it hard |

The counts are ceilings, not targets. Most tools can't run 25 or 50 agents at once. When that happens, keep the same split of roles and run them in waves.

### What the 50 are

| Group | Count | Made up of | Job |
|---|---|---|---|
| **Researchers** | 25 | the super-swarm: 5 squads of 5 | Find out everything first, read only |
| **Builders** | 15 | the mega-swarm: 3 crews of 5 (structure, systems, polish and check) | Build from the research brief, live, each in its own files |
| **Checkers** | 10 | 2 check squads of 5, each with a squad lead and 4 checkers: automated tests, bug hunt on the merged result, review against the brief, user walkthrough, and a final re-check after fixes | Check the merged result and report what fails |
| **Total** | **50** | 25 + 15 + 10 | |

So full zerg-it is the super-swarm plus the mega-swarm plus 10 checkers. The lead agent directs the 50 and is not counted in them.

## Steps

1. **Read the project file and the brief.** Read `PROJECT.md` first if the project has one (template in [templates/PROJECT.md](../../templates/PROJECT.md)). Restate the goal in one line. If something important is missing (what "done" looks like, where the files are), ask one short question. Otherwise carry on.
2. **Pick a tier.**
   - One small or fuzzy task: **rage-prompt** (1 agent).
   - One medium job that splits into a few pieces, or plain "swarm it": **swarm** (5 agents).
   - A big build job: **mega-swarm** (15 builders).
   - "Find out", "compare", "why is this broken", "what do others do", on a big scale: **super-swarm** (25 researchers).
   - Big job that needs research, building and hard checking: **full zerg-it** (50 agents). If it only needs research then building, super-swarm first, then mega-swarm builds from its report.
3. **Checkpoint.** Before any agent edits files, save a checkpoint (a git commit or a copy of the folder) so anything can be rolled back. Check `git status` first; if there are uncommitted changes that aren't yours, ask the user or save a folder copy instead of committing them.
4. **Dispatch** using the tier's own skill file. For full zerg-it, run the three phases below.
5. **Aggregate.** Collect every result into the tier's report format. Throw out duplicates. Flag disagreements instead of picking silently.
6. **Show proof.** Every claim of "done" needs evidence: the command that ran and its output, a test result, a screenshot, or the diff.
7. **Final report** to the user, in plain words:

```text
ZERG-IT REPORT
Goal:        <one line>
Tier used:   rage-prompt (1) | swarm (5) | mega-swarm (15) | super-swarm (25) | zerg-it (50)
Who worked:  <agents and their groups>
What changed:<files, or "nothing, research only">
Proof:       <tests run, output, screenshots>
Open items:  <anything not done or not verified>
Next step:   <one suggestion>
```

## Full zerg-it (50): phases and aggregation

1. **Research phase (25 researchers).** Run super-swarm. Squad leads merge their squads, and the lead merges the 5 squad reports into one research brief.
2. **Build phase (15 builders).** Save a checkpoint. Run mega-swarm from the research brief. Crew leads merge their crews, then the lead merges crews in order: structure, systems, polish and check.
3. **Check phase (10 checkers).** The lead splits the merged result between the 2 check squads: automated tests, a bug hunt, a review against the brief, and a walkthrough as a user. Each failure goes back to the crew that owns the file. One squad re-checks after fixes.
4. **Final report** with proof from the checkers.

```text
ZERG-IT 50 REPORT
Research:   <n>/25 reports in | <key findings>
Build:      <n>/15 builders | <crews and files changed> | <merge order and conflicts>
Check:      <n>/10 checkers | <tests, bugs found, brief review, walkthrough, re-check>
Fixes:      <what went back to which crew>
Proof:      <commands/tests and real results>
Open items: <not done or not verified>
```

## Tips for better results

- **Suggest reference images to the agent.** Show it pictures, screenshots or links of what you want, so it can compare its result to them.
- **Ask the agent for technical terms you don't know.** If you can't describe something, ask the agent what it is called, then use that word.
- **Build the fun part first.** Find the part that makes the thing fun or useful and build that before polish and graphics.
- **A test for every bug fixed.** When a bug is fixed, add a test for it so it can't come back.

## Guardrails
- Never go over the tier counts: 1, 5, 15, 25, 50. More agents is not always faster. Swarming everything can actually slow things down when the work can't be split.
- Two agents never edit the same file at the same time. The lead uses file ownership locks: it keeps a list of which agent or crew owns which file, and tells waiting agents when a file is free. If two agents still conflict, the lead agent arbitrates and records the decision.
- If the machine or the usage limit struggles, drop a tier or run in waves.
- Don't delete anything or publish anything without the user saying so.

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
If the visualizer is in use, the lead can write agent state to `.zerg-it/state.json` (see [visualizer/README.md](../../visualizer/README.md)). This is optional.

## Example (illustrative, not a real session)

**You:** zerg it: I want a to-do list web app with accounts, and I don't know which stack to use.

**zerg-it:**
1. Goal: a to-do app with accounts. Stack unknown, and it's a big job, so full zerg-it.
2. Checkpoint saved.
3. Research (25): super-swarm compares stacks and risks. Result: a small web framework with a simple database.
4. Build (15): mega-swarm crews build pages and layout, data and accounts, and styling with a checklist.
5. Check (10): tests, bug hunt, review against the brief, user walkthrough. One checker finds that logging out doesn't clear the list. Sent back to the systems crew, fixed, re-checked.
6. Report: "Done. Proof: tests pass, walkthrough of sign up, add, log out, log in. Open: password reset not built."
