#!/usr/bin/env python3
"""zerg-it agent visualizer: command-center HUD (starter skeleton).

Draws agents as radar blips moving between labeled stations on a dark
strategy-game style map, read from a JSON state file that any harness can
write. Spec: README.md in this folder.

Examples:
    python zerg_viz.py --state samples/mega-swarm.json
    python zerg_viz.py --state samples/zerg-it.json --screenshot frame.png --frames 120
    python zerg_viz.py --state samples/swarm.json --terminal
"""
import argparse
import json
import math
import os
import sys
import time

WIDTH, HEIGHT = 1280, 800
FPS = 60
SPEED = 110.0  # pixels per second

TIERS = {
    "rage-prompt": 1,
    "swarm": 5,
    "mega-swarm": 15,
    "super-swarm": 25,
    "zerg-it": 50,
}
TIER_NAMES = {
    "rage-prompt": "RAGE-PROMPT",
    "swarm": "SWARM",
    "mega-swarm": "MEGA-SWARM",
    "super-swarm": "SUPER-SWARM",
    "zerg-it": "ZERG-IT",
}
GROUPS = ("lead", "helper", "builder", "researcher", "checker")
TASK_TYPES = ("building", "research", "checking", "idle", "blocked", "error")
STATUSES = ("idle", "working", "moving", "blocked", "error", "done")
PHASES = ("research", "build", "check")

PALETTE = {
    "bg": "#060A12",          # background
    "panel": "#0A101C",       # side panel and top bar
    "zone": "#0B1220",        # zone fill
    "zone_active": "#0E1828", # active phase zone fill
    "line": "#1E2B40",        # thin panel and zone lines
    "bracket": "#3B4E6E",     # inactive corner brackets
    "text": "#E6EDF7",        # main text
    "muted": "#8C9BB3",       # secondary text
    "dim": "#56657C",         # labels, tick marks
    "building": "#00E5FF",    # electric cyan
    "research": "#A3FF12",    # lime
    "checking": "#FFB020",    # amber
    "lead": "#B388FF",        # violet ring around the lead
    "idle": "#6B7280",        # gray, idle or done
    "blocked": "#FF3B30",     # red, blocked or error
    "trail": "#7FA8D9",
}

# Layout. Rectangles are (x, y, w, h) in a 1280x800 window.
TOP_H = 58
FOOT_H = 24
MAP = (16, TOP_H + 12, 944, HEIGHT - TOP_H - FOOT_H - 24)
SIDE = (972, TOP_H + 12, 292, HEIGHT - TOP_H - FOOT_H - 24)

SQUAD_TOPICS = ("references", "options", "bug hunter", "risk check", "tests and users")
CREW_TOPICS = ("structure", "systems", "polish and check")
CHECK_TOPICS = ("tests, bugs", "brief, user view")


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, t):
    a, b = hex_rgb(c1) if isinstance(c1, str) else c1, hex_rgb(c2) if isinstance(c2, str) else c2
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def inset(rect, dx, dy=None):
    dy = dx if dy is None else dy
    x, y, w, h = rect
    return (x + dx, y + dy, w - 2 * dx, h - 2 * dy)


# ---------------------------------------------------------------- state

def default_agents(tier):
    """Agents used when the state file only names a tier."""
    agents = []
    if tier == "rage-prompt":
        agents.append({"id": "solo", "group": "lead", "task_type": "building"})
    elif tier == "swarm":
        agents.append({"id": "lead", "group": "lead", "task_type": "idle"})
        for i, t in enumerate(("building", "building", "building", "checking")):
            agents.append({"id": "h%d" % (i + 1), "group": "helper", "task_type": t})
    elif tier == "mega-swarm":
        for crew in "ABC":
            agents.append({"id": crew + "-lead", "group": "builder", "task_type": "building"})
            for i in range(4):
                agents.append({"id": "%s%d" % (crew, i + 1), "group": "builder", "task_type": "building"})
    elif tier == "super-swarm":
        for s in range(1, 6):
            agents.append({"id": "R%d-lead" % s, "group": "researcher", "task_type": "research"})
            for i in range(4):
                agents.append({"id": "R%d-%d" % (s, i + 1), "group": "researcher", "task_type": "research"})
    elif tier == "zerg-it":
        agents += default_agents("super-swarm")
        agents += default_agents("mega-swarm")
        for s in range(1, 3):
            agents.append({"id": "C%d-lead" % s, "group": "checker", "task_type": "checking"})
            for i in range(4):
                agents.append({"id": "C%d-%d" % (s, i + 1), "group": "checker", "task_type": "checking"})
    return agents


def validate_state(data):
    """Return a list of problems. An empty list means the state is usable."""
    problems = []
    if not isinstance(data, dict):
        return ["state must be a JSON object"]
    tier = data.get("tier")
    if tier not in TIERS:
        problems.append("tier must be one of: " + ", ".join(TIERS))
    if "phase" in data and data["phase"] not in PHASES:
        problems.append("phase must be one of: " + ", ".join(PHASES))
    agents = data.get("agents", [])
    if not isinstance(agents, list):
        return problems + ["agents must be a list"]
    if tier in TIERS and len(agents) > TIERS[tier]:
        problems.append("%s allows at most %d agents, got %d" % (tier, TIERS[tier], len(agents)))
    seen = set()
    for i, a in enumerate(agents):
        if not isinstance(a, dict):
            problems.append("agent %d is not an object" % i)
            continue
        aid = a.get("id")
        if not isinstance(aid, str) or not aid:
            problems.append("agent %d has no id" % i)
        elif aid in seen:
            problems.append("duplicate id %r" % aid)
        seen.add(aid)
        if a.get("group", "helper") not in GROUPS:
            problems.append("agent %r: unknown group %r" % (aid, a.get("group")))
        if a.get("task_type", "idle") not in TASK_TYPES:
            problems.append("agent %r: unknown task_type %r" % (aid, a.get("task_type")))
        if a.get("status", "working") not in STATUSES:
            problems.append("agent %r: unknown status %r" % (aid, a.get("status")))
    return problems


class StateReader:
    """Reads the state file and re-reads it when it changes. Keeps the last
    good state if the file is missing, half written or invalid."""

    def __init__(self, path):
        self.path = path
        self.mtime = None
        self.state = None
        self.message = ""

    def poll(self):
        try:
            mtime = os.path.getmtime(self.path)
        except OSError:
            self.message = "state file not found: %s" % self.path
            return self.state
        if mtime == self.mtime and self.state is not None:
            return self.state
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            self.message = "could not read state (%s), keeping last good state" % e
            return self.state
        problems = validate_state(data)
        if problems:
            self.message = "invalid state: " + "; ".join(problems[:3])
            return self.state
        if not data.get("agents"):
            data["agents"] = default_agents(data["tier"])
        self.mtime = mtime
        self.state = data
        self.message = ""
        return self.state


def is_lead(agent):
    aid = agent["id"]
    return agent.get("group") == "lead" or aid == "lead" or aid.endswith("-lead")


def is_bad(agent):
    return agent.get("status") in ("blocked", "error") or agent.get("task_type") in ("blocked", "error")


def resolve_phase(state):
    """zerg-it phase: from the optional phase field, else inferred from which
    groups are still working. Returns (phase or None, inferred flag)."""
    if state["tier"] != "zerg-it":
        return None, False
    if state.get("phase") in PHASES:
        return state["phase"], False
    agents = state["agents"][:50]
    roles = [role_for("zerg-it", a, i) for i, a in enumerate(agents)]

    def busy(role):
        return any(r == role and a.get("status", "working") in ("working", "moving", "blocked", "error")
                   for a, r in zip(agents, roles))
    if busy("researcher"):
        return "research", True
    if busy("builder"):
        return "build", True
    if busy("checker"):
        return "check", True
    return "check", True


def is_active(agent):
    return agent.get("status", "working") in ("working", "moving") and not is_bad(agent)


# ---------------------------------------------------------------- layout

class Slot:
    __slots__ = ("x", "y", "dx", "dy", "zone")

    def __init__(self, x, y, dx=1.0, dy=0.0, zone=""):
        self.x, self.y, self.dx, self.dy, self.zone = x, y, dx, dy, zone


def grid(rect, cols, rows, n, zone=""):
    """First n slots of a cols x rows grid inside rect."""
    x, y, w, h = rect
    out = []
    for r in range(rows):
        for c in range(cols):
            out.append(Slot(x + w * (c + 0.5) / cols, y + h * (r + 0.5) / rows, zone=zone))
    return out[:n]


def row(rect, n, zone=""):
    return grid(rect, n, 1, n, zone)


def team_diamond(cx, cy, spread=24, zone=""):
    """Lead on top, four members below in a diamond. Returns 5 slots."""
    return [
        Slot(cx, cy - spread * 1.1, 0, -1, zone),
        Slot(cx - spread, cy, -1, 0, zone),
        Slot(cx + spread, cy, 1, 0, zone),
        Slot(cx - spread * 0.55, cy + spread * 0.95, -0.5, 1, zone),
        Slot(cx + spread * 0.55, cy + spread * 0.95, 0.5, 1, zone),
    ]


class Zone:
    def __init__(self, key, rect, title, sub="", color=None, phase=None, tag=""):
        self.key, self.rect, self.title, self.sub = key, rect, title, sub
        self.color = color or PALETTE["bracket"]
        self.phase, self.tag = phase, tag


class Layout:
    def __init__(self):
        self.zones = []
        self.home = []     # Slot per agent index
        self.away = []     # Slot or None per agent index (where it travels to)
        self.groups = []   # (zone_key, [agent indexes]) for sub labels
        self.links = []    # (from_xy, to_xy)
        self.role_of = []  # role per agent index


def role_for(tier, agent, index):
    g = agent.get("group", "helper")
    if tier == "zerg-it":
        if g in ("researcher", "builder", "checker"):
            return g
        return "researcher" if index < 25 else "builder" if index < 40 else "checker"
    if tier == "super-swarm":
        return "researcher"
    if tier == "mega-swarm":
        return "builder"
    if tier == "swarm":
        return "lead" if g == "lead" else ("checker" if agent.get("task_type") == "checking" else "helper")
    return "lead"


def build_layout(state):
    """Zones and station slots for the tier. Agent order decides seating."""
    tier = state["tier"]
    agents = state["agents"][:TIERS[tier]]
    L = Layout()
    L.role_of = [role_for(tier, a, i) for i, a in enumerate(agents)]
    mx, my, mw, mh = MAP
    n = len(agents)

    def pad(n_):
        L.home += [None] * (n_ - len(L.home))
        L.away += [None] * (n_ - len(L.away))

    if tier == "rage-prompt":
        z = Zone("solo", (mx + 232, my + 150, 480, 400), "SOLO STATION", "rage-prompt, 1 agent", PALETTE["building"])
        L.zones.append(z)
        L.home = [Slot(z.rect[0] + 240, z.rect[1] + 215, 0, -1, "solo")][:n]
        L.away = [None] * n

    elif tier == "swarm":
        z = Zone("swarm", (mx + 172, my + 120, 600, 460), "SWARM BAY", "lead and 4 helpers", PALETTE["building"])
        L.zones.append(z)
        cx, cy = z.rect[0] + 300, z.rect[1] + 240
        pts = [Slot(cx, cy - 20, 0, -1, "swarm")]
        for ang in (200, 340, 60, 120):
            a = math.radians(ang)
            pts.append(Slot(cx + 150 * math.cos(a), cy - 20 + 125 * math.sin(a), math.cos(a), math.sin(a), "swarm"))
        L.home = pts[:n]
        L.away = [None] * n

    elif tier == "mega-swarm":
        gap = 16
        cw = (mw - 2 * gap) / 3
        for i, crew in enumerate("ABC"):
            zx = mx + i * (cw + gap)
            z = Zone("crew" + crew, (zx, my + 110, cw, mh - 220), "CREW %s" % crew,
                     "5 builders, %s" % CREW_TOPICS[i], PALETTE["building"])
            L.zones.append(z)
            members = [k for k in range(n) if k // 5 == i]
            pts = team_diamond(zx + cw / 2, my + 110 + (mh - 220) / 2 + 16, 66, "crew" + crew)
            # lead first within the crew
            order = sorted(members, key=lambda k: (not is_lead(agents[k]), k))
            for k, slot in zip(order, pts):
                while len(L.home) <= k:
                    L.home.append(None)
                    L.away.append(None)
                L.home[k] = slot
        pad(n)
        L.links = []

    elif tier == "super-swarm":
        lib = Zone("library", (mx, my, mw, 236), "RESEARCH STATION", "sources and findings", PALETTE["research"])
        bay = Zone("bay", (mx, my + 252, mw, mh - 252), "RESEARCH BAY", "5 squads of 5", PALETTE["research"])
        L.zones += [lib, bay]
        cw = mw / 5
        L.home, L.away = [None] * n, [None] * n
        for s in range(5):
            members = [k for k in range(n) if k // 5 == s]
            order = sorted(members, key=lambda k: (not is_lead(agents[k]), k))
            cx = mx + cw * s + cw / 2
            pts = team_diamond(cx, my + 252 + (mh - 252) / 2 + 40, 46, "bay")
            libpts = team_diamond(cx, my + 150, 21, "library")
            for k, p, q in zip(order, pts, libpts):
                L.home[k], L.away[k] = p, q
            L.groups.append(("bay", s, cx))

    elif tier == "zerg-it":
        phase = state.get("_phase")
        top_h = 350
        rz = Zone("research", (mx, my, 548, top_h), "01  RESEARCH", "25 researchers, 5 squads", PALETTE["research"], "research")
        cz = Zone("check", (mx + 564, my, mw - 564, top_h), "03  CHECK", "10 checkers, 2 squads", PALETTE["checking"], "check")
        bz = Zone("build", (mx, my + top_h + 16, mw, mh - top_h - 16), "02  BUILD", "15 builders, 3 crews", PALETTE["building"], "build")
        L.zones += [rz, cz, bz]
        for z in L.zones:
            z.active = (phase == z.phase)
        L.home, L.away = [None] * n, [None] * n
        # researchers: 5 squads as columns inside the research zone
        res = [k for k in range(n) if L.role_of[k] == "researcher"]
        bld = [k for k in range(n) if L.role_of[k] == "builder"]
        chk = [k for k in range(n) if L.role_of[k] == "checker"]
        rx, ry, rw, rh = rz.rect
        cw = rw / 5
        for s in range(5):
            members = res[s * 5:(s + 1) * 5]
            order = sorted(members, key=lambda k: (not is_lead(agents[k]), k))
            cx = rx + cw * s + cw / 2
            pts = [
                Slot(cx, ry + 118, 0, -1, "research"),
                Slot(cx - 24, ry + 196, -1, 0, "research"),
                Slot(cx + 24, ry + 196, 1, 0, "research"),
                Slot(cx - 24, ry + 262, -1, 0, "research"),
                Slot(cx + 24, ry + 262, 1, 0, "research"),
            ]
            for k, p in zip(order, pts):
                L.home[k] = p
            L.groups.append(("research", s, cx))
        # builders: 3 crews inside the build zone
        bx, by, bw, bh = bz.rect
        cw = bw / 3
        for c in range(3):
            members = bld[c * 5:(c + 1) * 5]
            order = sorted(members, key=lambda k: (not is_lead(agents[k]), k))
            cx = bx + cw * c + cw / 2
            pts = team_diamond(cx, by + bh / 2 + 52, 48, "build")
            for k, p in zip(order, pts):
                L.home[k] = p
            L.groups.append(("build", c, cx))
        # checkers: 2 squads inside the check zone
        kx, ky, kw, kh = cz.rect
        cw = kw / 2
        for c in range(2):
            members = chk[c * 5:(c + 1) * 5]
            order = sorted(members, key=lambda k: (not is_lead(agents[k]), k))
            cx = kx + cw * c + cw / 2
            pts = team_diamond(cx, ky + rh / 2 + 58, 42, "check")
            for k, p in zip(order, pts):
                L.home[k] = p
            L.groups.append(("check", c, cx))
        # travel: in the build phase researchers carry findings to the build zone;
        # in the check phase checkers send results back to builders.
        if phase == "build":
            # researchers carry findings down to a delivery lane at the top of the build zone
            spots = grid((bx + 24, by + bh - 34, bw - 48, 10), 25, 1, 25, "build")
            for k, sp in zip(res, spots):
                L.away[k] = sp
        elif phase == "check":
            # checkers send results down to the delivery lane in the build zone
            spots = grid((bx + 120, by + bh - 34, bw - 240, 10), 10, 1, 10, "build")
            for k, sp in zip(chk, spots):
                L.away[k] = sp
    return L


# ---------------------------------------------------------------- units

class Unit:
    def __init__(self, agent, index, home, away, role):
        self.id = agent["id"]
        self.index = index
        self.home = home
        self.away = away
        self.role = role
        self.x, self.y = home.x, home.y
        self.trail = []
        self.moving = False
        self.phase = (index * 0.37) % 1.0
        self.squad_phase = ((index // 5) * 0.2) % 1.0
        self.update(agent)

    def update(self, agent):
        self.agent = agent
        self.group = agent.get("group", "helper")
        self.task = str(agent.get("task", "") or "")
        self.task_type = agent.get("task_type", "idle")
        self.status = agent.get("status", "working")
        self.label = str(agent.get("label", self.id) or self.id)
        self.lead = is_lead(agent)
        self.bad = is_bad(agent)

    def color_key(self):
        if self.bad:
            return "blocked"
        if self.status in ("done", "idle"):
            return "idle"
        if self.task_type in ("building", "research", "checking"):
            return self.task_type
        return "idle"

    def color(self):
        return PALETTE[self.color_key()]

    def position_at(self, t):
        """Where the unit wants to be at time t. Eased travel with a pause at each end."""
        hx, hy = self.home.x, self.home.y
        if self.bad or self.status in ("done", "idle") or self.away is None:
            # small idle drift so working units feel alive
            if self.bad or self.status in ("done", "idle"):
                return hx, hy
            a = 2 * math.pi * (t / 7.0 + self.phase)
            return hx + 3 * math.cos(a), hy + 2 * math.sin(a)
        period = 9.0
        c = (t / period + (self.squad_phase if self.role == "researcher" else self.phase)) % 1.0
        if c < 0.38:
            f = 0.0
        elif c < 0.5:
            f = (c - 0.38) / 0.12
        elif c < 0.88:
            f = 1.0
        else:
            f = 1.0 - (c - 0.88) / 0.12
        f = f * f * (3 - 2 * f)
        return hx + (self.away.x - hx) * f, hy + (self.away.y - hy) * f

    def step(self, t, dt):
        nx, ny = self.position_at(t)
        d = math.hypot(nx - self.x, ny - self.y)
        self.moving = d > 0.6
        if self.moving:
            self.trail.append((self.x, self.y))
            self.trail = self.trail[-14:]
        elif self.trail:
            self.trail = self.trail[1:]
        self.x, self.y = nx, ny


def build_units(state, layout):
    units = []
    for i, agent in enumerate(state["agents"][:TIERS[state["tier"]]]):
        home = layout.home[i] if i < len(layout.home) and layout.home[i] else Slot(*MAP[:2])
        away = layout.away[i] if i < len(layout.away) else None
        units.append(Unit(agent, i, home, away, layout.role_of[i]))
    return units


def sync_units(units, state, layout):
    ids = [a["id"] for a in state["agents"][:TIERS[state["tier"]]]]
    if (not units or units[0].home is None or state.get("_layout_key") != getattr(sync_units, "key", None)
            or [u.id for u in units] != ids):
        sync_units.key = state.get("_layout_key")
        return build_units(state, layout)
    by_id = {a["id"]: a for a in state["agents"]}
    for u in units:
        u.update(by_id[u.id])
    return units


# ---------------------------------------------------------------- drawing helpers

class Fonts:
    def __init__(self, pygame):
        self.pg = pygame
        self.cache = {}

    def _path(self, kind):
        names = {
            "display": ["Oxanium", "Rajdhani", "Chakra Petch", "DejaVu Sans"],
            "mono": ["JetBrains Mono", "DejaVu Sans Mono", "Liberation Mono"],
            "text": ["Inter", "DejaVu Sans"],
        }[kind]
        for n in names:
            p = self.pg.font.match_font(n.replace(" ", "").lower(), bold=False)
            if p:
                return p
        return None

    def get(self, kind, size, weight=None):
        key = (kind, size, weight)
        if key not in self.cache:
            f = self.pg.font.Font(self._path(kind), size)
            if weight and hasattr(f, "set_variation_by_name"):
                try:
                    f.set_variation_by_name(weight)
                except Exception:
                    pass
            self.cache[key] = f
        return self.cache[key]


def text(screen, font, s, pos, color, anchor="topleft", spacing=0):
    """Draw text, optionally with letter spacing. Returns the rect drawn."""
    col = hex_rgb(color) if isinstance(color, str) else color
    if spacing:
        glyphs = [font.render(ch, True, col) for ch in s]
        w = sum(g.get_width() for g in glyphs) + spacing * max(0, len(glyphs) - 1)
        h = font.get_height()
        r = font.render("", True, col).get_rect()
        r.size = (w, h)
        setattr(r, anchor, pos)
        x = r.x
        for g in glyphs:
            screen.blit(g, (x, r.y))
            x += g.get_width() + spacing
        return r
    img = font.render(s, True, col)
    r = img.get_rect()
    setattr(r, anchor, pos)
    screen.blit(img, r)
    return r


def brackets(pg, screen, rect, color, length=14, width=2, inset_px=0):
    x, y, w, h = rect
    x += inset_px
    y += inset_px
    w -= 2 * inset_px
    h -= 2 * inset_px
    x2, y2 = x + w - 1, y + h - 1
    L = length
    col = hex_rgb(color) if isinstance(color, str) else color
    for (cx, cy, sx, sy) in ((x, y, 1, 1), (x2, y, -1, 1), (x, y2, 1, -1), (x2, y2, -1, -1)):
        pg.draw.line(screen, col, (cx, cy), (cx + sx * L, cy), width)
        pg.draw.line(screen, col, (cx, cy), (cx, cy + sy * L), width)


_glow_cache = {}


def glow(pg, radius, color, alpha):
    key = (radius, color, alpha)
    if key not in _glow_cache:
        s = pg.Surface((radius * 2, radius * 2), pg.SRCALPHA)
        col = hex_rgb(color)
        steps = radius
        for i in range(steps, 0, -1):
            a = int(alpha * (1 - i / steps) ** 2)
            pg.draw.circle(s, col + (a,), (radius, radius), i)
        _glow_cache[key] = s
    return _glow_cache[key]


def polygon(pg, screen, shape, x, y, r, color, width=0, angle=0.0):
    if shape == "circle":
        pg.draw.circle(screen, color, (int(round(x)), int(round(y))), int(round(r)), width)
        return
    if shape == "triangle":
        pts = [(0, -r * 1.15), (r, r * 0.8), (-r, r * 0.8)]
    elif shape == "diamond":
        pts = [(0, -r * 1.2), (r * 1.2, 0), (0, r * 1.2), (-r * 1.2, 0)]
    elif shape == "square":
        pts = [(-r * 0.9, -r * 0.9), (r * 0.9, -r * 0.9), (r * 0.9, r * 0.9), (-r * 0.9, r * 0.9)]
    elif shape == "hex":
        pts = [(math.cos(math.radians(60 * i - 30)) * r * 1.1, math.sin(math.radians(60 * i - 30)) * r * 1.1) for i in range(6)]
    else:
        pts = [(0, -r), (r, 0), (0, r), (-r, 0)]
    ca, sa = math.cos(angle), math.sin(angle)
    out = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    pg.draw.polygon(screen, color, out, width)


ROLE_SHAPE = {"researcher": "diamond", "builder": "triangle", "checker": "square", "helper": "circle", "lead": "circle"}


def draw_blip(screen, pg, u, t, size):
    x, y = u.x, u.y
    col = u.color()
    shape = ROLE_SHAPE.get(u.role, "circle")
    # motion trail
    if len(u.trail) > 1:
        n = len(u.trail)
        for i, (tx, ty) in enumerate(u.trail):
            a = int(90 * (i + 1) / n)
            s = pg.Surface((6, 6), pg.SRCALPHA)
            pg.draw.circle(s, hex_rgb(col) + (a,), (3, 3), 2)
            screen.blit(s, (tx - 3, ty - 3))
    # halo
    g = glow(pg, int(size * 3.2), col, 70 if not u.bad else 90)
    screen.blit(g, (x - g.get_width() / 2, y - g.get_height() / 2))
    if u.bad:
        # pulsing red ring
        p = (math.sin(t * 4.0 + u.index) + 1) / 2
        rr = size + 6 + 6 * p
        s = pg.Surface((int(rr * 2 + 6), int(rr * 2 + 6)), pg.SRCALPHA)
        pg.draw.circle(s, hex_rgb(col) + (int(200 - 120 * p),), (s.get_width() // 2, s.get_height() // 2), int(rr), 2)
        screen.blit(s, (x - s.get_width() / 2, y - s.get_height() / 2))
    if u.status == "done":
        polygon(pg, screen, shape, x, y, size, hex_rgb(col), 2)
    else:
        polygon(pg, screen, shape, x, y, size + 1.5, mix(col, PALETTE["bg"], 0.35))
        polygon(pg, screen, shape, x, y, size, hex_rgb(col))
        # bright core
        pg.draw.circle(screen, mix(col, "#FFFFFF", 0.55), (int(round(x)), int(round(y))), max(1, int(size * 0.28)))
    if u.lead:
        ring = hex_rgb(PALETTE["blocked"] if u.bad else PALETTE["lead"])
        pg.draw.circle(screen, ring, (int(round(x)), int(round(y))), int(size + 6), 1)


# ---------------------------------------------------------------- scene

def draw_background(screen, pg, t):
    screen.fill(hex_rgb(PALETTE["bg"]))
    # very subtle vignette: darker toward the edges
    v = getattr(draw_background, "vig", None)
    if v is None:
        small = pg.Surface((64, 40), pg.SRCALPHA)
        for yy in range(40):
            for xx in range(64):
                dx = (xx - 31.5) / 31.5
                dy = (yy - 19.5) / 19.5
                d = min(1.0, math.hypot(dx, dy) / 1.25)
                small.set_at((xx, yy), (0, 0, 0, int(95 * d * d)))
        v = pg.transform.smoothscale(small, (WIDTH, HEIGHT))
        draw_background.vig = v
    screen.blit(v, (0, 0))


def draw_zone(screen, pg, fonts, z):
    x, y, w, h = z.rect
    active = getattr(z, "active", None)
    fill = PALETTE["zone_active"] if active else PALETTE["zone"]
    pg.draw.rect(screen, hex_rgb(fill), z.rect)
    if active:
        line = mix(PALETTE["line"], z.color, 0.55)
    else:
        line = hex_rgb(PALETTE["line"])
    pg.draw.rect(screen, line, z.rect, 1)
    if active:
        bcol = z.color
    elif active is None:
        bcol = mix(PALETTE["bracket"], z.color, 0.55)
    else:
        bcol = PALETTE["bracket"]
    brackets(pg, screen, z.rect, bcol, length=18, width=2)
    if active:
        # thin accent line along the top edge of the active phase
        pg.draw.line(screen, hex_rgb(z.color), (x + 20, y), (x + w - 20, y), 2)

    hx, hy = x + 16, y + 11
    title_col = PALETTE["text"] if active in (None, True) else PALETTE["muted"]
    text(screen, fonts.get("display", 19, "SemiBold"), z.title, (hx, hy), title_col, spacing=2)
    if z.sub:
        text(screen, fonts.get("mono", 11), z.sub, (hx + 1, hy + 27), PALETTE["dim"])
    if active is not None:
        tag = "ACTIVE" if active else ("DONE" if z.done else "STANDBY")
        tf = fonts.get("mono", 11, "Bold")
        tw = tf.size("STANDBY")[0] + 14
        tr = pg.Rect(int(x + w - 16 - tw), int(hy + 3), int(tw), 18)
        if active:
            pg.draw.rect(screen, hex_rgb(z.color), tr)
            text(screen, tf, tag, tr.center, PALETTE["bg"], anchor="center", spacing=1)
        else:
            pg.draw.rect(screen, hex_rgb(PALETTE["line"]), tr, 1)
            text(screen, tf, tag, tr.center, PALETTE["dim"], anchor="center", spacing=1)
    pg.draw.line(screen, hex_rgb(PALETTE["line"]), (x + 14, y + 54), (x + w - 14, y + 54))
    if active:
        pg.draw.line(screen, hex_rgb(z.color), (x + 14, y + 54), (x + 110, y + 54), 2)


def zone_counts(units, key):
    us = [u for u in units if u.home.zone == key or (u.away is not None and False)]
    return us


def fmt_elapsed(sec):
    sec = int(max(0, sec))
    return "%02d:%02d" % (sec // 60, sec % 60)


def draw_top(screen, pg, fonts, state, units, elapsed):
    pg.draw.rect(screen, hex_rgb(PALETTE["panel"]), (0, 0, WIDTH, TOP_H))
    pg.draw.line(screen, hex_rgb(PALETTE["line"]), (0, TOP_H), (WIDTH, TOP_H))
    pg.draw.line(screen, hex_rgb(PALETTE["building"]), (0, TOP_H), (120, TOP_H), 2)
    # logo mark
    polygon(pg, screen, "diamond", 30, TOP_H / 2, 8, hex_rgb(PALETTE["research"]))
    text(screen, fonts.get("display", 22, "Bold"), "ZERG-IT", (48, TOP_H / 2), PALETTE["text"], anchor="midleft", spacing=3)
    text(screen, fonts.get("mono", 12), "COMMAND MAP", (160, TOP_H / 2 + 1), PALETTE["dim"], anchor="midleft", spacing=2)

    tier = state["tier"]
    total = TIERS[tier]
    active = sum(1 for u in units if is_active(u.agent))
    bad = sum(1 for u in units if u.bad)
    cells = [("TIER", TIER_NAMES[tier], PALETTE["text"]),
             ("AGENTS", "%d / %d" % (active, total), PALETTE["text"])]
    if tier == "zerg-it":
        ph = state.get("_phase")
        cells.append(("PHASE", ph.upper() if ph else "NONE", {"research": PALETTE["research"], "build": PALETTE["building"], "check": PALETTE["checking"]}.get(ph, PALETTE["muted"])))
    cells.append(("ALERTS", str(bad), PALETTE["blocked"] if bad else PALETTE["muted"]))
    cells.append(("ELAPSED", fmt_elapsed(elapsed), PALETTE["text"]))
    x = 318
    lf = fonts.get("mono", 10)
    vf = fonts.get("display", 19, "SemiBold")
    for label, val, col in cells:
        text(screen, lf, label, (x, 12), PALETTE["dim"], spacing=1)
        r = text(screen, vf, val, (x, 26), col, spacing=1)
        x = max(r.right, x + lf.size(label)[0]) + 34
        pg.draw.line(screen, hex_rgb(PALETTE["line"]), (x - 17, 14), (x - 17, TOP_H - 14))


def draw_footer(screen, pg, fonts, message, state_path=".zerg-it/state.json"):
    y = HEIGHT - FOOT_H
    pg.draw.line(screen, hex_rgb(PALETTE["line"]), (0, y), (WIDTH, y))
    if message:
        text(screen, fonts.get("mono", 11), message[:150], (16, y + FOOT_H / 2), PALETTE["blocked"], anchor="midleft")
    else:
        shown = state_path
        if len(shown) > 60:
            try:
                rel = os.path.relpath(state_path)
                if not rel.startswith(".."):
                    shown = rel
            except ValueError:
                pass
        if len(shown) > 60:
            shown = ".../" + os.path.basename(state_path)
        text(screen, fonts.get("mono", 11), "STATE  " + shown, (16, y + FOOT_H / 2), PALETTE["dim"], anchor="midleft")
    text(screen, fonts.get("mono", 11), "ESC QUIT", (WIDTH - 16, y + FOOT_H / 2), PALETTE["dim"], anchor="midright")


def roster_groups(state, units):
    tier = state["tier"]
    out = []
    if tier == "zerg-it":
        out.append(("RESEARCH", PALETTE["research"], [u for u in units if u.role == "researcher"]))
        out.append(("BUILD", PALETTE["building"], [u for u in units if u.role == "builder"]))
        out.append(("CHECK", PALETTE["checking"], [u for u in units if u.role == "checker"]))
    elif tier == "super-swarm":
        for s_ in range(5):
            out.append(("SQUAD %d  %s" % (s_ + 1, SQUAD_TOPICS[s_].upper()), PALETTE["research"], units[s_ * 5:(s_ + 1) * 5]))
    elif tier == "mega-swarm":
        for c in range(3):
            out.append(("CREW %s  %s" % ("ABC"[c], CREW_TOPICS[c].upper()), PALETTE["building"], units[c * 5:(c + 1) * 5]))
    else:
        out.append(("TEAM", PALETTE["building"], list(units)))
    return [(a, b, c) for a, b, c in out if c]


def clip(font, s_, maxw):
    if font.size(s_)[0] <= maxw:
        return s_
    while s_ and font.size(s_.rstrip() + "...")[0] > maxw:
        s_ = s_[:-1]
    return s_.rstrip() + "..."


def draw_legend(screen, pg, fonts, x, y, w):
    pg.draw.line(screen, hex_rgb(PALETTE["line"]), (x + 14, y), (x + w - 14, y))
    text(screen, fonts.get("mono", 10, "Bold"), "LEGEND", (x + 14, y + 8), PALETTE["dim"], spacing=1)
    lf = fonts.get("mono", 11)
    legend = [("building", "building"), ("research", "research"), ("checking", "checking"),
              ("idle", "idle or done"), ("blocked", "blocked or error")]
    for i, (k, name) in enumerate(legend):
        cx = x + 22 + (i % 2) * 136
        cyy = y + 32 + (i // 2) * 18
        pg.draw.circle(screen, hex_rgb(PALETTE[k]), (int(cx), int(cyy)), 4)
        text(screen, lf, name, (cx + 12, cyy), PALETTE["muted"], anchor="midleft")
    cyy = y + 32 + 3 * 18
    sx = x + 22
    for role, name in (("researcher", "research"), ("builder", "build"), ("checker", "check")):
        polygon(pg, screen, ROLE_SHAPE[role], sx, cyy, 4.5, hex_rgb(PALETTE["muted"]), 1)
        r = text(screen, lf, name, (sx + 11, cyy), PALETTE["muted"], anchor="midleft")
        sx = r.right + 14
    pg.draw.circle(screen, hex_rgb(PALETTE["lead"]), (int(sx + 3), int(cyy)), 6, 1)
    text(screen, lf, "lead", (sx + 14, cyy), PALETTE["muted"], anchor="midleft")


def draw_side(screen, pg, fonts, state, units, message):
    x, y, w, h = SIDE
    pg.draw.rect(screen, hex_rgb(PALETTE["panel"]), SIDE)
    pg.draw.rect(screen, hex_rgb(PALETTE["line"]), SIDE, 1)
    brackets(pg, screen, SIDE, PALETTE["bracket"], length=14, width=2)
    text(screen, fonts.get("display", 16, "SemiBold"), "ROSTER", (x + 14, y + 10), PALETTE["text"], spacing=2)
    text(screen, fonts.get("mono", 11), "%d UNIT%s" % (len(units), "" if len(units) == 1 else "S"),
         (x + w - 14, y + 14), PALETTE["dim"], anchor="topright")

    counts = {"building": 0, "research": 0, "checking": 0, "idle": 0, "blocked": 0}
    for u in units:
        counts[u.color_key()] += 1
    sy = y + 40
    items = [("building", "BUILD"), ("research", "RESEARCH"), ("checking", "CHECK"), ("idle", "IDLE"), ("blocked", "ALERT")]
    cw = (w - 28) / 5
    for i, (k, name) in enumerate(items):
        cx = x + 14 + cw * i + cw / 2
        text(screen, fonts.get("display", 20, "SemiBold"), str(counts[k]), (cx, sy),
             PALETTE[k] if counts[k] else PALETTE["dim"], anchor="midtop")
        text(screen, fonts.get("mono", 9), name, (cx, sy + 26), PALETTE["dim"], anchor="midtop")
    pg.draw.line(screen, hex_rgb(PALETTE["line"]), (x + 14, sy + 44), (x + w - 14, sy + 44))

    top = sy + 52
    legend_h = 104
    if state["tier"] == "zerg-it":
        # compact two column roster: researchers left, builders and checkers right
        cols = [
            (x + 12, [("RESEARCH", PALETTE["research"], [u for u in units if u.role == "researcher"])]),
            (x + 152, [("BUILD", PALETTE["building"], [u for u in units if u.role == "builder"]),
                       ("CHECK", PALETTE["checking"], [u for u in units if u.role == "checker"])]),
        ]
        colw = 132
        rh = 15
        idf = fonts.get("mono", 11)
        alerts = []
        for cx0, groups in cols:
            cy = top
            for name, col, us in groups:
                if not us:
                    continue
                pg.draw.rect(screen, hex_rgb(col), (cx0, cy + 4, 3, 10))
                text(screen, fonts.get("mono", 11, "Bold"), "%s %d" % (name, len(us)), (cx0 + 9, cy + 2), PALETTE["muted"], spacing=1)
                cy += 19
                for u in sorted(us, key=lambda u: (not u.lead, u.index)):
                    mid = cy + rh / 2
                    polygon(pg, screen, ROLE_SHAPE.get(u.role, "circle"), cx0 + 7, mid, 4, hex_rgb(u.color()))
                    if u.lead:
                        pg.draw.circle(screen, hex_rgb(PALETTE["lead"]), (int(cx0 + 7), int(mid)), 7, 1)
                    text(screen, idf, u.id, (cx0 + 19, mid), PALETTE["blocked"] if u.bad else PALETTE["text"], anchor="midleft")
                    if u.bad:
                        alerts.append(u)
                    elif u.status == "done":
                        text(screen, fonts.get("mono", 10), "done", (cx0 + colw - 4, mid), PALETTE["dim"], anchor="midright")
                    cy += rh
                cy += 8
        ay = y + h - legend_h - 62
        pg.draw.line(screen, hex_rgb(PALETTE["line"]), (x + 14, ay), (x + w - 14, ay))
        text(screen, fonts.get("mono", 10, "Bold"), "ALERTS", (x + 14, ay + 7), PALETTE["blocked"] if alerts else PALETTE["dim"], spacing=1)
        af = fonts.get("mono", 11)
        if not alerts:
            text(screen, af, "none", (x + 14, ay + 24), PALETTE["dim"])
        for i, u in enumerate(alerts[:2]):
            yy = ay + 25 + i * 16
            pg.draw.circle(screen, hex_rgb(PALETTE["blocked"]), (int(x + 19), int(yy + 6)), 3)
            label = "%s  %s" % (u.id, u.task or u.status)
            text(screen, af, clip(af, label, w - 44), (x + 28, yy), PALETTE["blocked"])
        draw_legend(screen, pg, fonts, x, y + h - legend_h, w)
        return

    groups = roster_groups(state, units)
    bottom = y + h - legend_h - 8
    rows = sum(len(g[2]) for g in groups)
    heads = len(groups)
    rh = min(19, (bottom - top - heads * 20) / max(1, rows))
    rh = max(12, rh)
    idf = fonts.get("mono", 11)
    tf = fonts.get("mono", 11)
    cy = top
    for name, col, us in groups:
        pg.draw.rect(screen, hex_rgb(col), (x + 14, cy + 4, 3, 10))
        text(screen, fonts.get("mono", 11, "Bold"), name, (x + 23, cy + 2), PALETTE["muted"], spacing=1)
        cy += 19
        for u in sorted(us, key=lambda u: (not u.lead, u.index)):
            mid = cy + rh / 2
            polygon(pg, screen, ROLE_SHAPE.get(u.role, "circle"), x + 22, mid, 4, hex_rgb(u.color()))
            if u.lead:
                pg.draw.circle(screen, hex_rgb(PALETTE["lead"]), (int(x + 22), int(mid)), 7, 1)
            text(screen, idf, u.id, (x + 36, mid), PALETTE["blocked"] if u.bad else PALETTE["text"], anchor="midleft")
            stw = 52
            task = u.task or u.label
            text(screen, tf, clip(tf, task, (x + w - 14 - stw) - (x + 104) - 8), (x + 104, mid),
                 PALETTE["blocked"] if u.bad else PALETTE["muted"], anchor="midleft")
            text(screen, tf, u.status, (x + w - 14, mid), PALETTE["blocked"] if u.bad else PALETTE["dim"], anchor="midright")
            cy += rh
        cy += 3
    draw_legend(screen, pg, fonts, x, y + h - legend_h, w)


def overlaps(a, b, pad=2):
    return not (a.right + pad <= b.left or b.right + pad <= a.left or a.bottom + pad <= b.top or b.bottom + pad <= a.top)


LABEL_LOG = []  # rects of labels drawn in the last frame, for tests


def label_lines(u, n):
    """Lines of a map label: id, plus the task on small tiers."""
    name = u.id
    if u.bad:
        return [name, (u.task or u.status)[:26]] if (u.task or u.status) else [name]
    if n <= 15:
        detail = u.task
        return [name, detail[:26]] if detail and detail != name else [name]
    return [name]


SUBLABEL_LOG = []


def draw_labels(screen, pg, fonts, state, units, layout):
    n = len(units)
    del LABEL_LOG[:]
    placed = []
    for z in layout.zones:
        placed.append(pg.Rect(z.rect[0], z.rect[1], z.rect[2], 56))
    for r in SUBLABEL_LOG:
        placed.append(r)
    f = fonts.get("mono", 12 if n <= 15 else 11)
    size = 8 if n <= 5 else 7 if n <= 15 else 6 if n <= 25 else 5.5
    if n <= 15:
        wanted = list(units)
    else:
        wanted = [u for u in units if u.lead or u.bad]
    order = sorted(wanted, key=lambda u: (0 if u.bad else 1 if u.lead else 2, u.index))
    for u in order:
        lines = label_lines(u, n)
        col = PALETTE["blocked"] if u.bad else PALETTE["text"]
        imgs = [f.render(t, True, hex_rgb(col if i == 0 or u.bad else PALETTE["muted"])) for i, t in enumerate(lines)]
        w = max(i.get_width() for i in imgs) + 10
        h = sum(i.get_height() for i in imgs) + 4
        gap = size + (13 if (u.lead or u.bad) else 9)
        dx, dy = u.home.dx, u.home.dy
        if u.bad:
            # alerts: prefer a free side so the label does not sit on a neighbour
            cands = ["right", "left", "above", "below"]
        elif n <= 15 and not u.bad:
            # small tiers: labels sit under the blip, leads above
            cands = ["above", "below", "right", "left"] if u.lead else ["below", "above", "right", "left"]
        elif abs(dy) >= abs(dx) and dy < 0:
            cands = ["above", "right", "left", "below"]
        elif abs(dy) >= abs(dx) and dy > 0:
            cands = ["below", "right", "left", "above"]
        elif dx < 0:
            cands = ["left", "above", "below", "right"]
        elif dx > 0:
            cands = ["right", "above", "below", "left"]
        else:
            cands = ["above", "below", "right", "left"]
        zone = next((z for z in layout.zones if pg.Rect(*z.rect).collidepoint(u.x, u.y)), None)
        chosen = None
        for c in cands:
            r = pg.Rect(0, 0, w, h)
            if c == "above":
                r.midbottom = (u.x, u.y - gap)
            elif c == "below":
                r.midtop = (u.x, u.y + gap)
            elif c == "left":
                r.midright = (u.x - gap, u.y)
            else:
                r.midleft = (u.x + gap, u.y)
            r = pg.Rect(int(r.x), int(r.y), w, h)
            if zone and not pg.Rect(*zone.rect).inflate(-6, -6).contains(r):
                continue
            if any(overlaps(r, p, 3) for p in placed):
                continue
            if any(r.inflate(10, 10).collidepoint(v.x, v.y) for v in units if v is not u):
                continue
            chosen = r
            break
        if chosen is None and u.bad:
            # nothing free nearby: try spots further out, then the spot that covers the fewest blips
            def cover(r):
                return sum(1 for v in units if v is not u and r.inflate(10, 10).collidepoint(v.x, v.y))
            best = None
            for mult in (2.2, 3.4, 4.6):
                for c in ("below", "above", "right", "left"):
                    r = pg.Rect(0, 0, w, h)
                    g2 = gap * mult
                    if c == "above":
                        r.midbottom = (u.x, u.y - g2)
                    elif c == "below":
                        r.midtop = (u.x, u.y + g2)
                    elif c == "left":
                        r.midright = (u.x - g2 - w / 2 + gap, u.y)
                    else:
                        r.midleft = (u.x + g2 + w / 2 - gap, u.y)
                    r = pg.Rect(int(r.x), int(r.y), w, h)
                    if zone and not pg.Rect(*zone.rect).inflate(-6, -6).contains(r):
                        continue
                    if any(overlaps(r, p, 3) for p in placed):
                        continue
                    cv = cover(r)
                    if cv == 0:
                        chosen = r
                        break
                    if best is None or cv < best[0]:
                        best = (cv, r)
                if chosen is not None:
                    break
            if chosen is None and best is not None:
                chosen = best[1]
        if chosen is None:
            if not (u.bad or u.lead):
                continue
            for c in ("above", "below", "right", "left"):
                r = pg.Rect(0, 0, w, h)
                if c == "above":
                    r.midbottom = (u.x, u.y - gap)
                elif c == "below":
                    r.midtop = (u.x, u.y + gap)
                elif c == "left":
                    r.midright = (u.x - gap, u.y)
                else:
                    r.midleft = (u.x + gap, u.y)
                r = pg.Rect(int(r.x), int(r.y), w, h)
                if not any(overlaps(r, p, 1) for p in LABEL_LOG + SUBLABEL_LOG) and \
                        not any(r.inflate(10, 10).collidepoint(v.x, v.y) for v in units if v is not u):
                    chosen = r
                    break
            if chosen is None and u.lead and not u.bad:
                # lead is passing under a header or another label: hide this label for now
                continue
            if chosen is None:
                chosen = pg.Rect(int(u.x - w / 2), int(u.y - gap - h), w, h)
        placed.append(chosen)
        LABEL_LOG.append(chosen)
        bg = pg.Surface(chosen.size, pg.SRCALPHA)
        bg.fill(hex_rgb(PALETTE["bg"]) + (225,))
        screen.blit(bg, chosen.topleft)
        pg.draw.rect(screen, hex_rgb(PALETTE["blocked"] if u.bad else PALETTE["line"]), chosen, 1)
        yy = chosen.y + 2
        for im in imgs:
            screen.blit(im, (chosen.centerx - im.get_width() / 2, yy))
            yy += im.get_height()


def draw_scene(screen, pg, fonts, state, units, layout, t, elapsed, message, state_path=".zerg-it/state.json"):
    draw_background(screen, pg, t)
    tier = state["tier"]
    order = {"research": 0, "build": 1, "check": 2}
    for z in layout.zones:
        z.done = bool(z.phase and state.get("_phase") and order[z.phase] < order[state["_phase"]])
        draw_zone(screen, pg, fonts, z)
    # sub labels for squads and crews
    mf = fonts.get("mono", 11)
    del SUBLABEL_LOG[:]

    def sub(s_, pos, col, font=None, **kw):
        font = font or mf
        SUBLABEL_LOG.append(text(screen, font, s_, pos, col, **kw))

    for key, idx, cx in layout.groups:
        z = next(z for z in layout.zones if z.key == key)
        if key == "research":
            yy = z.rect[1] + 64
            sub("SQUAD %d" % (idx + 1), (cx, yy), PALETTE["muted"], anchor="midtop", spacing=1)
            sub(SQUAD_TOPICS[idx], (cx, yy + 15), PALETTE["dim"], anchor="midtop")
        elif key == "build":
            yy = z.rect[1] + 92
            sub("CREW %s" % "ABC"[idx], (cx, yy), PALETTE["muted"], anchor="midtop", spacing=1)
            sub(CREW_TOPICS[idx], (cx, yy + 15), PALETTE["dim"], anchor="midtop")
        elif key == "check":
            yy = z.rect[1] + 64
            sub("CHECK SQUAD %d" % (idx + 1), (cx, yy), PALETTE["muted"], anchor="midtop", spacing=1)
            sub(CHECK_TOPICS[idx], (cx, yy + 15), PALETTE["dim"], anchor="midtop")
        elif key == "bay":
            yy = z.rect[1] + 64
            sub("SQUAD %d" % (idx + 1), (cx, yy), PALETTE["muted"], anchor="midtop", spacing=1)
            sub(SQUAD_TOPICS[idx], (cx, yy + 15), PALETTE["dim"], anchor="midtop")
    n = len(units)
    size = 8 if n <= 5 else 7 if n <= 15 else 6 if n <= 25 else 5.5
    for u in sorted(units, key=lambda u: (u.bad, u.lead)):
        draw_blip(screen, pg, u, t, size)
    draw_labels(screen, pg, fonts, state, units, layout)
    draw_side(screen, pg, fonts, state, units, message)
    draw_top(screen, pg, fonts, state, units, elapsed)
    draw_footer(screen, pg, fonts, message, state_path)


# ---------------------------------------------------------------- loops

def run_pygame(args):
    if args.screenshot:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame
    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("zerg-it command map")
    fonts = Fonts(pygame)
    clock = pygame.time.Clock()

    reader = StateReader(args.state)
    units, state, layout = [], None, None
    t = 0.0
    frames = 0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
        dt = (1.0 / FPS) if args.screenshot else clock.tick(FPS) / 1000.0
        t += dt

        if frames % 15 == 0 or state is None:
            new_state = reader.poll()
            if new_state is not None:
                new_state["_phase"], new_state["_phase_inferred"] = resolve_phase(new_state)
                key = (new_state["tier"], new_state.get("_phase"), tuple(a["id"] for a in new_state["agents"]))
                changed = key != getattr(sync_units, "key", None)
                state = new_state
                state["_layout_key"] = key
                if changed or layout is None:
                    layout = build_layout(state)
                    sync_units.key = None
                units = sync_units(units, state, layout)
        if state is None:
            draw_background(screen, pygame, t)
            text(screen, fonts.get("mono", 16), reader.message or "waiting for state", (WIDTH / 2, HEIGHT / 2),
                 PALETTE["blocked"], anchor="center")
        else:
            for u in units:
                u.step(t, dt)
            draw_scene(screen, pygame, fonts, state, units, layout, t, t, reader.message, args.state)
        pygame.display.flip()

        frames += 1
        if args.screenshot and frames >= args.frames:
            pygame.image.save(screen, args.screenshot)
            running = False
        if args.max_frames and frames >= args.max_frames:
            running = False
    pygame.quit()
    if state is None:
        print(reader.message or "no state", file=sys.stderr)
        return 1
    return 0


def run_terminal(args):
    """Fallback view: clean rich panels in the terminal, refreshed every second."""
    try:
        from rich.console import Console, Group
        from rich.table import Table
        from rich.panel import Panel
        from rich.columns import Columns
        from rich.text import Text
        from rich.live import Live
        from rich import box
    except ImportError:
        print("rich is not installed: pip install rich", file=sys.stderr)
        return 1
    reader = StateReader(args.state)
    start = time.time()
    style = {"building": "#00E5FF", "research": "#A3FF12", "checking": "#FFB020", "idle": "#6B7280", "blocked": "#FF3B30"}
    glyph = {"researcher": "◆", "builder": "▲", "checker": "■", "helper": "●", "lead": "◎"}

    def color_key(a):
        if is_bad(a):
            return "blocked"
        if a.get("status", "working") in ("done", "idle"):
            return "idle"
        tt = a.get("task_type", "idle")
        return tt if tt in ("building", "research", "checking") else "idle"

    def render():
        state = reader.poll()
        if state is None:
            return Panel(Text(reader.message or "waiting for state", style="#FF3B30"), title="ZERG-IT COMMAND",
                         border_style="#1E2B40", box=box.SQUARE)
        tier = state["tier"]
        agents = state["agents"][:TIERS[tier]]
        roles = [role_for(tier, a, i) for i, a in enumerate(agents)]
        active = sum(1 for a in agents if is_active(a))
        bad = sum(1 for a in agents if is_bad(a))
        head = Text()
        head.append("TIER ", style="#56657C")
        head.append(TIER_NAMES[tier] + "   ", style="bold #E6EDF7")
        head.append("ACTIVE ", style="#56657C")
        head.append("%d/%d   " % (active, TIERS[tier]), style="bold #E6EDF7")
        if tier == "zerg-it":
            ph = resolve_phase(state)[0]
            head.append("PHASE ", style="#56657C")
            head.append((ph.upper() if ph else "NONE") + "   ", style="bold " + style.get({"research": "research", "build": "building", "check": "checking"}.get(ph, "idle"), "#8C9BB3"))
        head.append("ALERTS ", style="#56657C")
        head.append("%d   " % bad, style="bold " + ("#FF3B30" if bad else "#8C9BB3"))
        head.append("TIME ", style="#56657C")
        head.append(fmt_elapsed(time.time() - start), style="bold #E6EDF7")

        table = Table(box=box.SIMPLE_HEAD, expand=True, header_style="#8C9BB3", pad_edge=False)
        for col in ("", "id", "role", "task type", "status", "task"):
            table.add_column(col)
        for a, role in zip(agents, roles):
            k = color_key(a)
            st = a.get("status", "working")
            table.add_row(Text(glyph.get(role, "●"), style=style["blocked"] if is_bad(a) else style[k]),
                          Text(a["id"], style="bold #E6EDF7" if is_lead(a) else "#E6EDF7"),
                          role, Text(a.get("task_type", "idle"), style=style[k]),
                          Text(st, style="#FF3B30" if st in ("blocked", "error") else "#8C9BB3"),
                          Text(str(a.get("task", "")), style="#FF3B30" if is_bad(a) else "#8C9BB3"))
        legend = Text()
        for k, name in (("building", "building"), ("research", "research"), ("checking", "checking"),
                        ("idle", "idle or done"), ("blocked", "blocked or error")):
            legend.append("● ", style=style[k])
            legend.append(name + "   ", style="#8C9BB3")
        legend.append("  ◆ research  ▲ build  ■ check", style="#56657C")
        body = Group(head, table, legend)
        panel = Panel(body, title=Text("ZERG-IT COMMAND MAP", style="bold #E6EDF7"), title_align="left", border_style="#3B4E6E", box=box.SQUARE,
                      subtitle=Text(reader.message, style="#FF3B30") if reader.message else None)
        return panel

    if args.once:
        Console().print(render())
        return 0
    with Live(render(), refresh_per_second=2) as live:
        try:
            while True:
                time.sleep(0.5)
                live.update(render())
        except KeyboardInterrupt:
            return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="zerg-it agent visualizer, command-center HUD (starter skeleton)")
    p.add_argument("--state", default=".zerg-it/state.json", help="path to the state JSON file")
    p.add_argument("--screenshot", help="render headless and save one frame to this PNG, then exit")
    p.add_argument("--frames", type=int, default=120, help="frames to simulate before the screenshot")
    p.add_argument("--max-frames", type=int, default=0, help="quit after this many frames (testing)")
    p.add_argument("--terminal", action="store_true", help="terminal fallback using rich")
    p.add_argument("--once", action="store_true", help="with --terminal, print once and exit")
    p.add_argument("--check", action="store_true", help="validate the state file and exit")
    args = p.parse_args(argv)

    if args.check:
        try:
            with open(args.state, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            print("cannot read state:", e)
            return 1
        problems = validate_state(data)
        print("ok" if not problems else "\n".join(problems))
        return 0 if not problems else 1
    if args.terminal:
        return run_terminal(args)
    return run_pygame(args)


if __name__ == "__main__":
    sys.exit(main())
