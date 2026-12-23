#!/usr/bin/env python3
"""vol6_voice_pass.py — the Planned Community voice rewrite, applied (2026-12-22).

Andy: "the dialogue is all around terrible. stilted, robotic, monotone ...
these young people don't feel like teenagers ... They need personalities and
quirks and humor and playfulness ... banter, not listing what has happened and
what should happen ... a journey with them, not being told of their
coordinates at all times ... the chief should be a threatening authority
figure ... more conflict, more stakes to the first half." The rules are in
lore/_VOL6_VOICES.md; the new words live in godot/tools/vol6_voice/*.py, one
file per draft, each a dict of edits:

    TEXT    {(scene, node): "new text"}              the line's words (cues kept as written)
    CHAR    {(scene, node): ("Speaker", "expr")}     the line moves to another speaker
    OPTS    {(scene, node): ["option 1", ...]}        a choice's option texts, in order
    RETIRE  {(scene, node): "why"}                   a narration line that only logged
                                                     coordinates: kept in place as "retired"
    CARD    {(scene, node): {"text": .., "sub": ..}} an interlude card's title / subtitle
                                                     (its clock time is a coordinate too)
    BG      {(scene, node): "3d:preset"}             a background node's set (a line moved
                                                     to the right car, room or street)

Voiced chapters: no node is inserted or removed (takes, cues and choices point
at node positions). Every changed line is recorded in
godot/tools/voice_rewrites.json — its take still says the old words; the Voice
Studio marks it for a new take.

    python3 godot/tools/vol6_voice_pass.py vol6_voice/draft1_sam.py [--dry-run]
"""
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
GODOT = TOOLS.parent
SCENES = GODOT / "resources" / "scenes"
LOG = TOOLS / "voice_rewrites.json"


def spans_of(s):
    m = re.search(r'"nodes"\s*:\s*\[', s)
    pos = m.end()
    dec = json.JSONDecoder()
    spans = []
    while True:
        while s[pos] in " \t\r\n,":
            pos += 1
        if s[pos] == "]":
            break
        _, end = dec.raw_decode(s, pos)
        spans.append((pos, end))
        pos = end
    return spans


FILE_ASCII = [True]      # the scene file's own style: \u escapes (True) or raw characters


def _replace_value(obj_text, key, old_val, new_val):
    """Replace "key": <old_val> inside one node's own text, keeping its layout
    and the file's way of writing non-ASCII characters."""
    for ea in (True, False):
        jo = json.dumps(old_val, ensure_ascii=ea)
        pat = re.compile(r'("%s"\s*:\s*)%s' % (re.escape(key), re.escape(jo)))
        if len(pat.findall(obj_text)) == 1:
            return pat.sub(lambda m: m.group(1) + json.dumps(new_val, ensure_ascii=FILE_ASCII[0]), obj_text, count=1)
    raise ValueError(f"cannot find {key}={old_val!r}")


def _insert_key(obj_text, key, val):
    close = obj_text.rstrip().rfind("}")
    p = len(obj_text[:close].rstrip())
    if "\n" in obj_text[:close]:
        line = obj_text[:p].rsplit("\n", 1)[-1]
        indent = line[:len(line) - len(line.lstrip())]
        return obj_text[:p] + ",\n" + indent + json.dumps(key) + ": " + json.dumps(val, ensure_ascii=False) + obj_text[p:]
    return obj_text[:p] + ", " + json.dumps(key) + ": " + json.dumps(val, ensure_ascii=False) + obj_text[p:]


def scene_file(sid):
    hits = sorted(SCENES.glob(f"vol*/{sid}.json"))
    if not hits:
        raise SystemExit(f"no scene {sid}")
    return hits[0]


def load_spec(path):
    p = Path(path)
    if not p.is_absolute():
        p = TOOLS / p
    spec = importlib.util.spec_from_file_location("voice_draft", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {k: getattr(mod, k, {}) for k in ("TEXT", "CHAR", "OPTS", "RETIRE", "CARD", "BG")}


def apply(spec, dry=False):
    by_scene = {}
    for kind in ("TEXT", "CHAR", "OPTS", "RETIRE", "CARD", "BG"):
        for (sid, i), v in spec[kind].items():
            by_scene.setdefault(sid, []).append((i, kind, v))
    try:
        log = json.loads(LOG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        log = {"_comment": "Lines whose words were rewritten after their voice take was made "
                           "(vol6_voice_pass.py). The take still says the old words; the Voice Studio "
                           "marks these for a new take. Remove an entry once its new take is kept.",
               "lines": {}}
    today = date.today().isoformat()
    changed = 0
    for sid, edits in sorted(by_scene.items()):
        f = scene_file(sid)
        s = f.read_text(encoding="utf-8")
        data = json.loads(s)
        n0 = len(data["nodes"])
        FILE_ASCII[0] = not any(ord(c) > 127 for c in s)
        for i, kind, v in sorted(edits, key=lambda e: e[0]):
            spans = spans_of(s)
            a, b = spans[i]
            obj = s[a:b]
            node = json.loads(obj)
            if kind == "TEXT":
                if node.get("t") not in ("say", "think", "narrate"):
                    raise SystemExit(f"{sid} #{i} is a {node.get('t')}, not a line")
                old = node.get("text", "")
                if old == v:
                    continue
                obj = _replace_value(obj, "text", old, v)
                if "voice" in node:
                    rec = log["lines"].setdefault(f"{sid}#{i}", {"old": old, "take": node["voice"], "at": today})
                    rec["new"] = v
            elif kind == "CHAR":
                who, expr = v
                obj = _replace_value(obj, "char", node.get("char", ""), who) if "char" in node else _insert_key(obj, "char", who)
                if expr:
                    obj = _replace_value(obj, "expr", node["expr"], expr) if "expr" in node else _insert_key(obj, "expr", expr)
                if "voice" in node:
                    rec = log["lines"].setdefault(f"{sid}#{i}", {"old": node.get("text", ""), "take": node["voice"], "at": today})
                    rec["speaker"] = who
            elif kind == "OPTS":
                if node.get("t") != "choice":
                    raise SystemExit(f"{sid} #{i} is not a choice")
                for k, txt in enumerate(v):
                    old = node["opts"][k]["text"]
                    if old != txt:
                        # each option's "text" is unique within the node
                        for ea in (True, False):
                            jo = json.dumps(old, ensure_ascii=ea)
                            if obj.count('"text": ' + jo) == 1:
                                obj = obj.replace('"text": ' + jo, '"text": ' + json.dumps(txt, ensure_ascii=FILE_ASCII[0]))
                                break
                        else:
                            raise SystemExit(f"{sid} #{i} option {k}: cannot find its text")
            elif kind == "CARD":
                if node.get("t") != "interlude":
                    raise SystemExit(f"{sid} #{i} is not an interlude card")
                for k2, v2 in v.items():
                    if node.get(k2) != v2:
                        obj = _replace_value(obj, k2, node[k2], v2) if k2 in node else _insert_key(obj, k2, v2)
            elif kind == "BG":
                if node.get("t") != "bg":
                    raise SystemExit(f"{sid} #{i} is not a bg node")
                if node.get("src") == v:
                    continue
                obj = _replace_value(obj, "src", node["src"], v)
            elif kind == "RETIRE":
                if node.get("t") == "retired":
                    continue
                if node.get("t") not in ("narrate",):
                    raise SystemExit(f"{sid} #{i}: only narration is retired, not {node.get('t')}")
                obj = json.dumps({"t": "retired", "was": node, "why": v}, ensure_ascii=FILE_ASCII[0])
                if "voice" in node:
                    log["lines"].setdefault(f"{sid}#{i}", {"old": node.get("text", ""), "take": node["voice"], "at": today})["retired"] = True
            s = s[:a] + obj + s[b:]
            changed += 1
        d2 = json.loads(s)
        if len(d2["nodes"]) != n0:
            raise SystemExit(f"{sid}: node count changed ({n0} -> {len(d2['nodes'])})")
        if not dry:
            f.write_text(s, encoding="utf-8")
    if not dry:
        LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    spec = load_spec(argv[0])
    n = apply(spec, dry="--dry-run" in argv)
    print(f"vol6_voice_pass · {n} edit(s){' (dry run)' if '--dry-run' in argv else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
