"""patch.py — small faults in saved paintings, mended for nothing (draft 1, 2026-12-24).

  python3 patch.py                    every place that has a recipe (patches/<place>.py) and its paintings here
  python3 patch.py v6_maya_bedroom    one place (--angle 2 or --angle 2,5: only those)
  python3 patch.py v6_maya_bedroom --in FOLDER --to FOLDER      vNNN.back.png from one folder, the patched ones into another (for trying out)

The painter's own picture ask/vNNN.back.png is never changed. The patched one lies beside it as ask/vNNN.patch.png, and angle_tool.py takes that one
when it finishes a painting again ("redo"). A recipe names the very picture it is for, so a painting made since is left alone. The Studio asks here how many
pictures wait (waiting) without the picture maths, so nothing but the standard library is loaded before a patch is made."""
import argparse, ast, hashlib, importlib, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE / 'patches'; WORK = HERE.parent.parent / 'assets/concept/scenes/angles'
_seen = {}


def md5(f):
    f = Path(f); s = f.stat(); key = (str(f), s.st_size, s.st_mtime_ns)
    if key not in _seen: _seen[key] = hashlib.md5(f.read_bytes()).hexdigest()
    return _seen[key]


def recipes(): return sorted(f.stem for f in R.glob('*.py') if f.stem != 'touch' and not f.stem.startswith('_'))


def recipe(place):
    if str(R) not in sys.path: sys.path.insert(0, str(R))
    return importlib.import_module(place)


def of(place):
    """the pictures a recipe is for, {angle from 0: md5}, read from its text (the recipe itself loads the picture maths)"""
    f = R / (place + '.py')
    if not f.exists(): return {}
    try: return next((ast.literal_eval(n.value) for n in ast.parse(f.read_text(encoding='utf-8')).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'OF'), {})
    except (SyntaxError, ValueError): return {}


def state(place, ask):
    """the angles whose painting here is the very one a recipe is for: {angle: whether its patched copy is there, made by the recipe as it is now}"""
    ask = Path(ask); mark = None; out = {}
    for k, h in sorted(of(place).items()):
        f = ask / ('v%03d.back.png' % k); t = ask / ('v%03d.patch.json' % k)
        if not f.exists() or md5(f) != h: continue
        mark = mark or mark_of(place); out[k] = (ask / ('v%03d.patch.png' % k)).exists() and t.exists() and json.loads(t.read_text()) == {'of': h, 'by': mark}
    return out


def waiting(place, ask): return [k for k, made in state(place, ask).items() if not made]


def mark_of(place): return hashlib.md5((R / (place + '.py')).read_bytes() + (R / 'touch.py').read_bytes()).hexdigest()[:12]


def one(place, k, src, to, name):
    try:
        import cv2; m = recipe(place); p = m.Pic(cv2.imread(str(src))); getattr(m, 'v%03d' % k)(p); ok, data = cv2.imencode('.png', p.done()); t = Path(to) / (name % k); part = Path(str(t) + '.part'); part.write_bytes(data.tobytes()); os.replace(part, t)
        return k, True, '%s angle %d patched, %.1f%% of it touched' % (place, k + 1, 100 * p.T.mean())
    except Exception as ex:  # noqa: BLE001 — one recipe that fails must not keep the others from being made
        return k, False, '%s angle %d could not be patched, its original stays in use: %s: %s' % (place, k + 1, type(ex).__name__, ex)


def patch(place, ask, to=None, name='v%03d.patch.png', only=None):
    """makes the patched copies; returns (made, failed)"""
    ask = Path(ask); want = of(place); todo = [k for k in sorted(want) if (ask / ('v%03d.back.png' % k)).exists() and md5(ask / ('v%03d.back.png' % k)) == want[k] and (only is None or k in only)]; made, failed = [], []
    if to: Path(to).mkdir(parents=True, exist_ok=True)
    if not todo: return made, failed
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1, len(todo))) as e:
        for k, ok, says in e.map(one, [place] * len(todo), todo, [ask / ('v%03d.back.png' % k) for k in todo], [to or ask] * len(todo), [name] * len(todo)):
            if ok and not to: (ask / ('v%03d.patch.json' % k)).write_text(json.dumps({'of': want[k], 'by': mark_of(place)}))
            (made if ok else failed).append(k); print(says, flush=True)
    return made, failed


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('place', nargs='?'); ap.add_argument('--in', dest='src'); ap.add_argument('--to'); ap.add_argument('--angle', help='counted from 1, one or several: 2,5'); a = ap.parse_args(); bad = []; good = []
    for place in [a.place] if a.place else recipes():
        ask = Path(a.src) if a.src else WORK / place / 'ask'; todo = None if a.src or a.place else waiting(place, ask)
        if todo is None or todo: m, f = patch(place, ask, a.to, 'v%03d.back.png' if a.to else 'v%03d.patch.png', [int(k) - 1 for k in a.angle.split(',')] if a.angle else todo); good += m; bad += f
    if bad and not good: sys.exit(1)
