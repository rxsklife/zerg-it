---
name: rage-prompt
description: Tier 1. One agent works alone (no helpers) and turns a messy, rambling, voice-dictated request into a clear brief, then does the work and shows proof. Trigger words: rage prompt, rage-prompt, slop prompt.
---

# rage-prompt (Tier 1: one agent, you talk, it builds)

## In one sentence
You ramble about what you want, and the AI tidies it into a clear plan, builds it, and shows you proof, all by itself with no helpers.

## Dispatch spec

| Item | Value |
|---|---|
| Agents | **1**, working alone |
| Helper agents | 0 |
| Runs | foreground |
| Edits code | yes |
| Escalates to | swarm (5 agents) if the job splits into a few pieces; mega-swarm (15 builders) for big build jobs; super-swarm (25 researchers) if it needs a lot of research first |

## Steps

1. **Catch the ramble.** Keep every detail the user gave, even odd ones. Don't drop ideas just because they sound messy.
2. **Turn it into a brief.** Fill this in. Leave a field blank rather than inventing it, and mark guesses as guesses.

```text
RAGE-PROMPT BRIEF
What to make:     <platform + thing>
Like what:        <games, apps or sites it should feel like>
Vibe:             <look and feel in a few words>
Do now:           <the one part to build first>
Don't do yet:     <what to leave out>
Must be true:     <rules that can't break, e.g. "saved tasks survive a reload">
Done looks like:  <how we check it worked>
Who uses it:      <who uses it and how, e.g. "me, on my phone, one-handed">
```

3. **Show the brief back** in 5 lines or fewer. If the user says go, continue.
4. **Build it.** The agent does the work itself. If it starts handing the user code to paste, the user can say: *"You need to run the code yourself. That's your job. My job is to describe what I want."*
5. **Check it** against "Done looks like" and "Must be true".
6. **Show proof** and list what's left.
7. **Iterate in small rounds.** The user looks, says what's wrong from the user's point of view, and sends it back, for example: *"It should feel easy to use on a phone. You can do better. Lock it in."*

## Example (illustrative, not a real session)

**You (talking out loud):** ok so like a little quiz page, kinda like kahoot but not timed, just fun, only 5 questions for now, no login, and it should tell you your score at the end and make no mistakes

**Agent brief:**
```text
What to make:     a web quiz page
Like what:        Kahoot, but not timed
Vibe:             fun, bright
Do now:           5 questions, score at the end
Don't do yet:     no login, no timer, no leaderboard
Must be true:     one answer per question, score out of 5
Done looks like:  play through, get a score, restart works
Who uses it:      a casual player on a phone or laptop
```

**Agent after building:** "Built `quiz.html`. Proof: played all 5 questions, score showed 4/5, restart cleared answers. Left out: timer and login, as asked."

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

**Shared files.** You are the only agent here, so there are no file conflicts. If you hand work to another tier later, the lead of that tier gives each file one owner and arbitrates any conflict.

## Optional: visualizer state
If the visualizer is in use, the agent can write its state to `.zerg-it/state.json` (see [visualizer/README.md](../../visualizer/README.md)). This is optional.
