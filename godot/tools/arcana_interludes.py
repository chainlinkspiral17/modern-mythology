#!/usr/bin/env python3
"""arcana_interludes.py — the Major Arcana prologue as interludes between Volumes 4 and 5.

Andy, 2026-12-25: "the major arcana prologue should be broken into multiple
interludes between vol 4 and 5." and "remove the doubles."

resources/scenes/vol5_interludes.json is the one place that says which scenes
make an interlude, in what order and under what title. This script writes that
into everything that reads it:

  * each scene's "chapter" ("Interlude 3"), "between" and shown episode number
  * the channel page of every Whispers interlude (only its own episodes) and
    where each episode, and "Leave it.", goes next
  * Volume 5's play order in index.json
  * the channel theme's scene list in music_catalog.json and the new pages'
    trip level in trip_direction.json
  * the retired scenes' line in tools/scene_allowlist.txt

    python3 godot/tools/arcana_interludes.py           # write
    python3 godot/tools/arcana_interludes.py --check   # exit 1 if anything is out of step
    python3 godot/tools/arcana_interludes.py --locks on    # interludes wait for what was read (off: all open)

Scene ids never change (paintings, sets and saves point at them), and no node
moves inside an existing scene, so a save made before the split opens where it
was. Idempotent.
"""
import json
import re
import sys
from pathlib import Path

GODOT = Path(__file__).resolve().parent.parent
SCENES = GODOT / "resources" / "scenes"
VOL5 = SCENES / "vol5"
PLAN = SCENES / "vol5_interludes.json"
CATALOG = GODOT / "resources" / "music_catalog.json"
TRIP = GODOT / "resources" / "vn" / "trip_direction.json"
ALLOW = GODOT / "tools" / "scene_allowlist.txt"
PRE = "vol5_prelude_arcana_"
HUB = PRE + "whispers"            # the first Whispers interlude keeps the old page's id
DOOR = PRE + "channel"            # and its way in
EP_WORDS = re.compile(r"ep\. ?\d+ · (.*)$", re.S)


class Out:
    """The files as they should be, compared with the files as they are."""

    def __init__(self):
        self.files = {}

    def put(self, path, text):
        self.files[Path(path)] = text

    def put_json(self, path, data, indent):
        path = Path(path)
        old = path.read_text(encoding="utf-8") if path.exists() else "\n"
        self.put(path, json.dumps(data, indent=indent, ensure_ascii=False) + ("\n" if old.endswith("\n") else ""))

    def stale(self):
        return [p for p, t in self.files.items() if not p.exists() or p.read_text(encoding="utf-8") != t]


def load(sid):
    return json.loads((VOL5 / f"{sid}.json").read_text(encoding="utf-8"))


def head(scene, label, between, plate=None):
    """`chapter` / `between` / `plate`, in one fixed place in the file."""
    out = {}
    for k, v in scene.items():
        if k in ("between", "plate", "retired"):
            continue
        out[k] = label if k == "chapter" else v
        if k == "chapter":
            out["between"] = between
            if plate:
                out["plate"] = plate
    return out


def last_jump(scene, target):
    node = scene["nodes"][-1]
    if node.get("t") != "jump":
        sys.exit(f"{scene['id']}: does not end on a jump")
    node["scene"] = target


def keep_card(scene):
    """A title page opens this scene now, and the engine drops the cards that
    follow one as repeats. This one says something the title does not."""
    for n in scene["nodes"]:
        if n.get("t") == "interlude":
            n["keep"] = True
            return


def check_unlocks(plan):
    """Every flag an interlude waits for is one that Volumes 1 to 4 set."""
    known = set()
    for v in "1234":
        for f in (SCENES / f"vol{v}").glob("*.json"):
            known |= {n.get("key") for n in json.loads(f.read_text(encoding="utf-8"))["nodes"] if n.get("t") == "flag"}
    for g in plan["interludes"]:
        for flag in (k for way in g.get("unlock", []) for k in way):
            if flag not in known:
                sys.exit(f"{g['title']}: nothing in Volumes 1 to 4 sets {flag!r}")


def set_locks(on):
    text = PLAN.read_text(encoding="utf-8")
    new = re.sub(r'"all_open": (true|false)', f'"all_open": {"false" if on else "true"}', text)
    PLAN.write_text(new, encoding="utf-8")
    print("interludes 2 and on wait for what was read" if on else "every interlude is open")


def build():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    check_unlocks(plan)
    words, between = plan["channel"], plan["between"]
    groups = plan["interludes"]
    out, order, hubs = Out(), [], []

    # every interlude's first scene, so that each can hand over to the next
    doors, whispers_seen = [], 0
    for i, g in enumerate(groups, 1):
        if "episodes" in g:
            whispers_seen += 1
            g["hub"] = HUB if whispers_seen == 1 else f"{HUB}_{i}"
            hubs.append(g["hub"])
            doors.append(DOOR if whispers_seen == 1 else g["hub"])
        else:
            doors.append(PRE + g["scenes"][0])
    doors.append(plan["then"])

    n_ep, first_label = 0, "Interlude %d" % (1 + next(k for k, g in enumerate(groups) if "episodes" in g))
    for i, g in enumerate(groups, 1):
        label, nxt = f"Interlude {i}", doors[i]
        if "scenes" in g:
            ids = [PRE + s for s in g["scenes"]]
            for k, sid in enumerate(ids):
                sc = head(load(sid), label, between, g.get("plate") if k == 0 else None)
                if k == 0:
                    sc["title"] = g["title"]
                    if not g.get("plate"):
                        keep_card(sc)
                last_jump(sc, ids[k + 1] if k + 1 < len(ids) else nxt)
                out.put_json(VOL5 / f"{sid}.json", sc, 2)
            order += ids
            continue

        opts, eps = [], []
        for ep in g["episodes"]:
            sid = PRE + ep
            n_ep += 1
            sc = head(load(sid), label, between)
            m = EP_WORDS.search(sc["title"])
            if not m:
                sys.exit(f"{sid}: no episode name in its title")
            name = m.group(1)
            sc["title"] = words["episode_title"].format(n=n_ep, name=name)
            for node in sc["nodes"]:
                if node.get("t") == "interlude" and EP_WORDS.search(node.get("text", "")):
                    node["text"] = words["episode_card"].format(n=n_ep, name=EP_WORDS.search(node["text"]).group(1))
                    break
            last_jump(sc, g["hub"])
            out.put_json(VOL5 / f"{sid}.json", sc, 2)
            opts.append({"text": words["option"].format(n=n_ep, name=name), "scene": sid})
            eps.append(sid)
        # "Leave it." falls through to a jump: a choice cuts straight to its
        # scene, a jump brings the next interlude's title page
        opts.append({"text": words["leave"]})

        hub = head(load(HUB), label, between)
        door = load(DOOR)
        choice = next(k for k, n in enumerate(hub["nodes"]) if n["t"] == "choice")
        lead = hub["nodes"][:choice]
        ask = {**hub["nodes"][choice], "opts": opts}
        if g["hub"] == HUB:
            door = head(door, label, between)
            door["title"] = g["title"]
            keep_card(door)
            out.put_json(VOL5 / f"{DOOR}.json", door, 2)
            hub["nodes"] = lead + [ask, {"t": "jump", "scene": nxt}]
            order.append(DOOR)
        else:
            hub["id"], hub["title"] = g["hub"], g["title"]
            card = dict(next(n for n in door["nodes"] if n["t"] == "interlude"))
            flag = f"vol5_prelude_whispers_{i}_opened"
            lead = [n for n in lead if n["t"] != "interlude" and n["t"] != "flag"]
            hub["nodes"] = lead + [{**card, "keep": True, "when_not_flag": flag},
                                   {"t": "flag", "key": flag, "val": True},
                                   ask, {"t": "jump", "scene": nxt}]
        out.put_json(VOL5 / f"{g['hub']}.json", hub, 2)
        order += [g["hub"]] + eps

    # out of play, still on disk: it goes on to the interlude it stood in
    retired = [PRE + s for s in plan["retired"]]
    for sid in retired:
        sc = {}
        for k, v in head(load(sid), first_label, between).items():
            sc[k] = v
            if k == "chapter":
                sc["retired"] = True
        last_jump(sc, HUB)
        out.put_json(VOL5 / f"{sid}.json", sc, 2)

    index = json.loads((SCENES / "index.json").read_text(encoding="utf-8"))
    index["5"] = order + [s for s in index["5"] if not s.startswith(PRE)]
    out.put_json(SCENES / "index.json", index, 1)

    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    for e in cat:
        ch = e.get("chapters") or []
        if HUB in ch:
            e["chapters"] = [s for s in ch if not s.startswith(HUB)] + hubs
    out.put_json(CATALOG, cat, 1)

    trip = json.loads(TRIP.read_text(encoding="utf-8"))
    old = {k: v for k, v in trip["scenes"].items() if not (k.startswith(HUB + "_") and k not in hubs)}
    new = {}
    for k, v in old.items():
        new[k] = v
    for h in hubs:
        if HUB in old:
            new.setdefault(h, dict(old[HUB]))
    trip["scenes"] = dict(sorted(new.items())) if list(old) == sorted(old) else new
    out.put_json(TRIP, trip, 1)

    allow = ALLOW.read_text(encoding="utf-8")
    missing = [s for s in retired if s not in allow.split()]
    if missing:
        allow = allow.rstrip("\n") + "\n#\n# --- Vol 5 interludes: scenes taken out of play (vol5_interludes.json, \"retired\").\n" \
            + "\n".join(missing) + "\n"
    out.put(ALLOW, allow)
    gone = [p for p in VOL5.glob("vol5_prelude_arcana_whispers_*.json") if p.stem not in hubs]
    return out, gone, n_ep, len(groups)


def main():
    if "--locks" in sys.argv:
        want = sys.argv[sys.argv.index("--locks") + 1:][:1]
        if want not in (["on"], ["off"]):
            sys.exit("--locks on | off")
        set_locks(want == ["on"])
        return 0
    out, gone, n_ep, n = build()
    stale = out.stale()
    if "--check" in sys.argv:
        for p in stale + gone:
            print(f"out of step: {p.relative_to(GODOT)}")
        print(f"arcana_interludes · {n} interludes · {n_ep} episodes · {len(stale) + len(gone)} file(s) out of step")
        return 1 if stale or gone else 0
    for p in stale:
        p.write_text(out.files[p], encoding="utf-8")
        print(f"wrote {p.relative_to(GODOT)}")
    for p in gone:
        p.unlink()
        print(f"removed {p.relative_to(GODOT)}")
    print(f"arcana_interludes · {n} interludes · {n_ep} episodes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
