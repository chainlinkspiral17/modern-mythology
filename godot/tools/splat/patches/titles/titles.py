"""titles.py — the palms out of Volume 6's title pictures (draft 2, 2026-12-24). Andy: "not pine trees, palm." / "they're in the windows, and show up in a lot of
pictures for some reason." / "if we are just going to remove them from windows, it's not a big deal, or paste over the photos." On having the game use them, on Andy's
machine only: "Swap them".

  python3 titles.py --game [ch01 letter …]               the patched copies for the game, where git ignores them and SAVE sends them to the Drive (the Studio's button)
  python3 titles.py --old | --new                        the game shows the old pictures again, or the patched ones; nothing is deleted
  python3 titles.py --to FOLDER [ch01 letter …]          into any folder outside the game, to look at

No original is ever changed. The game (scripts/vn/TitlePatch.gd) takes a copy only for the very picture it was made from, so one made anew shows as it is. One recipe
a picture (chNN.py, letter.py), made with ../touch.py. Nothing but the standard library is loaded until one is made: the Studio asks here how things stand (state)."""
import argparse, hashlib, json, os, runpy, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; ASSETS = HERE.parents[3] / 'assets'; GAME = 'concept/scenes/titles'
OF = {
    'ch01': ('vn/plates/chapter_v6_ch01.jpg', '654a65d24a17839a42eb6314e0773c99'),
    'ch02': ('vn/plates/chapter_v6_ch02.jpg', 'c3e19308294478c7f6f7b66ba9ee5987'),
    'ch03': ('vn/plates/chapter_v6_ch03.jpg', 'cafff3ae8469c87450a43c6aa7388a06'),
    'ch04': ('vn/plates/chapter_v6_ch04.jpg', 'c6cb5464a6dc632d030defa87f69d15a'),
    'ch05': ('vn/plates/chapter_v6_ch05.jpg', 'ecae6bbffe3bda3886ee86f222ce7f6d'),
    'ch07': ('vn/plates/chapter_v6_ch07.jpg', '749fc915d741ed570e238afba06587c9'),
    'ch12': ('vn/plates/chapter_v6_ch12.jpg', 'e601fffd31faa28c3e87ccab8a29c44a'),
    'ch13': ('vn/plates/chapter_v6_ch13.jpg', 'd5c1cd804bfedd8209b391ea850845b5'),
    'ch14': ('vn/plates/chapter_v6_ch14.jpg', '636f072ba909f2289cf896b9f6e4a459'),
    'ch16': ('vn/plates/chapter_v6_ch16.jpg', '8831012ac099f5db01169f2cd1815158'),
    'ch20': ('vn/plates/chapter_v6_ch20.jpg', '1f3d2c6f63c2ee01ac6ec88d2fb59bca'),
    'ch21': ('vn/plates/chapter_v6_ch21.jpg', '7d2a2e6b4f6575b4ecf18a0b8b7577c9'),
    'ch23': ('vn/plates/chapter_v6_ch23.jpg', 'ec2ab537f4fab79221c82323f6ee0c1c'),
    'letter': ('cg/panel_vol6_diego_letter.jpg', '786dbc9e1fdd4fcbac1704ec76a3ed1c'),
}
_seen = {}


def md5(f):
    s = Path(f).stat(); key = (str(f), s.st_size, s.st_mtime_ns)
    if key not in _seen: _seen[key] = hashlib.md5(Path(f).read_bytes()).hexdigest()
    return _seen[key]


def mark_of(name): return hashlib.md5((HERE / (name + '.py')).read_bytes() + (HERE.parent / 'touch.py').read_bytes()).hexdigest()[:12]


def notes(assets=ASSETS):
    try: n = json.loads((Path(assets) / GAME / 'made.json').read_text(encoding='utf-8')); return n if isinstance(n.get('pictures'), dict) else {'on': True, 'pictures': {}}
    except (OSError, ValueError, AttributeError): return {'on': True, 'pictures': {}}


def write(n, assets=ASSETS):
    f = Path(assets) / GAME / 'made.json'; f.parent.mkdir(parents=True, exist_ok=True); part = f.with_name('made.json.part'); part.write_text(json.dumps(n, indent=1), encoding='utf-8'); os.replace(part, f)


def state(assets=ASSETS):
    """how it stands on this machine: the pictures a recipe is for ({name: whether its patched copy is made, by the recipe as it is now}) and whether the game uses the copies"""
    assets = Path(assets); n = notes(assets); out = {}
    for name, (f, h) in OF.items():
        if (assets / f).exists() and md5(assets / f) == h: out[name] = (assets / GAME / Path(f).name).exists() and n['pictures'].get(f) == {'of': h, 'by': mark_of(name)}
    return {'pictures': out, 'on': bool(n.get('on', True))}


def one(name, to):
    try:
        f, h = OF[name]
        if not (ASSETS / f).exists(): return name, False, '%s is not on this machine: left alone' % f
        if md5(ASSETS / f) != h: return name, False, '%s is another picture by now: left alone' % f
        import cv2; sys.path.insert(0, str(HERE.parent)); p = runpy.run_path(str(HERE / (name + '.py')))['p']; ok, data = cv2.imencode('.jpg', p.done(), [cv2.IMWRITE_JPEG_QUALITY, 95])
        t = Path(to) / Path(f).name; part = Path(str(t) + '.part'); part.write_bytes(data.tobytes()); os.replace(part, t); return name, True, '%s: patched, %.1f%% of it touched' % (t.name, 100 * p.T.mean())
    except Exception as ex:  # noqa: BLE001 — one recipe that fails must not keep the others from being made
        return name, False, '%s could not be patched, the old picture stays in use: %s: %s' % (name, type(ex).__name__, ex)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--to'); ap.add_argument('--game', action='store_true'); ap.add_argument('--old', action='store_true'); ap.add_argument('--new', action='store_true')
    ap.add_argument('which', nargs='*', help='only these: ch01 letter'); a = ap.parse_args()
    if sum(map(bool, (a.to, a.game, a.old, a.new))) != 1: sys.exit('Say one of --game, --old, --new or --to FOLDER.')
    if any(w not in OF for w in a.which): sys.exit('There is a recipe for: %s' % ' '.join(OF))
    if a.old or a.new: write(dict(notes(), on=a.new)); print('The game shows the %s title pictures.' % ('patched' if a.new else 'old')); sys.exit()
    to = ASSETS / GAME if a.game else Path(a.to).resolve()
    if a.to and (to == ASSETS or ASSETS in to.parents): sys.exit('Choose a folder outside the game: the originals stay as they are.')
    to.mkdir(parents=True, exist_ok=True); todo = a.which or ([n for n, made in state()['pictures'].items() if not made] if a.game else list(OF)); good = []
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as e:
        for name, ok, says in e.map(one, todo, [str(to)] * len(todo)): print(says, flush=True); good += [name] * ok
    if a.game: n = notes(); n['on'] = True; n['pictures'].update({OF[k][0]: {'of': OF[k][1], 'by': mark_of(k)} for k in good}); write(n)
    if len(good) < len(todo): sys.exit('%d of %d could not be patched (see above). The old ones stay in use.' % (len(todo) - len(good), len(todo)))
