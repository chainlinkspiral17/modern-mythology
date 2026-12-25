"""paid.py — pictures that were bought and came back, and were never finished, because the tool stopped in between; and the few it finished badly.

DRAFT 1 (2026-12-25). Andy, at the water tower: "Stopped: IndexError: index 2048 is out of bounds for axis 1 with size 2048". The painter's picture was
saved (ask/v###.back.png) and paid for, the step after it fell over, and the page showed that angle as not painted: ticked, to be bought again. Now the page
shows such a picture as paid for, and finishing it costs nothing (angle_tool.py redo --only). Stdlib only; nothing here changes a file.
"""
import hashlib, json
from pathlib import Path
FIXES = Path(__file__).resolve().parent / "fixes"


def owed(w, n=99):
    """{angle: its picture}. Also finds one that was put by in sets/ with this very set, by pressing "Show the angles" after the stop"""
    w = Path(w); out = {}
    try: now = json.loads((w / "set.json").read_text()).get("set") if (w / "set.json").exists() else None
    except ValueError: now = None
    put = sorted((s for s in (w / "sets").glob("*") if now and (s.name == now or s.name.startswith(now + "-"))), key=lambda s: s.stat().st_mtime, reverse=True) if (w / "sets").exists() else []
    for k in range(n):
        v = "v%03d" % k; back = w / "ask" / (v + ".back.png"); done = w / "painted" / (v + ".png"); note = w / "painted" / (v + ".json")
        if back.exists():
            t = back.stat().st_mtime; old = [f.stat().st_mtime for f in (w / "painted" / "older_set").glob(v + "*.png")]      # painted on a set of long ago (a tool of Dec 24 left the picture in ask/)
            if not done.exists(): out.update({} if old and max(old) >= t else {k: back})
            elif any((w / "ask" / "before").glob(v + "*.back.png")) and max(f.stat().st_mtime for f in (done, note) if f.exists()) < t - 2: out[k] = back      # painted again, stopped, and the earlier painting is in use again
        elif not done.exists():
            for s in put:
                if (s / "ask" / (v + ".back.png")).exists() and not (s / "painted" / (v + ".png")).exists(): out[k] = s / "ask" / (v + ".back.png"); break
    return out


def again(w):
    """[angle]: pictures whose finish spoilt something, by the step of the tool that has been mended since. fixes/<place>.json names them ("finish_again": {angle: md5 of the painter's picture}),
    so nothing else is touched. The painter's own picture was never changed, so they are finished again from it, for nothing"""
    w = Path(w); f = FIXES / (w.name + ".json"); out = []
    for k, md5 in (json.loads(f.read_text(encoding="utf-8")).get("finish_again", {}) if f.exists() else {}).items():
        back = w / "ask" / ("v%03d.back.png" % int(k)); note = w / "painted" / ("v%03d.json" % int(k))
        if back.exists() and note.exists() and json.loads(note.read_text()).get("take", 1) < 5 and hashlib.md5(back.read_bytes()).hexdigest() == md5: out.append(int(k))
    return sorted(out)
