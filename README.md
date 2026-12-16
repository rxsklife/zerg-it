<div align="center">

<img src="assets/banner.png" alt="zerg-it banner: ZERG-IT, Rage-prompt. Mega-swarm. Super-swarm., with tier chips RAGE-PROMPT 1, SWARM 5, MEGA-SWARM 15, SUPER-SWARM 25, ZERG-IT 50" width="100%">

<p align="center">
<a href="https://video.twimg.com/amplify_video/2131769269457174529/vid/avc1/1440x1080/kMuUWb7sHeiGIgeR.mp4"><img src="assets/demo-poster.png" alt="Video demo: xQc on stream" width="900"></a>
</p>

# just zerg-it

### Tell the AI what you want in plain words. It picks how many helpers to use, builds it, and shows you that it works.

<p>
<a href="#the-whole-thing-in-30-seconds"><img src="assets/buttons/nav-start.png" alt="Start here" height="36"></a>
<a href="#the-five-skills"><img src="assets/buttons/nav-skills.png" alt="The skills" height="36"></a>
<a href="#how-the-team-gets-picked"><img src="assets/buttons/nav-how.png" alt="How it works" height="36"></a>
<a href="#rules-the-team-follows"><img src="assets/buttons/nav-rules.png" alt="Team rules" height="36"></a>
<a href="#try-it"><img src="assets/buttons/nav-try.png" alt="Try it" height="36"></a>
<a href="#import-the-skills-into-your-ai-tool"><img src="assets/buttons/nav-import.png" alt="Import the skills" height="36"></a>
<a href="#where-the-words-come-from"><img src="assets/buttons/nav-words.png" alt="Word origins" height="36"></a>
</p>

</div>

> [!NOTE]
> Unofficial template inspired by xQc's vibe coding streams. Not affiliated with or endorsed by xQc, Anthropic, OpenAI or Kick.

**Watched xQc build things with AI and want to work the same way?** These skills are how you get a similar workflow. You talk, the AI does the building, and you ask it to prove it works. You don't need to know how to code, and you can use them with the AI tools you may already have.

---

## The whole thing in 30 seconds

You talk to an AI coding helper (a program that writes code when you describe what you want). **zerg-it** is a set of instruction files. They tell the AI how to split work between helpers and check it.

<table>
<tr>
<td align="center" width="25%"><b>1. You talk</b><br><sub>Say what you want, messy is fine.</sub></td>
<td align="center" width="25%"><b>2. It picks a team</b><br><sub>Just itself, 5 agents, 15 builders, 25 researchers, or the full 50.</sub></td>
<td align="center" width="25%"><b>3. The team works</b><br><sub>Each helper gets its own job.</sub></td>
<td align="center" width="25%"><b>4. You get proof</b><br><sub>One report showing what works.</sub></td>
</tr>
</table>

---

## Words you'll see

| Word | What it means here |
|---|---|
| **Agent** | One AI helper doing one job. |
| **Lead** | The agent in charge of the others. It hands out the jobs and puts the results together. |
| **Skill** | An instruction file that teaches your AI a way of working. |
| **Checkpoint** | A saved copy of your project before big changes, so you can go back if something breaks. |
| **Proof** | Something you can see that shows it works: a test result, a screenshot, or the AI trying it out. |
| **Tier** | A team size. A bigger tier means more helpers. |

---

## The five skills

| Skill | Agents | What it does | Best for | File |
|---|---|---|---|---|
| **zerg-it** | up to **50** | The boss that listens to you, picks which team to send, and brings back one clean answer. A full run is 25 researchers + 15 builders + 10 checkers = 50 agents. It also saves a checkpoint first, checks the work and writes the final report. | Any request. It decides the tier. | [skills/zerg-it/SKILL.md](skills/zerg-it/SKILL.md) |
| **rage-prompt** | **1** | You ramble about what you want, and the AI tidies it into a clear plan, builds it alone, and shows you it works. | Small jobs, or ideas that aren't clear yet | [skills/rage-prompt/SKILL.md](skills/rage-prompt/SKILL.md) |
| **swarm** | **5** | A small team of five, the lead plus four helpers, splits one medium job into a few pieces and puts it back together. Each helper edits only its own files. | One medium job, or when you say "swarm it" | [skills/swarm/SKILL.md](skills/swarm/SKILL.md) |
| **mega-swarm** | **15** builders | Fifteen builders working on different parts of the same job at once, in three crews of five, while you watch. Then the lead checks the parts fit together. Each builder edits only its own files. | Big build jobs that split into many pieces | [skills/mega-swarm/SKILL.md](skills/mega-swarm/SKILL.md) |
| **super-swarm** | **25** researchers | Twenty-five researchers in five squads look around before anyone builds anything. Each squad comes back with notes and the lead turns them into one plan. They look only and don't edit code. | "Why is this broken?", "Which option is best?", "What do others do?" | [skills/super-swarm/SKILL.md](skills/super-swarm/SKILL.md) |

<p>
<a href="skills/zerg-it/SKILL.md"><img src="assets/buttons/skill-zerg-it.png" alt="Open zerg-it skill" height="36"></a>
<a href="skills/rage-prompt/SKILL.md"><img src="assets/buttons/skill-rage-prompt.png" alt="Open rage-prompt skill" height="36"></a>
<a href="skills/swarm/SKILL.md"><img src="assets/buttons/skill-swarm.png" alt="Open swarm skill" height="36"></a>
<a href="skills/mega-swarm/SKILL.md"><img src="assets/buttons/skill-mega-swarm.png" alt="Open mega-swarm skill" height="36"></a>
<a href="skills/super-swarm/SKILL.md"><img src="assets/buttons/skill-super-swarm.png" alt="Open super-swarm skill" height="36"></a>
</p>

**Agent counts at a glance:** rage-prompt 1, swarm 5, mega-swarm 15, super-swarm 25, zerg-it 50.

The counts are this template's design choices. The one part that comes from xQc is his definition of "zerg it" as "swarming it times ten": with swarm at 5 agents, 5 x 10 = 50, the zerg-it ceiling. These are upper limits. The AI uses fewer when the job is small.

---

## How the team gets picked

```mermaid
flowchart TD
    U["You describe what you want"] --> Z["zerg-it<br/>the boss reads your request"]
    Z --> C{"What kind of job is it?"}
    C -->|"Small or unclear"| R["rage-prompt<br/>1 agent, solo"]
    C -->|"Medium job, or 'swarm it'"| W["swarm<br/>5 agents: lead + 4 helpers"]
    C -->|"Big build job"| M["mega-swarm<br/>15 builders, live<br/>3 crews of 5"]
    C -->|"Needs a lot of finding out first"| S["super-swarm<br/>25 researchers, background<br/>5 squads of 5"]
    C -->|"Biggest job: research, build, check"| G["zerg-it full run<br/>50 agents"]

    W --> WH["Helpers: Structure, Logic,<br/>Polish, Check or look up"]
    WH --> WM["Lead merges and runs the checks"]

    S --> SQ["5 squads: References, Options, Bug hunter,<br/>Risk check, Tests and user view"]
    SQ --> SB["Squad leads merge, then<br/>the lead writes one research brief"]
    SB -->|"If building follows"| M

    M --> CR["Crew A Structure<br/>Crew B Systems<br/>Crew C Polish and check"]
    CR --> MM["Crew leads merge their crews,<br/>then the lead merges A, B, C<br/>and runs the checks"]

    G --> G1["Phase 1: 25 researchers"]
    G1 --> G2["Phase 2: 15 builders"]
    G2 --> G3["Phase 3: 10 checkers"]
    G3 --> GP["Lead merges the phase reports<br/>and sends failures back to file owners"]

    R --> P["Show proof<br/>one final report"]
    WM --> P
    MM --> P
    SB --> P
    GP --> P
```

---

## Who does what

### swarm: 5 agents

| Agent | Job | Touches |
|---|---|---|
| **Lead** | Splits the job, merges, checks, writes the report | shared files only |
| **Helper 1: Structure** | Builds the main feature or layout | its own files |
| **Helper 2: Logic** | Makes it behave (rules, data) | its own files |
| **Helper 3: Polish** | Makes it look good | its own files |
| **Helper 4: Check or look up** | Writes and runs the test checklist, or looks something up | tests, or look only |

**How results get joined:** the lead reads the 4 helper reports, joins them in order Structure, Logic, Polish, Check, runs the checks, and sends any break back to the helper who owns that file. Then it shows you proof.

### mega-swarm: 15 builders, working live

| Crew | Made up of | Job | Touches |
|---|---|---|---|
| **A: Structure** | 1 crew lead + 4 builders | Builds the main thing (pages, features, levels) | the main files |
| **B: Systems** | 1 crew lead + 4 builders | Makes it behave (rules, logic, saved data) | logic and data files |
| **C: Polish and check** | 1 crew lead + 4 builders | Makes it look good and writes and runs the test checklist | styles, images, tests |

15 builders = 3 crews of 5.

**How results get joined:** each crew lead joins its own crew's work and sends one crew report up. The lead reads the 3 crew reports, joins them in order A, then B, then C, runs the checks on the whole thing, and sends any break back to the crew that owns that file. Then it shows you proof.

### super-swarm: 25 researchers, working in the background

| Squad | Made up of | Finds out |
|---|---|---|
| **1 References** | 1 squad lead + 4 researchers | Examples worth copying or learning from |
| **2 Options** | 1 squad lead + 4 researchers | Different ways to build it, and the trade-offs |
| **3 Bug hunter** | 1 squad lead + 4 researchers | What's broken, where, and how to make it happen again |
| **4 Risk check** | 1 squad lead + 4 researchers | What could go wrong (safety, privacy, cost, losing work) |
| **5 Tests and user view** | 1 squad lead + 4 researchers | How to prove it works, and how a real person will use it |

25 researchers = 5 squads of 5.

**How results get joined:** each squad lead joins its squad's notes into one squad report. The lead collects the 5 squad reports, removes repeats, keeps both sides when reports disagree, sorts findings into "must know" and "good to know", and writes one research brief. If building comes next, swarm or mega-swarm builds from that brief.

### zerg-it: 50 agents, the full run

| Group | Count | What it does |
|---|---|---|
| **Researchers** | 25 | the super-swarm, finding out everything first (look only) |
| **Builders** | 15 | the mega-swarm, building from the research brief, live, each in its own files |
| **Checkers** | 10 | 2 check squads of 5: tests, a bug hunt, a review against your request, a walkthrough as a user, and a re-check after fixes |
| **Total** | **50** | 25 + 15 + 10 |

**How results get joined:** the lead runs three phases in order. First the 25 researchers, whose reports become one research brief. Then the 15 builders, merged crew by crew. Then the 10 checkers, who test the merged result and send each failure back to the crew that owns the file. The lead writes one final report with proof.

**Why 50?** On stream, xQc defined "zerg it" as "swarming it times ten". In this template swarm is 5 agents, so times ten is 5 x 10 = 50. The split into 25 researchers, 15 builders and 10 checkers is this template's own design.

### The limits

| Rule | Limit |
|---|---|
| Agents in rage-prompt | 1 |
| Agents in swarm | 5 |
| Builders in mega-swarm | 15 |
| Researchers in super-swarm | 25 |
| Agents in a full zerg-it run | 50 |
| Two helpers editing the same file | never |
| Checkpoint before big changes | always |
| "Done" without proof | never |

All of these counts are this template's design choices, except the "times ten" definition behind the 50. More helpers isn't always faster: on a coaching call with xQc, one of the coaches said swarming everything "can actually slow you down" when the work can't be split up. Most tools can't run 25 or 50 agents at once, so the skills allow running big teams in waves.

---

## Rules the team follows

Every skill file carries these rules, so they apply whichever tier runs.

### Start of session: the project file

Every new session reads the project file first. It holds the goal, the spec, how to run and check the project, past decisions and the current state, so a new session picks up where the last one stopped. Write the spec first, and when you're unsure about an approach, note it there and have the agent build a couple of small prototypes for you to pick from.

<p><a href="templates/PROJECT.md"><img src="assets/buttons/project-template.png" alt="Open the project file template" height="36"></a></p>

### Security

- Agents never print, paste, log or commit API keys, passwords, tokens or other secrets in their output.
- Agents never show secrets in reports, screenshots, diffs or error messages. If a secret shows up, they hide it and tell you.

### Security checklist before you go online

Are you building an app, web app, or website that you plan to put online? If so, follow this security checklist.

<p><a href="https://github.com/rxsklife/vibe-coder-security-checklist"><img src="assets/buttons/security-checklist.png" alt="Open the security checklist" height="36"></a></p>

### Done checklist

Before an agent marks a task complete, it ticks every item:

- [ ] The requested behavior works, and it was tried
- [ ] Tests pass
- [ ] Style matches the existing code
- [ ] No leftover debug code (messages meant only for testing, old code left commented out, temporary files)
- [ ] The project's own tests and style checks (called lint) were run
- [ ] Anything not checked is listed as unverified

### Code quality

- Read the nearby code first and match the existing codebase style.
- Before declaring done, run the project's own test and lint checks.
- Don't add new packages or libraries without asking you.

### If a fix fails

A helper gets 2 tries on its own, then the lead gets 3 tries, then it asks you for help. Before asking, the agent rolls back to the checkpoint if the files are in a bad state, and tells you what was tried.

### When two agents want the same file

Each file has one owner, like a lock on a door. If a second agent wants to change that file, it waits until the file is free, then reads it again before starting. If two agents still disagree, the lead settles it: it compares both versions against your request and the checks, keeps the one that passes, and writes down why.

### Checkpoints

Before big changes, agents commit or snapshot (a saved copy of your project, either a git commit or a plain copy of the folder) so the work can be rolled back. They look at what has changed first, and if some changes aren't theirs, they ask you or save a folder copy instead of saving your unrelated work.

---

## Bad prompts and good prompts

| Bad prompt | Good prompt | Why the good one works better |
|---|---|---|
| "make a game" | "make a small 2D platformer for the browser, like a tiny Mario level, 3 platforms, no enemies yet, and show me it runs" | Says what to build, what to leave out, and how to check it |
| "fix it" | "when I click Add, nothing happens and the page goes blank. Find the cause, fix it, and show me it works" | Says what you did, what you expected and what happened |
| "make it better" | "the buttons are tiny on my phone and new items show at the bottom. Make buttons bigger and put newest first. Keep the colors" | Names the problems from the user's view and what to keep |
| "build the whole app" | "build only the login page for now. No sign-up, no password reset. Stop and show me when login works" | Keeps the job small enough to check |

More ready-made prompts are in [prompts/](prompts/bootstrap.md).

---

## Tips from the coaching call

These tips came out of the coaching calls with xQc:

| Tip | How to use it | Credit |
|---|---|---|
| **Suggest reference images to the agent** | Show it pictures, screenshots or links of what you want, and ask it to compare its result to them | Lauren Tan |
| **Ask the agent for technical terms you don't know** | If you can't describe something, ask the agent what it's called, then use that word | Lauren Tan |
| **Build the fun part first** | Find the part that makes the thing fun or useful and build that before polish and graphics | Lauren Tan |
| **A test for every bug fixed** | When a bug is fixed, add a test for it so it can't come back | One of the coaches, Dec 12 coaching call (the transcript doesn't make clear which coach said it) |

---

## Try it

1. Copy the `skills/` folder into your AI tool's skills folder. See [Import the skills into your AI tool](#import-the-skills-into-your-ai-tool) for each tool.
2. Copy the standing instructions in [prompts/system-prompt.md](prompts/system-prompt.md) into your project's instructions file.
3. Copy [templates/PROJECT.md](templates/PROJECT.md) into your project as `PROJECT.md` and fill in what you know.
4. Say what you want, and add a trigger word if you like:

| Say this | What happens |
|---|---|
| "rage prompt: ..." | 1 agent tidies your idea and builds it alone |
| "swarm it: ..." or "swarm: ..." | a team of 5 agents works on it |
| "mega swarm: ..." | 15 builders work on it live |
| "super swarm: ..." | 25 researchers look into it and report back |
| "zerg it: ..." | the boss picks the team for you, up to the full 50 |

### Ready-made prompts

| Prompt | Use it to |
|---|---|
| [system-prompt.md](prompts/system-prompt.md) | set the ground rules once |
| [bootstrap.md](prompts/bootstrap.md) | start a new project |
| [iteration.md](prompts/iteration.md) | ask for the next round of fixes |
| [debugging.md](prompts/debugging.md) | report something broken |
| [show-proof.md](prompts/show-proof.md) | ask for progress and evidence |

Every prompt file has a filled-in example. All examples in this repo are made up to show how it works, not real sessions.

### Import the skills into your AI tool

Each skill is a folder with a `SKILL.md` file inside, the same layout used by the Agent Skills format. Copy the five folders inside `skills/` (`zerg-it`, `rage-prompt`, `swarm`, `mega-swarm`, `super-swarm`) into the skills folder of your tool. The folders below come from each tool's own docs, checked on Dec 16, 2026.

| Tool | Where the skill folders go | Notes |
|---|---|---|
| **Claude Code** | `.claude/skills/<skill-name>/SKILL.md` in your project, or `~/.claude/skills/<skill-name>/SKILL.md` for all your projects | Then type `/` and the skill name. Source: [Claude Code skills docs](https://code.claude.com/docs/en/skills) |
| **Codex** | `.agents/skills/<skill-name>/SKILL.md` in your repo, or `$HOME/.agents/skills/<skill-name>/SKILL.md` for all repos | Use `/skills` or type `$` to pick a skill. Restart Codex if a new skill doesn't show up. Source: [Codex skills docs](https://developers.openai.com/codex/skills) |
| **Hermes Agent** | `~/.hermes/skills/<skill-name>/SKILL.md` (Hermes also allows a category folder in between) | Each skill becomes a slash command, for example `/zerg-it`. New skills load in new sessions, or use `/reset`. Source: [Hermes skills guide](https://hermes-agent.nousresearch.com/docs/guides/work-with-skills) |
| **Grok Build** | `.grok/skills/<skill-name>/SKILL.md` in your project, or `~/.grok/skills/<skill-name>/SKILL.md` for all projects | Also reads `.agents/skills/`, `.claude/skills/` and `.codex/skills/`. Sources: [Grok Build skills docs](https://x.ai/docs/build/features/skills-plugins-marketplaces), [Grok skills help](https://grok.com/help/customization/skills) |
| **Any other tool** | Not checked | Paste the contents of the `SKILL.md` files into the tool's instructions or system prompt, together with [prompts/system-prompt.md](prompts/system-prompt.md). This is the fallback for any tool that lets you set instructions. |

The skills have not been tested in every tool. If your tool can't start helper agents, the lead runs the same steps one after another in the same chat and says so in the report.

---

## Troubleshooting

| Problem | What to try |
|---|---|
| **Workers not starting** | Check the skill files are in the right folder for your tool (see the import table above) and start a new session. Say the trigger word, for example "swarm it" or "mega swarm". If your tool can't start helper agents, ask the lead to do the same steps one after another in this chat. If the machine or usage limit struggles, drop a tier or ask for the team to run in waves. |
| **Agents hanging** | Ask for a progress update ("show proof: what is finished, what is stuck?"). A stuck worker gets a clearer brief from its lead. If a fix keeps failing, the rule applies: a helper gets 2 tries on its own, then the lead gets 3 tries, then it asks you for help. You can roll back to the last checkpoint and try a smaller step. |
| **The chat gets too long, or the AI forgets things** | Start a new session and have it read `PROJECT.md` first. Ask the lead to keep worker reports short and to merge squad or crew reports before passing them on. Run big teams in waves, and keep long logs and large files out of the chat. |
| **Two agents changing the same file** | Remind the lead of the one-owner rule: one owner per file, the other agent waits. The lead settles it if they still disagree. |
| **The agent says done without proof** | Ask it to go through the done checklist and show the test output, a screenshot or the files changed. |

---

## Watch the agents (visualizer)

The [visualizer/](visualizer/README.md) folder has a spec and a starter script for a small Python app that draws the agents as a command-center map: radar-style blips moving between labeled zones, colored by what they're doing. It reads a simple state file, `.zerg-it/state.json`, that the lead agent can write while it works. Writing that file is optional.

---

## Where the words come from

| Word | What we found |
|---|---|
| **zerg it** | xQc explained it on stream: "when I say I want you to zerg it, it means you are doing swarming it times ten." The word "zerg" is older and comes from StarCraft. |
| **mega swarm** | xQc said "start mega swarming" and "Mega swarm the creation of..." on stream. |
| **rage prompting** | xQc described himself as "fully rage prompting". |
| **swarm it** | xQc uses it constantly, but "swarm" for groups of AI agents was already common. In this template it starts the swarm tier, a team of 5 agents. |
| **super swarm** | Not found as an xQc phrase. It's a name chosen for this template. |
| **zerg-it** (this repo) | The repo name, written with a hyphen. It's the same phrase as "zerg it" above: xQc's own on-stream definition, "swarming it times ten". The word "zerg" itself comes from StarCraft, and we don't claim he coined it. |

Full details and links: [docs/phrase-sources.md](docs/phrase-sources.md).

---

## License

MIT. See [LICENSE](LICENSE).

<div align="center">
<sub>For people who have never written code. You describe it, the AI writes it.</sub>
</div>
