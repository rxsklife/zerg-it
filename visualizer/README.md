# zerg-it agent visualizer (spec and starter skeleton)

A small Python app that shows the agents of a zerg-it run as a strategy-game command map. Agents are radar-style blips that move between clearly labeled zones, colored by what they are doing. This folder holds the spec and a starter skeleton that runs. It is not a production app.

The visualizer reads a simple JSON state file that the lead agent, or any harness, can write. It does not talk to any AI tool directly, so it works with any harness that can write a file.

## Visual language

The look is a command-center map, not an office. The background is a clean dark blue with a very soft vignette that darkens the edges a little. There are no grid lines, no furniture and no cartoon figures.

### Agents

Each agent is a small geometric blip, like a contact on a radar screen.

- A soft halo in the agent's color around the shape.
- A bright core dot in the middle.
- A short dotted trail behind the blip while it moves, which fades once it stops.
- A thin violet ring around every lead.
- A red pulsing ring around any agent that is blocked or in error. The ring grows and fades about twice a second. Blocked and error agents stop moving until their status changes.
- Done agents are drawn as outlines instead of filled shapes.

The shape shows the role:

| Role | Shape |
|---|---|
| researcher | diamond |
| builder | triangle |
| checker | square |
| helper (swarm) | circle |
| lead | circle with a violet ring |

### Colors

| Task type or state | Color | Hex |
|---|---|---|
| building | electric cyan | `#00E5FF` |
| research | lime | `#A3FF12` |
| checking | amber | `#FFB020` |
| blocked or error | red | `#FF3B30` |
| idle or done | gray | `#6B7280` |
| lead ring | violet | `#B388FF` |

Interface colors:

| Part | Hex |
|---|---|
| background | `#060A12` |
| top bar and side panel | `#0A101C` |
| zone fill | `#0B1220` |
| active phase zone fill | `#0E1828` |
| thin zone and panel lines | `#1E2B40` |
| corner brackets, inactive | `#3B4E6E` |
| main text | `#E6EDF7` |
| secondary text | `#8C9BB3` |
| small labels | `#56657C` |

The cyan, lime and background colors match the repo banner.

### Zones

Stations are zones: slightly lighter rectangles with a 1 pixel border and HUD-style corner brackets. Each zone has a header with its name in capitals, a short subtitle (for example "15 builders, 3 crews") and a thin divider line under the header. Squads and crews inside a zone get small centered captions.

In zerg-it the three phases are three separate zones. The active phase zone gets:

- a brighter fill
- corner brackets and a top accent line in the phase color
- a filled ACTIVE tag in the top right corner

The other phase zones show a STANDBY tag, or DONE if that phase has already passed. Inactive zones use muted titles.

### HUD panels

- **Top bar:** the ZERG-IT logo and "COMMAND MAP" on the left, then the tier, agents active out of total, the phase (zerg-it only), the alert count (red when above zero) and elapsed time.
- **Side panel (right):** a roster. At the top, counts for build, research, check, idle and alert. Below that, every agent with its shape, id, task and status, grouped by team, crew or squad. For zerg-it the roster uses two columns: researchers on the left, builders and checkers on the right, followed by an ALERTS list of blocked and error agents. The legend sits at the bottom of the panel: colors by task type and shapes by role.
- **Footer:** the state file path on the left, any state message in red in the middle, and "ESC QUIT" on the right.

### Labels

Labels are small dark tags with a thin border, placed next to the blip.

- **1 to 15 agents** (rage-prompt, swarm, mega-swarm): every agent gets a label with its id and task. Leads are labeled above the blip, others below, and a label moves to the side if that spot is taken.
- **25 and 50 agents** (super-swarm, zerg-it): only leads and blocked or error agents get a label, and it shows the id only. Blocked and error labels also show the problem text and use a red border. Everyone else is listed in the roster.
- Labels never overlap each other, the zone headers, the squad captions or other blips. Each label tries above, below, right and left of its blip. An alert label that finds no free spot nearby tries spots further out. A lead label that has no free spot, for example while the lead passes under a header, is hidden for a moment rather than drawn on top of something.

### Animation

- Working agents drift slightly around their spot, a few pixels over 7 seconds, offset per agent.
- Agents that travel between zones use eased movement on a 9 second cycle: wait, move out, wait, move back. Each squad is offset so they do not all move together.
- Trails follow moving blips, and alert rings pulse.
- Movement is driven by time, not by the state file. A later version can add a target field to drive movement from the state.

## What each tier shows

| Tier | Agents | Zones |
|---|---|---|
| rage-prompt | 1 | SOLO STATION in the middle of the map, with the one agent. |
| swarm | 5 | SWARM BAY in the middle: the lead in the center with 4 helpers around it. |
| mega-swarm | 15 | Three crew zones side by side, CREW A, CREW B and CREW C, each with 5 builders in a diamond with the crew lead on top. |
| super-swarm | 25 | RESEARCH STATION across the top and RESEARCH BAY below it, with 5 squads of 5. Squads travel from the bay up to the research station and back. |
| zerg-it | 50 | 01 RESEARCH (top left, 25 researchers in 5 squads), 03 CHECK (top right, 10 checkers in 2 squads) and 02 BUILD (bottom, 15 builders in 3 crews). In the build phase, researchers carry findings down to a delivery lane along the bottom of the build zone. In the check phase, checkers go down to the same lane to report results. |

The zerg-it phase comes from the optional `phase` field. If it is missing, the visualizer infers it: research while any researcher is still working, then build while any builder is still working, otherwise check.

## File structure

```text
visualizer/
  README.md            this spec
  zerg_viz.py          starter skeleton: pygame renderer, terminal fallback, state check
  state.schema.json    JSON Schema for the state file
  requirements.txt     pygame-ce and rich
  samples/
    rage-prompt.json   1 agent
    swarm.json         5 agents
    mega-swarm.json    15 agents, one blocked
    super-swarm.json   25 agents, one error
    zerg-it.json       50 agents, phase research, one blocked and one error
```

The skills write their state to `.zerg-it/state.json` in the project folder. That is the default path the visualizer reads.

## State file (JSON schema)

The full schema is in [state.schema.json](state.schema.json). The only change from the first version is the optional `phase` field, so older state files still work. Example:

```json
{
  "version": 1,
  "tier": "swarm",
  "updated_at": "2026-12-16T11:30:00-06:00",
  "agents": [
    {"id": "lead", "label": "lead", "group": "lead", "task": "merging", "task_type": "idle", "status": "working"},
    {"id": "h1", "label": "helper 1", "group": "helper", "task": "contact page", "task_type": "building", "status": "working"},
    {"id": "h4", "label": "helper 4", "group": "helper", "task": "test checklist", "task_type": "checking", "status": "blocked"}
  ]
}
```

| Field | Required | Values |
|---|---|---|
| `version` | no | 1 |
| `tier` | yes | `rage-prompt`, `swarm`, `mega-swarm`, `super-swarm`, `zerg-it` |
| `phase` | no | `research`, `build`, `check`. zerg-it only, sets the active phase zone |
| `updated_at` | no | ISO 8601 time |
| `agents` | no | list of agents, at most the tier count. If missing or empty, the tier's default team is shown |
| `agents[].id` | yes | unique string. An id of `lead` or one ending in `-lead` marks a lead |
| `agents[].label` | no | short name, used when `task` is empty |
| `agents[].group` | no | `lead`, `helper`, `builder`, `researcher`, `checker` |
| `agents[].task` | no | task text, shown in the label on small tiers and in the roster |
| `agents[].task_type` | no | `building`, `research`, `checking`, `idle`, `blocked`, `error` |
| `agents[].status` | no | `idle`, `working`, `moving`, `blocked`, `error`, `done` |

Seating order follows the order of the `agents` list. For zerg-it, list the 25 researchers first, then the 15 builders, then the 10 checkers, so each group lands in its own zone. If groups are missing, the first 25 agents are treated as researchers, the next 15 as builders and the last 10 as checkers.

A log file also works if the harness prefers logs: write one JSON object per line in the same shape, and point the visualizer at a small script that copies the last line into `state.json`. Reading logs directly is not in the skeleton yet.

### Writing state from the skills

This is optional. When the lead starts a tier, changes an agent's task, moves to another zerg-it phase, or an agent gets blocked or finishes, it rewrites `.zerg-it/state.json` with the current tier, phase and agent list. Write to a temporary file and rename it over the old one, so the visualizer never reads a half-written file. If the file is missing or broken, the visualizer keeps the last good state and shows a message.

## Layout

The window is 1280 x 800. The top bar is 58 pixels tall and the footer is 24. The map area is (16, 70, 944, 694) and the side panel is (972, 70, 292, 694). Zones are rectangles `(x, y, w, h)`:

| Tier | Zone | Rectangle |
|---|---|---|
| rage-prompt | solo station | (248, 220, 480, 400) |
| swarm | swarm bay | (188, 190, 600, 460) |
| mega-swarm | crew A | (16, 180, 304, 474) |
| mega-swarm | crew B | (336, 180, 304, 474) |
| mega-swarm | crew C | (656, 180, 304, 474) |
| super-swarm | research station | (16, 70, 944, 236) |
| super-swarm | research bay | (16, 322, 944, 442) |
| zerg-it | 01 research | (16, 70, 548, 350) |
| zerg-it | 03 check | (580, 70, 380, 350) |
| zerg-it | 02 build | (16, 436, 944, 328) |

Teams are placed in a small diamond: the lead on top and the other four below it in two rows. `build_layout()` in `zerg_viz.py` returns the zones and the home and away spots for every agent.

Fonts: Oxanium for headings, JetBrains Mono for labels and numbers, and Inter for other text. If they are not installed, the app falls back to DejaVu Sans and DejaVu Sans Mono.

## Main loop design

```text
load state file
create window (1280 x 800), fonts, clock
units = []
loop at 60 FPS:
    handle quit and Escape
    every 15 frames: if the state file changed, re-read it
        if the new state is valid: keep it, work out the zerg-it phase,
            and rebuild units if the tier, phase or ids changed
        if not: keep the last good state and remember the message
    for each unit:
        pick its spot for this moment (home spot, away spot on a trip, idle drift)
        blocked, error, idle and done units stay at their home spot
    draw background and vignette
    draw zones for the tier, with the active zerg-it phase highlighted
    draw squad and crew captions
    draw blips, alerts and leads on top
    draw labels that fit without overlap
    draw the side roster, legend, top bar and footer
    if --screenshot: save the frame after --frames frames and exit
```

## Run it

```bash
cd visualizer
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python zerg_viz.py --state samples/mega-swarm.json          # window
python zerg_viz.py                                          # reads .zerg-it/state.json
python zerg_viz.py --state samples/zerg-it.json --check      # validate only
python zerg_viz.py --state samples/swarm.json --terminal     # terminal fallback
```

Headless, for testing or saving a frame:

```bash
SDL_VIDEODRIVER=dummy python zerg_viz.py --state samples/zerg-it.json --screenshot zerg-it.png --frames 150
SDL_VIDEODRIVER=dummy python zerg_viz.py --state samples/swarm.json --max-frames 60
```

| Flag | What it does |
|---|---|
| `--state PATH` | state file to read (default `.zerg-it/state.json`) |
| `--check` | validate the state file, print ok or the problem, and exit |
| `--screenshot PNG` | render without a window, save the frame and exit |
| `--frames N` | frames to simulate before the screenshot (default 120) |
| `--max-frames N` | close the window after N frames (testing) |
| `--terminal` | use the rich terminal view |
| `--once` | with `--terminal`, print once and exit |

## Terminal fallback

`--terminal` shows the run in the terminal with [rich](https://github.com/Textualize/rich) inside a clean panel titled ZERG-IT COMMAND MAP. The first line shows the tier, active out of total, the phase for zerg-it, alerts and time. Below it is a table with one row per agent: its shape glyph, id, role, task type, status and task, colored by task type, with blocked and error agents in red. A legend follows at the bottom. The view refreshes twice a second, and `--once` prints it one time.

## What the skeleton does

1. Reads and validates the state file, re-reads it when it changes, and keeps the last good state.
2. Builds the zones and spots for the tier.
3. Draws one blip per agent, shaped by role and colored by task type.
4. Moves researchers between zones in super-swarm, and moves researchers or checkers to the build zone delivery lane during the zerg-it build and check phases.
5. Highlights the active zerg-it phase.
6. Saves a PNG with `--screenshot`, checks files with `--check`, and has a rich terminal view.

What is left for a real version:

1. Read JSON-lines logs directly.
2. Drive movement from the state (for example a target zone per agent).
3. Click a blip to see its full task and files.
4. A Textual map for terminals.

## Test result

Tested on this box with pygame-ce 2.5.8 and rich 15 in a virtual environment, using `SDL_VIDEODRIVER=dummy`. All five sample files pass `--check` and match the schema. Each tier rendered a 1280 x 800 PNG without errors, and the zerg-it build and check phases were rendered from copies of the sample with `phase` set. A label check over 10 seconds of animation for all seven states found no overlapping labels and no labels covering other blips. The window loop ran with `--max-frames` and exited cleanly. Broken, missing and invalid state files were reported without a crash. The terminal view printed for all five samples, including at 80 columns.
