#!/usr/bin/env python3
"""voice_said.py — what each take SAYS, so a reworded line lists itself (2026-12-25).

Andy, 2026-12-25: "we can update the tool for changed lines now, I think."
Until now a line reached the Voice Studio's NEEDS A VOICE panel (1c) as
REWRITTEN only when whoever changed its words also wrote it into
voice_rewrites.json; 154 changed lines never got there. Now the tool looks
for itself: voice_said.json holds, for every take in the game, a fingerprint
of the words it speaks and the character it was recorded as, and
voice_recast.py compares that with the line as the scene has it today.

    {"scenes": {"vol6_ch0_prelude": {"032.ogg": "1c2d3e4f _narrator_vol6"}}}

  * Words only: [shot:…] and [mood:…] tags, capitals, commas and full stops
    are not heard and never count; a question mark does.
  * The character: a line given to another character needs a new take, unless
    the two share one voice ID. Recasting a character (a new ID) does not
    list its lines — 1b is for that.
  * A line that plays PART of its take ("voice_part") was fitted to its words
    by hand: it counts as changed only against that same part's record.
  * A take with no record is taken at its word (no way to know), and gets one
    the next time a take of its scene is kept or imported, or from `learn`.

KEEP, RESTORE and the zip importer write the record; nobody edits it by hand.
A session that rewords a voiced line has nothing to do.

    python3 godot/tools/voice_said.py            how many takes are on record, and what changed
    python3 godot/tools/voice_said.py learn      a record for every take that has none
"""
import json
import re
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_common as VC  # noqa: E402

PATH = Path(__file__).resolve().parent / "voice_said.json"
COMMENT = ("What each voice take says (a fingerprint of its words) and the character it was recorded as. "
           "Written by the Voice Studio's KEEP and the importer; see voice_said.py.")
_TAG = re.compile(r"\[[^\]]*\]")
_NOT_HEARD = re.compile(r"[^\w\s?]", re.U)


def words(text):
    """The line as it is heard: no tags, no case, no punctuation but "?"."""
    t = _TAG.sub(" ", VC.speakable_text(text or ""))
    t = t.replace("’", "'").replace("‘", "'").replace("'", "").lower()
    return " ".join(_NOT_HEARD.sub(" ", t).replace("?", " ? ").split())


def fingerprint(text):
    return f"{zlib.crc32(words(text).encode('utf-8')) & 0xFFFFFFFF:08x}"


def load():
    try:
        d = json.loads(PATH.read_text(encoding="utf-8"))
        return d["scenes"] if isinstance(d.get("scenes"), dict) else {}
    except (OSError, ValueError, AttributeError, KeyError):
        return {}


def dump(scenes):
    """One scene to a line, so two machines' changes rarely meet in a merge."""
    rows = [f" {json.dumps(s)}: {json.dumps(dict(sorted(t.items())), ensure_ascii=False)}"
            for s, t in sorted(scenes.items()) if t]
    return ('{"_comment": ' + json.dumps(COMMENT) + ',\n"scenes": {\n' + ",\n".join(rows) + "\n}}\n")


def save(scenes):
    PATH.write_text(dump(scenes), encoding="utf-8")


def take_key(scene_id, take, part=None):
    """032.ogg in its own scene's folder, else folder/032.ogg; a part of a
    take has its own record."""
    k = (take or "").split("assets/audio/voice/", 1)[-1]
    k = k[len(scene_id) + 1:] if k.startswith(scene_id + "/") else k
    if part:
        k += " " + json.dumps(part, sort_keys=True, separators=(",", ":"))
    return k


def record(text, key):
    return f"{fingerprint(text)} {key}"


def changed(said, chars, scene_id, take, node, key):
    """"" when the take still fits the line, "words" when it says other
    words, "speaker" when it is another character's voice."""
    rec = said.get(scene_id, {}).get(take_key(scene_id, take, (node or {}).get("voice_part")))
    if not take or not rec:
        return ""
    fp, _, was = rec.partition(" ")
    if fp != fingerprint((node or {}).get("text", "")):
        return "words"
    if was and was != key:
        def vid(k):
            return ((chars.get(k) or {}).get("voice_id") or "").strip()
        if vid(was) and vid(was) != vid(key):
            return "speaker"
    return ""


def learn(said, scene_id, lines):
    """A record for each take of `lines` [(take, node, key)] that has none."""
    d = said.setdefault(scene_id, {})
    n = 0
    for take, node, key in lines:
        k = take_key(scene_id, take, node.get("voice_part")) if take else ""
        if k and k not in d:
            d[k] = record(node.get("text", ""), key)
            n += 1
    return n


def note(scene_id, data, path, takes):
    """The record of takes just wired into a scene: {index: (the words it was
    recorded from, the speaker it was recorded as)}; None for either means the
    line's own, as the scene has it. The scene's other takes are learned."""
    vmap = VC.load_voice_map()
    aliases, vol = VC.alias_table(vmap), VC.scene_vol_number(data, path)
    said = load()
    d = said.setdefault(scene_id, {})
    rest = []
    for i, n in enumerate(data.get("nodes") or []):
        if not (isinstance(n, dict) and n.get("t") in VC.VOICE_KINDS and n.get("voice")):
            continue
        text, char = takes.get(i, (None, None))
        who = n.get("char") if char is None else char
        key = VC.resolve_char(vmap, "" if n["t"] == "narrate" else (who or ""), n["t"], scene_id, aliases, vol)[0]
        if i in takes:
            d[take_key(scene_id, n["voice"], n.get("voice_part"))] = record(
                n.get("text", "") if text is None else text, key)
        else:
            rest.append((n["voice"], n, key))
    learn(said, scene_id, rest)
    save(said)


def main(argv):
    import voice_recast as VR
    vmap = VR._vmap()
    chars = vmap.get("characters", {})
    said = load()
    by_scene, takes, out = {}, 0, []
    for sid, _vol, i, n, key, _chain in VR._iter_lines(vmap):
        take = n.get("voice") or ""
        if not take:
            continue
        takes += 1
        by_scene.setdefault(sid, []).append((take, n, key))
        why = changed(said, chars, sid, take, n, key)
        if why:
            out.append(f"  {sid} #{i:03d} {why}: {VC.speakable_text(n.get('text', ''))[:70]}")
    if argv[:1] == ["learn"]:
        new = sum(learn(said, s, ls) for s, ls in by_scene.items())
        if new:
            save(said)
        print(f"{new} take(s) added to the record")
        return 0
    none = sum(1 for s, ls in by_scene.items() for t, n, _k in ls
               if take_key(s, t, n.get("voice_part")) not in said.get(s, {}))
    print("\n".join(out))
    print(f"{takes} line(s) with a take · {len(out)} no longer fit · {none} take(s) with no record")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
