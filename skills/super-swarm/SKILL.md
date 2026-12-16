---
name: super-swarm
description: Tier 4. The lead agent dispatches 25 background research agents that do not edit code, organized in 5 squads of 5 (references, options, bugs, risks, tests and user view). Squad leads merge their squad, and the lead merges the squad reports into one research brief. Trigger words: super swarm, super-swarm, research swarm.
---

# super-swarm (Tier 4: 25 researchers reporting back)

## In one sentence
Like sending twenty-five scouts out in five groups to look around before anyone starts building: each group comes back with notes, and the boss turns all the notes into one plan.

## Dispatch spec

| Item | Value |
|---|---|
| Lead agent (the boss) | 1, writes the questions, merges the reports. The lead is the coordinator and is not one of the 25 |
| Research agents | **25**, background, read only, in 5 squads of 5 |
| Edits code | **no**, read only |
| Input | a question or a goal that needs finding out first |
| Output | one research brief the user or a build tier can act on |

### The 5 squads (25 researchers)

| Squad | Squad lead | 4 researchers | Finds out |
|---|---|---|---|
| **1 References** | merges the squad | each takes a different slice | Examples to copy or learn from: similar apps, games, designs, screenshots, links |
| **2 Options** | merges the squad | each takes a different slice | Ways to build it (tools, frameworks, libraries), with pros and cons |
| **3 Bug hunter** | merges the squad | each takes a different slice | What is broken now, where, and how to reproduce it |
| **4 Risk check** | merges the squad | each takes a different slice | What could go wrong: security, privacy, cost, data loss, things that could break later |
| **5 Tests and user view** | merges the squad | each takes a different slice | How to prove it works, and how a real person will use it, what would confuse or annoy them |

25 = 5 squad leads + 20 researchers. The squads keep the six research roles from earlier versions of this template, with test planner and user view sharing one squad.

## Steps

1. **Lead writes one question per squad**, based on the goal. Each squad lead splits its question into up to 4 slices.
2. **Dispatch all 25 in the background.** Each gets this card:

```text
SUPER-SWARM RESEARCHER CARD
You are:       Squad <1-5> <lead|researcher n>, <role>
Question:      <your question or slice>
Look at:       <files, folders, links, docs>
Rules:         read only, do not edit or delete anything, do not run commands that change things
Report back:   findings (short), evidence (file paths, links, quotes), confidence (high/medium/low), open questions
```

3. **Researchers report back** to their squad lead. Each returns findings with evidence. "I couldn't find it" is a valid answer.
4. **Squad merge.** Each squad lead removes duplicates inside the squad, keeps disagreements, notes any researcher that failed or timed out, and sends one squad report up.
5. **Lead merge.**
   1. Lead collects the 5 squad reports and notes any squad that is missing reports.
   2. Remove duplicates across squads.
   3. Where squads disagree, keep both views and say so. Don't quietly pick one.
   4. Rank findings: must know, good to know, ignore.
   5. Turn it into a plan: recommended approach, first build steps, checks to run.
6. **Hand off.** The user decides. If building follows, swarm, mega-swarm, or rage-prompt for small jobs, builds from this brief.

## Aggregation report format

```text
SUPER-SWARM RESEARCH BRIEF
Question:             <what we needed to find out>
Reports in:           <n>/25 researchers, <n>/5 squads (list any missing)
Squad 1 References:   <summary with evidence>
Squad 2 Options:      <summary with evidence>
Squad 3 Bug hunter:   <summary with evidence>
Squad 4 Risk check:   <summary with evidence>
Squad 5 Tests/users:  <summary with evidence>
Must know:            <top findings with evidence>
Good to know:         <secondary findings>
Disagreements:        <where reports conflict>
Recommended:          <approach and why>
Build plan:           <first steps for swarm, mega-swarm or rage-prompt>
Checks to run:        <from the tests and user view squad>
Not verified:         <claims without evidence>
```

## Guardrails
- Researchers never edit, delete, install or publish anything.
- Never more than 25 researchers.
- Every finding needs evidence or is marked "not verified".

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

**When researchers disagree.** Researchers don't edit files, so file conflicts don't come up here. If researchers disagree about a finding, keep both views in the brief. If the lead has to pick one, the lead agent arbitrates and records why.

## Optional: visualizer state
If the visualizer is in use, the lead can write the team's state to `.zerg-it/state.json` (see [visualizer/README.md](../../visualizer/README.md)). This is optional.

## Example (illustrative, not a real session)

**You:** super swarm: why does my recipe site load so slowly, and how should I fix it?

**Squad reports (made up for the example):**
1. References: similar sites lazy-load images and serve smaller sizes on phones.
2. Options: compress images, make smaller copies per device, or use a CDN.
3. Bug hunter: homepage loads 14 full-size photos, about 38 MB total (`index.html` lines 40 to 95). One recipe page also loads a 6 MB video.
4. Risk check: compressing photos is safe; don't delete originals.
5. Tests and user view: measure load time before and after with the browser's network tab; people leave if the page takes more than a few seconds on a phone.

**Lead merge:** "Must know: oversized images are the main cause (squad 3, confirmed by squad 1), plus one heavy video. Recommended: smaller copies per device, keep originals, lazy-load, compress the video. Checks: load time before and after." Then it offers to hand the fix to swarm or mega-swarm.
