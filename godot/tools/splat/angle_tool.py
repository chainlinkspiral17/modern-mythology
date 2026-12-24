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
  python3 $A build --out work/diner --name diner_counter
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


def model_of(plan):
    """a set that is only for painting on: a model from tools/blender/locales, with no place in the game's list of rooms.
    It is built here the first time, and again when its builder is newer than it: nobody has to remember to."""
    kit = os.path.join(GODOT, 'tools/blender'); by = os.path.join(kit, 'locales/build_%s.py' % plan['glb']); p = os.path.join(GODOT, 'assets/3d/locales', plan['glb'] + '.glb')
    if not os.path.exists(p) or (os.path.exists(by) and os.path.getmtime(by) > os.path.getmtime(p) + 1):
        print('building the 3D set with Blender first (a minute or two)', flush=True)
        r = subprocess.run(['bash', os.path.join(kit, 'run_cathedral.sh'), os.path.basename(by)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
        if r.returncode or not os.path.exists(p) or os.path.getmtime(by) > os.path.getmtime(p) + 1: sys.exit("Blender couldn't build this set: " + ' '.join(([l for l in r.stdout.splitlines() if 'Error' in l or l.startswith('✗')] or r.stdout.splitlines() or [''])[-1:])[:200])
    return p


def art_of(plan):
    """the drawing that sets the look: the finished background, or its concept picture while the background isn't cut yet"""
    a = os.path.join(GODOT, plan.get('art', '')); c = os.path.join(GODOT, 'assets/concept/meshy', os.path.splitext(os.path.basename(a))[0], 'front.png')
    return a if os.path.isfile(a) else c if os.path.isfile(c) else None


def where(plan, a):
    """how PlaceCapture is told which set"""
    more = (['--drop', ','.join(plan['drop'])] if 'drop' in plan else []) + (['--add', os.path.join(HERE, 'stages', plan['add'] + '.json')] if 'add' in plan else [])
    return (['--stage', os.path.join(HERE, 'stages', plan['stage'] + '.json')] if 'stage' in plan else ['--stage', model_of(plan)] if 'glb' in plan else ['--preset', a.preset or plan['preset']]) + more


def set_id(plan):
    """changes whenever the cameras or the stand-in set change, or how they are photographed"""
    import hashlib
    h = hashlib.sha1(('2' + json.dumps([plan['angles'], plan.get('preset')] + [plan[k] for k in ('reach', 'drop') if k in plan], sort_keys=True)).encode())
    for k in ('stage', 'add'):
        if k in plan: h.update(open(os.path.join(HERE, 'stages', plan[k] + '.json'), 'rb').read())
    if 'glb' in plan: h.update(open(os.path.join(GODOT, 'tools/blender/locales', 'build_%s.py' % plan['glb']), 'rb').read())      # the builder, not the model: two machines build it alike but not byte for byte
    return h.hexdigest()[:12]


def aside(out, k, where):
    """a painting that no longer counts is kept, one folder down"""
    os.makedirs('%s/painted/%s' % (out, where), exist_ok=True)
    for e in ('png', 'json'):
        f = '%s/painted/v%03d.%s' % (out, k, e)
        if os.path.exists(f): os.replace(f, '%s/painted/%s/v%03d.%s' % (out, where, k, e))


def edges(z):
    """where one thing ends before another: paint there belongs to neither"""
    k = np.ones((3, 3), np.uint8); step = (cv2.dilate(z, k) - cv2.erode(z, k)) > .03 + .06 * z
    w = 1 / np.maximum(z, .05); bend = np.zeros_like(w); bend[:, 1:-1] = np.abs(w[:, 2:] + w[:, :-2] - 2 * w[:, 1:-1]); bend[1:-1] = np.maximum(bend[1:-1], np.abs(w[2:] + w[:-2] - 2 * w[1:-1])); step &= (z < 12) | (cv2.dilate((bend * z).astype(np.float32), k) > .02)      # flat ground runs away fast far off: that is no edge
    return cv2.dilate(step.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0


def carry(out, to, views):
    done = [v for v in views if v['k'] != to and os.path.exists('%s/painted/v%03d.png' % (out, v['k']))]
    stage = cv2.imread('%s/v%03d.png' % (out, to)); T = View(out, next(v for v in views if v['k'] == to)); P = T.points(); N = T.normals(P)
    best = np.zeros((T.h, T.w), np.float32); col = np.zeros((T.h, T.w, 3), np.float32); sky = T.z > .98 * T.reach
    for v in done:
        S = View(out, v); pic = cv2.imread('%s/painted/v%03d.png' % (out, v['k'])).astype(np.float32); pic = cv2.resize(pic, (S.w, S.h), interpolation=cv2.INTER_AREA) if pic.shape[:2] != (S.h, S.w) else pic
        x, y, z = (a.astype(np.float32) for a in S.look(P)); seen = cv2.remap(S.z, x, y, cv2.INTER_NEAREST, borderValue=0); rim = edges(S.z) | (cv2.dilate(S.glass.astype(np.uint8), np.ones((9, 9), np.uint8)) != cv2.erode(S.glass.astype(np.uint8), np.ones((9, 9), np.uint8))); lost = kept_here(pic, cv2.imread('%s/v%03d.png' % (out, v['k'])), S.z) < .6
        bad = cv2.remap((rim | lost).astype(np.float32), x, y, cv2.INTER_LINEAR, borderValue=1); pane = cv2.remap(S.glass.astype(np.uint8), x, y, cv2.INTER_NEAREST, borderValue=0) > 0
        ray = S.pos - P; ray /= np.maximum(np.linalg.norm(ray, axis=-1, keepdims=True), 1e-6); face = (N * ray).sum(-1)
        ok = (z > .1) & (np.abs(seen - z) < .02 + .015 * z) & (bad < .05) & (face > np.where(T.z > 40, .02, .16)) & (pane == T.glass) & ~sky      # paint seen through a window stays behind windows
        w = np.where(ok, face * np.clip(T.z / np.maximum(z, .1), 0, 2), 0).astype(np.float32)      # straight on, and from no farther than we look
        c = cv2.remap(pic, x, y, cv2.INTER_CUBIC); take = w > best; col[take] = c[take]; best = np.maximum(best, w)
        if sky.any():                                       # the sky has no place, only a direction
            x, y, z = (a.astype(np.float32) for a in S.toward(P, T.pos)); far = cv2.remap(S.z, x, y, cv2.INTER_NEAREST, borderValue=0) > .98 * S.reach; bad = cv2.remap((rim | lost).astype(np.float32), x, y, cv2.INTER_LINEAR, borderValue=1); pane = cv2.remap(S.glass.astype(np.uint8), x, y, cv2.INTER_NEAREST, borderValue=0) > 0
            w = np.where(sky & (z > 0) & far & (bad < .05) & (pane == T.glass), .5, 0).astype(np.float32); c = cv2.remap(pic, x, y, cv2.INTER_CUBIC); take = w > best; col[take] = c[take]; best = np.maximum(best, w)
    have = cv2.morphologyEx((best > .12).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    os.makedirs(out + '/ask', exist_ok=True); ask = np.where(have[..., None], col, blocking(stage, T))
    cv2.imwrite('%s/ask/v%03d.png' % (out, to), np.clip(ask, 0, 255).astype(np.uint8)); cv2.imwrite('%s/ask/v%03d.open.png' % (out, to), np.where(have, 0, 255).astype(np.uint8))
    print('view %d: %.0f%% carried over from %d painted angles' % (to, 100 * have.mean(), len(done))); return have, col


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


def agrees(img, stage, z):
    """0..1: how much of the stage's outlines the picture still has where they belong"""
    a = lines(stage); hard = edges(z) & (a > 1.2) & (z < NEAR); b = cv2.dilate(lines(img), np.ones((5, 5), np.uint8)); return float((b[hard] > 1.2).mean()) if hard.sum() > 500 else 1.


def kept_here(img, stage, z):
    """the same, place by place: 1 where nothing says otherwise. Paint from a corner the painter drew elsewhere is carried nowhere."""
    a = lines(stage); hard = edges(z) & (a > 1.2) & (z < NEAR); b = cv2.dilate(lines(img), np.ones((5, 5), np.uint8)); n = soft(hard.astype(np.float32), 50); m = soft((hard & (b > 1.2)).astype(np.float32), 50); return np.where(n > .004, m / (n + 1e-6), 1.)


def take(out, to, picture, views, keep=True):
    """a finished picture comes in; what was carried stays as it was, so the angles agree"""
    stage = cv2.imread('%s/v%03d.png' % (out, to)); h, w = stage.shape[:2]; new = cv2.imread(picture); H = int(round(new.shape[1] * h / w)); new = cv2.resize(new, (w, h), interpolation=cv2.INTER_AREA) if abs(H - new.shape[0]) < 12 else cv2.resize(new[(new.shape[0] - H) // 2:][:H], (w, h), interpolation=cv2.INTER_AREA)
    z = metres('%s/d%03d.png' % (out, to)); new, off = true_up(new, stage, z); new = new.astype(np.float32); have, col = carry(out, to, views); apart = 0.
    if keep and have.any():
        m = np.clip(cv2.distanceTransform(have.astype(np.uint8), cv2.DIST_L2, 5) / 24, 0, 1)[..., None]; mm = soft(have.astype(np.float32), 40)[..., None] + 1e-3; light = soft((col - new) * have[..., None], 40)
        light = (light if light.ndim == 3 else light[..., None]) / mm; new = np.clip(new + light * np.clip(mm, 0, 1), 0, 255)      # first the same light, then the same paint
        apart = float(np.abs(soft(new, 3) - soft(col.astype(np.float32), 3))[have].mean()); new = new * (1 - m) + col * m
    same = agrees(new, stage, z); lost = float((kept_here(new, stage, z) < .6).mean()); out_there = z.max() > 60; good = (same > .70 and lost < .18 and off < 10 and apart < 32) if out_there else (same > .75 and lost < .15 and off < 7 and apart < 26)      # outdoors there is more to redraw: railings, leaves, wires
    os.makedirs(out + '/painted', exist_ok=True); cv2.imwrite('%s/painted/v%03d.png' % (out, to), np.clip(new, 0, 255).astype(np.uint8))
    json.dump({'outlines': round(same, 2), 'shifted': round(off, 1), 'apart': round(apart, 1), 'elsewhere': round(lost, 2), 'good': good}, open('%s/painted/v%03d.json' % (out, to), 'w'))
    print('view %d: outlines kept %.0f%%, shifted %.1f px (put back), paint %.0f/255 from its neighbours, %.0f%% drawn somewhere else: %s' % (to, 100 * same, off, apart, 100 * lost, 'good' if good else 'STRAYS from the set'))


WORDS = """The FIRST image is only a rough blocking of a real place: plain stand-in shapes that say where each thing is, how big it is and where the camera stands. Paint the finished place over it.
The LAST image is the concept art: take the whole look from it - the hand, the light, the palette, the depth of shadow, the material detail and how finished everything is.{between}
Keep from the first image: the camera, the perspective, and the position, size and outer outline of every wall, edge and object, to the pixel, because this is one of many angles of the same place and they must line up. Do not move, add or remove large things.
Do not keep from it: its flat colours, its plain light, its simple surfaces. Every stand-in becomes the real thing in full detail within its outline, with true material and wear.
{carried}No people. No lettering, except where the place plainly has a sign. {more}"""
BETWEEN = " The images between them are the same place already finished: use exactly their paint, colours, materials and light, with no variation."
CARRIED = "Large parts of the first image are already finished paint: keep those exactly as they are, and continue the same paint over the pale blocked-in parts, so that no seam shows.\n"


def blocking(stage, V):
    """the stage as the painter sees it: pale clay lit from above, a breath of its colours and markings, so that nobody copies its look or its light"""
    P = V.points(); N = V.normals(P); up = N @ np.array([-.35, .8, .45]) / .985; c = stage.astype(np.float32); l = np.log1p(c.mean(-1)); mark = np.clip(l - soft(l, 25), -1, 1)
    tint = np.clip((c - c.mean(-1, keepdims=True)) / (c.mean(-1, keepdims=True) + 25), -.6, .9) * 42; out = 172 + 46 * up + 16 * mark
    sky = V.z > .98 * V.reach; air = 1 - np.exp(-np.maximum(V.z - 25, 0) / 260); out = out + (214 - out) * air; tint = tint * (1 - air)[..., None]      # the farther, the paler: so the painter sees how big the place is
    out = np.where(sky, 226, out); tint = np.where(sky[..., None], np.array([6, 0, -6], np.float32), tint)
    return np.clip(out[..., None] + tint - (60 * soft(edges(V.z).astype(np.float32), .8) * np.where(sky, .5, 1 - .6 * air))[..., None], 0, 255)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('do', choices=['shoot', 'carry', 'paint', 'take', 'build', 'set', 'look', 'words']); ap.add_argument('--out', required=True); ap.add_argument('--to', type=int, default=0)
    ap.add_argument('--preset'); ap.add_argument('--plan'); ap.add_argument('--godot', default=os.environ.get('GODOT', 'godot')); ap.add_argument('--size', default='2048x1152')
    ap.add_argument('--art'); ap.add_argument('--more', default=''); ap.add_argument('--frames', default='24'); ap.add_argument('--model', default='gpt-image-2.5-sunburst'); ap.add_argument('--quality', default='high'); ap.add_argument('--yes', action='store_true'); ap.add_argument('--fill', action='store_true', help='let the stage show, in the paint\'s colours, where no painted angle looked')
    ap.add_argument('--picture'); ap.add_argument('--name'); ap.add_argument('--cell', type=float, default=.0022); ap.add_argument('--min', type=float, default=.003)
    a = ap.parse_args(); a.out = os.path.abspath(a.out); os.makedirs(a.out, exist_ok=True)
    if a.do == 'shoot':
        plan = json.load(open(a.plan)); was = {k: metres('%s/d%03d.png' % (a.out, k)) for k in range(99) if os.path.exists('%s/painted/v%03d.png' % (a.out, k)) and os.path.exists('%s/d%03d.png' % (a.out, k))}; at = ';'.join(','.join('%.4f' % x for x in v['at']) for v in plan['angles'])
        reach = float(plan.get('reach', 50)); open(a.out + '/reach.txt', 'w').write(str(reach))
        godot(a, 'res://tools/splat/PlaceCapture.tscn', where(plan, a) + ['--out', a.out, '--paint', '0', '--size', a.size, '--at', at, '--reach', str(reach)], a.size); json.dump({'set': set_id(plan)}, open(a.out + '/set.json', 'w'))
        for k, z in was.items():                               # a painting of a set that has moved since would put its paint in the wrong place
            n = metres('%s/d%03d.png' % (a.out, k)) if k < len(plan['angles']) else z * 0; n = cv2.resize(n, z.shape[::-1], interpolation=cv2.INTER_NEAREST); moved = float(((np.abs(n - z) > .05 + .03 * z) & (np.minimum(n, z) < 40)).mean())
            if moved > .06: aside(a.out, k, 'older_set'); print('angle %d was painted on an older set, %.0f%% of it has moved: kept in painted/older_set, paint it again' % (k + 1, 100 * moved))
        print(len(json.load(open(a.out + '/views.json'))), 'angles shot'); return
    if a.do == 'set':                                          # the paint laid on the set's own shape: what the game shows (paint_set.py)
        plan = json.load(open(a.plan)); shape = a.out + '/shape'; godot(a, 'res://tools/splat/PlaceCapture.tscn', where(plan, a) + ['--out', a.out, '--paint', '0', '--mesh', shape], '320x180')
        if not os.path.exists(shape + '.bin'): sys.exit('The set could not be read. Send Claude the lines above.')
        subprocess.run([sys.executable, os.path.join(HERE, 'paint_set.py'), '--set', shape, '--views', a.out, '--painted', a.out + '/painted', '--out', os.path.join(GODOT, 'assets/3d/splats', a.name + '.set.bin'), '--fixes', os.path.join(HERE, 'fixes', a.name + '.json'), '--marks', a.out + '/marks.json'], check=True); return
    if a.do == 'look':
        godot(a, 'res://tools/splat/AngleLook.tscn', ['--splat', os.path.join(GODOT, 'assets/3d/splats', a.name + '.walk.bin'), '--plan', os.path.abspath(a.plan), '--out', a.out, '--frames', a.frames], '1280x720'); print(a.frames, 'looks taken'); return
    views = json.load(open(a.out + '/views.json')); plan = json.load(open(a.plan)) if a.plan else {}; art = a.art or art_of(plan)
    words = lambda have: WORDS.format(more=a.more or plan.get('more', ''), carried=CARRIED if have else '', between=BETWEEN if a.to else '')
    if a.do == 'carry': carry(a.out, a.to, views)
    elif a.do == 'words': print(words(carry(a.out, a.to, views)[0].any()))
    elif a.do == 'take': take(a.out, a.to, a.picture, views)
    elif a.do == 'paint':
        have, _ = carry(a.out, a.to, views)
        if not a.yes: print('This buys one picture from OpenAI (%s, %s). Say --yes to go ahead.' % (a.model, a.quality)); return
        sys.path.insert(0, os.path.dirname(HERE)); import meshy_pipeline as mp; first = '%s/painted/v%03d.png' % (a.out, 0)
        got = mp.openai_generate(words(have.any()), '16:9', a.model, mp.get_api_key('openai'), refs=['%s/ask/v%03d.png' % (a.out, a.to)] + ([first] if os.path.exists(first) and a.to else []) + ([art] if art else []), quality=a.quality, size=a.size); tmp = '%s/ask/v%03d.back.png' % (a.out, a.to)
        open(tmp, 'wb').write(got[0][0]); take(a.out, a.to, tmp, views)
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
