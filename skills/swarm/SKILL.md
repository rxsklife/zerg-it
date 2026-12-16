---
name: swarm
description: Tier 2. A team of 5 agents, the lead plus 4 helpers, works on one medium job. Helpers build in their own files, or look things up when the job needs it, then the lead merges, checks and shows proof. Trigger words: swarm, swarm it.
---

# swarm (Tier 2: a team of 5)

## In one sentence
A small team of five, the boss plus four helpers, splits one medium job into a few pieces and puts it back together.

## Dispatch spec

| Item | Value |
|---|---|
| Team size | **5 agents**: the lead plus 4 helpers |
| Runs | foreground |
| Edits code | yes, each helper only in the files it owns; a helper that only looks things up is read only |
| Input | a rage-prompt brief, or the user's request |
| Output | one merged change plus proof |
| Step up | mega-swarm (15 builders) for big build jobs; super-swarm (25 researchers) for big research jobs |

### The 5 agents

| Agent | Default job | Edits code? |
|---|---|---|
| **Lead** | Splits the job, writes the helper cards, merges, runs the checks, writes the report | yes, shared files only |
| **Helper 1: Structure** | The main feature or layout | yes, its own files |
| **Helper 2: Logic** | Rules, data, behavior | yes, its own files |
| **Helper 3: Polish** | Look and feel | yes, its own files |
| **Helper 4: Check or look up** | Writes and runs the test checklist, or looks something up if the job needs it | tests only, or read only |

If the job splits differently, the lead changes the helper jobs but keeps the team at 5 or fewer agents.

## Steps

1. **Checkpoint.** Lead saves a git commit or a copy of the folder before anyone edits files, so the work can be rolled back. Check `git status` first; if there are uncommitted changes that aren't yours, ask the user or save a folder copy instead of committing them.
2. **Split the job** into up to 4 pieces that don't share files. If two pieces need the same file, one helper owns it (a file ownership lock) and the other waits. The lead tells the waiting helper when the file is free, and it re-reads the file before starting.
3. **Brief each helper** with this card:

```text
SWARM HELPER CARD
You are:        Helper <1-4>, <job name>
Goal:           <what your piece must do>
You own:        <files/folders you may edit, or "nothing, read only">
Do not touch:   <files owned by others>
Context:        <the brief>
Done when:      <check that proves your piece works>
Report back:    files changed, what you tested, what failed, what's left
```

4. **Helpers work.** The lead watches and unblocks. If a helper stalls, the lead gives it a clearer card.
5. **Aggregate (the merge).**
   1. Lead reads all helper reports.
   2. Lead merges in order: Structure, Logic, Polish, then Check.
   3. Lead runs the project's checks (build, tests, or opening it and trying it).
   4. If something breaks, it goes back to the helper that owns that file.
   5. Lead writes the report with proof.
6. **Show proof** to the user.

## Report format

```text
SWARM REPORT
Team:                  lead + <n> helpers (max 5 agents)
Helper 1 (<job>):      <files changed> | <tested how> | <status>
Helper 2 (<job>):      <files changed> | <tested how> | <status>
Helper 3 (<job>):      <files changed> | <tested how> | <status>
Helper 4 (<job>):      <files changed or findings> | <tested how> | <status>
Merge:                 <order, conflicts, how they were fixed>
Checks:                <commands/tests and real results>
Open items:            <not done or not verified>
```

## Guardrails
- Never more than 5 agents in this tier, counting the lead.
- No two agents edit the same file.
- Save a checkpoint before edits.
- Don't delete or publish anything without the user saying so.
- If the job is too big for 5, step up to mega-swarm. If the computer or usage limit struggles, drop to rage-prompt.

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

**You:** swarm it: add a contact page to my site with a form that emails me.

**Lead:** checkpoint saved. Team of 5.
- Helper 1 Structure: contact page layout (`contact.html`)
- Helper 2 Logic: form sending and checks for empty fields (`contact.js`)
- Helper 3 Polish: match the site's styles (`contact.css`)
- Helper 4 Check: test checklist for the form

**Reports back (made up for the example):** all four done, checklist 4 of 5 passing (error message missing for empty email).

**Lead merge:** Structure, Logic, Polish, Check. Sent the missing error message back to Helper 2. Checklist 5 of 5.

**To you:** "Done. Proof: checklist 5/5, test message sent. Open: spam protection not added."
