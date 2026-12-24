#!/usr/bin/env python3
"""manuscript_pictures.py — the places pass's pictures as Hero Studio roster entries (2026-12-23).

manuscript_vn.py puts a place's picture where the reader arrives in it
(lore/manuscripts/<volume>/places.json, the places pass); this lists those
pictures for the user to generate — the user: "Let me know the images to
generate and I will." It never generates anything. Each picture becomes one
scene2d roster entry (role bg, subject places): the place's name, the hour it
is painted at, and the manuscript's own words for it as `canon` (the places
pass copied them word for word), under the volume's own look:

  * vol 8 SCUMM — style `scumm`: "256 color lucasarts/sierra graphic adventure
    video game from the 1990s" (Andy, 2026-12-23); Andy's own 2024 concept
    stills are the reference (Drive: SCUMM/stills; lore/_VOL8_SCUMM.md);
  * vol 9 Por Puesto — style `porpuesto`: "modern south american magickal
    realism" and "south american dreamlink magical realism art inspired by
    venezuela … weird, magickal, 1960s inspired visuals" (Andy, 2026-12-23);
    reference: Drive: por puesto (Runway video, 2024).

vn.json names the look (`picture_style`), the people line (`picture_subject`:
`places` — nobody; `crowd` — Por Puesto's faceless life in motion) and what each
world in places.json is (`worlds`: the {setting} the preamble names). A volume's
`pictures.json` (`{"directions": {place: text}}`, the personality pass) gives a
place its own written art direction: history, life, tics. Entries already in the roster are
left alone (a picture someone has worked on keeps its words); the roster
round-trips byte for byte.

    python3 godot/tools/manuscript_pictures.py lore/manuscripts/vol8_scumm --list   # the list only
    python3 godot/tools/manuscript_pictures.py lore/manuscripts/vol8_scumm          # add the entries
"""
import argparse
import json
import hashlib
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent.parent
SCENES = TOOLS.parent / "resources" / "scenes"
ROSTER = TOOLS / "meshy_roster.json"
sys.path.insert(0, str(TOOLS))
import manuscript_vn as MV  # noqa: E402

HOUR = {"day": "by day", "night": "at night", "dusk": "at dusk", "dawn": "at dawn", "": ""}
CANON_MAX = 6
TAIL = "The place itself, as the quoted words give it; nothing they do not."
# a prompt this tool wrote (either form), which --refresh may rewrite; a prompt
# the user has changed is theirs and is left alone
TOOL_PROMPT = re.compile(r"^(.+?(, (by day|at night|at dusk|at dawn))?\. |(By day|At night|At dusk|At dawn)\. )?"
                         + re.escape(TAIL) + "$")
# with a written direction (pictures.json, the personality pass) the quotes
# still lead and the direction dresses them
TAIL_DIRECTED = "The quoted words come first: the direction dresses the place and never contradicts them."
# the fields --refresh rewrites
OWNED = ("name", "tag", "style", "setting", "subject", "scenes", "prompt", "prompt_name", "prompt_mode", "canon",
         "notes", "prompt_by_tool", "words_language")


def prompt_sha(prompt):
    return hashlib.sha1((prompt or "").encode("utf-8")).hexdigest()[:12]


def tool_owned(entry):
    """Did this tool write the entry's prompt (and nobody has changed it since)?"""
    prompt = entry.get("prompt") or ""
    return bool(TOOL_PROMPT.match(prompt)) or entry.get("prompt_by_tool") == prompt_sha(prompt)


def where_used(vol):
    """{src: [scene ids]} in reading order."""
    out = {}
    for sid in json.loads((SCENES / "index.json").read_text()).get(str(vol), []):
        f = SCENES / f"vol{vol}" / f"{sid}.json"
        if not f.exists():
            continue
        for n in json.loads(f.read_text()).get("nodes", []):
            if n.get("t") == "bg":
                out.setdefault(n.get("src", ""), [])
                if sid not in out[n["src"]]:
                    out[n["src"]].append(sid)
    return out


def chapter_of(scene_id):
    m = re.search(r"_ch(\d+)", scene_id or "")
    return int(m.group(1)) if m else 0


def step_for(progression, chapter):
    """The progression line for a picture first seen in `chapter` ("" when none)."""
    text = ""
    for step in progression:
        if chapter >= int(step.get("from_chapter", 0)):
            text = step.get("text", "")
    return (text.strip() + " ") if text.strip() else ""


def unmarked(t):
    """The map's "(chosen)" marks are for the next reader, not the painter."""
    return re.sub(r"\s*\(chosen\)", "", t or "").strip()


def excerpt(t):
    t = t.strip()
    return t if re.search(r"[.!?”…]$", t) else t + " …"


def pictures(folder):
    cfg = json.loads((folder / "vn.json").read_text(encoding="utf-8"))
    vol = int(cfg["vol"])
    prefix = f"vol{vol}"
    places = MV.load_places(folder)
    pics = MV.place_pictures(places)
    used = where_used(vol)
    worlds = cfg.get("worlds", {})
    style = cfg.get("picture_style", "")
    subject = cfg.get("picture_subject", "places")      # vol 9: "crowd" — life in motion, faceless
    language = cfg.get("picture_language", "")            # vol 9: "Spanish" — the city's own writing
    # (2026-12-23, Andy on Por Puesto: "about 50 percent too many virgens ... if
    # more of the Virgens looked like Aria, or did so as the narrative
    # progressed, that'd be more interesting") a line that changes with the
    # book: the entry takes the last step whose from_chapter it has reached
    progression = sorted(cfg.get("picture_progression", []), key=lambda x: x.get("from_chapter", 0))
    # the personality pass (2026-12-23, Andy on SCUMM: "the prompter needs a
    # personality pass, the imagined small wood needs a boost, more detail and
    # history and life"): a written direction per place, beside the manuscript
    try:
        pictures_json = json.loads((folder / "pictures.json").read_text(encoding="utf-8"))
        directions = pictures_json.get("directions", {})
        # the map pass (2026-12-23, Andy: "topology of small wood and various
        # locales aren't consistent so far"): where each place sits in its
        # world's one map, and what is seen from it; it wins over a direction
        topology = pictures_json.get("topology", {})
    except (OSError, ValueError):
        directions, topology = {}, {}
    out = []
    for slug, p in places.get("places", {}).items():
        if slug not in pics:
            continue
        info = pics[slug]
        for hour in [info["base"]] + info["variants"]:
            src = MV.place_src(prefix, slug, hour if hour != info["base"] else "", pics)
            stem = Path(src).stem
            scenes = used.get(src, [])
            if not scenes:
                continue
            name = p["name"] + (f" ({hour})" if hour else "")
            canon = [{"src": f"vol{vol}/{scenes[0]}.json", "text": excerpt(t)} for t in p.get("text", [])[:CANON_MAX]]
            e = {
                "slug": stem, "kind": "scene2d", "name": name,
                "file": f"backgrounds/{stem}.jpg", "vol": [vol], "keys": [stem],
                "tag": f"vol{vol} · BG · {p['name']}" + (f" · {hour}" if hour else ""),
                "aspect": "16:9", "pose": None, "role": "bg",
            }
            if style:
                e["style"] = style
            if language:
                e["words_language"] = language
            setting = worlds.get(p.get("world", ""), "")
            if setting:
                e["setting"] = setting
            e.update({
                "subject": subject,
                "scenes": scenes,
                # (2026-12-23) the name rides once, in the description's head, and
                # the prompt does not repeat it: a name said three times came back
                # painted on a sign ("ARCADEUM — A LIBRARY OF GAMES")
                "prompt": (HOUR[hour].capitalize() + ". " if hour else "")
                          + ((directions[slug].strip() + " ") if directions.get(slug) else "")
                          + (("Where it sits (its world's one map; where anything above disagrees, this wins): "
                              + unmarked(topology[slug]["where"]) + " What is seen from it: "
                              + unmarked(topology[slug]["sees"]) + " ")
                             if topology.get(slug) else "")
                          + step_for(progression, chapter_of(scenes[0]))
                          + (TAIL_DIRECTED if directions.get(slug) else TAIL),
                "prompt_name": p["name"],
                "prompt_mode": "append",
                "canon": canon,
                "notes": "PLACES PASS (draft 3, 2026-12-23): a place the reader arrives in, read from the "
                         f"manuscript (lore/manuscripts/{folder.name}/places.json); `canon` is the manuscript's "
                         "own words for it. The text visits it "
                         f"{info['count']} time(s); this picture is painted "
                         + (f"{HOUR[hour]}." if hour else "at no particular hour.")
                         + " Generated by the user in Hero Studio (manuscript_pictures.py lists it).",
                "_count": info["count"],
            })
            e["prompt_by_tool"] = prompt_sha(e["prompt"])
            out.append(e)
    out.sort(key=lambda e: -e["_count"])
    return vol, out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder", nargs="+", help="lore/manuscripts/<volume>")
    ap.add_argument("--list", action="store_true", help="print the list; write nothing")
    ap.add_argument("--top", type=int, default=0, help="print only the first N per volume")
    ap.add_argument("--refresh", action="store_true",
                    help="rewrite this tool's fields on entries already in the roster whose prompt it wrote")
    a = ap.parse_args(argv)
    text = ROSTER.read_text(encoding="utf-8")
    roster = json.loads(text)
    have = {e["slug"] for e in roster["entries"]}
    by_slug = {e["slug"]: e for e in roster["entries"]}
    added = refreshed = 0
    for f in a.folder:
        vol, entries = pictures(Path(f).resolve())
        new = [e for e in entries if e["slug"] not in have]
        print(f"vol {vol}: {len(entries)} picture(s) for its places · {len(new)} not in the roster yet")
        for i, e in enumerate(entries[:a.top or None]):
            mark = " " if e["slug"] in have else "+"
            print(f"  {mark} {i + 1:3d}. {e['slug']:44s} ×{e['_count']:<3d} {e['name']}")
        for e in new:
            e.pop("_count", None)
            roster["entries"].append(e)
            have.add(e["slug"])
            added += 1
        if a.refresh:
            for e in entries:
                old = by_slug.get(e["slug"])
                if old is None or old is e or not tool_owned(old):
                    continue
                for k in OWNED:
                    if k in e:
                        old[k] = e[k]
                refreshed += 1
    if a.refresh:
        print(f"refreshed {refreshed} entr{'y' if refreshed == 1 else 'ies'} this tool wrote")
    if (added or refreshed) and not a.list:
        ROSTER.write_text(json.dumps(roster, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {ROSTER.relative_to(ROOT)}: {added} added, {refreshed} refreshed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
