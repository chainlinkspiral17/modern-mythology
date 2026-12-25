#!/usr/bin/env python3
"""music_liner_notes.py — THE LINER NOTES: what the music player says about each track.

    python3 godot/tools/music_liner_notes.py            # write resources/music/liner_notes.json
    python3 godot/tools/music_liner_notes.py --check    # CI: exit 1 if the file is stale

The user (2026-12-19): "we can probably expand the music player, show the track info,
the artist, original title as well. drop some lore and visual art to go with each one."

Everything here is READ from files that already hold it; nothing is invented:
  - the catalog (resources/music_catalog.json): the game's title, the composer, `desc`
    (the scene note each track was placed by), `chars` (whose theme), `chapters`;
  - the Drive placements (resources/music/pd_cc_placements.json): the recording's
    ORIGINAL title, its artist, its licence, its credit line, its placeholder flag;
  - the music director (tools/music_direction.py simulate): which scenes actually play
    each track, so "PLAYS IN" is the game's truth, not a wish list;
  - the scenes (resources/scenes/vol*/): one line OF THE TEXT from a scene the track
    plays in — verbatim, cleaned of directives (CANON = THE TEXT);
  - a sleeve made for the track (assets/cg/sleeve_<catalog id>.jpg, the roster's
    `sleeve_<id>` entries) if there is one;
  - the pictures its Drive placement names ("art" in pd_cc_placements.json);
    then the Hero Studio roster (tools/meshy_roster.json): pictures whose canon lines
    come from those scenes (signs and screens last), then the scenes' own 2D
    backgrounds / CGs, then the chapter plate, then a theme's face or a gauntlet
    track's arcana card. The player shows the first one that exists on the machine (the user's
    hero art is not in git) and draws a sleeve of its own when none does.

Each track also gets a MOOD for the light synth (scenes/menu/MusicVisualizer.gd):
{"palette": moonlight | tide | fog | ember | violet | bone | sodium | neon | jungle | arcade, "viz": mode}.
The user (same day): "A bit too bright and colorful for the mood of most the volumes.
More visualizers that evoke the mood of the music. Ethereal, haunting, interesting."
The palette is the one whose words the track's own title and note use most, else its
volume's; the slowstick banks keep the neon (the Minter register lives on the shelf).
(2026-12-25, draft 4) The two new volumes have registers of their own: Por Puesto (vol 9)
"jungle" (greens, oranges, pinks and purples, never a yellow wash) drawn as CARNIVAL MASK,
SCUMM (vol 8, Andy's 256-colour exception) "arcade" drawn as COLOUR CYCLE; a track whose
words ask for a darker mood (fog, moonlight, tide) still gets it.

The music player (scenes/menu/MusicPlayerOverlay.gd) reads the output. Generated —
never hand-edit it; re-run this after the catalog, the placements or the direction
change.
"""
import json, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import music_direction as MD  # noqa: E402  (simulate, load_json, scenes)

CATALOG = os.path.join(GODOT, "resources", "music_catalog.json")
PLACEMENTS = os.path.join(GODOT, "resources", "music", "pd_cc_placements.json")
ROSTER = os.path.join(HERE, "meshy_roster.json")
OUT = os.path.join(GODOT, "resources", "music", "liner_notes.json")

PLAYS_IN_MAX = 10
ART_MAX = 6
DIRECTIVE = re.compile(r"\[[a-z_]+:[^\]]*\]|\[[a-z_]+\]")
# words a liner note likes to quote: the line where the scene is LISTENING
SOUND_WORDS = re.compile(
    r"\b(music|song|songs|sing|sings|singing|sang|hum|hums|humming|radio|record|records|"
    r"tape|cassette|jukebox|guitar|piano|organ|drum|drums|bass|melody|tune|chord|note|notes|"
    r"band|playing|listen|listens|listening|quiet|silence|silent|noise|sound|sounds|echo|"
    r"static|signal|frequency|choir|hymn|whistle|whistles|bell|bells)\b", re.I)
HEADING = re.compile(r"^(EXT|INT|EST)\b|^[A-Z0-9 .,'’—–\-:]+$")


# A mood's words, read in a track's title + note (whole words, lower case).
MOOD_WORDS = {
    "tide": "river water sea ocean beach rain lake flood ice boat harbor harbour estuary tide tides "
            "wave waves shore surf creek riverboat swim pool grunion bay",
    "moonlight": "drone hum hums signal static radio transmission carrier tape broadcast phone "
                 "frequency pod satellite moon cassette reel recording voicemail",
    "fog": "night dark grave graveyard ghost ghosts demon fog haunt haunted dread funeral death dead "
           "empty alone void hollow husk silence cold winter",
    "ember": "fire candle candles ember embers rust cathedral kitchen woodstove stove warm hearth lamp "
             "diner coffee dinner supper bonfire",
    "sodium": "summer sun dance party jukebox arcade neon texas disco highway road car drive driving "
              "bar strip parking",
    "bone": "bird birds starling flock wind sky forest wings moth paper zine scraps xerox letter page",
    "violet": "dream dreams sleep memory liminal imagination meld kaleidoscope seam spirit ritual tarot "
              "magic mystery priestess vision",
    "jungle": "carnival parade drums drum mask masks jungle market mercado fever bolero boleros macaw frog "
              "mango arepa cuatro salsa",
    "arcade": "cabinet cabinets game games coil claw crab token tokens pixel colors colours chaos",
}
MOOD_WORDS = {k: set(v.split()) for k, v in MOOD_WORDS.items()}
VIZ_WORDS = [  # a word that asks for one mode (first match wins)
    ({"starling", "flock", "birds", "bird", "moth", "wings"}, "murmuration"),
    ({"steamboat", "paddle"}, "steamboat_wheel"),
    ({"tape", "cassette", "reel"}, "cassette_reels"),
    ({"candle", "candles", "lantern", "lamp"}, "fog_lantern"),
    ({"fire", "ember", "embers", "rust", "cathedral", "bonfire", "woodstove"}, "cathedral_drift"),
    ({"moon", "lake", "pool", "bay"}, "moon_water"),
    ({"highway", "road", "drive", "driving"}, "highway_tunnel"),
]
REGISTER_OF = {"jungle": 9, "arcade": 8}      # a register belongs to its volume: no other volume's track turns jungle or arcade on a word
VOL_MOOD = {0: "violet", 1: "sodium", 2: "fog", 3: "moonlight", 4: "bone", 5: "ember", 6: "fog", 7: "moonlight",
            8: "arcade", 9: "jungle"}
# a palette's modes when no word asks for one: the track's id picks among them,
# so a volume's tracks do not all draw the same picture
PALETTE_VIZ = {"neon": ["neon_rose"], "sodium": ["fog_lantern", "ghost_wire", "veil"],
               "ember": ["fog_lantern", "cathedral_drift", "veil"],
               "moonlight": ["ghost_wire", "moon_water", "veil"], "tide": ["moon_water", "ghost_wire"],
               "fog": ["fog_lantern", "murmuration", "ghost_wire"], "violet": ["veil", "fog_lantern"],
               "bone": ["murmuration", "ghost_wire"],
               "jungle": ["carnival_mask", "carnival_mask", "murmuration"], "arcade": ["colour_cycle", "colour_cycle", "night_signal"]}
SHELF_VIZ = ["neon_rose", "night_signal", "highway_tunnel", "butterfly_beams", "spectrum_bars"]


def mood_of(t):
    words = set(re.findall(r"[a-z]+", (str(t.get("title", "")) + " " + str(t.get("desc", ""))).lower()))
    if str(t.get("section", "")).upper().startswith("SLOWSTICK"):
        viz = next((v for ws, v in VIZ_WORDS if words & ws and v in ("steamboat_wheel", "cassette_reels",
                    "highway_tunnel")), "")
        if not viz:
            viz = SHELF_VIZ[sum(ord(c) for c in t["id"]) % len(SHELF_VIZ)]
        return {"palette": "neon", "viz": viz}
    vol = int(t.get("vol", 0) or 0)
    scores = {k: len(words & ws) for k, ws in MOOD_WORDS.items() if REGISTER_OF.get(k, vol) == vol}
    best = max(scores.values())
    vol_pal = VOL_MOOD.get(int(t.get("vol", 0) or 0), "moonlight")
    if best == 0:
        pal = vol_pal
    else:
        tied = [k for k, v in scores.items() if v == best]
        pal = vol_pal if vol_pal in tied else tied[0]
    pick = PALETTE_VIZ[pal][sum(ord(c) for c in t["id"]) % len(PALETTE_VIZ[pal])]
    viz = next((v for ws, v in VIZ_WORDS if words & ws), pick)
    if vol == 9 and words & {"carnival", "parade", "mask", "masks", "drums", "drum"}:
        viz = "carnival_mask"          # Por Puesto's carnival wears the mask (a register belongs to its volume)
    return {"palette": pal, "viz": viz}


def clean(text):
    t = DIRECTIVE.sub("", str(text or ""))
    t = re.sub(r"\[/?(?:b|i|u|s|color|font|font_size|center|right|wave|shake|fade)\b[^\]]*\]", "", t)   # a cut quote can keep one half of a [i]…[/i]
    t = re.sub(r"\s+", " ", t).strip()
    return t


def status_of(p):
    """A short, honest licence status for the card."""
    if p is None:
        return "original score"
    flag = p.get("flag", "none")
    lic = p.get("license", "unknown")
    if flag == "third_party":
        return "placeholder · third-party recording · not for release"
    if flag == "license_check" and "-NC" in lic and "unverified" not in lic:
        return "placeholder · non-commercial · " + lic.replace(" (non-commercial)", "")
    if flag == "license_check":
        return "placeholder · licence to confirm"
    if lic.upper().startswith("CC0") or lic.lower().startswith("public domain"):
        return "free to use · " + lic
    return "free to use · " + lic


def source_of(p):
    """The credit's provenance clause (what follows title — artist — licence)."""
    if p is None:
        return ""
    parts = [s.strip() for s in str(p.get("credit", "")).split(" — ")]
    tail = [s for s in parts[3:] if s]
    src = " — ".join(tail)
    if p.get("source_url"):
        src = (src + " · " if src else "") + p["source_url"]
    return src


GALLERY_FACES = {"elicia": ["elicia", "elicia_face"], "nicola": ["nicola", "nicola_face"],
                 "frasier": ["frasier_face", "frasiertemple"], "john_frank": ["johnfrank_face"],
                 "john": ["johnfrank_face"], "stranger": ["stranger_face"]}
ARCANA = ["high_priestess", "hierophant", "magician", "empress", "emperor", "chariot", "lovers",
          "hermit", "justice", "death", "devil", "moon", "fool", "judgement", "hanged_man"]


def arcana_of(t):
    """A Tarot Gauntlet track's arcana card, read off its note ("Tarot Gauntlet · Magician · …")."""
    m = re.match(r"\s*(?:Tarot Gauntlet · )?([A-Za-z ]+?) (?:finale stinger|·)", str(t.get("desc", "")))
    name = m.group(1).strip().lower().replace(" ", "_") if m else ""
    if "Tarot Gauntlet" in str(t.get("desc", "")):
        name = str(t["desc"]).split(" · ")[1].strip().lower().replace(" ", "_") if " · " in t["desc"] else name
    name = {"priestess": "high_priestess"}.get(name, name)
    return name if name in ARCANA else ""


def heard_in(t, has_scenes):
    """Where a track is heard when no VN scene plays it: its shelf, its game, its unlock."""
    sec = str(t.get("section", ""))
    if sec:
        return sec.title().replace("Slowstick · ", "SLOWSTICK · ")
    desc = str(t.get("desc", ""))
    if desc.startswith("Tarot Gauntlet"):
        return " · ".join(desc.split(". ")[0].split(" · ")[:3])
    if "finale stinger" in desc:
        return "Tarot Gauntlet · " + desc.split(" — ")[0]
    if desc.startswith("Released the first time"):
        return desc.split(". ")[0].rstrip(".")
    if int(t.get("vol", 0) or 0) == 0:
        return "the title menu"
    if t.get("chars") and not has_scenes:
        return "the theme of " + ", ".join(str(c).strip().replace("_", " ").title() for c in t["chars"])
    return ""


def speaking_scenes(who, vol, scenes):
    """Scenes of a volume ordered by how much `who` speaks in them."""
    key = who.lower().replace(" ", "_")
    cnt = collections.Counter()
    for sid, sc in scenes.items():
        if vol and int(sc.get("vol", 0) or 0) != vol:
            continue
        for n in sc.get("nodes", []):
            if n.get("t") in ("say", "think") and str(n.get("char", "")).lower().replace(" ", "_") == key:
                cnt[sid] += 1
    return [sid for sid, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))][:6]


def pick_quote(scene_ids, scenes, who_only=""):
    best, best_score = None, -1e9
    key = who_only.lower().replace(" ", "_")
    for rank, sid in enumerate(scene_ids[:PLAYS_IN_MAX]):
        sc = scenes.get(sid)
        if not sc:
            continue
        for n in sc.get("nodes", []):
            if n.get("t") not in ("narrate", "say", "think"):
                continue
            if key and str(n.get("char", "")).lower().replace(" ", "_") != key:
                continue
            t = clean(n.get("text", ""))
            if len(t) < 40 or len(t) > 190 or "{" in t or HEADING.match(t):
                continue
            score = 6.0 * len(SOUND_WORDS.findall(t))
            score -= abs(len(t) - 110) / 30.0     # a line the card can hold
            score -= rank * 0.6                     # the track's first scenes first
            if n.get("t") == "say":
                score += 0.5
            if score > best_score:
                who = n.get("char") if n.get("t") in ("say", "think") else ""
                best_score = score
                best = {"text": t, "who": str(who or ""), "scene": sid,
                        "scene_title": str(sc.get("title", ""))}
    return best


def roster_art_by_scene():
    """scene id → [(rank, res path)] from the roster's canon lines."""
    out = collections.defaultdict(list)
    try:
        roster = MD.load_json(ROSTER)
    except (OSError, ValueError):
        return out
    for e in roster.get("entries", []):
        kind = e.get("kind")
        f = str(e.get("file", ""))
        if kind not in ("art", "scene2d") or not f:
            continue
        if kind == "scene2d":
            path = "res://assets/" + f
            rank = 2 if f.startswith("vn/plates/") else 0
        else:
            path = "res://assets/art/hero/" + f
            # a sleeve wants a picture, not a sign or a screen full of type
            rank = 3 if e.get("art_cat") in ("SIGN", "SCREEN") else 1
        seen = set()
        for c in e.get("canon", []) or []:
            src = str(c.get("src", "") if isinstance(c, dict) else "")
            sid = os.path.splitext(os.path.basename(src))[0]
            if sid and sid not in seen:
                seen.add(sid)
                out[sid].append((rank, path))
    return out


def scene_pictures(sc):
    """The scene's own 2D backgrounds and CGs, in order."""
    out = []
    for n in sc.get("nodes", []):
        t = n.get("t")
        src = str(n.get("src", ""))
        if t in ("bg", "cg") and src and not src.startswith("3d:") and "." in src:
            out.append(src if src.startswith("res://") else "res://" + src)
    return out


def chapter_key(ch):
    s = str(ch).strip()
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return "ch%02d" % abs(int(float(s)))
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    up = s.upper()
    if up and all(c in vals for c in up):
        total = 0
        for i, c in enumerate(up):
            v = vals[c]
            total += -v if i + 1 < len(up) and vals[up[i + 1]] > v else v
        return "ch%02d" % total
    return "ch_" + "".join(c if c.isalnum() and c.isascii() else "_" for c in s.lower())


def build():
    cat = MD.load_json(CATALOG)
    direction = MD.load_json(MD.DIRECTION)
    scenes = MD.scenes()
    cat_by_src = {t["src"]: t["id"] for t in cat}
    by_id = {t["id"]: t for t in cat}
    placements = {}
    try:
        for p in MD.load_json(PLACEMENTS).get("placements", []):
            placements[p.get("catalog_id")] = p
    except (OSError, ValueError):
        pass

    # which scenes the director plays each track in (simulate), in volume order
    plays = collections.defaultdict(list)
    def order(sid):
        sc = scenes[sid]
        try:
            ch = float(sc.get("chapter", 0))
        except (TypeError, ValueError):
            ch = 999.0
        return (int(sc.get("vol", 0) or 0), ch, sid)
    for sid in sorted(scenes, key=order):
        sim = MD.simulate(sid, scenes[sid], direction, cat_by_src)
        for tid, _role in sim["tracks"]:
            if tid in by_id and sid not in plays[tid]:
                plays[tid].append(sid)
    # the chapter queue (catalog `chapters`) where the director did not already say so
    for t in cat:
        for sid in t.get("chapters", []) or []:
            if sid in scenes and sid not in plays[t["id"]]:
                plays[t["id"]].append(sid)

    art_idx = roster_art_by_scene()
    tracks = {}
    for t in cat:
        tid = t["id"]
        p = placements.get(tid)
        sids = plays.get(tid, [])
        comp = str(t.get("composer", "—"))
        artist = (p or {}).get("artist") or ("" if comp in ("", "—") else comp)
        note = {
            "title": t.get("title", tid),
            "artist": artist,
            "original_title": (p or {}).get("title", ""),
            "licence": (p or {}).get("license", ""),
            "status": status_of(p),
            "source": source_of(p),
            "theme_of": [str(c).strip() for c in (t.get("chars") or []) if str(c).strip()],
            "lore": str(t.get("desc", "")),
        }
        if note["original_title"] and note["original_title"] == note["title"]:
            note["original_title"] = ""
        plist = []
        for sid in sids[:PLAYS_IN_MAX]:
            sc = scenes[sid]
            plist.append({"vol": int(sc.get("vol", 0) or 0), "scene": sid,
                          "title": clean(sc.get("title", sid))})
        note["plays_in"] = plist
        note["plays_in_more"] = max(0, len(sids) - PLAYS_IN_MAX)
        note["heard_in"] = heard_in(t, bool(sids))
        quote_from = sids
        who_only = ""
        if not sids and note["theme_of"]:
            # a theme the director has not queued yet: the character's own words
            who_only = note["theme_of"][0]
            quote_from = speaking_scenes(who_only, int(t.get("vol", 0) or 0), scenes)
        if note["theme_of"] and not who_only:
            who_only = note["theme_of"][0]      # a theme quotes its own character first
        q = pick_quote(quote_from, scenes, who_only) or pick_quote(sids, scenes)
        if q:
            note["quote"] = q
        art = []
        def add(path):
            if path and path not in art and len(art) < ART_MAX:
                art.append(path)
        # a sleeve made FOR the track wins (assets/cg/sleeve_<id>.jpg: the Hero
        # Studio roster's `sleeve_<id>` entries — the user's to generate),
        # then the pictures of its scenes
        add("res://assets/cg/sleeve_%s.jpg" % tid)
        # then the pictures its placement names for it (2026-12-25: a scene
        # scored with several tracks gives each its own picture first)
        for path in (p or {}).get("art") or []:
            add("res://assets/" + str(path))
        if str(t.get("section", "")).upper().startswith("SLOWSTICK"):
            # one sleeve for a slowstick's whole bank (roster `sleeve_stick_<stick>`)
            stick = re.sub(r"[^a-z0-9]+", "_", str(t["section"]).lower().replace("slowstick · ", "")).strip("_")
            add("res://assets/cg/sleeve_stick_%s.jpg" % stick)
        ranked = []
        for i, sid in enumerate(sids[:PLAYS_IN_MAX]):
            for rank, path in art_idx.get(sid, []):
                ranked.append((rank, i, path))
        for _r, _i, path in sorted(ranked):
            if _r < 2:
                add(path)
        for sid in sids[:PLAYS_IN_MAX]:
            for path in scene_pictures(scenes[sid]):
                add(path)
        for sid in sids[:3]:
            sc = scenes[sid]
            add("res://assets/vn/plates/chapter_v%d_%s.jpg" % (int(sc.get("vol", 0) or 0), chapter_key(sc.get("chapter", 0))))
        for _r, _i, path in sorted(ranked):
            if _r == 3:
                add(path)
        for c in note["theme_of"]:
            for stem in GALLERY_FACES.get(c.lower(), [c.lower()]):
                add("res://assets/gallery/%s.png" % stem)
        arc = arcana_of(t)
        if arc:
            add("res://assets/gallery/%s.png" % arc)
        for sid in quote_from[:2] if not sids else []:
            for rank, path in art_idx.get(sid, []):
                if rank in (0, 1):
                    add(path)
        note["art"] = art
        # the sleeve's own colour when no picture is on the machine: stable per track
        note["mood"] = mood_of(t)
        note["hue"] = round((sum(ord(c) * (i + 1) for i, c in enumerate(tid)) % 997) / 997.0, 3)
        tracks[tid] = note
    return {
        "_doc": "THE LINER NOTES — GENERATED by godot/tools/music_liner_notes.py from the catalog, the Drive "
                "placements, the music director and the scenes. Never hand-edit; re-run the tool. Read by "
                "scenes/menu/MusicPlayerOverlay.gd.",
        "tracks": tracks,
    }


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def main():
    data = dump(build())
    if "--check" in sys.argv:
        try:
            cur = open(OUT, encoding="utf-8").read()
        except OSError:
            cur = ""
        if cur != data:
            print("liner_notes.json is stale: run python3 godot/tools/music_liner_notes.py")
            return 1
        print("liner_notes.json OK")
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(data)
    d = json.loads(data)["tracks"]
    print("wrote %s · %d tracks · %d with a quote · %d with art candidates · %d playing nowhere" % (
        os.path.relpath(OUT, GODOT), len(d), sum(1 for v in d.values() if v.get("quote")),
        sum(1 for v in d.values() if v.get("art")), sum(1 for v in d.values() if not v.get("plays_in"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
