#!/usr/bin/env python3
"""angle_tool.py — a place painted from many angles, and one splat made of them.

DRAFT 1 (2026-12-23). Andy: "it still looks like 2D planes cut out and not a 3D
gaussian splat" and "We can work on a generator tool that renders the scenes
from a variety of angles, too. We should be building the tool for this process."
One painting only knows the side that faces us. So:

  1. shoot   the 3D stage of a place, from any angles, each with its distances
             (PlaceCapture.gd): the shape is known, nothing is guessed;
  2. carry   what is painted already goes into the next angle, pixel by pixel,
             through those distances. What no painted angle saw stays open;
  3. paint   the painter gets that half-painted picture, the stage's own view
             and the concept art, and paints the rest in the same hand;
  4. build   all painted angles into one cloud the camera can walk in
             (views_to_splat.py).

  A=godot/tools/splat/angle_tool.py
  python3 $A shoot --preset diner_interior --plan godot/tools/splat/plans/diner_counter.json --out work/diner
  python3 $A carry --out work/diner --to 1                 # writes ask/v001.png and ask/v001.open.png
  python3 $A paint --out work/diner --to 1 --art plate.png # OpenAI, with your own key (costs money: --yes)
  python3 $A take  --out work/diner --to 1 --picture painted_elsewhere.png
  python3 $A redo  --out work/diner --plan ...             # painted/ made again from ask/v###.back.png (or its patched copy, patch.py), for nothing; --only 0,3: just those
  python3 $A build --out work/diner --name diner_counter
A plan may say what exists only once ("once": what, box or dir, name, glow): each
angle is then told whether it is in view, and a second one is caught.
Draft 2 targets: line a painted view up again where the painter drifted; more
angles near what the scene looks at; soft splats at the edges of things.
"""
import argparse, base64, hashlib, json, os, re, shutil, subprocess, sys
import numpy as np, cv2
import running            # beside this file: long steps, with their seconds and a time limit
import paid               # beside this file: pictures that came back and were never finished
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import space      # one folder up: names the Drive already uses
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE))


def reach_of(folder):
    """how far the distances in a folder go: 50 m in a room, hundreds outdoors. Past it is the sky."""
    f = os.path.join(folder, 'reach.txt'); return float(open(f).read()) if os.path.exists(f) else 50.


def metres(path):
    """the distances PlaceCapture wrote: three digits of 96 steps"""
    d = cv2.imread(path)[..., ::-1].astype(np.float32); g = np.clip(np.round((d - 64) / 2), 0, 95)
    return (g @ np.array([9216, 96, 1], np.float32)) * reach_of(os.path.dirname(path)) / 884735


class View:
    def __init__(self, out, v, size=None):
        self.k = v['k']; self.pos = np.array(v['pos'], float); a, b = v['rot']; c, s, cp, sp = np.cos(b), np.sin(b), np.cos(a), np.sin(a)
        self.R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        self.reach = reach_of(out); self.z = metres('%s/d%03d.png' % (out, self.k)); h, w = self.z.shape; g = '%s/g%03d.png' % (out, self.k)
        self.glass = metres(g) < self.z - .02 - .01 * self.z if os.path.exists(g) else np.zeros((h, w), bool)      # seen through a pane
        if size: self.z = cv2.resize(self.z, size, interpolation=cv2.INTER_NEAREST); w, h = size
        self.h, self.w = h, w; t = np.tan(np.radians(v['fov']) / 2); self.ty, self.tx = (t, t * w / h) if v['keep'] == 1 else (t * h / w, t)

    def points(self):
        X, Y = np.meshgrid(((np.arange(self.w) + .5) / self.w * 2 - 1) * self.tx, (1 - (np.arange(self.h) + .5) / self.h * 2) * self.ty)
        return np.stack([X * self.z, Y * self.z, -self.z], -1) @ self.R.T + self.pos

    def look(self, P):
        q = (P - self.pos) @ self.R; z = -q[..., 2]; s = np.maximum(z, 1e-4)
        return (q[..., 0] / s / self.tx + 1) * self.w / 2 - .5, (1 - q[..., 1] / s / self.ty) * self.h / 2 - .5, z

    def toward(self, P, eye):
        """where something endlessly far away stands in this picture, seen from `eye` in the direction of P: the sky"""
        return self.look(self.pos + (P - eye) * 1e4)

    def normals(self, P):
        gx, gy = np.zeros_like(P), np.zeros_like(P); gx[:, 1:-1] = P[:, 2:] - P[:, :-2]; gy[1:-1] = P[:-2] - P[2:]
        n = np.cross(gx, gy); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


def colours(out, have):
    """what the painter made of each colour of the stage"""
    n = 12; tot = np.zeros((n, n, n, 3), 'f'); cnt = np.zeros((n, n, n, 1), 'f')
    for v in have:
        s = cv2.resize(cv2.imread('%s/v%03d.png' % (out, v['k'])), (480, 270), interpolation=cv2.INTER_AREA); p = cv2.resize(cv2.imread('%s/painted/v%03d.png' % (out, v['k'])), (480, 270), interpolation=cv2.INTER_AREA).astype('f').reshape(-1, 3); i = tuple(np.clip(np.round(s.reshape(-1, 3) / 255 * (n - 1)), 0, n - 1).astype(int).T)
        np.add.at(tot, i, p); np.add.at(cnt, i, 1)
    from scipy.ndimage import gaussian_filter, map_coordinates
    t, c = np.zeros_like(tot), np.zeros_like(cnt)
    for sig, w in ((.6, 1), (1.5, .05), (4, .002)):                  # colours it never met: from their neighbours
        t += w * gaussian_filter(tot, (sig, sig, sig, 0)); c += w * gaussian_filter(cnt, (sig, sig, sig, 0))
    t /= np.maximum(c, 1e-6); return lambda s: np.clip(np.stack([map_coordinates(t[..., k], np.moveaxis(s.astype('f') / 255 * (n - 1), -1, 0), order=1) for k in range(3)], -1), 0, 255).astype(np.uint8)


def godot(a, scene, args, size):
    exe = a.godot.split(); cmd = exe + ['--path', GODOT, '--rendering-driver', 'opengl3', '--resolution', size, scene, '--'] + args
    if not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')) and shutil.which('xvfb-run'): cmd = ['xvfb-run', '-a', '-s', '-screen 0 %sx24' % size] + cmd
    r = subprocess.run(cmd, env=dict(os.environ, MM_NO_POST='1'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    if r.returncode: sys.exit('Godot stopped: ' + '\n'.join([l for l in r.stdout.splitlines() if 'rror' in l][-6:] or r.stdout.splitlines()[-6:]))


def why_not(out):
    """what Blender really stumbled over, in one line: the error itself and the file and line it came from. Its own last word ("script failed, file ..") names only a file"""
    L = out.splitlines(); err = [i for i, l in enumerate(L) if re.match(r'\s*(?:[\w.]*(?:Error|Exception|Interrupt)|AssertionError)\b(?!: script failed)', l)]
    if not err: return ' '.join(([l for l in L if 'Error' in l or l.startswith('✗')] or L or [''])[-1:])[:300]
    i = err[-1]; at = next((m for m in (re.search(r'File "(?:.*/)?([^"/]+)", line (\d+)', l) for l in reversed(L[:i])) if m), None); return (L[i].strip()[:260] + (' (%s, line %s)' % at.groups() if at else ''))


def built(name, kits=False):
    """a set's model from tools/blender/locales. It is built here the first time, and again when its builder (or, with kits, a
    _props file the builder draws from) is newer than it: nobody has to remember to. Says where it is, and whether it is new"""
    import re
    kit = os.path.join(GODOT, 'tools/blender'); by = os.path.join(kit, 'locales/build_%s.py' % name); p = os.path.join(GODOT, 'assets/3d/locales', name + '.glb'); src = [by] if os.path.exists(by) else []
    for f in src if kits else []: src += [q for w in re.findall(r'^\s*from (?:_props)?\.?(?:(\w+) import|\s*import ([\w, ]+))', open(f, errors='replace').read(), re.M) for m in (w[0] or w[1]).split(',') if m.strip().startswith(('deep_', 'fit_', name)) for q in [os.path.join(kit, '_props', m.split()[0] + '.py')] if os.path.exists(q) and q not in src]
    new = max([os.path.getmtime(f) for f in src] or [0])
    if finished(p) and new <= os.path.getmtime(p) + 1: return p, False
    print('Building the 3D set with Blender first. Most take under a minute, a big one a few', flush=True)
    code, out = running.watched(['bash', os.path.join(kit, 'run_cathedral.sh'), os.path.basename(by)], lambda s: print('Blender is still building the set, %d seconds so far' % s, flush=True), 60 * BLENDER_MINUTES)
    if code is None: sys.exit("Blender was still building this set after %d minutes, so I ended it. Nothing was bought. Send Claude this line" % BLENDER_MINUTES)
    if code or not finished(p) or new > os.path.getmtime(p) + 1: sys.exit("Blender couldn't build this set: " + why_not(out))
    print('Looking at the finished set in Godot', flush=True); return p, True


BLENDER_MINUTES = 15


def finished(glb):
    """a model is there and complete: one that was cut off while it was written is shorter than it says it is"""
    if not os.path.exists(glb): return False
    with open(glb, 'rb') as f: head = f.read(12)
    return len(head) == 12 and head[:4] == b'glTF' and int.from_bytes(head[8:], 'little') == os.path.getsize(glb)


def model_of(plan):
    """a set that is only for painting on: a model from tools/blender/locales, with no place in the game's list of rooms"""
    return built(plan['glb'])[0]


def room_of(plan, a):
    """a room of the game's own list. When the plan says which model it stands on ("set"), that model is kept as new as its builder too;
    the game reads its own copy of a model, so that copy is made again as well (twice: one pass can leave the room itself behind)"""
    if 'set' in plan and built(plan['set'], True)[1]:
        for _ in range(2): subprocess.run(a.godot.split() + ['--headless', '--path', GODOT, '--import'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return a.preset or plan['preset']


def art_of(plan):
    """the drawing that sets the look: the finished background, or its concept picture while the background isn't cut yet"""
    a = os.path.join(GODOT, plan.get('art', '')); c = os.path.join(GODOT, 'assets/concept/meshy', os.path.splitext(os.path.basename(a))[0], 'front.png')
    return a if os.path.isfile(a) else c if os.path.isfile(c) else None


def where(plan, a):
    """how PlaceCapture is told which set"""
    more = (['--light', '1'] if plan.get('light') else []) + (['--drop', ','.join(plan['drop'])] if 'drop' in plan else []) + (['--add', os.path.join(HERE, 'stages', plan['add'] + '.json')] if 'add' in plan else [])
    return (['--stage', os.path.join(HERE, 'stages', plan['stage'] + '.json')] if 'stage' in plan else ['--stage', model_of(plan)] if 'glb' in plan else ['--preset', room_of(plan, a)]) + more


def set_id(plan):
    """changes whenever the cameras or the stand-in set change, or how they are photographed"""
    import hashlib
    h = hashlib.sha1((('3' if 'preset' in plan else '2') + json.dumps([[{k: v for k, v in q.items() if k != 'outside'} for q in plan['angles']], plan.get('preset')] + [plan[k] for k in ('reach', 'drop', 'light') if k in plan], sort_keys=True)).encode())
    for k in ('stage', 'add'):
        if k in plan: h.update(open(os.path.join(HERE, 'stages', plan[k] + '.json'), 'rb').read())
    if 'glb' in plan or 'set' in plan: h.update(open(os.path.join(GODOT, 'tools/blender/locales', 'build_%s.py' % (plan.get('glb') or plan['set'])), 'rb').read())      # the builder, not the model: two machines build it alike but not byte for byte
    return h.hexdigest()[:12]


def keep(f, folder):
    """moves a file into a folder and never writes over one that is there"""
    os.makedirs(folder, exist_ok=True); a, e = os.path.basename(f).split('.', 1); n = 1; to = os.path.join(folder, a + '.' + e)
    while space.taken(to): n += 1; to = os.path.join(folder, '%s-%d.%s' % (a, n, e))      # taken: also when the Drive has a file of that name and this machine doesn't
    os.replace(f, to)


def aside(out, k, where):
    """a painting that no longer counts is kept, one folder down"""
    for e in ('png', 'json', 'fits.png'):
        f = '%s/painted/v%03d.%s' % (out, k, e)
        if os.path.exists(f): keep(f, '%s/painted/%s' % (out, where))


OURS = re.compile(r'^(?:[vdg]\d{3}\.png|views\.json|reach\.txt|set\.json|order\.json|walls\.json|names\.json|marks\.json|painted|ask|look.*\.jpg)(?:\.import)?$')      # what belongs to one state of a set


def put_by(out):
    """everything photographed and painted on the set as it is now goes into sets/<its id>, whole, so that it can come back"""
    name = json.load(open(out + '/set.json')).get('set', 'first') if os.path.exists(out + '/set.json') else 'first'; to = '%s/sets/%s' % (out, name); n = 1
    while os.path.exists(to): n += 1; to = '%s/sets/%s-%d' % (out, name, n)
    os.makedirs(to)
    for q in os.listdir(out):
        if OURS.match(q): os.replace(out + '/' + q, to + '/' + q)
    return to


def adopt(out, plan):
    """the new set (next/) takes the place of the old one. The old one is put by whole; paintings that still stand right on the new one come along as copies"""
    old = put_by(out); moved = json.load(open(out + '/next/moved.json')); os.remove(out + '/next/moved.json'); kept = [int(k) for k, m in moved.items() if m <= MOVED]
    for q in os.listdir(out + '/next'): os.replace(out + '/next/' + q, out + '/' + q)
    os.rmdir(out + '/next')
    for k in kept:
        for d in ('painted', 'ask'):
            for g in os.listdir(old + '/' + d) if os.path.isdir(old + '/' + d) else []:
                if g.startswith('v%03d.' % k): os.makedirs(out + '/' + d, exist_ok=True); shutil.copy2('%s/%s/%s' % (old, d, g), '%s/%s/%s' % (out, d, g))
    if built_round(old, plan): [refit(out, k, plan) for k in kept]
    if len(kept) == len(moved): open(old + '/all_in_use', 'w').write('every painting in here also stands in the set that came after it\n')
    print('the new set is in place. %d of %d paintings stand right on it too; all of them are kept in %s' % (len(kept), len(moved), os.path.relpath(old, out)))


def bring_back(out, name):
    """an earlier state of the set, with its paintings, takes its place again; what was there is put by"""
    src = next((p for p in ('%s/%s/%s' % (out, d, os.path.basename(name)) for d in ('sets', 'older')) if os.path.isdir(p)), '')      # older/ is where a tool of Dec 24 copied them
    if not src: sys.exit('There is no earlier set called ' + name)
    put_by(out)
    for q in os.listdir(src): os.replace(src + '/' + q, out + '/' + q)
    if os.path.exists(out + '/all_in_use'): os.remove(out + '/all_in_use')
    os.rmdir(src); print('the paintings of the earlier set are back')


MOVED = .06      # a painting whose set has moved by more than this share of its picture would put its paint in the wrong place


def edges(z):
    """where one thing ends before another: paint there belongs to neither"""
    k = np.ones((3, 3), np.uint8); step = (cv2.dilate(z, k) - cv2.erode(z, k)) > .03 + .06 * z
    w = 1 / np.maximum(z, .05); bend = np.zeros_like(w); bend[:, 1:-1] = np.abs(w[:, 2:] + w[:, :-2] - 2 * w[:, 1:-1]); bend[1:-1] = np.maximum(bend[1:-1], np.abs(w[2:] + w[:-2] - 2 * w[1:-1])); step &= (z < 12) | (cv2.dilate((bend * z).astype(np.float32), k) > .02)      # flat ground runs away fast far off: that is no edge
    return cv2.dilate(step.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0


def carry(out, to, views, write=True, plan=None):
    """what is painted already, brought into this angle. Returns (sharp, colour, near enough): `sharp` marks paint that
    arrives as fine as it left, and only that goes to the painter as finished; the rest only says what colour things have.
    DRAFT 3 (2026-12-24, Andy: "the close-up details on the location are muddy and smeared"): paint seen from far off
    was stretched over what stands close, sent as finished, and laid over the new picture again when it came back."""
    done = [v for v in views if v['k'] != to and os.path.exists('%s/painted/v%03d.png' % (out, v['k']))]
    stage = cv2.imread('%s/v%03d.png' % (out, to)); T = View(out, next(v for v in views if v['k'] == to)); P = T.points(); N = T.normals(P)
    best = np.zeros((T.h, T.w), np.float32); col = np.zeros((T.h, T.w, 3), np.float32); fine = np.zeros((T.h, T.w), bool); sky = T.z > .98 * T.reach
    here = T.pos - P; here /= np.maximum(np.linalg.norm(here, axis=-1, keepdims=True), 1e-6); facing = np.abs((N * here).sum(-1)); step = T.z * T.ty / T.h; low = (-here[..., 1] < .16) if T.reach > 100 else np.zeros_like(fine)      # outdoors, a strip of sky over the horizon is painted anew each time: chimneys and masts another picture put there stay its own
    for v in done:
        S = View(out, v); pic = over_set('%s/painted/v%03d.png' % (out, v['k'])).astype(np.float32); pic = cv2.resize(pic, (S.w, S.h), interpolation=cv2.INTER_AREA) if pic.shape[:2] != (S.h, S.w) else pic
        x, y, z = (a.astype(np.float32) for a in S.look(P)); seen = cv2.remap(S.z, x, y, cv2.INTER_NEAREST, borderValue=0); lost, loose = left_out(out, v['k'], pic, cv2.imread('%s/v%03d.png' % (out, v['k'])), S)
        rim = spill(S.z) | (cv2.dilate(S.glass.astype(np.uint8), np.ones((9, 9), np.uint8)) != cv2.erode(S.glass.astype(np.uint8), np.ones((9, 9), np.uint8)))
        bad = cv2.remap((rim | lost).astype(np.float32), x, y, cv2.INTER_LINEAR, borderValue=1); pane = cv2.remap(S.glass.astype(np.uint8), x, y, cv2.INTER_NEAREST, borderValue=0) > 0
        ray = S.pos - P; ray /= np.maximum(np.linalg.norm(ray, axis=-1, keepdims=True), 1e-6); face = (N * ray).sum(-1)
        ok = (z > .1) & (np.abs(seen - z) < .02 + .015 * z) & (bad < .05) & (face > np.where(T.z > 40, .02, .16)) & (pane == T.glass) & ~sky      # paint seen through a window stays behind windows
        stretch = (z * S.ty / S.h) / np.maximum(step, 1e-6) * np.maximum(1, facing / np.maximum(face, .02))      # how many pixels here one painted pixel has to fill
        w = np.where(ok, 1 / np.maximum(stretch, .5), 0).astype(np.float32)
        c = cv2.remap(pic, x, y, cv2.INTER_CUBIC); take = w > best; col[take] = c[take]; fine[take] = (stretch < STRETCH)[take] & (not loose); best = np.maximum(best, w)
        if sky.any():                                       # the sky has no place, only a direction
            x, y, z = (a.astype(np.float32) for a in S.toward(P, T.pos)); far = cv2.remap(S.z, x, y, cv2.INTER_NEAREST, borderValue=0) > .98 * S.reach; bad = cv2.remap((rim | lost).astype(np.float32), x, y, cv2.INTER_LINEAR, borderValue=1); pane = cv2.remap(S.glass.astype(np.uint8), x, y, cv2.INTER_NEAREST, borderValue=0) > 0
            w = np.where(sky & (z > 0) & far & (bad < .05) & (pane == T.glass), .5, 0).astype(np.float32); c = cv2.remap(pic, x, y, cv2.INTER_CUBIC); take = w > best; col[take] = c[take]; fine[take] = ~low[take] & (not loose); best = np.maximum(best, w)
    some = best > .02; have = cv2.morphologyEx((fine & some).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0; have &= cv2.blur(have.astype(np.float32), (61, 61)) > .35; have = whole(have, T.z, sky, T.reach <= 100)
    if write:
        os.makedirs(out + '/ask', exist_ok=True); clay = blocking(frames(stage, T, plan) if plan else stage, T)
        if some.any():                                      # what is known only in part gives the clay its colour, fading out, and nothing else
            m = soft(some.astype(np.float32), 12); hue = soft(col * some[..., None], 12) / (m[..., None] + 1e-3); hue = hue - hue.mean(-1, keepdims=True); clay = np.clip(clay + np.clip(hue * .5, -26, 26) * (np.clip(m * 2 - 1, 0, 1) * ~sky)[..., None], 0, 255)
        k = np.clip(cv2.distanceTransform(cv2.copyMakeBorder(have.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[1:-1, 1:-1] / (28 if T.reach <= 100 else 48), 0, 1)[..., None] if have.any() else 0.; ask = col * k + clay * (1 - k); cv2.imwrite('%s/ask/v%03d.png' % (out, to), np.clip(ask, 0, 255).astype(np.uint8)); cv2.imwrite('%s/ask/v%03d.open.png' % (out, to), np.where(have, 0, 255).astype(np.uint8))
        print('view %d: %.0f%% carried over from %d painted angles, %.0f%% more known by its colour' % (to, 100 * have.mean(), len(done), 100 * (some & ~have).mean()))
    return have, col, some


def whole(have, z, sky, room=False):
    """only big, whole parts of finished paint go to the painter, and they fade out where they end.
    DRAFT 4 (2026-12-24, Andy's first paintings made with draft 3): a scrap with a hard edge is taken for a thing of its own. Dark scraps of sky came back as a timber roof over the river
    and as orange panels in the Whataburger's window, the strip of Sam's desk that angle 2 knew as a second corkboard, a scrap of ground as a plank. All of those were under 190 pixels wide
    for each pixel of cut edge, so what counts here is thick: 300, and at least a tenth of the picture; sky only when nearly all of it is known. The rest only gives the clay its colour, and the reference picture shows the look.
    DRAFT 5 (2026-12-24, 8 PM, Andy in Graciela's bedroom: "tool seems broken, no continuinty now"): that measure was the riverboat's. In a small, full room every part is under it, so nothing at
    all went along and eight angles were painted from scratch. In a room a part counts from a hundredth of the picture and 60 pixels for each pixel of cut edge, and its rims are always soft."""
    least, thick = (.01, 60) if room else (.1, 300)
    out = np.zeros_like(have); rims = cv2.dilate(edges(z).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0; k = np.ones((3, 3), np.uint8)
    for part, of in ((have & ~sky, 1.), (have & sky, float(sky.sum()))):
        n, L, S, _ = cv2.connectedComponentsWithStats(part.astype(np.uint8), connectivity=8)
        for i in range(1, n):
            a = int(S[i, 4])
            if a < (least * have.size if of == 1. else .85 * of): continue
            m = L == i; cut = int((m & (cv2.erode(m.astype(np.uint8), k, borderValue=1) == 0) & ~rims).sum())
            if a > thick * cut: out |= m
    return out


STRETCH = 1.4      # a painted pixel may fill this many pixels of the next angle and still count as finished paint


def spill(z):
    """the edges of things, and a wider strip on the far side of each: a painter draws a lamp a little bigger than the set has it, and that paint must not land on the wall behind"""
    near = cv2.erode(z, np.ones((121, 121), np.uint8)); return edges(z) | (z - near > .06 + .08 * z)


def soft(a, s): return cv2.GaussianBlur(a, (0, 0), s)


def lines(img):
    """where things begin and end, whatever they are painted with"""
    g = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); g = np.log1p(g); g = soft(g, 1.2)
    e = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)); return e / (soft(e, 40) + .02)


def true_up(new, stage, z):
    """a painter shifts things a few pixels: put every part back over the stage. Returns the picture, how far it was off, and how far each point was moved."""
    a = lines(stage) + 1.5 * soft(edges(z).astype(np.float32), 1); b = lines(new); q = lambda e: np.clip(e * 60, 0, 255).astype(np.uint8); h, w = z.shape
    S, step, R = 96, 48, 14; ys, xs = range(R, h - S - R, step), range(R, w - S - R, step); D = np.zeros((len(ys), len(xs), 2), np.float32); W = np.zeros((len(ys), len(xs)), np.float32); A, B = q(a).astype(np.float32), q(b).astype(np.float32)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            t = A[y:y + S, x:x + S]
            if t.std() < 8: continue
            m = cv2.matchTemplate(B[y - R:y + S + R, x - R:x + S + R], t, cv2.TM_CCOEFF_NORMED); _, best, _, at = cv2.minMaxLoc(m); D[i, j] = at[0] - R, at[1] - R; W[i, j] = max(0, best - .25) * (best - np.median(m) > .15)
    if W.sum() < 1: return new, 99., np.zeros((h, w, 2), np.float32)
    n = W[..., None] + 1e-4; far = np.linalg.norm(D - np.median(D[W > 0], 0), axis=-1); W = W * (far < 9); n = soft(W, 1.6)[..., None] + 1e-3 * W.max() + 1e-6; F = soft(D * W[..., None], 1.6) / n
    yy = (np.arange(h) - R - S / 2) / step; xx = (np.arange(w) - R - S / 2) / step; mx, my = np.meshgrid(xx.astype(np.float32), yy.astype(np.float32)); f = cv2.remap(F, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return nudged(new, f), float(np.average(np.linalg.norm(D, axis=-1), weights=W + 1e-9)), f


NEAR = 40.      # what stands farther off is landscape: the painter may move a treetop there, and nobody walks up to it


def near_of(z):
    """how far off a view is judged. From high over the river the boat itself is 60 to 80 m away and hardly anything is close: there the check looks as far as the town (2026-12-25: two right pictures
    scored 29 and 36 % because only far treetops were left to judge; now 68 and 80 %, and pictures of other views 10 to 14 %)"""
    return NEAR if (z < NEAR).mean() >= .3 else 250.




def tiles(img, stage, z, S=96, step=48, R=22):
    """piece by piece: does the painting have the set's outlines where they belong? 1 yes, -1 no, 0 nothing there to judge by (flat or black).
    DRAFT 3 (2026-12-24, Andy: "the tool for checking if it matches is failing"): the old check only asked whether there is contrast near each outline, and a busy night picture
    has contrast everywhere: a painting of quite another view scored 59 to 72 %, a right one 82 to 93 %, with the line at 70. This one compares the shape of the outlines:
    on the riverboat's saved paintings right ones score 52 to 86 % and wrong ones 5 to 25 %."""
    hard = edges(z) & (z < near_of(z)); a = soft(hard.astype(np.float32), 1.6); b = np.clip(soft(lines(img), 1.2), 0, 3); g = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY); h, w = z.shape; ys, xs = range(R, h - S - R, step), range(R, w - S - R, step)
    K = np.zeros((len(ys), len(xs)), np.float32)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            if hard[y:y + S, x:x + S].sum() < 350: continue
            m = cv2.matchTemplate(b[y - R:y + S + R, x - R:x + S + R], a[y:y + S, x:x + S], cv2.TM_CCOEFF_NORMED); K[i, j] = 1 if m[R - 7:R + 8, R - 7:R + 8].max() > .24 else -1 if g[y:y + S, x:x + S].std() > 9 else 0
    return K


def spread(K, shape, S=96, step=48, R=22):
    """the pieces laid out over the whole picture: how many are in place (0..1), 1 where there is nothing to judge"""
    h, w = shape; mx, my = np.meshgrid(((np.arange(w) - R - S / 2) / step).astype(np.float32), ((np.arange(h) - R - S / 2) / step).astype(np.float32)); up = lambda k: cv2.remap(soft(k.astype(np.float32), 1.3), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    n, m = up(K != 0), up(K > 0); return np.where(n > .2, m / (n + 1e-6), 1.)


FITS = .40      # this share of the outlines in place: between what right paintings score and what wrong ones do


def verdict(img, stage, z):
    """(how much of what can be judged is in place, how much of the picture shows something else than the set, the map of it)"""
    K = tiles(img, stage, z); n = int((K != 0).sum()); t = spread(K, z.shape); return (float((K > 0).sum()) / n if n > 12 else 1.), float((t < .25).mean()), t


def nudged(img, f):
    """a picture with every point taken from f pixels beside it"""
    h, w = img.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); return cv2.remap(img, X + f[..., 0], Y + f[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def beside(f, step=48):
    """how far each part of a painting stands beside the set, small enough for its note: every 48 pixels, in quarter pixels"""
    h, w = f.shape[:2]; g = cv2.resize(f, (w // step + 1, h // step + 1), interpolation=cv2.INTER_AREA); return [g.shape[1], g.shape[0], base64.b64encode(np.clip(np.round(g * 4), -32000, 32000).astype('<i2').tobytes()).decode()]


def put_over(img, note):
    """a finished painting of a room is kept as the painter drew it (take). Where its paint is laid on the set, in another angle or in the game, it goes on this copy, put back over the set.
    Whoever reads painted/ by itself to lay a ROOM on its set (clean_angles.py with lay_paint.py does so for places outdoors, which need none of this) takes over_set() or all_over()"""
    b = note.get('beside')
    if not b: return img
    h, w = img.shape[:2]; g = np.frombuffer(base64.b64decode(b[2]), '<i2').reshape(b[1], b[0], 2).astype(np.float32) / 4; f = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR); return nudged(img, f * (w / note.get('wide', w)))


def note_of(painting):
    n = painting[:-3] + 'json'; return json.load(open(n)) if os.path.exists(n) else {}


def over_set(painting):
    """the painting (a file in painted/) as it lies on the set"""
    return put_over(cv2.imread(painting), note_of(painting))


def all_over(out):
    """painted/, or a copy of it with every room painting put back over the set, for the step that lays the paint on the set's own shape"""
    here = out + '/painted'; to = out + '/over'; shutil.rmtree(to, ignore_errors=True); ks = [k for k in range(99) if note_of('%s/v%03d.png' % (here, k)).get('beside') and os.path.exists('%s/v%03d.png' % (here, k))]
    if not ks: return here
    os.makedirs(to)
    for f in os.listdir(here):
        if os.path.isfile(here + '/' + f): (cv2.imwrite(to + '/' + f, over_set(here + '/' + f)) if f in ['v%03d.png' % k for k in ks] else shutil.copy2(here + '/' + f, to))
    return to


def kept_here(out, k, img, stage, z):
    """place by place: 1 where nothing says otherwise. Paint from a corner the painter drew elsewhere is carried nowhere. Worked out once for each painting."""
    f, p = '%s/painted/v%03d.fits.png' % (out, k), '%s/painted/v%03d.png' % (out, k)
    if os.path.exists(f) and os.path.getmtime(f) >= os.path.getmtime(p): return cv2.imread(f)[..., 0].astype(np.float32) / 255
    t = verdict(img, stage, z)[2]; cv2.imwrite(f, np.clip(t * 255, 0, 255).astype(np.uint8)); return t


SHARES = .25      # an angle that shares this much with finished ones is not bought with none of their paint in it


def left_out(out, k, img, stage, S):
    """(what of a finished angle goes into no other, is it good for its colours only). The check says where a painting that fits shows something else. One that is drawn loosely, or that the check
    can't be sure of, lends its colours but is pasted nowhere: its vase would stand a hand's breadth beside the set's and come back as a second one. It goes along whole, as a picture to look at
    (reference). DRAFT 5: a dark room failed the check, and all its paint was dropped with it"""
    f = '%s/painted/v%03d.json' % (out, k); n = json.load(open(f)) if os.path.exists(f) else {}; fits = kept_here(out, k, img, stage, S.z)
    if n.get('good', True) and not n.get('loose') or n.get('twice') or n.get('hanging') or S.reach > 100: return fits < .25, False
    m = fits <= 0 if n.get('take', 1) >= 4 else np.zeros(fits.shape, bool)
    if n.get('take', 1) < 4:
        for e in n.get('extra', []): m |= shape_of(e, S, 41) > 0
        for x, y, a, b in n.get('signs', []): m[max(0, y - 40):y + b + 40, max(0, x - 60):x + a + 60] = True
    return m, True


def field(A, B, S, step, R, conf=.2):
    """piece by piece: where a part of A is found in B, up to R beside its place; near counts more than far"""
    h, w = A.shape; ys, xs = range(0, h - S + 1, step), range(0, w - S + 1, step); D = np.zeros((len(ys), len(xs), 2), np.float32); W = np.zeros((len(ys), len(xs)), np.float32); P = cv2.copyMakeBorder(B, R, R, R, R, cv2.BORDER_REFLECT); g = np.arange(-R, R + 1) / R; near = .10 * (g[:, None] ** 2 + g[None] ** 2)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            q = A[y:y + S, x:x + S]
            if q.std() < 6: continue
            m = cv2.matchTemplate(P[y:y + S + 2 * R, x:x + S + 2 * R], q, cv2.TM_CCOEFF_NORMED) - near; _, b, _, at = cv2.minMaxLoc(m); D[i, j] = at[0] - R, at[1] - R; W[i, j] = max(0, b - conf) * (b - np.median(m) > .15)
    return D, W


def pull(new, stage, z):
    """a painter who gets no finished paint draws a room by feel, with things up to 90 pixels beside their places. This finds the shift of the whole picture and of its parts and undoes it.
    Returns how far to move each point, or None when it finds nothing to go by. It bends straight lines, so nobody gets to see a picture moved this way (DRAFT 6)"""
    k = 3; h, w = z.shape; q = lambda a: np.clip(cv2.resize(soft(np.clip(a, 0, 3).astype(np.float32), 3), (w // k, h // k), interpolation=cv2.INTER_AREA) * 80, 0, 255).astype(np.float32)
    D, W = field(q(soft(edges(z).astype(np.float32), 2) * 2 + lines(stage)), q(lines(new)), 72, 24, 30); on = W > 0
    if on.sum() < 12: return None
    j, i = np.meshgrid(np.arange(W.shape[1]), np.arange(W.shape[0])); c = np.stack([j * 24 + 36, i * 24 + 36], -1).astype(np.float32); cv2.setRNGSeed(7)
    M, fit_ = cv2.estimateAffine2D(c[on], (c + D)[on], method=cv2.RANSAC, ransacReprojThreshold=7, maxIters=4000, confidence=.995)
    if M is None or fit_.mean() < .22 or not .8 < abs(np.linalg.det(M[:, :2])) < 1.25: return None
    base = c @ M[:, :2].T + M[:, 2] - c; W = W * (np.linalg.norm(D - base, axis=-1) < 14); F = base + soft((D - base) * W[..., None], 1.4) / (soft(W, 1.4)[..., None] + .02 * W.max() + 1e-6)
    mx, my = np.meshgrid(((np.arange(w) / k - 36) / 24).astype(np.float32), ((np.arange(h) / k - 36) / 24).astype(np.float32)); f = cv2.remap(F.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * k
    return f


def lift(new, z, R=190):
    """a painter who is shown a wide hollow from above draws the horizon up to 155 pixels too high, and everything under it less so. This looks for each strip of the set across the whole width of the
    painting, and returns one smooth way to move the rows back, or None (2027-01-01, Andy's ruins: five angles round the sinkhole)"""
    h, w = z.shape; E = soft(edges(z).astype(np.float32), 3); B = cv2.copyMakeBorder(soft(np.clip(lines(new), 0, 3), 3), R, R, 0, 0, cv2.BORDER_CONSTANT, value=0); P = []
    for y in range(0, h - 70 + 1, 24):
        e = E[y:y + 70, 60:w - 60]
        if e.std() < .02: continue
        _, top, _, at = cv2.minMaxLoc(cv2.matchTemplate(B[y:y + 70 + 2 * R], e, cv2.TM_CCOEFF_NORMED))
        if top > .2: P.append((y + 35, at[1] - R, at[0] - 60, (top - .2) ** 2))
    if len(P) < 4: return None
    P = np.array(P); W = P[:, 3].copy()
    for _ in range(8): c = np.polyfit(P[:, 0] / h, P[:, 1], 2, w=np.sqrt(W)); W = P[:, 3] / (1 + ((np.polyval(c, P[:, 0] / h) - P[:, 1]) / 10) ** 2)
    f = np.zeros((h, w, 2), np.float32); f[..., 1] = np.polyval(c, np.arange(h) / h)[:, None]; f[..., 0] = np.average(P[:, 2], weights=W); return f


def outdoors(raw, stage, z):
    """how a painting of an outdoor place lies on the set. true_up undoes up to 14 pixels; where that leaves it astray, the picture is first brought back from farther off. One that lies right is not touched"""
    over, off, f = true_up(raw, stage, z); same = verdict(over.astype(np.float32), stage, z)[0]
    if same > FITS: return over, off, f
    ways, g = [pull(raw, stage, z)], lift(raw, z)
    for _ in range(5 if g is not None else 0):                  # pulled once it only just passed here (.43) and did not on Andy's machine (.19): each pull starts from where the last one left it
        c = pull(nudged(raw, g), stage, z)
        if c is None: break
        g = nudged(g, c) + c; ways.append(g)
    for g in ways:
        if g is None: continue
        p, o, e = true_up(nudged(raw, g), stage, z); s = verdict(p.astype(np.float32), stage, z)[0]
        if s > FITS and s > same + .04: f = nudged(g, e) + e; over, off, same = nudged(raw, f), o, s
    return over, off, f


def in_one(new, stage, z):
    """the same, but the whole picture moves in one piece, the way a camera would have moved it: a straight line stays straight. Returns how far to move each point, or None"""
    h, w = z.shape; k = 3; S, step, R = 96, 48, 22; q = lambda a: np.clip(cv2.resize(soft(np.clip(a, 0, 3).astype(np.float32), 3), (w // k, h // k), interpolation=cv2.INTER_AREA) * 80, 0, 255).astype(np.float32); set_ = q(soft(edges(z).astype(np.float32), 2) * 2 + lines(stage)); cv2.setRNGSeed(7)
    hard = np.clip((lines(stage) + 1.5 * soft(edges(z).astype(np.float32), 1)) * 60, 0, 255).astype(np.uint8).astype(np.float32); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); rim = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2); best = None
    small = lambda H: H is not None and np.abs(cv2.perspectiveTransform(rim, H.astype(np.float64)) - rim).max() < .07 * w      # as far as a painter drifts, and no farther
    D, W = field(set_, q(lines(new)), 72, 24, 30); on = W > 0; j, i = np.meshgrid(np.arange(W.shape[1]), np.arange(W.shape[0])); c = (np.stack([j * 24 + 36, i * 24 + 36], -1).astype(np.float32) + .5) * k - .5; first = [np.eye(3)]
    if on.sum() >= 12:
        a, b = c[on], (c + D * k)[on]; H, ok = cv2.findHomography(a, b, cv2.RANSAC, 16, maxIters=6000, confidence=.997); A, ok_ = cv2.estimateAffine2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=16, maxIters=6000, confidence=.997)
        first += [m for m, n in ((H, ok), (None if A is None else np.vstack([A, [0, 0, 1]]), ok_)) if m is not None and n.mean() >= .2 and small(m)]
    for H in first:
        for _ in range(3):                                  # from roughly right to right: what lies within 22 pixels of its place, looked at sharply
            g = np.clip(lines(cv2.warpPerspective(new, H, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)) * 60, 0, 255).astype(np.uint8).astype(np.float32); a, b = [], []
            for y in range(R, h - S - R, step):
                for x in range(R, w - S - R, step):
                    t = hard[y:y + S, x:x + S]
                    if t.std() < 8: continue
                    m = cv2.matchTemplate(g[y - R:y + S + R, x - R:x + S + R], t, cv2.TM_CCOEFF_NORMED); _, top, _, at = cv2.minMaxLoc(m)
                    if top > .28 and top - np.median(m) > .15: a.append((x + S / 2 - .5, y + S / 2 - .5)); b.append((x + S / 2 - .5 + at[0] - R, y + S / 2 - .5 + at[1] - R))
            if len(a) < 30: break
            N, ok = cv2.findHomography(np.float32(a), cv2.perspectiveTransform(np.float32(b).reshape(-1, 1, 2), H.astype(np.float64)), cv2.RANSAC, 7, maxIters=4000, confidence=.997)
            if N is None or ok.mean() < .3 or not small(N): break
            H = N
        d = H[2, 0] * X + H[2, 1] * Y + H[2, 2]; f = np.dstack([(H[0, 0] * X + H[0, 1] * Y + H[0, 2]) / d - X, (H[1, 0] * X + H[1, 1] * Y + H[1, 2]) / d - Y]).astype(np.float32); got = verdict(nudged(new, f).astype(np.float32), stage, z)[0]
        if best is None or got > best[0] + .01: best = (got, f)
    return best[1]


def onto(raw, stage, z):
    """how a painting of a room lies on the set: (the picture put back over it, how far its parts are still off, how far each point was moved). In one piece where that serves as well, because then even the
    paint it lends to another angle keeps its straight lines; else part by part"""
    over, off, f = true_up(raw, stage, z); same = verdict(over.astype(np.float32), stage, z)[0]
    if same < .6:
        g = pull(raw, stage, z)
        if g is not None:
            p, o, e = true_up(nudged(raw, g), stage, z); s = verdict(p.astype(np.float32), stage, z)[0]
            if s > same + .04: f = nudged(g, e) + e; over, off, same = nudged(raw, f), o, s
    g = in_one(raw, stage, z); one = nudged(raw, g); s = verdict(one.astype(np.float32), stage, z)[0]
    if s >= same - .03 and (s > FITS or same <= FITS): over, off, f = one, true_up(one, stage, z)[1], g
    return over, off, f


def suits(img, out, to, views):
    """does a painting suit its own angle better than every other angle of the room? (its own, the next best, that one's number). A candle-lit room full of lace and wool never has 40 % of the set's
    outlines sharp and in place, right or not. But of 31 saved paintings of four bedrooms 27 suit their own angle best, and a painting of another angle passes for this one 1 time in 50"""
    b = cv2.resize(soft(np.clip(lines(img), 0, 3), 3), (512, 288), interpolation=cv2.INTER_AREA); R = 14; P = cv2.copyMakeBorder(b, R, R, R, R, cv2.BORDER_REFLECT); g = np.arange(-R, R + 1) / R; near = .15 * (g[:, None] ** 2 + g[None] ** 2); got = {}
    for v in views:
        z = metres('%s/d%03d.png' % (out, v['k'])); e = cv2.resize(soft((edges(z) & (z < near_of(z))).astype(np.float32), 3), (512, 288), interpolation=cv2.INTER_AREA); S = []
        for y in range(0, 288 - 48 + 1, 24):
            for x in range(0, 512 - 64 + 1, 32):
                q = e[y:y + 48, x:x + 64]
                if q.std() >= .02: S.append(float((cv2.matchTemplate(P[y:y + 48 + 2 * R, x:x + 64 + 2 * R], q, cv2.TM_CCOEFF_NORMED) - near).max()))
        got[v['k']] = float(np.mean(S)) if S else 0.
    other = max((k for k in got if k != to), key=got.get, default=to); return got[to], got[other] if other != to else 0., other


def sky_beside(img, sky, boxes):
    """something painted into the open sky that the set does not have there (a second water tower, a branch of no tree): the sky from beside it is laid over, softly.
    boxes: [left, top, right, bottom] in shares of the picture; only what is sky in the set changes. Returns the picture and where it was mended"""
    h, w = sky.shape; img = img.astype(np.float32).copy(); bad = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in boxes: bad[int(y0 * h):int(np.ceil(y1 * h)), int(x0 * w):int(np.ceil(x1 * w))] = True
    good = sky & ~cv2.dilate(bad.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool); q = max(1, w // 320); done = np.zeros((h, w), bool); f = max(3, w // 60)
    for x0, y0, x1, y1 in sorted(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1])):
        X0, X1, Y0, Y1 = int(x0 * w), int(np.ceil(x1 * w)), int(y0 * h), int(np.ceil(y1 * h)); m = np.zeros((h, w), np.uint8); m[Y0:Y1, X0:X1] = 1; m &= sky.astype(np.uint8); yy, xx = np.where(m)
        if not len(yy): continue
        rim = (cv2.dilate(m, np.ones((2 * f + 1, 2 * f + 1), np.uint8)) > 0) & ~(m > 0) & good; ry, rx = np.where(rim); ry, rx = ry[::7], rx[::7]; best = None
        for turn in (1, -1):                                 # beside it as it is, or as in a mirror: a wide box has little sky beside it
            for off in range(-w, 2 * w, max(1, w // 64)):
                for dy in (0, -h // 40, h // 40, -h // 14, h // 14):
                    sx, sy = turn * xx[::97] + off, yy[::97] + dy; ok = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h); ok[ok] = good[sy[ok], sx[ok]]
                    if ok.mean() < .60: continue
                    tx, ty = turn * rx + off, ry + dy; on = (tx >= 0) & (tx < w) & (ty >= 0) & (ty < h)
                    e = (float(np.abs(img[ry[on], rx[on]] - img[ty[on], tx[on]]).mean()) if on.sum() > 20 else 60.) + 80 * (1 - ok.mean()) + abs(dy) * 100 / h
                    if best is None or e < best[0]: best = (e, turn, off, dy)
        if best is None: continue
        _, turn, off, dy = best; sx, sy = np.clip(turn * xx + off, 0, w - 1), np.clip(yy + dy, 0, h - 1); ok = good[sy, sx]; new = img.copy(); hole = np.zeros((h, w), np.uint8); new[yy[ok], xx[ok]] = img[sy[ok], sx[ok]]; hole[yy[~ok], xx[~ok]] = 255
        if hole.any(): small = cv2.inpaint(np.clip(cv2.resize(new, (w // 4, h // 4), interpolation=cv2.INTER_AREA), 0, 255).astype(np.uint8), cv2.resize(hole, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA); up = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC); new[hole > 0] = up[hole > 0]
        far = np.minimum.reduce([np.where(X0 == 0, 1e9, np.arange(w) - X0)[None].repeat(h, 0), np.where(X1 >= w, 1e9, X1 - 1 - np.arange(w))[None].repeat(h, 0), np.where(Y0 == 0, 1e9, np.arange(h) - Y0)[:, None].repeat(w, 1), (Y1 - 1 - np.arange(h))[:, None].repeat(w, 1)]); a_ = np.where(m > 0, np.clip((far + 1) / f, 0, 1), 0)[..., None]
        img = img * (1 - a_) + new * a_; done |= m > 0; good |= m > 0
    return img, done


def made_for(painted, k, F):
    """do the boxes of fixes/<place>.json speak of the painting that is here now? They were drawn for one certain picture. An angle painted again since ("before": when, in seconds) owes them nothing (2026-12-25:
    a new picture of an angle lost the very parts the old one had wrong)"""
    f = '%s/v%03d.json' % (painted, k); n = json.load(open(f)) if os.path.exists(f) else {}
    if 'refit' in n or 'before' not in F: return True                        # it came along to a set built round it
    b = '%s/ask/v%03d.back.png' % (os.path.dirname(os.path.abspath(painted)), k); return not os.path.exists(b) or os.path.getmtime(b) < F['before']


def boxes_of(plan, k, h, w, out):
    """the part of painting k that fixes/<place>.json says is used nowhere, as a mask"""
    f = os.path.join(HERE, 'fixes', plan.get('name', '') + '.json'); F = json.load(open(f)) if plan.get('name') and os.path.exists(f) else {}; m = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in F.get('skip', {}).get(str(k), []) + F.get('sky', {}).get(str(k), []) if made_for(out + '/painted', k, F) else []: m[int(y0 * h):int(np.ceil(y1 * h)), int(x0 * w):int(np.ceil(x1 * w))] = True
    return m


def not_from(plan, k, fits, out):
    """paint that is used nowhere: the boxes under "skip" in fixes/<place>.json ({"angle, from 0": [[left, top, right, bottom] in shares of the picture]}), where two paintings contradict each other and this one lost"""
    fits[boxes_of(plan, k, *fits.shape[:2], out)] = 0; return fits


def spots(angle):
    """where a painting of this angle may have been made from: the plan's camera, or ("was") the one it was asked from, when the picture itself showed that it was drawn from a step beside it (Graciela's room:
    the painter kept to the room but not to the lens, and laid from the spot it was really drawn from a picture lands within a finger's breadth instead of two hands)"""
    return [angle['at']] + ([angle['was']] if 'was' in angle else [])


def built_round(out, plan):
    """was the set of this plan built again round the very paintings that are in this folder? The plan names the earlier set ("painted_on"); its angles came first, new ones after them"""
    if 'painted_on' not in plan or not os.path.exists(out + '/views.json'): return False
    was = json.load(open(out + '/set.json')).get('set') if os.path.exists(out + '/set.json') else None; return was in plan['painted_on'] or len(json.load(open(out + '/views.json'))) < len(plan['angles'])


def refit(out, k, plan):
    """a painting that came along to a set built again round it: where it fits is worked out anew. What it was found to have too much of stays out"""
    p = '%s/painted/v%03d' % (out, k); img = over_set(p + '.png'); h, w = img.shape[:2]; z = cv2.resize(metres('%s/d%03d.png' % (out, k)), (w, h), interpolation=cv2.INTER_NEAREST); same, lost, fits = verdict(img.astype(np.float32), None, z)
    if os.path.exists(p + '.json'):
        n = json.load(open(p + '.json')); V = View(out, next(v for v in json.load(open(out + '/views.json')) if v['k'] == k))
        for x, y, a, b in n.get('signs', []): fits[max(0, y - 40):y + b + 40, max(0, x - 60):x + a + 60] = 0
        n['extra'] = n.get('extra') or extras(img.astype(np.float32), V, plan)
        for e in n.get('extra', []): fits[shape_of(e, V, 41) > 0] = 0
        n.update(outlines=round(same, 2), elsewhere=round(lost, 2), good=True, refit=True); json.dump(n, open(p + '.json', 'w'))
    cv2.imwrite(p + '.fits.png', np.clip(not_from(plan, k, fits, out) * 255, 0, 255).astype(np.uint8)); print('angle %d was painted before the set was built round it: %.0f%% of the outlines in place, kept' % (k + 1, 100 * same))


OUTSHINES, ROUND = 30, .5      # of 255, and of the circle round it. 14 painted moons and 2 suns (Dec 24): 2 suns 49 and 54 brighter than the rest of the sky, .76 and .81 round, the bright moons 56 to 90 and .60 to .82; 17 clouds and one white tank: 1 to 19 brighter, .12 to .55 round


def shines(l, p, sky, x, y, own):
    """is this bright spot a sun or a moon? One outshines all the rest of the sky, and it is round. (2026-12-25, Andy's water tower at sunrise: lit clouds and the white tank passed for a second sun, and
    sky was laid over them, over the tank and over a tree.) l, p: how light the picture is, softened by 9 and by 3; own: where the real one stands, which does not count"""
    h, w = sky.shape; yy, xx = np.ogrid[0:h, 0:w]; rest = sky & (np.hypot(xx - x, yy - y) > 170)
    if own: rest &= np.hypot(xx - own[0], yy - own[1]) > 170
    if rest.sum() < 2000 or l[y, x] - np.percentile(l[rest], 98) < OUTSHINES: return False
    a, b = max(0, y - 140), max(0, x - 140); q = p[a:y + 140, b:x + 140]; near = np.where(np.hypot(*(np.mgrid[a:a + q.shape[0], b:b + q.shape[1]] - np.array([y, x])[:, None, None])) < 30, q, -1); at = np.unravel_index(int(near.argmax()), q.shape); far = np.hypot(*(np.mgrid[a:a + q.shape[0], b:b + q.shape[1]] - np.array([y, x])[:, None, None])); ring = (far > 90) & (far < 140) & sky[a:y + 140, b:x + 140]
    if not ring.any(): return False
    base = float(np.median(q[ring])); _, L = cv2.connectedComponents((q > base + .5 * (q[at] - base)).astype(np.uint8)); m = L == L[at]; R = cv2.minEnclosingCircle(np.argwhere(m).astype(np.float32))[1]; return bool(R < 90 and m.sum() > ROUND * np.pi * R * R)


def strangers(img, V, plan):
    """things that exist once, found a second time: a lit sign of the same colour above the ground and off its place, a second moon. Returns [(what, x, y, radius)]"""
    out = []; P = V.points(); pic = np.clip(img, 0, 255).astype(np.float32)
    for t in plan.get('once', []):
        if 'glow' in t:
            H = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(int); hue = int(cv2.cvtColor(np.uint8([[t['glow'][::-1]]]), cv2.COLOR_BGR2HSV)[0, 0, 0]); m = (np.abs((H[..., 0] - hue + 90) % 180 - 90) < 5) & (H[..., 1] > 140) & (H[..., 2] > 170) & (P[..., 1] > 1.5); own = seen_of(V, t)[2].astype(np.uint8); own = cv2.dilate(own, np.ones((5, 41), np.uint8)); up = own.copy()
            for q in range(10, 111, 10): up[:-q] |= own[q:]      # its own sign may stand a little above it, nowhere else
            m &= ~(up > 0); d = cv2.blur(m.astype(np.float32), (61, 61))
            while d.max() > .05: y, x = np.unravel_index(int(d.argmax()), d.shape); out.append((t.get('name', t['what']), int(x), int(y), 90)); d[max(0, y - 160):y + 160, max(0, x - 260):x + 260] = 0
        if 'dir' in t:
            sky = V.z > .98 * V.reach; l = np.where(sky, soft(pic.min(-1), 9), 0); x, y, z = V.look(V.pos + np.array(t['dir'], float) * 1e4); whole_, p = l.copy(), soft(pic.min(-1), 3)
            for _ in range(3):
                j, i = np.unravel_index(int(l.argmax()), l.shape)
                if l[j, i] < 112: break
                ring = l[max(0, j - 70):j + 70, max(0, i - 70):i + 70]
                if (z < 0 or np.hypot(i - x, j - y) > 130) and l[j, i] - np.median(ring) > 25 and shines(whole_, p, sky, int(i), int(j), (float(x), float(y)) if z > 0 else None): out.append((t.get('name', t['what']), int(i), int(j), 170))
                l[max(0, j - 170):j + 170, max(0, i - 170):i + 170] = 0
    return out


HANGS = .10      # of the picture: the timber roofs of 2026-12-24 took 14 %, a stray sign with its posts and smoke stacks up to 8 %


def hanging(img, V):
    """something solid painted well up in the open sky, where the set has nothing: the parts of the picture it takes. Clouds are soft; boards, beams and roofs are not"""
    if V.reach <= 100: return np.zeros((V.h, V.w), bool)
    d = V.points() - V.pos; high = d[..., 1] / np.maximum(np.linalg.norm(d, axis=-1), 1e-6) > .156; sky = cv2.erode((V.z > .98 * V.reach).astype(np.uint8), np.ones((41, 41), np.uint8)) > 0
    l = np.log1p(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)); fine = np.abs(l - soft(l, 1.6)) * sky; m = cv2.blur(fine.astype(np.float32), (41, 41)) / (cv2.blur(sky.astype(np.float32), (41, 41)) + 1e-3)
    b = cv2.morphologyEx(((m > .09) & sky & high).astype(np.uint8), cv2.MORPH_OPEN, np.ones((61, 61), np.uint8)); n, L, S, _ = cv2.connectedComponentsWithStats(b); return np.isin(L, [i for i in range(1, n) if S[i, 4] > HANGS * b.size])


def clear_sky(img, V, x, y, r):
    """paints a second moon out: the cloudy sky from beside it is laid over, softly"""
    sky = V.z > .98 * V.reach; h, w = sky.shape; yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx - x, yy - y); m = np.clip((r * 1.25 - d) / (r * .5), 0, 1) * (d < r * 1.3); best = None
    by, bx = np.where((m > 0) & sky); rim = d[by, bx] > r
    if not len(by): return img
    if not rim.any(): rim[:] = True
    for dx in range(-900, 901, 60):
        for dy in (-90, -45, 0, 45, 90):
            if abs(dx) < 2.4 * r: continue
            X, Y = bx + dx, by + dy; on = (X >= 0) & (X < w) & (Y >= 0) & (Y < h); X, Y = np.clip(X, 0, w - 1), np.clip(Y, 0, h - 1)      # up to 2 % of it may lie past the edge of the picture: the last pixel stands in for it (2026-12-25, the water tower: it was read anyway, and the tool stopped)
            if on.sum() < .98 * len(on) or not sky[Y, X].all(): continue
            e = float(np.abs(img[by[rim], bx[rim]] - img[Y[rim], X[rim]]).mean()) + .02 * float(img[Y, X].max())
            if best is None or e < best[0]: best = (e, dx, dy)
    if best is None: return img
    src = img[np.clip(yy + best[2], 0, h - 1), np.clip(xx + best[1], 0, w - 1)]; k = (m * sky)[..., None]; return img * (1 - k) + src * k


def fit(picture, w, h):
    """a picture from the painter, at the size of the angle"""
    new = cv2.imread(picture)
    if new is None: sys.exit('This picture could not be read: ' + picture)
    H = int(round(new.shape[1] * h / w)); return cv2.resize(new, (w, h), interpolation=cv2.INTER_AREA) if abs(H - new.shape[0]) < 12 else cv2.resize(new[max(0, (new.shape[0] - H) // 2):][:H], (w, h), interpolation=cv2.INTER_AREA)


TAKE = 8      # which way of taking a picture in made painted/: 1 laid old paint over it, 2 keeps every stroke the painter sent, 3 no longer takes a street lamp for a second sign and sees what hangs in the sky, 4 pulls a loosely drawn room into place and judges a dark one by which angle it suits, 5 no longer takes a lit cloud for a second sun (fixes/PLACE.json "finish_again" names what 4 spoilt), 6 keeps a painting of a room as it was drawn: 4 and 5 bent its straight lines to lay it over the set, 7 puts an outdoor one back that was drawn up to 155 pixels too high, 8 does it in several small pulls: with one, angle 3 of the ruins was too close a call


def sent(out, k):
    """the picture to finish angle k from: what the painter sent, or its patched copy (patch.py) as long as that is a copy of this very picture"""
    f, t, n = ('%s/ask/v%03d.%s' % (out, k, e) for e in ('back.png', 'patch.png', 'patch.json'))
    return t if all(os.path.exists(x) for x in (f, t, n)) and json.load(open(n)).get('of') == hashlib.md5(open(f, 'rb').read()).hexdigest() else f


def take(out, to, picture, views, plan={}, keep=True, write=True):
    """a finished picture comes in. Every stroke in it stays: it is only brought to the general light of the angles beside it, and outdoors put back over the set where it drifted.
    DRAFT 6 (2026-12-26): in a room the parts were put back over the set too, each by its own way, and the finished pictures of Dante's office came out with bent beams and doubled edges. A room is
    kept as it was drawn now. The copy that lies over the set is worked out as before, to check the painting and to lend its paint to other angles, and nobody sees it (put_over)"""
    stage = cv2.imread('%s/v%03d.png' % (out, to)); h, w = stage.shape[:2]; raw = fit(picture, w, h); z = metres('%s/d%03d.png' % (out, to)); room = is_room(plan); new, off, f = onto(raw, stage, z) if room else outdoors(raw, stage, z); loose = suit = None
    if room: suit = suits(new, out, to, views)
    came = new; new = new.astype(np.float32); _, col, some = carry(out, to, views, write); apart = 0.
    if keep and some.mean() > .02:
        mm = soft(some.astype(np.float32), 160)[..., None] + 1e-3; light = soft((col - new) * some[..., None], 160) / mm * np.clip(mm * 1.5, 0, 1); grey = light.mean(-1, keepdims=True); light = np.clip(grey, -22, 22) + np.clip(light - grey, -7, 7); new = np.clip(new + light, 0, 255); raw = np.clip(raw + light, 0, 255); apart = float(np.abs(soft(new, 12) - soft(col, 12))[some].mean())
    same, lost, fits = verdict(new, stage, z); fits = np.maximum(fits, .02)
    if room or np.abs(f).max() > 20: X, Y = np.meshgrid(np.arange(w), np.arange(h)); fits[(X + f[..., 0] < -1) | (Y + f[..., 1] < -1) | (X + f[..., 0] > w) | (Y + f[..., 1] > h)] = 0      # the painting ends there
    V = View(out, next(v for v in views if v['k'] == to)); odd = strangers(new, V, plan)
    for what, x, y, r in odd:                               # a moon too many is painted out; paint round a second sign is carried nowhere
        if r == 170:
            new = clear_sky(new, V, x, y, 90).astype(np.float32)
            if room: raw = clear_sky(raw, V, int(x + f[min(int(y), h - 1), min(int(x), w - 1), 0]), int(y + f[min(int(y), h - 1), min(int(x), w - 1), 1]), 90).astype(np.float32)
        else: fits[max(0, y - 140):y + 170, max(0, x - 520):x + 520] = 0
    roof = hanging(came, V); fits[cv2.dilate(roof.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0] = 0
    signs = lit_signs(new, V, plan)
    for x, y, a, b in signs: fits[max(0, y - 40):y + b + 40, max(0, x - 60):x + a + 60] = 0
    twice = sorted({o[0] for o in odd if o[3] != 170}); sound = not twice and not roof.any(); good = bool(same > FITS and lost < .30 and off < 14 and sound)
    if suit and not good and sound and suit[0] > 1.08 * suit[1]: good = loose = True      # the right angle, drawn a little beside the set
    unsure = bool(suit and not good and sound and suit[1] < 1.6 * suit[0])               # neither right nor wrong can be told: that is no failure
    more = extras(new, V, plan)                              # an extra poster stays in this picture, and goes into no other
    if loose or unsure: more = [e for e in more if not any((shape_of(e, V, 121) & outline(V, h)).any() for h in hangings(plan) if h['kind'] != 'opening' and on_wall(V, h)[0] > 0)]      # the set's own picture, drawn a little beside its place
    for e in more: fits[shape_of(e, V, 41) > 0] = 0
    fits = not_from(plan, to, fits, out)
    os.makedirs(out + '/painted', exist_ok=True); cv2.imwrite('%s/painted/v%03d.png' % (out, to), np.clip(raw if room else new, 0, 255).astype(np.uint8)); cv2.imwrite('%s/painted/v%03d.fits.png' % (out, to), np.clip(fits * 255, 0, 255).astype(np.uint8))
    json.dump({'outlines': round(same, 2), 'shifted': round(off, 1), 'apart': round(apart, 1), 'elsewhere': round(lost, 2), 'twice': twice, 'hanging': round(float(roof.mean()), 2), 'extra': more, 'signs': signs, 'good': good, 'loose': bool(loose), 'unsure': unsure, 'patched': picture.endswith('.patch.png'), 'as_far': near_of(z), 'take': TAKE, **({'beside': beside(f), 'wide': w} if room else {})}, open('%s/painted/v%03d.json' % (out, to), 'w'))
    print('view %d: %.0f%% of the outlines are in place (%.0f%% is enough), %s %.1f px%s: %s' % (to, 100 * same, 100 * FITS, 'kept as it was painted, beside the set by' if room else 'put back by', float(np.median(np.linalg.norm(f, axis=-1))) if room else off, ''.join(', and there is a second %s in it' % t for t in twice) + (', and something solid hangs in the open sky' if roof.any() else '') + (', and something hangs on the %s wall that the set does not have' % ' and '.join(WALL[q] for q in sorted({o[4] for o in more})) if more else '') + (', and there may be a lit sign out of the window: look whether it is this place\'s own' if signs else ''), 'suits this angle best, drawn a little loosely: matches' if loose else 'matches' if good else "can't tell by the outlines, so look at it yourself" if unsure else 'looks more like angle %d: STRAYS from the set' % (suit[2] + 1) if suit and sound and suit[1] >= 1.6 * suit[0] else 'STRAYS from the set')); return good


def redo(out, views, plan={}, only=None):
    """painted/ made again from what the painter sent (ask/v###.back.png, or its patched copy), in the order it was painted. Buys nothing. only: just these angles, after a patch, or
    because their picture came back and was never finished (paid.py)"""
    late = {k: f for k, f in paid.owed(out).items() if only is not None and k in only}
    for k, f in late.items():
        if not os.path.exists('%s/ask/v%03d.back.png' % (out, k)): os.makedirs(out + '/ask', exist_ok=True); shutil.copy2(f, '%s/ask/v%03d.back.png' % (out, k))
    have = [v['k'] for v in views if (only is None or v['k'] in only) and (v['k'] in late or os.path.exists('%s/painted/v%03d.png' % (out, v['k']))) and os.path.exists('%s/ask/v%03d.back.png' % (out, v['k']))]; have.sort(key=lambda k: (k > 0, os.path.getmtime('%s/ask/v%03d.back.png' % (out, k)), k))
    if not have: print('nothing to redo: no picture from the painter is here'); return
    for k in have:
        if only is None: aside(out, k, 'laid_over'); continue
        for e in ('png', 'json', 'fits.png'):                   # a copy: the painting stays in use until its patched one is finished
            f = '%s/painted/v%03d.%s' % (out, k, e); n = '%s/painted/before_patch/v%03d.%s' % (out, k, e)
            if os.path.exists(f) and not space.taken(n): os.makedirs(os.path.dirname(n), exist_ok=True); shutil.copy2(f, n)
    good = [take(out, k, sent(out, k), views, plan, write=False) for k in have]; print('%d paintings made again from the painter\'s own pictures, %d match the set' % (len(have), sum(good)))


WORDS = """The FIRST image is only a rough blocking of a real place: plain pale stand-in shapes that say where each thing is, how big it is and where the camera stands. Paint the finished place over it.
{look}
Keep from the first image: the camera, the perspective, and the position, size and outer outline of every wall, edge and object, to the pixel, because this is one of many angles of the same place and they must line up. Do not move, add or remove large things.
Do not keep from it: its flat colours, its plain light, its simple surfaces. A faint tint on a pale shape only says which colour that thing already has. Every stand-in becomes the real thing in full detail within its outline, with true material and wear.
{carried}DETAIL: as much as the picture can hold, everywhere, sharp from edge to edge, as if every part of it were a close-up of its own.
{near}- Farther off, every board, pane, rail, wire, brick and branch is still its own clean shape with its own edge.
- The farthest things are small and pale, but drawn, with crisp small outlines.
- No blur, no smears, no soft focus, no melted or doubled shapes, no haze over near things, no large empty surface: where the stand-in is bare, show what the surface is made of.
{once}No people. No lettering, except where the place plainly has a sign. {more}{far}"""
LOOK_ART = "The LAST image is the concept art: take the whole look from it - the hand, the light, the palette, the depth of shadow, the material detail and how finished everything is."
LOOK_ELSE = "The LAST image is a sheet of swatches cut from a finished painting of another place. Take from it only the hand, the light, the palette, the depth of shadow and how finished everything is. It shows no thing that is here."
ELSE = re.compile(r"painting(?: given)? (?:is|shows) (?:not of|of another|of an? |another|a (?:room|garage|classroom)|the (?:outside|store from outside|museum from outside|ruin next door|classroom across)|of the (?:riverbank|kitchen downstairs|comic shop))", re.I)      # plans whose drawing is of another room
LOOK_REF = " The images between them are the same place already finished: use the same paint, colours, materials and light, with no variation. Take from them how things look, never which things are there: they were seen from other spots."
LOOK_ROOM = "The other {images} the very same room, already finished, seen from {spots}. Whatever is in this view and in {them} is one and the same thing: give it the same pattern, colours, wood, cloth, trim, number of drawers and knobs, the same small things standing on it, and the same light, as if one camera had turned. Where a thing stands and how big it is comes from the first image alone; what the first image does not show stays out."
LOOK_LIKE = "The other {images} the very same place, already finished, seen from {spots}. What stands in this view and in {them} is one and the same thing: give it the same build, colours, sign, lamps, lit windows, wear and light, as if the camera had flown there. Where a thing stands and how big it is comes from the first image alone; what the first image does not show stays out."
LOOK_ONLY = "The other image is the same place already finished, looking another way: use the same hand, paint, colours, materials, light and depth of shadow, with no variation. Take from it how things look, never which things are there."
CARRIED = "Parts of the first image are already finished paint: keep those exactly as they are, and continue the same paint over the pale parts, so that no seam shows.\n"


def near_words(V):
    """what stands within reach of the camera is asked for by its distance: that is where a picture of a whole place goes soft"""
    z = V.z[V.z < .98 * V.reach]; close = float((z < 4).mean()) if len(z) else 0; mid = float(((z >= 4) & (z < 14)).mean()) if len(z) else 0; at = 'the bottom' if (V.z[int(V.h * .7):] < 4).mean() > .5 else 'the front'
    a = '- What is within arm\'s length (%s of the picture) holds the finest detail of all: grain and knots, saw marks, nail and screw heads, splits, chipped and layered paint, rust blooms, stitches, scratches, grit, single beads of water. It must stand up to being looked at from a hand away.\n' % at if close > .06 else ''
    b = '- Across the next steps every plank, plate, rivet, hinge, bolt, bracket, cable, label, seam, leaf and pebble is separate and sharp.\n' if mid > .06 else ''; return a + b


SEEN = .0004       # a thing that takes less of the picture than this is not in it


def seen_of(V, thing):
    """how much of the picture a named thing takes, and where: things that exist once are in the plan as "once": what, and a box in metres (or "dir": a direction, for what hangs in the sky)"""
    if 'dir' in thing: x, y, z = V.look(V.pos + np.array(thing['dir'], float) * 1e4); on = z > 0 and 0 < x < V.w and 0 < y < V.h; r = V.w // 48; return (.01 if on and V.z[max(0, int(y) - r):int(y) + r, max(0, int(x) - r):int(x) + r].max() > .98 * V.reach else 0.), (float(x) / V.w if on else .5), None      # a beam or a branch right before it does not hide the sun
    P = V.points(); b = np.array(thing['box'], float); m = ((P > b[:3]) & (P < b[3:])).all(-1); return float(m.mean()), (float(np.where(m)[1].mean()) / V.w if m.any() else .5), m


def once_words(V, plan):
    """what exists once: told where it is, or that it is not in this view, so that no angle grows another one"""
    out = ''
    for t in plan.get('once', []):
        if t.get('wall') and is_room(plan): continue      # in a room the walls tell it (room_words)
        n, x, _ = seen_of(V, t); side = 'at the left' if x < .36 else 'at the right' if x > .64 else 'in the middle'
        out += ('- There is only one %s, and it is the one %s of the first image. Paint no second one anywhere, near or far.\n' % (t['what'], side)) if n > SEEN else ('- NOT in this view: %s. We look away from it. Do not paint it or anything like it here%s.\n' % (t['what'], t.get('not', '')))
    return 'THINGS THAT EXIST ONLY ONCE:\n' + out if out else ''


HUNG = re.compile(r'(?i)poster|picture|photograph(?!ic)|calendar|chart|cork board|corkboard|tapestry|mirror(?! cabinet)|crucifix on|map|flag|sign|clock|timer|print|board')
WALL = {'N': 'north', 'E': 'east', 'S': 'south', 'W': 'west'}      # north is -z, as the set builders have it


def is_room(plan):
    """a room, told by its walls. One with a long view out of its windows reaches farther than 100 m and says "inside": true"""
    return bool(plan.get('inside')) or plan.get('reach', 50) <= 100


def read_plan(path):
    p = json.load(open(path)); p['name'] = os.path.splitext(os.path.basename(path))[0]; return p


def hangings(plan):
    """what hangs on the walls of a room, and its windows and doors, each on its wall (walls.py reads them from the set)"""
    if plan.get('earlier'): return []
    own = [t for t in plan.get('once', []) if 'box' in t and t.get('wall') in tuple('NESW')] if is_room(plan) else []
    if own: return [{'what': 'the ' + t['what'], 'wall': t['wall'], 'box': t['box'], 'kind': 'opening' if re.match(r'(?:small |large )?(?:window|door)\b', t['what']) else 'hangs' if HUNG.search(t['what']) else 'stands'} for t in own]      # the plan names them itself
    f = os.path.join(HERE, 'stages', 'walls', plan.get('name', '') + '.json'); listed = json.load(open(f)) if os.path.exists(f) else []; at = plan.get('_at')
    return listed if not at or not is_room(plan) else plan.setdefault('_hangs', here_hangs(at, plan, listed))


def here_hangs(at, plan, listed):
    """the hangings of the model these pictures were taken of. Graciela's room, 2026-12-24: the list came from a newer model than the one on Andy's machine, so the painter was told of pictures that no angle showed, and hung them somewhere else each time"""
    keep = at + '/hangs.json'; shots = at + '/views.json'; src = os.path.join(HERE, 'stages', 'walls', plan.get('name', '') + '.json'); mine = None
    try:
        import walls
        g = walls.model(plan)[0]; m = walls.built(g); born = max(os.path.getmtime(p) for p in (shots, src, walls.__file__) if os.path.exists(p))
        if os.path.exists(keep) and os.path.getmtime(keep) >= born: return json.load(open(keep))
        if g and os.path.exists(m) and os.path.getmtime(m) <= os.path.getmtime(shots) + 5: mine = walls.walls(plan['name'])      # the model has not been built again since these pictures were taken
    except Exception as e: print('the hangings of this room could not be read from its model (%s): I go by the list' % e)
    if mine is None: mine = [h for h in listed if h['kind'] != 'hangs' or h.get('drawn') or in_picture(at, h)]
    if any(not (h.get('drawn') or h['kind'] == 'opening') for h in mine) or not listed: json.dump(mine, open(keep, 'w'), ensure_ascii=False)
    return mine


def in_picture(at, h):
    """whether any angle of the set shows this hanging: something of another colour than the wall round it"""
    best = 0.; seen = False
    for v in json.load(open(at + '/views.json')):
        V = View(at, v, (1024, 576))
        if on_wall(V, h)[0] < .5: continue
        m = outline(V, h) > 0
        if m.sum() < 40: continue
        r = max(5, int(.25 * np.sqrt(m.sum()))) | 1; one = m.astype(np.uint8); ring = (cv2.dilate(one, np.ones((2 * r + 5, 2 * r + 5), np.uint8)) > 0) & ~(cv2.dilate(one, np.ones((5, 5), np.uint8)) > 0); L = cv2.cvtColor(cv2.resize(cv2.imread('%s/v%03d.png' % (at, v['k'])), (V.w, V.h)), cv2.COLOR_BGR2LAB).astype(np.float32)
        if ring.sum() > 40: seen = True; d = np.abs(L - np.median(L[ring], 0)).sum(-1); best = max(best, float(np.percentile(d[m], 92) - np.percentile(d[ring], 80)))
    return best > 9 or not seen


def frames(stage, V, plan):
    """an empty frame where a picture hangs that the painter once added and that stays: with a shape to fill it comes to the same place in every angle"""
    for h in hangings(plan) if is_room(plan) else ():
        if not h.get('drawn') or on_wall(V, h)[0] < .04: continue
        b = np.array(h['box'], float); w = h['wall']; f = b[0] if w == 'E' else b[3] if w == 'W' else b[5] if w == 'N' else b[2]
        def ring(e): return np.array([[f, y, z] for y, z in ((b[1] + e, b[2] + e), (b[1] + e, b[5] - e), (b[4] - e, b[5] - e), (b[4] - e, b[2] + e))] if w in 'EW' else [[x, y, f] for x, y in ((b[0] + e, b[1] + e), (b[3] - e, b[1] + e), (b[3] - e, b[4] - e), (b[0] + e, b[4] - e))], float)
        free = V.z > 0; x, y, z = V.look(ring(0.))
        if (z < .1).any(): continue
        near = V.z < float(z.mean()) - .12 - .06 * float(z.mean()); stage = stage.copy()      # what stands before it stays before it
        for e, c in ((0., (38, 44, 52)), (.035, (150, 156, 160))):
            x, y, _ = V.look(ring(e)); m = np.zeros((V.h, V.w), np.uint8); cv2.fillConvexPoly(m, np.stack([x, y], -1).astype(np.int32), 1, cv2.LINE_AA); stage[(m > 0) & ~near] = c
    return stage


def on_wall(V, h, n=9):
    """(how much of a hanging this angle sees, where it is from left to right)"""
    b = np.array(h['box'], float); side = h['wall'] in 'EW'; u, v = np.meshgrid(np.linspace(.06, .94, n), np.linspace(.06, .94, n)); face = b[0] if h['wall'] == 'E' else b[3] if h['wall'] == 'W' else b[5] if h['wall'] == 'N' else b[2]
    y = b[1] + v * (b[4] - b[1]); P = np.stack([np.full_like(u, face), y, b[2] + u * (b[5] - b[2])] if side else [b[0] + u * (b[3] - b[0]), y, np.full_like(u, face)], -1); x, yy, z = V.look(P); on = (z > .1) & (x > 0) & (x < V.w - 1) & (yy > 0) & (yy < V.h - 1); d = V.z[np.where(on, yy, 0).astype(int), np.where(on, x, 0).astype(int)]
    ok = on & (d > z - .12 - .03 * z) & ((d < z + .3 + .05 * z) | (h['kind'] == 'opening')); return float(ok.mean()), float(x[ok].mean() / V.w) if ok.any() else .5


def walls_seen(V):
    """the walls that take a fair part of the picture"""
    P = V.points()[::4, ::4]; N = V.normals(P); up = P[..., 1] > V.pos[1] - .7; far = V.z[::4, ::4] < .98 * V.reach; m = {'N': N[..., 2] > .9, 'S': N[..., 2] < -.9, 'E': N[..., 0] < -.9, 'W': N[..., 0] > .9}; return [w for w in 'NESW' if (m[w] & up & far).mean() > .05]


def room_words(V, plan, views=(), out=''):
    """Andy, 2026-12-24: "it keeps repeating wall hangings", "maybe label each wall as NESW". The words of a plan name everything in the room, and each angle hung all of it on whatever wall it saw. Now each hears which walls it faces and what hangs there, and that a bare wall stays bare"""
    if not is_room(plan): return ''
    if V.k < len(plan.get('angles', [])) and plan['angles'][V.k].get('outside'): return OUTSIDE      # a look from the drive or the back lot of a room
    here, away, stood, H = {}, [], [], hangings(plan); others = [View(out, v, (512, 288)) for v in views if v['k'] != V.k] if H else []
    for h in H:
        n, x = on_wall(V, h); name = h['what'] + (' of ' + h['shows'] if h.get('shows') and 'calendar' not in h['what'] else ', its picture ' + h['shows'] if h.get('shows') else '') + (' (part of it, cut by the edge of the picture)' if n < .55 and h['kind'] == 'hangs' else '')
        if h['kind'] == 'stands':
            if n > .08: stood.append((x, '%s %s' % (h['what'], 'at the left' if x < .36 else 'at the right' if x > .64 else 'in the middle')))
            continue
        if n > .08: here.setdefault(h['wall'], []).append((x, '%s %s' % (name, 'at the left' if x < .36 else 'at the right' if x > .64 else 'in the middle') + (', looking out on ' + h['out'] if h.get('out') else '')))
        elif any(on_wall(O, h)[0] > .08 for O in others): away.append((h['what'], WALL[h['wall']]))
    for w in walls_seen(V): here.setdefault(w, [])
    s = '\nTHIS ONE LOOK: the words above tell of the whole room, and this picture is one look into it. Every thing they name exists once, and stands or hangs only where the first image has its shape; what has no shape there is out of this view, so leave it out.'
    if H and here:
        s += ' The walls are called north, east, south and west here only to tell them apart: never write that in the picture.'
        for w in 'NESW':
            if w in here: s += ' On the %s wall: %s.' % (WALL[w], ', '.join(t for _, t in sorted(here[w])) if here[w] else 'nothing hangs in this view')
        if stood: s += ' Standing in the room, never hanging on a wall: %s.' % ', '.join(t for _, t in sorted(stood))
        gone = sorted(set(away)); s += ' Not in this view: %s.' % ', '.join('%s (%s wall)' % g for g in gone[:14]) if gone else ''
    return s + ' Where a wall is bare in the first image it stays bare, however empty: no poster, picture, photograph, calendar, chart, map, flag, mirror or shelf that the first image does not have. No two pictures on the walls are alike, and none shows this place itself unless it says so here.' + INSIDE


def outline(V, h, grow=0):
    """where a hanging stands in this picture"""
    b = np.array(h['box'], float); C = np.array([[x, y, z] for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]); x, y, z = V.look(C); m = np.zeros((V.h, V.w), np.uint8)
    if (z > .1).all(): cv2.fillConvexPoly(m, cv2.convexHull(np.stack([x, y], -1).astype(np.int32)), 1)
    return cv2.dilate(m, np.ones((grow, grow), np.uint8)) if grow and m.any() else m


def wall_of(V):
    """the plain walls of the set above the furniture, and which way each point faces"""
    P = V.points(); N = V.normals(P); return (np.abs(N[..., 1]) < .12) & (np.maximum(np.abs(N[..., 0]), np.abs(N[..., 2])) > .985) & (P[..., 1] > V.pos[1] - .75) & ~V.glass & (V.z < .98 * V.reach) & ~(cv2.dilate(edges(V.z).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0), N


def plaster(pic, V, m, own=None):
    """the wall carried on over the places in m: its light from all round, its grain from a clear piece of the same wall"""
    wall, N = wall_of(V); m = m > 0; clear = wall & ~(cv2.dilate(m.astype(np.uint8), np.ones((21, 21), np.uint8)) > 0) & (own == 0 if own is not None else True); pic = pic.astype(np.float32); n, L = cv2.connectedComponents(m.astype(np.uint8)); out = pic.copy(); grain = pic - soft(pic, 7)
    for i in range(1, n):
        q = L == i; c = np.median(N[q & wall], 0) if (q & wall).any() else None
        if c is None: continue
        src = clear & ((N @ c) > .95); lab = cv2.cvtColor(np.clip(pic, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); fine = cv2.blur(np.abs(grain).mean(-1), (31, 31))
        if src.any(): src &= (np.abs(lab - np.median(lab[src], 0))[..., 1:].sum(-1) < 14) & (fine < 2.2 * np.median(fine[src])); src = cv2.erode(src.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0      # not the wardrobe or the curtain that was painted a little wider than the set has it
        tiny = (V.w // 8, V.h // 8); a = cv2.resize(src.astype(np.float32), tiny, interpolation=cv2.INTER_AREA); p = cv2.resize(pic * src[..., None], tiny, interpolation=cv2.INTER_AREA); fill = np.full_like(p, 0) + (np.median(pic[src], 0) if src.any() else 0)
        for sg in (32, 14, 6): w = soft(a, sg); k = np.clip(w * 5 - .1, 0, 1)[..., None]; fill = fill * (1 - k) + soft(p, sg) / np.maximum(w[..., None], 1e-3) * k      # worked out small: it is only light
        fill = cv2.resize(fill, (V.w, V.h), interpolation=cv2.INTER_CUBIC)
        if src.mean() < .002: continue
        y, x = np.where(q); best = None
        for dy in range(-480, 481, 60):
            for dx in range(-960, 961, 60):
                Y, X = y[::97] + dy, x[::97] + dx; on = (Y >= 0) & (Y < V.h) & (X >= 0) & (X < V.w); ok = float(src[np.where(on, Y, 0), np.where(on, X, 0)][on].sum()) / len(Y) - 1e-5 * (abs(dx) + abs(dy))
                if best is None or ok > best[0]: best = (ok, dy, dx)
        Y, X = np.clip(y + best[1], 0, V.h - 1), np.clip(x + best[2], 0, V.w - 1); g = grain[Y, X] * src[Y, X][:, None]; new = np.zeros_like(pic); new[y, x] = fill[y, x] + np.clip(g, -14, 14); k = soft(q.astype(np.float32), 2.5)[..., None] * q[..., None]; out = out * (1 - k) + new * k
    return np.clip(out, 0, 255).astype(np.uint8)


def shape_of(e, V, grow=0):
    """an extra hanging as a patch of the picture"""
    m = np.zeros((V.h, V.w), np.uint8); cv2.fillPoly(m, [np.array(e[5], np.int32)], 1); return cv2.dilate(m, np.ones((grow, grow), np.uint8)) if grow else m


def extras(img, V, plan):
    """what the painter hung on a wall that is bare in the set: [x, y, wide, high, wall, outline]. A poster, a chart or a shelf has fine lines all over; plaster, cracks and the light of a window do not"""
    H = [h for h in hangings(plan) if on_wall(V, h)[0] > 0]
    if not is_room(plan) or not hangings(plan): return []
    wall, N = wall_of(V); own = np.zeros((V.h, V.w), np.uint8)
    for h in H: own |= outline(V, h, 61)
    bare = cv2.morphologyEx(cv2.morphologyEx((wall & (own == 0)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((61, 61), np.uint8)) > 0
    if bare.mean() < .01: return []
    l = np.log1p(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)); m = cv2.blur((np.abs(l - soft(l, 1.6)) * bare).astype(np.float32), (31, 31)) / (cv2.blur(bare.astype(np.float32), (31, 31)) + 1e-3); b = ((m > 2.6 * float(np.median(m[bare]))) & (m > .012) & bare).astype(np.uint8)
    n, L, S, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)), cv2.MORPH_OPEN, np.ones((45, 45), np.uint8))); out = []; lab = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); near = cv2.dilate(own, np.ones((15, 15), np.uint8)) > 0
    for i in range(1, n):
        x, y, w, h, a = (int(q) for q in S[i]); q = L == i
        if min(w, h) < 80 or a < .0032 * b.size or a < .55 * w * h or x + w >= V.w - 2 and w < 160 or (cv2.dilate(q.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)[near].any(): continue
        c = N[q].mean(0); g = max(h, 90); y0, y1, x0, x1 = max(0, y - g), min(V.h, y + h + g), max(0, x - g), min(V.w, x + w + g); same = bare & ((N @ c) > .9 * np.linalg.norm(c)) & (cv2.dilate(b, np.ones((25, 25), np.uint8)) == 0); a = soft(same.astype(np.float32), 90)
        off = np.linalg.norm(lab - soft(lab * same[..., None], 90) / (a[..., None] + 1e-4), axis=-1) > 7; r = np.zeros_like(b); r[y0:y1, x0:x1] = (off & bare)[y0:y1, x0:x1]; r = cv2.morphologyEx(r, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) | q.astype(np.uint8)      # the plain part of it too: the days under a calendar's picture
        _, R = cv2.connectedComponents(r); r = np.isin(R, np.unique(R[q])[np.unique(R[q]) > 0]); pts = np.argwhere(r)[:, ::-1].astype(np.int32); hull = cv2.convexHull(pts)[:, 0]
        if cv2.contourArea(hull) > 3 * w * h: hull = np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])
        out.append([x, y, w, h, ('E' if c[0] < 0 else 'W') if abs(c[0]) > abs(c[2]) else 'N' if c[2] > 0 else 'S', cv2.approxPolyDP(hull.astype(np.int32), 3, True)[:, 0].tolist() if len(hull) > 4 else hull.tolist()])
    return out


def lit_signs(img, V, plan):
    """lit lettering out of a window where the set has none: often the place's own sign, on a building across the road. [x, y, wide, high]"""
    if not is_room(plan): return []
    wins = [h for h in hangings(plan) if h['kind'] == 'opening' and 'window' in h['what']]; pane = np.zeros((V.h, V.w), np.uint8) if wins else V.glass.astype(np.uint8)      # glass may also be a candle's jar
    for h in wins:
        if on_wall(V, h)[0] > .05:
            m = outline(V, h) > 0; b = np.array(h['box'], float); i = 0 if h['wall'] in 'EW' else 2; deep = V.points()[..., i]; pane |= (m & (deep > b[i] - .25 if h['wall'] in 'ES' else m & (deep < b[i + 3] + .25))).astype(np.uint8)      # a paper or a lamp on the desk before the window is not out of it
    return lettering(img, pane > 0)


def lettering(img, pane):
    H = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(int); lit = ((H[..., 2] > 200) & (H[..., 1] > 90) & (H[..., 1] < 235) & pane).astype(np.uint8); n, L, S, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(lit, cv2.MORPH_CLOSE, np.ones((5, 15), np.uint8))); out = []
    for i in range(1, n):
        x, y, w, h, a = (int(q) for q in S[i]); box = lit[y:y + h, x:x + w]; turns = np.abs(np.diff(box.astype(int), axis=1)).sum(1).max() if w > 1 else 0
        if 2 < w / max(h, 1) < 12 and 9 < h < 140 and w > 40 and .2 < box.mean() < .8 and turns >= 8 and np.median(H[max(0, y - 2 * h):y + 3 * h, max(0, x - h):x + w + h, 2]) < 110 and lit[max(0, y - h // 2):y + h + h // 2, max(0, x - h // 2):x + w + h // 2].sum() < 1.25 * box.sum(): out.append([x, y, w, h])      # letters against the dark, a sign by itself, not a bright sky between branches
    return out


def note_walls(out, views, plan):
    """which walls each angle of a room sees and what hangs there, for the Studio's page"""
    f = out + '/walls.json'; src = os.path.join(HERE, 'stages', 'walls', plan.get('name', '') + '.json')
    if not is_room(plan) or (os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(p) for p in (out + '/views.json', src, __file__) if os.path.exists(p))): return
    plan = {k: v for k, v in dict(plan, _at=out).items() if k != '_hangs'}
    r = {}
    for v in views:
        V = View(out, v, (1024, 576)); H = [(h, *on_wall(V, h)) for h in hangings(plan)]; seen = {h['wall'] for h, n, _ in H if n > .08} | set(walls_seen(V)); r[v['k']] = {'walls': ''.join(w for w in 'NESW' if w in seen), 'hangs': ['%s: %s' % (h['wall'], h['what']) for h, n, _ in H if n > .08]}
    json.dump(r, open(f, 'w'), ensure_ascii=False)


def swatches(art, out):
    """a drawing of another place gives its hand, its light and its colours and nothing else. Whole, it leaked: the giant on the comic shop's window came up as a poster in the bedroom of the girl who works there, and the palms of the title pictures in every window. So only its lower part is used, under any window and horizon, cut up and laid out in another order"""
    p = cv2.imread(art); h, w = p.shape[:2]; p = p[int(h * .56):]; h = p.shape[0]; a, b = h // 3, w // 7; T = [cv2.resize(p[y * a:(y + 1) * a, x * b:(x + 1) * b], (320, 320 * a // b)) for y in range(3) for x in range(7)]; T = [T[i] for i in np.random.default_rng(7).permutation(21)[:20]]
    f = out + '/ask/swatches.png'; os.makedirs(out + '/ask', exist_ok=True); cv2.imwrite(f, np.vstack([np.hstack([cv2.copyMakeBorder(t, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=(128, 128, 128)) for t in T[r * 5:r * 5 + 5]]) for r in range(4)])); return f


GROWS = {('v6_', 'sam_kwik_stop'): ' No palm trees anywhere: not in a window, not on the horizon, not in a picture or a calendar. The trees of this Texas town are live oaks and crepe myrtles.'}      # Andy, 2026-12-24: palms "keep coming up"


OUTSIDE = '\nTHIS ONE LOOK: we stand OUT OF DOORS here, in the open air by this place, and look at what lies round it. The words above tell of its rooms as well: what has no shape in the first image is out of this view, so leave it out, and put no room, wall or window frame round the picture that the first image does not have. The name of the place is written nowhere.'      # an angle with "outside": true
INSIDE = ' We stand INSIDE this place, so its own front, roof and sign can never be seen through a window: outside are only the things named here or shown by the first image, at their own hour, and where it shows nothing out there, plain ground, trees and sky. The name of the place is written nowhere, not outside, not on a picture, unless these words put it there.'      # Andy, 2026-12-24: "again the issue of rendering the sign outside on another building of the space being occupied"


def without(pic, V, T, plan, extra=()):
    """the finished picture an angle copies the hand from, with the hangings taken off its walls that are not in this angle's view, or not in the set at all"""
    m = np.zeros((V.h, V.w), np.uint8)
    for h in hangings(plan):
        if h['kind'] == 'hangs' and on_wall(V, h)[0] > .04 and on_wall(T, h)[0] <= .08: m |= outline(V, h, 25)
    odd = np.zeros_like(m)
    for e in extra: odd |= shape_of(e, V, 45)
    m |= odd
    if not m.any(): return pic
    pic = (cv2.resize(pic, (V.w, V.h)) if pic.shape[:2] != (V.h, V.w) else pic).astype(np.float32); out = np.asarray(plaster(pic, V, m), np.float32); n, L = cv2.connectedComponents(m)
    for i in range(1, n):                                       # beside a candle the wall can't be carried on: a picture left hanging does less harm than a grey hole
        q = (L == i).astype(np.float32); inn = soft(out * q[..., None], 8).mean(-1) / (soft(q, 8) + 1e-3); far = soft(pic * (1 - q)[..., None], 8).mean(-1) / (soft(1 - q, 8) + 1e-3); rim = cv2.dilate(q, np.ones((3, 3), np.uint8)) > cv2.erode(q, np.ones((3, 3), np.uint8))
        if float((np.abs(inn - far) / (far + 15))[rim].mean()) > (2 * SEAM if (odd[q > 0] > 0).any() else SEAM): out[q > 0] = pic[q > 0]
    return np.clip(out, 0, 255).astype(np.uint8)


SEAM = .22      # so much of a step in brightness round a filled place shows; twice that is taken for a hanging the set does not have, which must not spread


def clear_part(full, sky):
    """the largest part of a picture, in a grid of 32 x 18, that shows none of `full`; ground counts, bare sky hardly does"""
    G = cv2.resize(cv2.dilate(full.astype(np.float32), np.ones((121, 121), np.uint8)), (32, 18), interpolation=cv2.INTER_AREA) > .002; A = cv2.resize(1 - sky.astype(np.float32), (32, 18), interpolation=cv2.INTER_AREA) + .1; I = cv2.integral(G.astype(np.float32)); J = cv2.integral(A.astype(np.float32)); best = (0., 0, 0, 32, 18)
    for h in range(10, 19):
        for w in range(10, 33):
            if w > 2.2 * h or h > 1.4 * w: continue            # a strip shows nothing whole
            empty = I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w] < .5; worth = np.where(empty, J[h:, w:] - J[:-h, w:] - J[h:, :-w] + J[:-h, :-w], 0); y, x = np.unravel_index(int(worth.argmax()), worth.shape)
            if worth[y, x] > best[0]: best = (float(worth[y, x]), int(x), int(y), w, h)
    return best[0] / (32 * 18), best[1:]


def marks_of(plan):
    """the landmarks of the country round a place, written by land.py beside its shapes"""
    f = os.path.join(HERE, 'stages', plan.get('add', '') + '.marks.json'); return json.load(open(f)) if 'add' in plan and os.path.exists(f) else []


def told(k, plan):
    """what the plan says of one view alone ("tell": {angle from 0: words}), for a thing the shapes of the first image leave open: which end of a boat it is, where the water stops"""
    w = plan.get('tell', {}).get(str(k)); return '\nABOUT THIS VIEW: ' + w if w else ''


def far_words(V, plan):
    """the words of a plan tell of the whole country round a place, and the painter put all of it on every horizon. So each angle hears what this one look shows, and which landmarks (land.py mark) it does not"""
    if is_room(plan): return ''
    marks = marks_of(plan); here, away = {}, []
    for t in marks:
        n, x, _ = seen_of(V, t)
        if n > SEEN / 4: here.setdefault(t['what'], set()).add('left' if x < .36 else 'right' if x > .64 else 'middle')
    for t in marks:
        if t['what'] not in here and t['what'] not in away: away.append(t['what'])
    out = '\nTHIS ONE LOOK: the words above tell of the whole place, and this picture is one look at it. Paint far things only where the first image has a shape for them, and as many as it has. Where it shows only trees, houses or open sky, leave it at that, however empty.'
    if here: out += ' In this view: %s; nowhere else in it.' % ', '.join('the %s %s' % (w, ' and '.join('in the middle' if q == 'middle' else 'at the ' + q for q in sorted(at))) for w, at in here.items())
    return out + (' Not in this view, not even small on the horizon, unless the first image has its shape: %s.' % ', '.join('the ' + w for w in away) if away else '')


def reference(out, to, views, plan):
    """the finished angle that shares most with this one, cut so that it shows nothing that exists once and is not in this view"""
    T = View(out, next(v for v in views if v['k'] == to)); room = is_room(plan); away = [t for t in plan.get('once', []) if not (room and 'box' in t) and seen_of(T, t)[0] <= SEEN]; far = [t for t in marks_of(plan) if seen_of(T, t)[0] <= SEEN / 4]; P = T.points()[::8, ::8]; N = T.z[::8, ::8] < .98 * T.reach; best = None; knows = {}
    for v in views:
        f = '%s/painted/v%03d.png' % (out, v['k'])
        if v['k'] == to or not os.path.exists(f) or (os.path.exists(f[:-3] + 'json') and (lambda n: n.get('twice') or n.get('hanging'))(json.load(open(f[:-3] + 'json')))): continue
        S = View(out, v); x, y, z = S.look(P); on = (z > .2) & (x > 0) & (y > 0) & (x < S.w - 1) & (y < S.h - 1); seen = S.z[np.where(on, y, 0).astype(int), np.where(on, x, 0).astype(int)]; both = on & N & (np.abs(seen - z) < .1 + .05 * z); share = float(both.mean()); knows[f] = both
        full = boxes_of(plan, v['k'], S.h, S.w, out).astype(np.uint8)        # a tower painted where there is none is shown to nobody
        if full.mean() > .75: knows.pop(f); continue
        if room: full[:] = 0
        for t in away + far:
            n, at, m = seen_of(S, t)
            if m is not None: full |= m.astype(np.uint8)
            elif n: x, y, _ = S.look(S.pos + np.array(t['dir'], float) * 1e4); cv2.circle(full, (int(x), int(y)), S.w // 16, 1, -1)
        worth, part = clear_part(full, S.z > .98 * S.reach); score = (share + .05 + (.02 if v['k'] == 0 else 0)) * worth
        if worth > .12 and (best is None or score > best[0]): best = (score, f, part, S.w, S.h)
    if best is None: return [], bool(away), 0.
    named = [q for q in ('%s/painted/v%03d.png' % (out, k) for k in plan.get('like', {}).get(str(to), [])) if q in knows][:2]
    if named:                                               # the plan says whose look this view takes: from high over the river no painted angle shares much, and the nearest one hardly shows the boat
        fs = []
        for i, q in enumerate(named): fs.append('%s/ask/v%03d.ref%s.png' % (out, to, '' if i == 0 else '2')); shutil.copy(q, fs[-1])
        return fs, bool(away), float(np.any(list(knows.values()), axis=0).mean())
    allof = float(np.any(list(knows.values()), axis=0).mean())
    if room:                                                # whole pictures: what is in both views must be the same thing
        got = [best[1]]; rest = {q: float((m & ~knows[best[1]]).mean()) for q, m in knows.items() if q != best[1]}
        if rest and max(rest.values()) > .08: got.append(max(rest, key=rest.get))
        out_ = []
        for i, q in enumerate(got): n = json.load(open(q[:-3] + 'json')) if os.path.exists(q[:-3] + 'json') else {}; pic = without(over_set(q), View(out, next(v for v in views if '/v%03d.' % v['k'] in q)), T, plan, n.get('extra', [])); f = '%s/ask/v%03d.ref%s.png' % (out, to, '' if i == 0 else '2'); cv2.imwrite(f, pic); out_.append(f)
        return out_, bool(away), allof
    pic = without(cv2.imread(best[1]), View(out, next(v for v in views if '/v%03d.' % v['k'] in best[1])), T, plan, (json.load(open(best[1][:-3] + 'json')) if os.path.exists(best[1][:-3] + 'json') else {}).get('extra', [])); H, W = pic.shape[:2]; x, y, w, h = best[2]; f = '%s/ask/v%03d.ref.png' % (out, to); cv2.imwrite(f, pic[y * H // 18:(y + h) * H // 18, x * W // 32:(x + w) * W // 32]); return [f], bool(away), allof


def order(views, out):
    """angle 1 first, it sets the look; then whatever stands closest to things, so that far angles take their paint from near ones and never the other way round"""
    near = {v['k']: float(np.median(np.minimum(View(out, v, (256, 144)).z, 60))) for v in views}; return sorted(near, key=lambda k: (k > 0, near[k]))


def blocking(stage, V):
    """the stage as the painter sees it: pale clay lit from above, a breath of its colours and markings, so that nobody copies its look or its light"""
    P = V.points(); N = V.normals(P); up = N @ np.array([-.35, .8, .45]) / .985; c = stage.astype(np.float32); l = np.log1p(c.mean(-1)); mark = np.clip(l - soft(l, 25), -1, 1)
    tint = np.clip((c - c.mean(-1, keepdims=True)) / (c.mean(-1, keepdims=True) + 25), -.6, .9) * 42; out = 172 + 46 * up + 16 * mark
    sky = V.z > .98 * V.reach; air = 1 - np.exp(-np.maximum(V.z - 25, 0) / 260); out = out + (214 - out) * air; tint = tint * (1 - air)[..., None]      # the farther, the paler: so the painter sees how big the place is
    out = np.where(sky, 226, out); tint = np.where(sky[..., None], np.array([6, 0, -6], np.float32), tint)
    return np.clip(out[..., None] + tint - (60 * soft(edges(V.z).astype(np.float32), .8) * np.where(sky, .5, 1 - .6 * air))[..., None], 0, 255)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('do', choices=['shoot', 'carry', 'paint', 'take', 'redo', 'order', 'build', 'set', 'look', 'words', 'adopt', 'back']); ap.add_argument('--out', required=True); ap.add_argument('--to', type=int, default=0)
    ap.add_argument('--preset'); ap.add_argument('--plan'); ap.add_argument('--godot', default=os.environ.get('GODOT', 'godot')); ap.add_argument('--size', default='2048x1152')
    ap.add_argument('--art'); ap.add_argument('--more', default=''); ap.add_argument('--frames', default='24'); ap.add_argument('--model', default='gpt-image-2.5-sunburst'); ap.add_argument('--quality', default='high'); ap.add_argument('--yes', action='store_true'); ap.add_argument('--anyway', action='store_true', help='paint: buy it even when no finished paint can go along'); ap.add_argument('--fill', action='store_true', help='let the stage show, in the paint\'s colours, where no painted angle looked')
    ap.add_argument('--adopt', action='store_true', help='shoot: take the new set even where paintings do not fit it'); ap.add_argument('--file', help='set: another name for the file it makes, in assets/3d/splats'); ap.add_argument('--shots', help='set: only what the shots of this stage see (in_shots.py)'); ap.add_argument('--picture'); ap.add_argument('--only', help='redo: only these angles, counted from 0'); ap.add_argument('--name'); ap.add_argument('--cell', type=float, default=.0022); ap.add_argument('--min', type=float, default=.003)
    a = ap.parse_args(); a.out = os.path.abspath(a.out); os.makedirs(a.out, exist_ok=True)
    if a.do == 'shoot':
        plan = read_plan(a.plan); done = [k for k in range(99) if os.path.exists('%s/painted/v%03d.png' % (a.out, k)) and os.path.exists('%s/d%03d.png' % (a.out, k))]; at = ';'.join(','.join('%.4f' % x for x in v['at']) for v in plan['angles'])
        to = a.out + '/next' if done else a.out; shutil.rmtree(a.out + '/next', ignore_errors=True); os.makedirs(to, exist_ok=True)      # with paintings here the new set is photographed beside the old one, and nothing of the old one is touched
        reach = float(plan.get('reach', 50)); open(to + '/reach.txt', 'w').write(str(reach)); 
        godot(a, 'res://tools/splat/PlaceCapture.tscn', where(plan, a) + ['--out', to, '--paint', '0', '--size', a.size, '--at', at, '--reach', str(reach)], a.size); json.dump({'set': set_id(plan)}, open(to + '/set.json', 'w'))
        shot = json.load(open(to + '/views.json')); json.dump(order(shot, to), open(to + '/order.json', 'w')); json.dump([v['name'] for v in plan['angles']], open(to + '/names.json', 'w')); note_walls(to, shot, plan); print(len(shot), 'angles shot')
        if done:
            moved = {}
            for k in done:
                z = metres('%s/d%03d.png' % (a.out, k)); n = metres('%s/d%03d.png' % (to, k)) if k < len(shot) else z * 0; n = cv2.resize(n, z.shape[::-1], interpolation=cv2.INTER_NEAREST); moved[k] = round(float(((np.abs(n - z) > .05 + .03 * z) & (np.minimum(n, z) < 40)).mean()), 3)
            if built_round(a.out, plan):      # this set was built again round these very paintings (plan "painted_on"): from the same spot they stay
                was = {v['k']: v for v in json.load(open(a.out + '/views.json'))}
                for v in shot:
                    if v['k'] in moved and v['k'] in was and any(max(abs(p - q) for p, q in zip(was[v['k']]['pos'] + was[v['k']]['rot'], c)) < .01 for c in spots(plan['angles'][v['k']])): moved[v['k']] = 0.
            json.dump(moved, open(to + '/moved.json', 'w')); off = [k + 1 for k in done if moved[k] > MOVED]
            if not off or a.adopt: adopt(a.out, plan)
            else: print('this set has changed since it was painted, and %d of your %d paintings do not stand right on the new one (angle %s). They stay in use, on the set they were painted on. Nothing was moved.' % (len(off), len(done), ', '.join(map(str, off))))
        return
    if a.do == 'adopt':
        if not os.path.exists(a.out + '/next/moved.json'): sys.exit('There is no newer set waiting here')
        adopt(a.out, read_plan(a.plan)); return
    if a.do == 'back': bring_back(a.out, a.name); return
    if a.do == 'set':                                          # the paint laid on the set's own shape: what the game shows (paint_set.py)
        plan = json.load(open(a.plan)); shape = a.out + '/shape'; godot(a, 'res://tools/splat/PlaceCapture.tscn', where(plan, a) + ['--out', a.out, '--paint', '0', '--mesh', shape], '320x180')
        if not os.path.exists(shape + '.bin'): sys.exit('The set could not be read. Send Claude the lines above.')
        subprocess.run([sys.executable, os.path.join(HERE, 'paint_set.py'), '--set', shape, '--views', a.out, '--painted', all_over(a.out), '--out', os.path.join(GODOT, 'assets/3d/splats', a.file or a.name + '.set.bin'), '--fixes', os.path.join(HERE, 'fixes', a.name + '.json'), '--marks', a.out + '/marks.json'] + (['--shots', a.shots] if a.shots else []), check=True); shutil.rmtree(a.out + '/over', ignore_errors=True); return
    if a.do == 'look':
        godot(a, 'res://tools/splat/AngleLook.tscn', ['--splat', os.path.join(GODOT, 'assets/3d/splats', a.name + '.walk.bin'), '--plan', os.path.abspath(a.plan), '--out', a.out, '--frames', a.frames], '1280x720'); print(a.frames, 'looks taken'); return
    views = json.load(open(a.out + '/views.json')); plan = dict(read_plan(a.plan), _at=a.out) if a.plan else {}
    if plan and os.path.exists(a.out + '/set.json') and json.load(open(a.out + '/set.json')).get('set') != set_id(plan): plan = dict(plan, earlier=True, once=[t for t in plan.get('once', []) if 'wall' not in t])      # these pictures belong to an earlier set: its things stood elsewhere
    art = a.art or art_of(plan); note_walls(a.out, views, plan)
    shared = [0.]                                              # how much of this view the finished angles have seen
    led = a.to > 0 or 'painted_on' in plan                     # angle 1 sets the look of a place, so nothing goes along with it; but in a set built round kept paintings those lead, and angle 1 painted again follows them
    def asking(have):                                          # the words and the pictures for one angle: only what is true of this view
        V = View(a.out, next(v for v in views if v['k'] == a.to)); ref, away, shared[0] = reference(a.out, a.to, views, plan) if led else ([], False, 0.); other = bool(ELSE.search(plan.get('more', ''))); plate = None if ref and (away or other or is_room(plan)) else swatches(art, a.out) if other and art else art      # the concept art shows the main thing: it stays home when that is out of view
        look = (LOOK_ELSE if other else LOOK_ART) + (LOOK_REF if ref else '') if plate else (LOOK_ROOM if is_room(plan) else LOOK_LIKE).format(images='image is' if len(ref) == 1 else 'images are', spots='another spot' if len(ref) == 1 else 'other spots', them='it' if len(ref) == 1 else 'them') if ref and (is_room(plan) or str(a.to) in plan.get('like', {})) else LOOK_ONLY if ref else ''
        return WORDS.format(look=look, carried=CARRIED if have else '', near=near_words(V), once=once_words(V, plan), more=a.more or plan.get('more', ''), far=told(a.to, plan) + far_words(V, plan) + room_words(V, plan, views, a.out) + ''.join(t for n, t in GROWS.items() if plan.get('name', '').startswith(n))), ['%s/ask/v%03d.png' % (a.out, a.to)] + ref + ([plate] if plate else [])
    if a.do == 'carry': carry(a.out, a.to, views, plan=plan)
    elif a.do == 'words': w, r = asking(carry(a.out, a.to, views, plan=plan)[0].any()); print(w); print('pictures sent: ' + ', '.join(os.path.basename(x) for x in r))
    elif a.do == 'take': take(a.out, a.to, a.picture or sent(a.out, a.to), views, plan)
    elif a.do == 'redo': redo(a.out, views, plan, [int(k) for k in a.only.split(',')] if a.only else None)
    elif a.do == 'order': json.dump(order(views, a.out), open(a.out + '/order.json', 'w'))
    elif a.do == 'paint':
        have, _, _ = carry(a.out, a.to, views, plan=plan)
        if not a.yes: print('This buys one picture from OpenAI (%s, %s). Say --yes to go ahead.' % (a.model, a.quality)); return
        sys.path.insert(0, os.path.dirname(HERE)); import meshy_pipeline as mp; w, r = asking(have.any())
        refs = sum('.ref' in x for x in r); print('going along: %.0f%% finished paint, and %d finished picture%s of this place to go by' % (100 * have.mean(), refs, '' if refs == 1 else 's'))
        if led and shared[0] > SHARES and not have.any() and not refs and not a.anyway: print('Nothing was bought: %.0f%% of this view is already in your finished angles, but none of that paint could go along, so it would have come out as another room' % (100 * shared[0])); sys.exit(7)      # it would come out as another place
        open('%s/ask/v%03d.txt' % (a.out, a.to), 'w').write(w)
        got = mp.openai_generate(w, '16:9', a.model, mp.get_api_key('openai'), refs=r, quality=a.quality, size=a.size); tmp = '%s/ask/v%03d.back.png' % (a.out, a.to)
        for e in ('back.png', 'patch.png', 'patch.json'):      # a picture that was paid for is never written over, and its patch goes with it
            f = '%s/ask/v%03d.%s' % (a.out, a.to, e)
            if os.path.exists(f): keep(f, a.out + '/ask/before')
        open(tmp, 'wb').write(got[0][0]); print('The picture is back: checking it', flush=True); take(a.out, a.to, tmp, views, plan)
    elif a.do == 'build':
        have = [v for v in views if os.path.exists('%s/painted/v%03d.png' % (a.out, v['k']))]; tmp = a.out + '/fuse'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        for v in have: cv2.imwrite('%s/v%03d.png' % (tmp, v['k']), over_set('%s/painted/v%03d.png' % (a.out, v['k']))); shutil.copy('%s/d%03d.png' % (a.out, v['k']), tmp)
        json.dump(have, open(tmp + '/views.json', 'w')); open(tmp + '/reach.txt', 'w').write(str(reach_of(a.out))); rest = [v for v in views if v not in have]; more = []
        if rest and a.fill:                                    # where no painted angle looked: the stage in the painting's colours
            fill = a.out + '/fill'; shutil.rmtree(fill, ignore_errors=True); os.makedirs(fill); table = colours(a.out, have); more = ['--fill', fill]
            for v in rest: cv2.imwrite('%s/v%03d.png' % (fill, v['k']), table(cv2.imread('%s/v%03d.png' % (a.out, v['k'])))); shutil.copy('%s/d%03d.png' % (a.out, v['k']), fill)
            json.dump(rest, open(fill + '/views.json', 'w')); open(fill + '/reach.txt', 'w').write(str(reach_of(a.out)))
        subprocess.run([sys.executable, os.path.join(HERE, 'views_to_splat.py'), '--views', tmp, '--out', os.path.join(GODOT, 'assets/3d/splats', a.name), '--cell', str(a.cell), '--min', str(a.min), '--far', str(json.load(open(a.plan)).get('far', 22) if a.plan else 22)] + more, check=True)


if __name__ == '__main__':
    main()
