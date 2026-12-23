#!/usr/bin/env python3
"""sound_survey.py — the visual novel's sound, measured (2026-12-17).

THE SOUND PASS, draft 1. The user: "there will need to be a sound design
pass ... for cleaning up voice lines and timing, sound effects, music and
ambient noise ... that's one of the roughest elements", and: "I want the
visual novel to be played and look and sound professionally timed in
auto-play, as smooth and well edited as a radio drama or audio book."

The recordings live on the Deck and the Drive, not in git, so this runs
WHERE THE FILES ARE. It changes no recording. It writes two files:

  godot/resources/audio/voice_levels.json
      the gain (dB) that brings each line to one loudness. AudioMgr
      .play_voice applies it; a limiter on the Voice bus catches peaks.
      Only lines more than LEVEL_MIN_DB off the target are listed.

  godot/tools/sound_survey_report.md
      per chapter: lines, voiced, HOLES (text nobody reads aloud in a
      chapter that is otherwise voiced — dead air in auto-play), lines
      whose pace says the take is wrong or cut short, clipped takes,
      missing files; the scripted sound effects (there are none yet) and
      the lines that describe a sound; the room tones each view plays.

    python3 godot/tools/sound_survey.py            # everything
    python3 godot/tools/sound_survey.py vol6       # one volume's report rows
    python3 godot/tools/sound_survey.py --no-audio # the script-side counts only

Needs ffmpeg for the audio half: the system's, else the static build
get_ffmpeg.sh fetches once into ~/.local/share/ffmpeg-static (the Steam
Machine has no system ffmpeg). Without one the audio columns are left out
and no levels are written. Measurements are cached
by file size and time in godot/tools/.sound_survey_cache.json (ignored by
git), so a second run only measures what changed. Stdlib only.
"""
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GODOT = Path(__file__).resolve().parent.parent
SCENES = GODOT / "resources" / "scenes"
VOICE = GODOT / "assets" / "audio" / "voice"
LEVELS = GODOT / "resources" / "audio" / "voice_levels.json"
REPORT = GODOT / "tools" / "sound_survey_report.md"
CACHE = GODOT / "tools" / ".sound_survey_cache.json"
AMBIENT = GODOT / "resources" / "audio" / "locale_ambient.json"

TEXT = ("narrate", "say", "think")
LEVEL_MIN_DB = 1.0        # a line this close to the target is left alone
LEVEL_MAX_DB = 9.0        # AudioMgr.VOICE_GAIN_MAX_DB
PEAK_CEIL_DB = -1.0       # a raised line's peak stays under this
TAIL_MIN_S = 0.25         # silence at a take's end worth telling the engine about
PACE_SLOW = 7.0           # characters a second: under this the take has dead air or extra words
PACE_FAST = 24.0          # over this the take is cut short or is another line
TAG = re.compile(r"\[[^\]\r\n]*\]")

# A line that DESCRIBES a sound: the seed of a cue sheet. Past and present
# tense both (vols 1-5 are past, 6 present).
SOUNDS = {
    "door": r"\b(door|screen door|gate)\b[^.]{0,40}\b(open(s|ed)?|clos(es|ed)|shut(s)?|slam(s|med)?|creak(s|ed)?|bang(s|ed)?|click(s|ed)?)\b|\bknock(s|ed|ing)?\b",
    "phone": r"\b(phone|telephone|cell|landline)\b[^.]{0,30}\b(r(i|a|u)ng(s)?|buzz(es|ed)?|chirp(s|ed)?|vibrat(es|ed))\b|\bdial tone\b|\bringtone\b",
    "bell": r"\bbell\b[^.]{0,30}\b(r(i|a|u)ng(s)?|ding(s|ed)?|jingl(es|ed)|toll(s|ed)?)\b|\bchime(s|d)?\b",
    "engine": r"\b(engine|motor|truck|car|van|bus|wagon|subaru)\b[^.]{0,30}\b(start(s|ed)?|idl(es|ed|ing)|rumbl(es|ed)|turn(s|ed)? over|pull(s|ed)? (in|out|up|away)|rev(s|ved)?)\b",
    "weather": r"\b(thunder|rain (on|against|hit)|rain (starts|started|began)|wind (picks|picked) up|hail)\b",
    "glass+dish": r"\b(glass|plate|mug|cup|bottle|dish(es)?)\b[^.]{0,25}\b(clink(s|ed)?|shatter(s|ed)?|break(s)?|broke|clatter(s|ed)?|set(s)? (it )?down)\b",
    "music": r"\b(guitar|drum(s)?|amp|bass|piano|jukebox|radio|record|speaker(s)?)\b[^.]{0,30}\b(play(s|ed|ing)?|start(s|ed)?|hum(s|med)?|feed(s)? back|crackl(es|ed))\b",
    "machine": r"\b(register|cooler|fridge|refrigerator|compressor|fan|dryer|microwave|coffee maker|printer|modem|computer)\b[^.]{0,30}\b(hum(s|med)?|beep(s|ed)?|ding(s|ed)?|kick(s|ed)? (on|in)|whir(s|red)?|click(s|ed)?)\b",
    "steps": r"\bfootsteps?\b|\b(stairs?|floorboards?|porch boards?)\b[^.]{0,25}\bcreak(s|ed)?\b",
    "animal": r"\b(dog|crow|cat|rooster|owl|coyote|cicadas?|crickets?|frogs?)\b[^.]{0,25}\b(bark(s|ed)?|caw(s|ed)?|call(s|ed)?|howl(s|ed)?|start(s|ed)? up|loud|hoot(s|ed)?)\b",
}
SOUND_RX = {k: re.compile(v, re.I) for k, v in SOUNDS.items()}


def spoken(text):
    return TAG.sub("", text or "").strip()


def scenes(only=None):
    for f in sorted(SCENES.glob("vol*/*.json")):
        if only and f.parent.name not in only:
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and isinstance(d.get("nodes"), list) and d.get("id"):
            yield f, d


def passages(nodes):
    """(voiced_first_index, [page indexes]) for each recording, and the HOLES:
    text nodes that are neither voiced nor a later page of a voiced line."""
    recs, holes = [], []
    chain = None
    for i, n in enumerate(nodes):
        if not isinstance(n, dict) or n.get("t") not in TEXT:
            chain = None
            continue
        if n.get("voice"):
            chain = (n.get("t"), n.get("char", ""))
            recs.append((i, [i]))
        elif chain == (n.get("t"), n.get("char", "")):
            recs[-1][1].append(i)
        elif spoken(n.get("text", "")):
            holes.append(i)
            chain = None
    return recs, holes


# ── audio ────────────────────────────────────────────────────────────────

FFMPEG = None


def find_ffmpeg():
    """(2026-12-23) The system's ffmpeg, else the static build get_ffmpeg.sh
    keeps in ~/.local/share/ffmpeg-static (fetched once, no root). The Steam
    Machine has no system ffmpeg, so the survey measured nothing there and
    the levels table was never written for the new takes."""
    hit = shutil.which("ffmpeg")
    if hit:
        return hit
    for p in (Path.home() / ".local" / "share" / "ffmpeg-static" / "ffmpeg", Path.home() / ".local" / "bin" / "ffmpeg"):
        if p.exists():
            return str(p)
    print("  no ffmpeg on this machine: fetching a static build once (~80 MB) …", flush=True)
    try:
        # stdout is the path; stderr (its progress) goes to the terminal, so a
        # first run that downloads is not a silent wait
        out = subprocess.run(["bash", str(GODOT / "tools" / "get_ffmpeg.sh")], stdout=subprocess.PIPE, text=True,
                             timeout=900).stdout.strip().splitlines()
        return out[-1] if out and Path(out[-1]).exists() else None
    except (OSError, subprocess.SubprocessError):
        return None


def measure(path):
    """{dur, lufs, peak, mean, lead, tail} for one recording, by ffmpeg."""
    r = subprocess.run(
        [FFMPEG or "ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
         "silencedetect=noise=-45dB:d=0.08,ebur128=peak=true,volumedetect", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace").stderr
    out = {}
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r)
    if not m:
        return None
    dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    out["dur"] = round(dur, 3)
    tail = r[r.rfind("Summary:"):] if "Summary:" in r else ""
    m = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    if m and float(m[1]) > -60.0:
        out["lufs"] = float(m[1])
    m = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    if m:
        out["peak"] = float(m[1])
    m = re.search(r"mean_volume: (-?[\d.]+) dB", r)
    if m:
        out["mean"] = float(m[1])
    m = re.search(r"max_volume: (-?[\d.]+) dB", r)
    if m and "peak" not in out:
        out["peak"] = float(m[1])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r)]
    out["lead"] = round(ends[0], 3) if starts and starts[0] <= 0.02 and ends else 0.0
    out["tail"] = round(dur - starts[-1], 3) if starts and (len(starts) > len(ends) or (ends and abs(ends[-1] - dur) < 0.05)) else 0.0
    return out


def measure_all(paths):
    cache = {}
    if CACHE.exists():
        try:
            cache = json.loads(CACHE.read_text())
        except ValueError:
            cache = {}
    todo, got = [], {}
    for p in paths:
        st = p.stat()
        key = str(p.relative_to(VOICE))
        c = cache.get(key)
        if c and c.get("_sz") == st.st_size and c.get("_mt") == int(st.st_mtime):
            got[key] = c
        else:
            todo.append((key, p, st))
    if todo:
        print(f"  measuring {len(todo)} recording(s) ({len(got)} cached) …", flush=True)

        def one(item):
            key, p, st = item
            m = measure(p)
            if m is None:
                return key, None
            m["_sz"], m["_mt"] = st.st_size, int(st.st_mtime)
            return key, m
        with ThreadPoolExecutor(max(2, (os.cpu_count() or 4))) as ex:
            for n, (key, m) in enumerate(ex.map(one, todo), 1):
                if m is not None:
                    got[key] = m
                    cache[key] = m
                if n % 1000 == 0:
                    print(f"    {n} / {len(todo)}", flush=True)
        CACHE.write_text(json.dumps(cache, separators=(",", ":")))
    return got


def write_levels(meas):
    """One loudness for every line: the corpus's own median, so the typical
    line (and the mix the user has by ear) does not move; only the lines
    that stand out are brought to it."""
    have = {k: m for k, m in meas.items() if "lufs" in m}
    if len(have) < 20:
        return None, {}
    # a take with no integrated loudness (under half a second) goes by its
    # mean level, offset by what the rest of the corpus shows between the two
    off = statistics.median(m["lufs"] - m["mean"] for m in have.values() if "mean" in m)
    target = round(statistics.median(m["lufs"] for m in have.values()), 1)
    lines = {}
    for k, m in meas.items():
        loud = m.get("lufs", (m["mean"] + off) if "mean" in m else None)
        if loud is None:
            continue
        gain = max(-LEVEL_MAX_DB, min(LEVEL_MAX_DB, target - loud))
        if gain > 0 and "peak" in m:
            gain = max(0.0, min(gain, PEAK_CEIL_DB - m["peak"] + 3.0))   # the bus limiter takes up to 3 dB
        if abs(gain) >= LEVEL_MIN_DB:
            lines[k] = round(gain, 1)
    # keep what an earlier run measured for files this machine does not hold
    old = {}
    if LEVELS.exists():
        try:
            old = json.loads(LEVELS.read_text()).get("lines", {})
        except ValueError:
            old = {}
    for k, v in old.items():
        if k not in meas:
            lines[k] = v
    # a take that ends in silence: the edit counts the line over when the
    # words are, not when the file is
    tails = {k: round(m["tail"], 2) for k, m in meas.items() if m.get("tail", 0.0) >= TAIL_MIN_S}
    old_tails = {}
    if LEVELS.exists():
        try:
            old_tails = json.loads(LEVELS.read_text()).get("tails", {})
        except ValueError:
            old_tails = {}
    for k, v in old_tails.items():
        if k not in meas:
            tails[k] = v
    doc = {
        "_doc": "Written by godot/tools/sound_survey.py — do not hand-edit. lines: dB of gain per recording "
                "(path under assets/audio/voice/) that brings it to target_lufs; lines within "
                f"{LEVEL_MIN_DB} dB are left out. tails: seconds of silence at the end of a take "
                f"({TAIL_MIN_S} s or more). AudioMgr applies both.",
        "target_lufs": target,
        "lines": dict(sorted(lines.items())),
        "tails": dict(sorted(tails.items())),
    }
    LEVELS.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return target, lines


# ── the survey ───────────────────────────────────────────────────────────

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = set(args) or None
    global FFMPEG
    FFMPEG = None if "--no-audio" in sys.argv else find_ffmpeg()
    audio = FFMPEG is not None
    if audio:
        print(f"  ffmpeg: {FFMPEG}", flush=True)
    if "--no-audio" not in sys.argv and not audio:
        print("  no ffmpeg here: the script-side counts only (no levels written)")

    rows, sound_hits, sfx_nodes, music_nodes = [], {}, 0, 0
    refs = {}                       # voice path -> (scene, node, chars)
    for f, d in scenes(only):
        nodes = d["nodes"]
        recs, holes = passages(nodes)
        text_n = sum(1 for n in nodes if isinstance(n, dict) and n.get("t") in TEXT and spoken(n.get("text", "")))
        row = {"vol": f.parent.name, "id": d["id"], "text": text_n, "recs": len(recs), "holes": holes,
               "sfx": 0, "music": 0, "sounds": 0, "missing": [], "pace": [], "clip": [], "quiet": [], "loud": []}
        for n in nodes:
            if not isinstance(n, dict):
                continue
            if n.get("t") == "sfx":
                row["sfx"] += 1
                sfx_nodes += 1
            if n.get("t") in ("bgm", "music"):
                row["music"] += 1
                music_nodes += 1
            if n.get("t") in TEXT:
                s = spoken(n.get("text", ""))
                for k, rx in SOUND_RX.items():
                    if rx.search(s):
                        row["sounds"] += 1
                        sound_hits.setdefault(f.parent.name, {}).setdefault(k, 0)
                        sound_hits[f.parent.name][k] += 1
                        break
        for first, pages in recs:
            src = str(nodes[first]["voice"]).replace("res://", "")
            key = src.replace("assets/audio/voice/", "")
            chars = sum(len(spoken(nodes[i].get("text", ""))) for i in pages)
            refs[key] = (row, first, chars)
        rows.append(row)

    meas, target, levels = {}, None, {}
    if audio:
        paths = [VOICE / k for k in refs if (VOICE / k).exists()]
        if not paths:
            print("  no recordings on this machine: the script-side counts only")
        else:
            meas = measure_all(paths)
            if not only:
                target, levels = write_levels(meas)
    held = bool(meas)
    here = {id(refs[k][0]) for k in meas}       # scenes with at least one recording on this machine
    away = {id(row): row for (row, _f, _c) in refs.values() if id(row) not in here}
    for key, (row, first, chars) in refs.items():
        m = meas.get(key)
        if m is None:
            # a scene none of whose takes are here is simply not on this
            # machine; a scene that has some and lacks others has lost files
            if held and id(row) in here and not (VOICE / key).exists():
                row["missing"].append(first)
            continue
        if m["dur"] > 0.6 and chars >= 12:
            cps = chars / m["dur"]
            if cps < PACE_SLOW or cps > PACE_FAST:
                row["pace"].append((first, round(cps, 1), m["dur"]))
        if m.get("peak", -9.0) >= -0.1:
            row["clip"].append(first)
        g = levels.get(key, 0.0)
        if g >= 4.0:
            row["quiet"].append((first, g))
        elif g <= -4.0:
            row["loud"].append((first, g))

    # ── the report ──
    L = ["# Sound survey", "",
         "Written by `godot/tools/sound_survey.py`. Run it where the recordings are; it changes none of them.", ""]
    vols = sorted({r["vol"] for r in rows})
    L += ["## By volume", "",
          "| volume | scenes | text lines | recordings | holes | scripted effects | music cues | lines that describe a sound |",
          "|---|---|---|---|---|---|---|---|"]
    for v in vols:
        rs = [r for r in rows if r["vol"] == v]
        voiced_rs = [r for r in rs if r["recs"]]
        L.append("| %s | %d | %d | %d | %d | %d | %d | %d |" % (
            v, len(rs), sum(r["text"] for r in rs), sum(r["recs"] for r in rs),
            sum(len(r["holes"]) for r in voiced_rs), sum(r["sfx"] for r in rs),
            sum(r["music"] for r in rs), sum(r["sounds"] for r in rs)))
    L += ["", "A HOLE is a line nobody reads aloud in a scene that otherwise has recordings: in auto-play the "
          "voice stops and the page waits out a silent reader's pace. Scenes with no recordings at all are not counted.", ""]
    if held:
        durs = sorted(m["dur"] for m in meas.values())
        louds = sorted(m["lufs"] for m in meas.values() if "lufs" in m)
        if louds:
            n = len(louds)
            L += ["## Recordings measured", "",
                  f"- {len(meas)} recordings, {sum(durs) / 3600.0:.1f} hours.",
                  f"- Loudness: median {louds[n // 2]:.1f} LUFS; the quietest tenth under {louds[n // 10]:.1f}, "
                  f"the loudest tenth over {louds[9 * n // 10]:.1f}; extremes {louds[0]:.1f} and {louds[-1]:.1f}.",
                  f"- Levels written for {len(levels)} line(s) more than {LEVEL_MIN_DB} dB off the target"
                  + (f" ({target} LUFS)." if target is not None else " (none: a single volume was asked for)."),
                  f"- {len(away)} scene(s) have recordings in the script and none on this machine (not pulled from the Drive)."
                  if away else "- Every scene with recordings in the script has them on this machine.",
                  f"- Silence at the head of a take: median {statistics.median(m['lead'] for m in meas.values()):.2f} s, "
                  f"longest {max(m['lead'] for m in meas.values()):.2f} s; at the tail: longest {max(m['tail'] for m in meas.values()):.2f} s.",
                  ""]
    L += ["## Scenes to look at", "",
          "Holes, takes whose pace says they are the wrong line or cut short (characters a second outside "
          f"{PACE_SLOW:.0f} – {PACE_FAST:.0f}), clipped takes, and lines 4 dB or more off the rest.", ""]
    flagged = 0
    for r in rows:
        bits = []
        if r["recs"] and r["holes"]:
            bits.append("holes at " + _nodes(r["holes"]))
        if r["missing"]:
            bits.append("no file for " + _nodes(r["missing"]))
        if r["pace"]:
            bits.append("pace: " + ", ".join("n%d %.0f c/s in %.1f s" % p for p in r["pace"][:8])
                        + (" …" if len(r["pace"]) > 8 else ""))
        if r["clip"]:
            bits.append("clipped: " + _nodes(r["clip"]))
        if r["quiet"]:
            bits.append("quiet: " + ", ".join("n%d +%.0f dB" % q for q in r["quiet"][:8]))
        if r["loud"]:
            bits.append("loud: " + ", ".join("n%d %.0f dB" % q for q in r["loud"][:8]))
        if bits:
            flagged += 1
            L.append("- **%s** (%d recordings / %d lines) — %s" % (r["id"], r["recs"], r["text"], "; ".join(bits)))
    if not flagged:
        L.append("- nothing flagged" + ("" if held else " (no recordings on this machine: holes only)"))
    L += ["", "## Lines that describe a sound, by kind", "",
          "| volume | " + " | ".join(SOUNDS) + " |", "|---|" + "---|" * len(SOUNDS)]
    for v in vols:
        h = sound_hits.get(v, {})
        L.append("| %s | " % v + " | ".join(str(h.get(k, 0)) for k in SOUNDS) + " |")
    L += ["", f"Scripted effect nodes in the whole novel: {sfx_nodes}. Music cue nodes: {music_nodes}.", ""]
    if AMBIENT.exists():
        beds = {}
        for view, cfg in json.loads(AMBIENT.read_text()).get("locales", {}).items():
            if isinstance(cfg, dict) and cfg.get("bed"):
                beds.setdefault(Path(cfg["bed"]).name, []).append(view)
        L += ["## Room tones", "", f"{sum(len(v) for v in beds.values())} views play {len(beds)} room tones. The most shared:", ""]
        for bed, views in sorted(beds.items(), key=lambda kv: -len(kv[1]))[:12]:
            L.append(f"- `{bed}` — {len(views)} views")
        L.append("")
    if not only:
        REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
        print(f"  wrote {REPORT.relative_to(GODOT.parent)}")
        if target is not None:
            print(f"  wrote {LEVELS.relative_to(GODOT.parent)} · target {target} LUFS · {len(levels)} line(s) levelled")
    else:
        print("\n".join(L))
    tot_holes = sum(len(r["holes"]) for r in rows if r["recs"])
    print(f"sound_survey · {len(rows)} scene(s) · {sum(r['recs'] for r in rows)} recording(s) referenced · "
          f"{len(meas)} measured · {tot_holes} hole(s) · {sfx_nodes} scripted effect(s)")
    return 0


def _nodes(xs):
    xs = list(xs)
    return ", ".join("n%d" % x for x in xs[:12]) + (" … (%d)" % len(xs) if len(xs) > 12 else "")


if __name__ == "__main__":
    sys.exit(main())
