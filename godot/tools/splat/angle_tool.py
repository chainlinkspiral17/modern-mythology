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
  python3 $A redo  --out work/diner --plan ...             # painted/ made again from ask/v###.back.png, for nothing
  python3 $A build --out work/diner --name diner_counter
A plan may say what exists only once ("once": what, box or dir, name, glow): each
angle is then told whether it is in view, and a second one is caught.
Draft 2 targets: line a painted view up again where the painter drifted; more
angles near what the scene looks at; soft splats at the edges of things.
"""
import argparse, json, os, shutil, subprocess, sys
import numpy as np, cv2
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


def built(name, kits=False):
    """a set's model from tools/blender/locales. It is built here the first time, and again when its builder (or, with kits, a
    _props file the builder draws from) is newer than it: nobody has to remember to. Says where it is, and whether it is new"""
    import re
    kit = os.path.join(GODOT, 'tools/blender'); by = os.path.join(kit, 'locales/build_%s.py' % name); p = os.path.join(GODOT, 'assets/3d/locales', name + '.glb'); src = [by] if os.path.exists(by) else []
    for f in src if kits else []: src += [q for w in re.findall(r'^\s*from (?:_props)?\.?(?:(\w+) import|\s*import ([\w, ]+))', open(f, errors='replace').read(), re.M) for m in (w[0] or w[1]).split(',') if m.strip().startswith(('deep_', name)) for q in [os.path.join(kit, '_props', m.split()[0] + '.py')] if os.path.exists(q) and q not in src]
    new = max([os.path.getmtime(f) for f in src] or [0])
    if os.path.exists(p) and new <= os.path.getmtime(p) + 1: return p, False
    print('building the 3D set with Blender first (a minute or two)', flush=True)
    r = subprocess.run(['bash', os.path.join(kit, 'run_cathedral.sh'), os.path.basename(by)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    if r.returncode or not os.path.exists(p) or new > os.path.getmtime(p) + 1: sys.exit("Blender couldn't build this set: " + ' '.join(([l for l in r.stdout.splitlines() if 'Error' in l or l.startswith('✗')] or r.stdout.splitlines() or [''])[-1:])[:200])
    return p, True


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
    h = hashlib.sha1(('2' + json.dumps([plan['angles'], plan.get('preset')] + [plan[k] for k in ('reach', 'drop', 'light') if k in plan], sort_keys=True)).encode())
    for k in ('stage', 'add'):
        if k in plan: h.update(open(os.path.join(HERE, 'stages', plan[k] + '.json'), 'rb').read())
    if 'glb' in plan or 'set' in plan: h.update(open(os.path.join(GODOT, 'tools/blender/locales', 'build_%s.py' % (plan.get('glb') or plan['set'])), 'rb').read())      # the builder, not the model: two machines build it alike but not byte for byte
    return h.hexdigest()[:12]


def put_by(out, plan):
    """before a changed set is photographed: every painting made on the old one, the painter's own pictures and the cameras they were painted from are
    copied to older/<that set's id>, so the whole of it can always be laid back"""
    f = out + '/set.json'; was = json.load(open(f)).get('set', '') if os.path.exists(f) else 'first'; to = '%s/older/%s' % (out, was or 'first'); P = out + '/painted'
    if was == set_id(plan) or not os.path.isdir(P) or not any(x.endswith('.png') for x in os.listdir(P)): return
    for d, ok in (('', lambda x: x[0] in 'vdg' and x.endswith('.png') or x in ('views.json', 'set.json', 'reach.txt', 'order.json')), ('painted', lambda x: True), ('ask', lambda x: x.endswith('.back.png'))):
        for x in os.listdir(os.path.join(out, d)) if os.path.isdir(os.path.join(out, d)) else ():
            a, b = os.path.join(out, d, x), os.path.join(to, d, x)
            if os.path.isfile(a) and ok(x) and not os.path.exists(b): os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)
    print('the paintings of the older set are kept whole in older/%s' % os.path.basename(to))


def aside(out, k, where):
    """a painting that no longer counts is kept, one folder down"""
    os.makedirs('%s/painted/%s' % (out, where), exist_ok=True)
    for e in ('png', 'json', 'fits.png'):
        f = '%s/painted/v%03d.%s' % (out, k, e)
        if os.path.exists(f): os.replace(f, '%s/painted/%s/v%03d.%s' % (out, where, k, e))


def edges(z):
    """where one thing ends before another: paint there belongs to neither"""
    k = np.ones((3, 3), np.uint8); step = (cv2.dilate(z, k) - cv2.erode(z, k)) > .03 + .06 * z
    w = 1 / np.maximum(z, .05); bend = np.zeros_like(w); bend[:, 1:-1] = np.abs(w[:, 2:] + w[:, :-2] - 2 * w[:, 1:-1]); bend[1:-1] = np.maximum(bend[1:-1], np.abs(w[2:] + w[:-2] - 2 * w[1:-1])); step &= (z < 12) | (cv2.dilate((bend * z).astype(np.float32), k) > .02)      # flat ground runs away fast far off: that is no edge
    return cv2.dilate(step.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0


def carry(out, to, views, write=True):
    """what is painted already, brought into this angle. Returns (sharp, colour, near enough): `sharp` marks paint that
    arrives as fine as it left, and only that goes to the painter as finished; the rest only says what colour things have.
    DRAFT 3 (2026-12-24, Andy: "the close-up details on the location are muddy and smeared"): paint seen from far off
    was stretched over what stands close, sent as finished, and laid over the new picture again when it came back."""
    done = [v for v in views if v['k'] != to and os.path.exists('%s/painted/v%03d.png' % (out, v['k']))]
    stage = cv2.imread('%s/v%03d.png' % (out, to)); T = View(out, next(v for v in views if v['k'] == to)); P = T.points(); N = T.normals(P)
    best = np.zeros((T.h, T.w), np.float32); col = np.zeros((T.h, T.w, 3), np.float32); fine = np.zeros((T.h, T.w), bool); sky = T.z > .98 * T.reach
    here = T.pos - P; here /= np.maximum(np.linalg.norm(here, axis=-1, keepdims=True), 1e-6); facing = np.abs((N * here).sum(-1)); step = T.z * T.ty / T.h; low = (-here[..., 1] < .16) if T.reach > 100 else np.zeros_like(fine)      # outdoors, a strip of sky over the horizon is painted anew each time: chimneys and masts another picture put there stay its own
    for v in done:
        S = View(out, v); pic = cv2.imread('%s/painted/v%03d.png' % (out, v['k'])).astype(np.float32); pic = cv2.resize(pic, (S.w, S.h), interpolation=cv2.INTER_AREA) if pic.shape[:2] != (S.h, S.w) else pic
        x, y, z = (a.astype(np.float32) for a in S.look(P)); seen = cv2.remap(S.z, x, y, cv2.INTER_NEAREST, borderValue=0); lost = kept_here(out, v['k'], pic, cv2.imread('%s/v%03d.png' % (out, v['k'])), S.z) < .25
        rim = spill(S.z) | (cv2.dilate(S.glass.astype(np.uint8), np.ones((9, 9), np.uint8)) != cv2.erode(S.glass.astype(np.uint8), np.ones((9, 9), np.uint8)))
        bad = cv2.remap((rim | lost).astype(np.float32), x, y, cv2.INTER_LINEAR, borderValue=1); pane = cv2.remap(S.glass.astype(np.uint8), x, y, cv2.INTER_NEAREST, borderValue=0) > 0
        ray = S.pos - P; ray /= np.maximum(np.linalg.norm(ray, axis=-1, keepdims=True), 1e-6); face = (N * ray).sum(-1)
        ok = (z > .1) & (np.abs(seen - z) < .02 + .015 * z) & (bad < .05) & (face > np.where(T.z > 40, .02, .16)) & (pane == T.glass) & ~sky      # paint seen through a window stays behind windows
        stretch = (z * S.ty / S.h) / np.maximum(step, 1e-6) * np.maximum(1, facing / np.maximum(face, .02))      # how many pixels here one painted pixel has to fill
        w = np.where(ok, 1 / np.maximum(stretch, .5), 0).astype(np.float32)
        c = cv2.remap(pic, x, y, cv2.INTER_CUBIC); take = w > best; col[take] = c[take]; fine[take] = (stretch < STRETCH)[take]; best = np.maximum(best, w)
        if sky.any():                                       # the sky has no place, only a direction
            x, y, z = (a.astype(np.float32) for a in S.toward(P, T.pos)); far = cv2.remap(S.z, x, y, cv2.INTER_NEAREST, borderValue=0) > .98 * S.reach; bad = cv2.remap((rim | lost).astype(np.float32), x, y, cv2.INTER_LINEAR, borderValue=1); pane = cv2.remap(S.glass.astype(np.uint8), x, y, cv2.INTER_NEAREST, borderValue=0) > 0
            w = np.where(sky & (z > 0) & far & (bad < .05) & (pane == T.glass), .5, 0).astype(np.float32); c = cv2.remap(pic, x, y, cv2.INTER_CUBIC); take = w > best; col[take] = c[take]; fine[take] = ~low[take]; best = np.maximum(best, w)
    some = best > .02; have = cv2.morphologyEx((fine & some).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0; have &= cv2.blur(have.astype(np.float32), (61, 61)) > .35      # whole parts, not crumbs
    if write:
        os.makedirs(out + '/ask', exist_ok=True); clay = blocking(stage, T)
        if some.any():                                      # where only coarse paint is known, the clay takes its colour and nothing else
            m = soft(some.astype(np.float32), 6) + 1e-3; hue = soft(col * some[..., None], 6) / m[..., None]; hue = hue - hue.mean(-1, keepdims=True); clay = np.clip(clay + np.where((some & ~have)[..., None], np.clip(hue * .5, -26, 26), 0), 0, 255)
        ask = np.where(have[..., None], col, clay); cv2.imwrite('%s/ask/v%03d.png' % (out, to), np.clip(ask, 0, 255).astype(np.uint8)); cv2.imwrite('%s/ask/v%03d.open.png' % (out, to), np.where(have, 0, 255).astype(np.uint8))
        print('view %d: %.0f%% carried over from %d painted angles, %.0f%% more known by its colour' % (to, 100 * have.mean(), len(done), 100 * (some & ~have).mean()))
    return have, col, some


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
    """a painter shifts things a few pixels: put every part back over the stage. Returns the picture and how far it was off."""
    a = lines(stage) + 1.5 * soft(edges(z).astype(np.float32), 1); b = lines(new); q = lambda e: np.clip(e * 60, 0, 255).astype(np.uint8); h, w = z.shape
    S, step, R = 96, 48, 14; ys, xs = range(R, h - S - R, step), range(R, w - S - R, step); D = np.zeros((len(ys), len(xs), 2), np.float32); W = np.zeros((len(ys), len(xs)), np.float32); A, B = q(a).astype(np.float32), q(b).astype(np.float32)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            t = A[y:y + S, x:x + S]
            if t.std() < 8: continue
            m = cv2.matchTemplate(B[y - R:y + S + R, x - R:x + S + R], t, cv2.TM_CCOEFF_NORMED); _, best, _, at = cv2.minMaxLoc(m); D[i, j] = at[0] - R, at[1] - R; W[i, j] = max(0, best - .25) * (best - np.median(m) > .15)
    if W.sum() < 1: return new, 99.
    n = W[..., None] + 1e-4; far = np.linalg.norm(D - np.median(D[W > 0], 0), axis=-1); W = W * (far < 9); n = soft(W, 1.6)[..., None] + 1e-3 * W.max() + 1e-6; F = soft(D * W[..., None], 1.6) / n
    yy = (np.arange(h) - R - S / 2) / step; xx = (np.arange(w) - R - S / 2) / step; mx, my = np.meshgrid(xx.astype(np.float32), yy.astype(np.float32)); f = cv2.remap(F, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); off = float(np.average(np.linalg.norm(D, axis=-1), weights=W + 1e-9))
    return cv2.remap(new, X + f[..., 0], Y + f[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), off


NEAR = 40.      # what stands farther off is landscape: the painter may move a treetop there, and nobody walks up to it


def tiles(img, stage, z, S=96, step=48, R=22):
    """piece by piece: does the painting have the set's outlines where they belong? 1 yes, -1 no, 0 nothing there to judge by (flat or black).
    DRAFT 3 (2026-12-24, Andy: "the tool for checking if it matches is failing"): the old check only asked whether there is contrast near each outline, and a busy night picture
    has contrast everywhere: a painting of quite another view scored 59 to 72 %, a right one 82 to 93 %, with the line at 70. This one compares the shape of the outlines:
    on the riverboat's saved paintings right ones score 52 to 86 % and wrong ones 5 to 25 %."""
    hard = edges(z) & (z < NEAR); a = soft(hard.astype(np.float32), 1.6); b = np.clip(soft(lines(img), 1.2), 0, 3); g = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY); h, w = z.shape; ys, xs = range(R, h - S - R, step), range(R, w - S - R, step)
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


def kept_here(out, k, img, stage, z):
    """place by place: 1 where nothing says otherwise. Paint from a corner the painter drew elsewhere is carried nowhere. Worked out once for each painting."""
    f, p = '%s/painted/v%03d.fits.png' % (out, k), '%s/painted/v%03d.png' % (out, k)
    if os.path.exists(f) and os.path.getmtime(f) >= os.path.getmtime(p): return cv2.imread(f)[..., 0].astype(np.float32) / 255
    t = verdict(img, stage, z)[2]; cv2.imwrite(f, np.clip(t * 255, 0, 255).astype(np.uint8)); return t


def strangers(img, V, plan):
    """things that exist once, found a second time: a lit sign of the same colour above the ground and off its place, a second moon. Returns [(what, x, y, radius)]"""
    out = []; P = V.points(); pic = np.clip(img, 0, 255).astype(np.float32)
    for t in plan.get('once', []):
        if 'glow' in t:
            c = np.array(t['glow'][::-1], np.float32); m = (np.abs(pic - c) < 55).all(-1) & (P[..., 1] > 1.5); own = seen_of(V, t)[2].astype(np.uint8); own = cv2.dilate(own, np.ones((5, 41), np.uint8)); up = own.copy()
            for q in range(10, 111, 10): up[:-q] |= own[q:]      # its own sign may stand a little above it, nowhere else
            m &= ~(up > 0); d = cv2.blur(m.astype(np.float32), (61, 61))
            while d.max() > .055: y, x = np.unravel_index(int(d.argmax()), d.shape); out.append((t.get('name', t['what']), int(x), int(y), 90)); d[max(0, y - 160):y + 160, max(0, x - 260):x + 260] = 0
        if 'dir' in t:
            sky = V.z > .98 * V.reach; l = np.where(sky, soft(pic.min(-1), 9), 0); x, y, z = V.look(V.pos + np.array(t['dir'], float) * 1e4)
            for _ in range(3):
                j, i = np.unravel_index(int(l.argmax()), l.shape)
                if l[j, i] < 112: break
                ring = l[max(0, j - 70):j + 70, max(0, i - 70):i + 70]
                if (z < 0 or np.hypot(i - x, j - y) > 130) and l[j, i] - np.median(ring) > 25: out.append((t.get('name', t['what']), int(i), int(j), 170))
                l[max(0, j - 170):j + 170, max(0, i - 170):i + 170] = 0
    return out


def clear_sky(img, V, x, y, r):
    """paints a second moon out: the cloudy sky from beside it is laid over, softly"""
    sky = V.z > .98 * V.reach; h, w = sky.shape; yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx - x, yy - y); m = np.clip((r * 1.25 - d) / (r * .5), 0, 1) * (d < r * 1.3); best = None
    for dx in range(-900, 901, 60):
        for dy in (-90, -45, 0, 45, 90):
            if abs(dx) < 2.4 * r: continue
            X, Y = xx + dx, yy + dy; b = (m > 0) & sky; on = b & (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
            if on.sum() < .98 * b.sum() or not sky[np.clip(Y[b], 0, h - 1), np.clip(X[b], 0, w - 1)].all(): continue
            rim = b & (d > r); e = float(np.abs(img[rim] - img[Y[rim], X[rim]]).mean()) + .02 * float(img[Y[b], X[b]].max())
            if best is None or e < best[0]: best = (e, dx, dy)
    if best is None: return img
    src = img[np.clip(yy + best[2], 0, h - 1), np.clip(xx + best[1], 0, w - 1)]; k = (m * sky)[..., None]; return img * (1 - k) + src * k


def fit(picture, w, h):
    """a picture from the painter, at the size of the angle"""
    new = cv2.imread(picture)
    if new is None: sys.exit('This picture could not be read: ' + picture)
    H = int(round(new.shape[1] * h / w)); return cv2.resize(new, (w, h), interpolation=cv2.INTER_AREA) if abs(H - new.shape[0]) < 12 else cv2.resize(new[max(0, (new.shape[0] - H) // 2):][:H], (w, h), interpolation=cv2.INTER_AREA)


TAKE = 2      # which way of taking a picture in made painted/: 1 laid old paint over it, 2 keeps every stroke the painter sent


def take(out, to, picture, views, plan={}, keep=True, write=True):
    """a finished picture comes in. Every stroke in it stays: it is only put back over the set where it drifted, and brought to the general light of the angles beside it"""
    stage = cv2.imread('%s/v%03d.png' % (out, to)); h, w = stage.shape[:2]; new = fit(picture, w, h); z = metres('%s/d%03d.png' % (out, to)); new, off = true_up(new, stage, z); new = new.astype(np.float32); _, col, some = carry(out, to, views, write); apart = 0.
    if keep and some.mean() > .02:
        mm = soft(some.astype(np.float32), 160)[..., None] + 1e-3; light = soft((col - new) * some[..., None], 160) / mm * np.clip(mm * 1.5, 0, 1); grey = light.mean(-1, keepdims=True); new = np.clip(new + np.clip(grey, -22, 22) + np.clip(light - grey, -7, 7), 0, 255); apart = float(np.abs(soft(new, 12) - soft(col, 12))[some].mean())
    same, lost, fits = verdict(new, stage, z); V = View(out, next(v for v in views if v['k'] == to)); odd = strangers(new, V, plan)
    for what, x, y, r in odd:                               # a moon too many is painted out; paint round a second sign is carried nowhere
        if r == 170: new = clear_sky(new, V, x, y, 90).astype(np.float32)
        else: fits[max(0, y - 140):y + 170, max(0, x - 520):x + 520] = 0
    twice = sorted({o[0] for o in odd if o[3] != 170}); good = bool(same > FITS and lost < .30 and off < 14 and not twice)
    os.makedirs(out + '/painted', exist_ok=True); cv2.imwrite('%s/painted/v%03d.png' % (out, to), np.clip(new, 0, 255).astype(np.uint8)); cv2.imwrite('%s/painted/v%03d.fits.png' % (out, to), np.clip(fits * 255, 0, 255).astype(np.uint8))
    json.dump({'outlines': round(same, 2), 'shifted': round(off, 1), 'apart': round(apart, 1), 'elsewhere': round(lost, 2), 'twice': twice, 'good': good, 'take': TAKE}, open('%s/painted/v%03d.json' % (out, to), 'w'))
    print('view %d: %.0f%% of the outlines are in place (%.0f%% is enough), shifted %.1f px (put back)%s: %s' % (to, 100 * same, 100 * FITS, off, ''.join(', and there is a second %s in it' % t for t in twice), 'matches' if good else 'STRAYS from the set')); return good


def redo(out, views, plan={}):
    """painted/ made again from what the painter sent (ask/v###.back.png), in the order it was painted. Buys nothing."""
    have = [v['k'] for v in views if os.path.exists('%s/painted/v%03d.png' % (out, v['k'])) and os.path.exists('%s/ask/v%03d.back.png' % (out, v['k']))]; have.sort(key=lambda k: (k > 0, os.path.getmtime('%s/ask/v%03d.back.png' % (out, k)), k))
    if not have: print('nothing to redo: no picture from the painter is here'); return
    for k in have: aside(out, k, 'laid_over')
    good = [take(out, k, '%s/ask/v%03d.back.png' % (out, k), views, plan, write=False) for k in have]; print('%d paintings made again from the painter\'s own pictures, %d match the set' % (len(have), sum(good)))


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
LOOK_REF = " The images between them are the same place already finished: use the same paint, colours, materials and light, with no variation. Take from them how things look, never which things are there: they were seen from other spots."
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
    if 'dir' in thing: x, y, z = V.look(V.pos + np.array(thing['dir'], float) * 1e4); on = z > 0 and 0 < x < V.w and 0 < y < V.h; return (.01 if on and V.z[int(y), int(x)] > .98 * V.reach else 0.), (float(x) / V.w if on else .5), None
    P = V.points(); b = np.array(thing['box'], float); m = ((P > b[:3]) & (P < b[3:])).all(-1); return float(m.mean()), (float(np.where(m)[1].mean()) / V.w if m.any() else .5), m


def once_words(V, plan):
    """what exists once: told where it is, or that it is not in this view, so that no angle grows another one"""
    out = ''
    for t in plan.get('once', []):
        n, x, _ = seen_of(V, t); side = 'at the left' if x < .36 else 'at the right' if x > .64 else 'in the middle'
        out += ('- There is only one %s, and it is the one %s of the first image. Paint no second one anywhere, near or far.\n' % (t['what'], side)) if n > SEEN else ('- NOT in this view: %s. We look away from it. Do not paint it or anything like it here%s.\n' % (t['what'], t.get('not', '')))
    return 'THINGS THAT EXIST ONLY ONCE:\n' + out if out else ''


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


def far_words(V, plan):
    """the words of a plan tell of the whole country round a place, and the painter put all of it on every horizon. So each angle hears what this one look shows, and which landmarks (land.py mark) it does not"""
    if plan.get('reach', 50) <= 100: return ''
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
    T = View(out, next(v for v in views if v['k'] == to)); away = [t for t in plan.get('once', []) if seen_of(T, t)[0] <= SEEN]; far = [t for t in marks_of(plan) if seen_of(T, t)[0] <= SEEN / 4]; P = T.points()[::8, ::8]; N = T.z[::8, ::8] < .98 * T.reach; best = None
    for v in views:
        f = '%s/painted/v%03d.png' % (out, v['k'])
        if v['k'] == to or not os.path.exists(f) or (os.path.exists(f[:-3] + 'json') and json.load(open(f[:-3] + 'json')).get('twice')): continue
        S = View(out, v); x, y, z = S.look(P); on = (z > .2) & (x > 0) & (y > 0) & (x < S.w - 1) & (y < S.h - 1); seen = S.z[np.where(on, y, 0).astype(int), np.where(on, x, 0).astype(int)]; share = float((on & N & (np.abs(seen - z) < .1 + .05 * z)).mean())
        full = np.zeros((S.h, S.w), np.uint8)
        for t in away + far:
            n, at, m = seen_of(S, t)
            if m is not None: full |= m.astype(np.uint8)
            elif n: x, y, _ = S.look(S.pos + np.array(t['dir'], float) * 1e4); cv2.circle(full, (int(x), int(y)), S.w // 16, 1, -1)
        worth, part = clear_part(full, S.z > .98 * S.reach); score = (share + .05 + (.02 if v['k'] == 0 else 0)) * worth
        if worth > .12 and (best is None or score > best[0]): best = (score, f, part, S.w, S.h)
    if best is None: return None, bool(away)
    pic = cv2.imread(best[1]); H, W = pic.shape[:2]; x, y, w, h = best[2]; f = '%s/ask/v%03d.ref.png' % (out, to); cv2.imwrite(f, pic[y * H // 18:(y + h) * H // 18, x * W // 32:(x + w) * W // 32]); return f, bool(away)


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
    ap = argparse.ArgumentParser(); ap.add_argument('do', choices=['shoot', 'carry', 'paint', 'take', 'redo', 'order', 'build', 'set', 'look', 'words']); ap.add_argument('--out', required=True); ap.add_argument('--to', type=int, default=0)
    ap.add_argument('--preset'); ap.add_argument('--plan'); ap.add_argument('--godot', default=os.environ.get('GODOT', 'godot')); ap.add_argument('--size', default='2048x1152')
    ap.add_argument('--art'); ap.add_argument('--more', default=''); ap.add_argument('--frames', default='24'); ap.add_argument('--model', default='gpt-image-2.5-sunburst'); ap.add_argument('--quality', default='high'); ap.add_argument('--yes', action='store_true'); ap.add_argument('--fill', action='store_true', help='let the stage show, in the paint\'s colours, where no painted angle looked')
    ap.add_argument('--picture'); ap.add_argument('--name'); ap.add_argument('--cell', type=float, default=.0022); ap.add_argument('--min', type=float, default=.003)
    a = ap.parse_args(); a.out = os.path.abspath(a.out); os.makedirs(a.out, exist_ok=True)
    if a.do == 'shoot':
        plan = json.load(open(a.plan)); put_by(a.out, plan); was = {k: metres('%s/d%03d.png' % (a.out, k)) for k in range(99) if os.path.exists('%s/painted/v%03d.png' % (a.out, k)) and os.path.exists('%s/d%03d.png' % (a.out, k))}; at = ';'.join(','.join('%.4f' % x for x in v['at']) for v in plan['angles'])
        reach = float(plan.get('reach', 50)); open(a.out + '/reach.txt', 'w').write(str(reach))
        godot(a, 'res://tools/splat/PlaceCapture.tscn', where(plan, a) + ['--out', a.out, '--paint', '0', '--size', a.size, '--at', at, '--reach', str(reach)], a.size); json.dump({'set': set_id(plan)}, open(a.out + '/set.json', 'w'))
        for k, z in was.items():                               # a painting of a set that has moved since would put its paint in the wrong place
            n = metres('%s/d%03d.png' % (a.out, k)) if k < len(plan['angles']) else z * 0; n = cv2.resize(n, z.shape[::-1], interpolation=cv2.INTER_NEAREST); moved = float(((np.abs(n - z) > .05 + .03 * z) & (np.minimum(n, z) < 40)).mean())
            if moved > .06: aside(a.out, k, 'older_set'); print('angle %d was painted on an older set, %.0f%% of it has moved: kept in painted/older_set, paint it again' % (k + 1, 100 * moved))
        shot = json.load(open(a.out + '/views.json')); json.dump(order(shot, a.out), open(a.out + '/order.json', 'w')); print(len(shot), 'angles shot'); return
    if a.do == 'set':                                          # the paint laid on the set's own shape: what the game shows (paint_set.py)
        plan = json.load(open(a.plan)); shape = a.out + '/shape'; godot(a, 'res://tools/splat/PlaceCapture.tscn', where(plan, a) + ['--out', a.out, '--paint', '0', '--mesh', shape], '320x180')
        if not os.path.exists(shape + '.bin'): sys.exit('The set could not be read. Send Claude the lines above.')
        subprocess.run([sys.executable, os.path.join(HERE, 'paint_set.py'), '--set', shape, '--views', a.out, '--painted', a.out + '/painted', '--out', os.path.join(GODOT, 'assets/3d/splats', a.name + '.set.bin'), '--fixes', os.path.join(HERE, 'fixes', a.name + '.json'), '--marks', a.out + '/marks.json'], check=True); return
    if a.do == 'look':
        godot(a, 'res://tools/splat/AngleLook.tscn', ['--splat', os.path.join(GODOT, 'assets/3d/splats', a.name + '.walk.bin'), '--plan', os.path.abspath(a.plan), '--out', a.out, '--frames', a.frames], '1280x720'); print(a.frames, 'looks taken'); return
    views = json.load(open(a.out + '/views.json')); plan = json.load(open(a.plan)) if a.plan else {}; art = a.art or art_of(plan)
    def asking(have):                                          # the words and the pictures for one angle: only what is true of this view
        V = View(a.out, next(v for v in views if v['k'] == a.to)); ref, away = reference(a.out, a.to, views, plan) if a.to else (None, False); plate = None if ref and away else art      # the concept art shows the main thing: it stays home when that is out of view
        look = LOOK_ART + (LOOK_REF if ref else '') if plate else LOOK_ONLY if ref else ''
        return WORDS.format(look=look, carried=CARRIED if have else '', near=near_words(V), once=once_words(V, plan), more=a.more or plan.get('more', ''), far=far_words(V, plan)), ['%s/ask/v%03d.png' % (a.out, a.to)] + ([ref] if ref else []) + ([plate] if plate else [])
    if a.do == 'carry': carry(a.out, a.to, views)
    elif a.do == 'words': w, r = asking(carry(a.out, a.to, views)[0].any()); print(w); print('pictures sent: ' + ', '.join(os.path.basename(x) for x in r))
    elif a.do == 'take': take(a.out, a.to, a.picture, views, plan)
    elif a.do == 'redo': redo(a.out, views, plan)
    elif a.do == 'order': json.dump(order(views, a.out), open(a.out + '/order.json', 'w'))
    elif a.do == 'paint':
        have, _, _ = carry(a.out, a.to, views)
        if not a.yes: print('This buys one picture from OpenAI (%s, %s). Say --yes to go ahead.' % (a.model, a.quality)); return
        sys.path.insert(0, os.path.dirname(HERE)); import meshy_pipeline as mp; w, r = asking(have.any()); open('%s/ask/v%03d.txt' % (a.out, a.to), 'w').write(w)
        got = mp.openai_generate(w, '16:9', a.model, mp.get_api_key('openai'), refs=r, quality=a.quality, size=a.size); tmp = '%s/ask/v%03d.back.png' % (a.out, a.to)
        open(tmp, 'wb').write(got[0][0]); take(a.out, a.to, tmp, views, plan)
    elif a.do == 'build':
        have = [v for v in views if os.path.exists('%s/painted/v%03d.png' % (a.out, v['k']))]; tmp = a.out + '/fuse'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        for v in have: shutil.copy('%s/painted/v%03d.png' % (a.out, v['k']), tmp); shutil.copy('%s/d%03d.png' % (a.out, v['k']), tmp)
        json.dump(have, open(tmp + '/views.json', 'w')); open(tmp + '/reach.txt', 'w').write(str(reach_of(a.out))); rest = [v for v in views if v not in have]; more = []
        if rest and a.fill:                                    # where no painted angle looked: the stage in the painting's colours
            fill = a.out + '/fill'; shutil.rmtree(fill, ignore_errors=True); os.makedirs(fill); table = colours(a.out, have); more = ['--fill', fill]
            for v in rest: cv2.imwrite('%s/v%03d.png' % (fill, v['k']), table(cv2.imread('%s/v%03d.png' % (a.out, v['k'])))); shutil.copy('%s/d%03d.png' % (a.out, v['k']), fill)
            json.dump(rest, open(fill + '/views.json', 'w')); open(fill + '/reach.txt', 'w').write(str(reach_of(a.out)))
        subprocess.run([sys.executable, os.path.join(HERE, 'views_to_splat.py'), '--views', tmp, '--out', os.path.join(GODOT, 'assets/3d/splats', a.name), '--cell', str(a.cell), '--min', str(a.min), '--far', str(json.load(open(a.plan)).get('far', 22) if a.plan else 22)] + more, check=True)


if __name__ == '__main__':
    main()
