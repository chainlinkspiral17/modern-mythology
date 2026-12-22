#!/usr/bin/env python3
"""Rules audit for every TAROT GAUNTLET scenario (2026-12-20).

Reads the engine (scenes/games/TarotGauntletGame.gd) to learn which effect
kinds, requirement kinds and win/loss keys it handles, then walks every
resources/games/<arcana>/setup_*.json the way _load_data does and reports
what a player would run into:

  effect_unhandled     a card / Gravity / item effect the engine logs as
                       "(unhandled effect)" and skips
  requirement_ignored  a card gate whose kind falls through _check_requirement
                       to `return true` (the card plays anywhere); gates inside
                       an `any_of` {of: [...]} group are checked too
  requirement_unworded a gate _describe_requirement has no words for, so the
                       "(needs …)" line shows the raw kind
  named_win_advisory   a named win key (require_tab_settled …) that no card in
                       the scenario can set, so the engine can't check it
  named_loss_advisory  the same for a named loss key (sat_on_the_stool …)
  orphan_space         a space the scenario adds with no edges (advisory: the
                       engine ties it to the start space until it gets real ones)
  unreachable          a visitor arrives on a space with no path from the start
  no_threshold         no door the player can walk to
  broken               a reference to a card / visitor / space that doesn't load

Run from godot/:  python3 tools/audit_gauntlet_rules.py [-v] [--json out.json]
Exit 1 if anything is `broken`, unhandled, ignored or unworded (the advisory lists are
authoring backlog, not failures).
"""
import json, re, sys
from collections import defaultdict, deque
from pathlib import Path

GODOT = Path(__file__).resolve().parent.parent
ENGINE = (GODOT / "scenes/games/TarotGauntletGame.gd").read_text()
DATA = GODOT / "resources/games"


def func_body(name):
    m = re.search(r"^func %s\(.*?$" % re.escape(name), ENGINE, re.M)
    rest = ENGINE[m.end():]
    nxt = re.search(r"^func ", rest, re.M)
    return rest[: nxt.start() if nxt else len(rest)]


def match_labels(body):
    out = set()
    for line in body.splitlines():
        if line.startswith("\t\t") and not line.startswith("\t\t\t"):
            m = re.match(r'^\s*((?:"[a-z0-9_]+"\s*,\s*)*"[a-z0-9_]+")\s*:', line)
            if m:
                out.update(re.findall(r'"([a-z0-9_]+)"', m.group(1)))
    return out


EFFECTS = match_labels(func_body("_resolve_effect"))
REQS = match_labels(func_body("_check_requirement"))
# Requirement kinds the "(needs …)" line has words for; has_<stat>_at_least
# is worded by a generic rule.
REQ_WORDS = match_labels(func_body("_describe_requirement"))


def req_worded(kind):
    return kind in REQ_WORDS or (kind.startswith("has_") and kind.endswith("_at_least"))


def flat_reqs(reqs, where, out, iss):
    """Requirements with any_of groups opened up; malformed turn_at_least /
    any_of entries go to `broken`."""
    for r in reqs or []:
        if not isinstance(r, dict):
            continue
        kind = r.get("kind", "")
        out.append((kind, where))
        if kind == "turn_at_least" and not isinstance(r.get("turn", r.get("n")), int):
            iss["broken"].append(f"turn_at_least without a whole-number 'turn' ({where})")
        if kind == "any_of":
            sub = r.get("of")
            if not isinstance(sub, list) or not sub:
                iss["broken"].append(f"any_of without a list of requirements in 'of' ({where})")
            else:
                flat_reqs(sub, where, out, iss)
COND_READ = set(re.findall(r'\.get\("((?:require_|inertia_max|visitors_claimed_max|stagnation_max|doubt_max|steamboat_|river_|master_reel|ledger_|signal_)[a-z0-9_]*)"', ENGINE))
SETTERS = {"set_flag", "set_meta", "increment_meta"}


def load(p):
    try:
        return json.loads(Path(p).read_text())
    except FileNotFoundError:
        return {}


def walk(effects, sink, where, settable):
    for e in effects or []:
        if not isinstance(e, dict):
            continue
        sink.append((e.get("kind", ""), where))
        if e.get("kind") in SETTERS and e.get("key"):
            settable.add(e["key"])
        for k in ("then", "else", "effects"):
            if isinstance(e.get(k), list):
                walk(e[k], sink, where, settable)
        for opt in e.get("options", []) or []:
            if isinstance(opt, dict):
                walk(opt.get("effects", []), sink, where, settable)


def named_key(key, value):
    n = key[len("require_"):] if key.startswith("require_") else key
    if n.startswith("not_") and isinstance(value, bool):
        n = n[4:]
    for suf in ("_at_least", "_min"):
        if n.endswith(suf) and not isinstance(value, bool):
            n = n[: -len(suf)]
    return n


def audit(arcana, path):
    sid = path.stem[len("setup_"):]
    s = load(path)
    iss = defaultdict(list)
    loc_id = s.get("location", "")
    loc = load(DATA / "locations" / f"{loc_id}.json")
    if not loc:
        iss["broken"].append(f"location '{loc_id}' has no JSON")
    cards = {c["id"]: c for c in load(DATA / "framework/action_tableau_core.json").get("cards", [])}
    for c in load(DATA / arcana / "action_cards.json").get("cards", []):
        locs = c.get("available_in_locations", [])
        if not locs or loc_id in locs:
            cards[c["id"]] = c
    for c in s.get("scenario_action_cards", []):
        cards[c["id"]] = c
    vdef = load(DATA / arcana / "visitors.json")
    visitors = {v["id"]: v for v in vdef.get("visitors", [])}
    for v in s.get("scenario_visitors", []):
        visitors[v["id"]] = v
    passive = {v["id"] for v in vdef.get("passive_witnesses", [])}
    spaces = {sp["id"]: sp for sp in loc.get("spaces", [])}
    for sp in s.get("scenario_spaces_additions", []):
        spaces[sp["id"]] = sp
    adj = defaultdict(set)
    for a, bs in (loc.get("adjacency", {}) or {}).items():
        for b in bs:
            adj[a].add(b); adj[b].add(a)
    extra = s.get("scenario_adjacency_additions", [])
    for pr in extra if isinstance(extra, list) else []:
        if isinstance(pr, list) and len(pr) >= 2:
            adj[pr[0]].add(pr[1]); adj[pr[1]].add(pr[0])
    # The engine ties an added space with no edges to the room's start
    # space (TarotGauntletGame._load_data); model that, and list them.
    hub = next((sp["id"] for sp in loc.get("spaces", []) if sp.get("is_start")), None) \
        or next((sp["id"] for sp in loc.get("spaces", [])), None)
    for sp in s.get("scenario_spaces_additions", []):
        if not adj[sp["id"]] and hub and sp["id"] != hub:
            adj[sp["id"]].add(hub); adj[hub].add(sp["id"])
            iss["orphan_space"].append(f"{sp['id']} (no edges; the engine links it to {hub})")
    eff, reqs, settable = [], [], set()
    for cid, c in cards.items():
        walk(c.get("effects", []), eff, f"card:{cid}", settable)
        flat_reqs(c.get("requires", []), f"card:{cid}", reqs, iss)
    gp = DATA / arcana / f"gravity_deck_{sid}.json"
    grav = load(gp) if gp.exists() else load(DATA / arcana / "gravity_deck.json")
    for g in grav.get("cards", []):
        walk(g.get("effects", []), eff, f"gravity:{g.get('id')}", settable)
    items = load(DATA / arcana / "items.json").get("items", {})
    for iid, it in (items.items() if isinstance(items, dict) else []):
        for k in ("on_pickup", "side_effects", "on_use"):
            walk(it.get(k, []), eff, f"item:{iid}", set())
    for d in s.get("scenario_deadlines", []):
        if d.get("key"):
            settable.add(d["key"])
    for d in s.get("scenario_deadlines", []):
        u = d.get("unless", "")
        if u and u not in settable:
            iss["broken"].append(f"deadline '{d.get('key')}' waits on '{u}', which no card sets")
    # Spaces that scenario cards name must be on this board.
    def _pos_names(objs):
        for o in objs or []:
            if not isinstance(o, dict):
                continue
            for k in ("pos", "at_pos"):
                if isinstance(o.get(k), str) and o.get(k) not in ("", "player_pos"):
                    yield o[k]
            for k in ("any_of", "positions"):
                if isinstance(o.get(k), list):
                    yield from (x for x in o[k] if isinstance(x, str))
            for k in ("then", "else", "effects"):
                if isinstance(o.get(k), list):
                    yield from _pos_names(o[k])
            for opt in o.get("options", []) if isinstance(o.get("options"), list) else []:
                if isinstance(opt, dict):
                    yield from _pos_names(opt.get("effects", []))
    for c in s.get("scenario_action_cards", []):
        for pn in set(_pos_names(c.get("requires", []))) | set(_pos_names(c.get("effects", []))):
            if pn not in spaces:
                iss["broken"].append(f"scenario card '{c.get('id')}' names space '{pn}', which isn't on this board")
    tstat = (s.get("starting_state", {}) or {}).get("tension_stat", "")
    aliases = ({f"lose_{tstat}", f"gain_{tstat}"} if tstat else set()) | {"lose_indecision"}
    for kind, where in eff:
        if kind and kind not in EFFECTS and kind not in aliases:
            iss["effect_unhandled"].append(f"{kind} ({where})")
    for kind, where in reqs:
        if kind and kind not in REQS:
            iss["requirement_ignored"].append(f"{kind} ({where})")
        elif kind and not req_worded(kind):
            iss["requirement_unworded"].append(f"{kind} ({where}): the card's \"needs\" line would show the raw kind")
    st = s.get("starting_state", {})
    for cid in st.get("starting_hand", []):
        if cid not in cards:
            iss["broken"].append(f"starting_hand card '{cid}' isn't available at {loc_id}")
    start = st.get("player_pos") or next((k for k, v in spaces.items() if v.get("is_start")), None)
    reach = set()
    if start in spaces:
        q = deque([start]); reach.add(start)
        while q:
            x = q.popleft()
            for y in adj[x]:
                if y not in reach and y in spaces:
                    reach.add(y); q.append(y)
    else:
        iss["broken"].append(f"start '{start}' isn't a space")
    for vid in s.get("visitors_present_at_start", []):
        if vid not in visitors:
            iss["broken"].append(f"visitor at start '{vid}' undefined" + (" (it's a passive_witness, which the engine doesn't load)" if vid in passive else ""))
    for e in s.get("visitor_schedule", []):
        vid, sp = e.get("visitor"), e.get("arrival_space")
        if vid not in visitors:
            iss["broken"].append(f"scheduled visitor '{vid}' undefined")
        if sp and sp not in spaces:
            iss["broken"].append(f"'{vid}' arrives at '{sp}', which isn't a space")
        elif sp and sp not in reach:
            iss["unreachable"].append(f"'{vid}' arrives at '{sp}' with no path from {start}")
    thr = [k for k, v in spaces.items() if v.get("kind") == "threshold"]
    if not any(t in reach for t in thr):
        iss["no_threshold"].append(f"no door reachable from {start} (doors: {thr})")
    for k, v in s.get("win_conditions", {}).items():
        if k in COND_READ or k == "description":
            continue
        (iss["named_win_live"] if named_key(k, v) in settable else iss["named_win_advisory"]).append(k)
    for k, v in s.get("loss_conditions", {}).items():
        if k in COND_READ:
            continue
        (iss["named_loss_live"] if v is True and named_key(k, v) in settable else iss["named_loss_advisory"]).append(k)
    return {"scenario": f"{arcana}/{sid}", "difficulty": s.get("difficulty", "?"),
            "issues": {k: sorted(set(v)) for k, v in iss.items()}}


def main():
    only = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")), "")
    rows = [audit(d.name, p) for d in sorted(x for x in DATA.iterdir() if x.is_dir())
            for p in sorted(d.glob("setup_*.json"))
            if not only or d.name == only or f"{d.name}/{p.stem[6:]}" == only]
    tot, hit = defaultdict(int), defaultdict(int)
    for r in rows:
        for k, v in r["issues"].items():
            tot[k] += len(v); hit[k] += 1
    print(f"engine: {len(EFFECTS)} effect kinds · {len(REQS)} requirement kinds · {len(COND_READ)} win/loss keys")
    print(f"scenarios: {len(rows)}")
    for k in sorted(tot):
        print(f"  {k:22s} {tot[k]:4d} in {hit[k]:2d} scenarios")
    if "-v" in sys.argv:
        for r in rows:
            if r["issues"]:
                print(f"\n== {r['scenario']} ({r['difficulty']})")
                for k, v in r["issues"].items():
                    for x in v:
                        print(f"   {k}: {x}")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))
    bad = sum(tot[k] for k in ("broken", "effect_unhandled", "requirement_ignored", "requirement_unworded"))
    sys.exit(1 if bad else 0)


main()
