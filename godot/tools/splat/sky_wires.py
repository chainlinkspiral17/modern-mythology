#!/usr/bin/env python3
"""sky_wires.py — takes the painted wires out of a laid shot's sky (draft 1, 2026-12-25).

The set has its own poles and wires, painted from the same picture. Those that a
painting drew a little beside them are left over in the sky, as a second set of
wires that does not move with the poles. This looks for them, long thin dark
lines that do not stand upright, and closes the sky over them.

  python3 sky_wires.py --laid FOLDER --where "u0,v0,u1,v1;..." [--spots "u0,v0,u1,v1;..."]
Shares of sky.png's width and height. --where: look for wires here. --spots:
close all of this, for a pole's top or a lamp that was left there. --marks: take
every small dark thing out of this, masts and bits of a painted roof that stands
elsewhere by now. --copies "u0,v0,u1,v1,du[,dv][,flip];...": put the piece of sky that lies du
beside (dv below) it here (woods or haze behind a roof that no painting saw), soft at its edges
and as light as what was there. The first run keeps the sky as it was laid in
sky_before.png; every run starts from that. --lines "u0,v0,u1,v1;...": carry
a painted wire on from here to there, where the painting had a roof in front of it.
--patches "u0,v0,u1,v1,du,dv[,flip];...": a thing that hangs in the open sky is grown over with
the clouds that lie du, dv away. --pale "u0,v0,u1,v1;...": cold pale shapes over the
tree tops, left where each painting's own trees were taken out, sink back into the dusk
round them; warm lights stay. Order: pale, patches, copies, marks, wires, spots, lines.
--list FILE.json does it for every shot of a place: {"SHOT": {"where": "", "spots": ""}},
with --laid the folder that holds the shots."""
import argparse, json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pics


def wires(a, thick=13, long=17):
    """thin dark lines that lie more than they stand"""
    g = a.astype(np.float32).mean(2); out = np.zeros(g.shape, np.uint8); m = (cv2.morphologyEx(g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (thick, thick))) - g > 12).astype(np.uint8); c = long // 2
    for deg in range(-50, 51, 10):
        k = np.zeros((long, long), np.uint8); r = np.radians(deg); d = np.array([np.cos(r), np.sin(r)]) * c; cv2.line(k, tuple(np.round(c - d).astype(int).tolist()), tuple(np.round(c + d).astype(int).tolist()), 1, 1); out |= cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    return cv2.dilate(out, np.ones((5, 5), np.uint8)) > 0


def boxes(text, W, H): return [(int(float(b[0]) * W), int(float(b[1]) * H), int(float(b[2]) * W), int(float(b[3]) * H)) for b in (q.split(',') for q in filter(None, text.split(';')))]


def marks(a, big=41):
    """everything dark and small, however it stands"""
    g = a.astype(np.float32).mean(2); m = (cv2.morphologyEx(g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (big, big))) - g > 9).astype(np.uint8); return cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0


def copy(s, x0, y0, x1, y1, dx, dy=0, flip=False, soft=30, side=60):
    """the sky from dx beside (or dy below), here"""
    W = s.shape[1]; w, h = x1 - x0, y1 - y0; u = np.arange(x0, x1); src = s[y0 + dy:y1 + dy, ((u[::-1] if flip else u) + dx) % W].astype(np.float32); was = s[y0:y1, x0:x1].astype(np.float32); e = lambda n, r: np.clip(np.minimum(np.arange(n) + 1, n - np.arange(n)) / r, 0, 1); g = np.minimum(e(w, min(side, w / 4))[None], e(2 * h, min(soft, h / 4))[:h, None])[..., None]; g = g * g * (3 - 2 * g)
    top = lambda a: cv2.blur(np.repeat(a[:soft].mean(0, keepdims=True), 9, 0), (161, 1))[4:5]; s[y0:y1, x0:x1] = np.clip(src * (1 if dy else np.clip(top(was) / np.maximum(top(src), 1), .6, 1.6)) * g + was * (1 - g), 0, 255).astype(np.uint8)


def patch(s, x0, y0, x1, y1, dx, dy=0, flip=False):
    """clouds from beside, grown in without a seam"""
    p = 12; W = s.shape[1]; u = np.arange(x0 - p, x1 + p); src = np.ascontiguousarray(s[y0 - p + dy:y1 + p + dy, ((u[::-1] if flip else u) + dx) % W]); h, w = src.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (p, p), (w - p, h - p), 255, -1); at = s[y0 - p:y1 + p, x0 - p:x1 + p]
    at[:] = cv2.seamlessClone(src, np.ascontiguousarray(at), m, (w // 2, h // 2), cv2.NORMAL_CLONE)


def dusk(s, x0, y0, x1, y1, share=22):
    """what is cold and paler than the darker part of its row goes down to it"""
    a = s[y0:y1, x0:x1].astype(np.float32); g = a.mean(2); cold = np.clip((a[..., 2] - a[..., 0] - 3) / 6, 0, 1); lev = np.array([np.percentile(r[c > .5], share) if (c > .5).sum() > 40 else r.mean() for r, c in zip(g, cold)], np.float32)
    lev = cv2.blur(lev[:, None].astype(np.float32), (1, 41)); h, w = g.shape; e = np.minimum(np.minimum(np.arange(w) + 1, w - np.arange(w)) / 90., 1)[None] * np.minimum((np.arange(h) + 1) / 34., 1)[:, None]; k = np.minimum(1, (lev + 1.5) / np.maximum(g, 1)); k = 1 + (k - 1) * cold * e; s[y0:y1, x0:x1] = np.clip(a * k[..., None], 0, 255).astype(np.uint8)


def close(laid, where='', spots='', small='', copies='', lines='', patches='', pale=''):
    was = laid + '/sky_before.png'; kept = os.path.exists(was) and os.path.getmtime(was) > os.path.getmtime(laid + '/laid.npz'); s = np.ascontiguousarray(pics.read(was if kept else laid + '/sky.png')).copy(); H, W = s.shape[:2]; m = np.zeros((H, W), bool)
    if not kept: pics.save(was, s)
    for b in boxes(pale, W, H): dusk(s, *b)
    for q in filter(None, patches.split(';')): b = q.split(','); f = [float(v) for v in b if v != 'flip'] + [0]; patch(s, *(int(round(v * n)) for v, n in zip(f, (W, H, W, H, W, H))), flip='flip' in b)
    for q in filter(None, copies.split(';')): b = q.split(','); f = [float(v) for v in b if v != 'flip'] + [0]; copy(s, *(int(round(v * n)) for v, n in zip(f, (W, H, W, H, W, H))), flip='flip' in b)
    for text, find in ((small, marks), (where, wires)):
        for x0, y0, x1, y1 in boxes(text, W, H): m[y0:y1, x0:x1] |= find(s[max(y0 - 20, 0):y1 + 20, max(x0 - 20, 0):x1 + 20])[min(y0, 20):min(y0, 20) + y1 - y0, min(x0, 20):min(x0, 20) + x1 - x0]
    for x0, y0, x1, y1 in boxes(spots, W, H): m[y0:y1, x0:x1] = True
    s = cv2.inpaint(np.ascontiguousarray(s), m.astype(np.uint8), 7, cv2.INPAINT_TELEA) if m.any() else s; k = np.zeros((H, W), np.uint8)
    for q in filter(None, lines.split(';')): b = [float(v) for v in q.split(',')]; at = lambda u, v: (int(round(u * W * 16)), int(round(v * H * 16))); cv2.line(k, at(*b[:2]), at(*b[2:]), 255, 1, cv2.LINE_AA, 4)
    k = cv2.GaussianBlur(k, (0, 0), .5).astype(np.float32)[..., None] / 255; pics.save(laid + '/sky.png', np.clip(s * (1 - k * .9), 0, 255).astype(np.uint8)); print(os.path.basename(laid), '%.2f%% of the sky closed' % (100 * m.mean()))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--laid', required=True); ap.add_argument('--where', default=''); ap.add_argument('--spots', default=''); ap.add_argument('--marks', default=''); ap.add_argument('--copies', default=''); ap.add_argument('--lines', default=''); ap.add_argument('--patches', default=''); ap.add_argument('--pale', default=''); ap.add_argument('--list'); a = ap.parse_args()
    if not a.list: close(a.laid.rstrip('/'), a.where, a.spots, a.marks, a.copies, a.lines, a.patches, a.pale); return
    for n, q in json.load(open(a.list)).items():
        if n[0] != '_' and os.path.isdir(a.laid + '/' + n): close(a.laid + '/' + n, q.get('where', ''), q.get('spots', ''), q.get('marks', ''), q.get('copies', ''), q.get('lines', ''), q.get('patches', ''), q.get('pale', ''))


if __name__ == '__main__': main()
