#!/usr/bin/env python3
"""coverage.py — which angles a place needs so that nothing near is left unpainted (draft 1, 2026-12-24).
Andy: "I would like to get as close to 360 degree coverage for the immediate exterior location."

It stands the camera at the plan's "stand" points, turns it all the way round, up and down, and counts what each
picture sees of what all of them see (through the distances, like the paint itself will be laid). The plan's own
named angles come first; then the picture that adds most, until `--near` of what stands within 30 m is covered.

  coverage.py --plan plans/X.json --out DIR --godot GODOT [--pool]   # --pool: photograph the round first
"""
import argparse, json, math, os, subprocess, sys
import numpy as np, cv2
import angle_tool as t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--plan', required=True); ap.add_argument('--out', required=True); ap.add_argument('--godot', default='godot'); ap.add_argument('--pool', action='store_true'); ap.add_argument('--near', type=float, default=.97); ap.add_argument('--most', type=int, default=17); ap.add_argument('--preset'); ap.add_argument('--parts', type=int, default=4, help='how many Godots at once'); a = ap.parse_args()
    plan = json.load(open(a.plan)); size = '512x288'; a.out = os.path.abspath(a.out); os.makedirs(a.out, exist_ok=True); st = plan['stand']; reach = float(plan.get('reach', 50))
    pool = [v['at'] for v in plan['angles'][:plan.get('named', len(plan['angles']))]]; named = len(pool)
    for s in st:
        for p in (-.55, -.05, .5):
            for i in range(8 if p else 12): pool.append([*s, p, round(-math.pi + 2 * math.pi * (i + .5 * (p > 0)) / 8, 3), 68])
    parts = a.parts; jobs = []
    for k in range(parts):
        d = '%s/p%d' % (a.out, k); os.makedirs(d, exist_ok=True); open(d + '/reach.txt', 'w').write(str(reach))
        if a.pool: jobs.append(subprocess.Popen(['xvfb-run', '-a', '-s', '-screen 0 512x288x24', a.godot, '--path', t.GODOT, '--rendering-driver', 'opengl3', '--audio-driver', 'Dummy', '--resolution', size, 'res://tools/splat/PlaceCapture.tscn', '--'] + t.where(plan, a) + ['--out', d, '--paint', '0', '--size', size, '--reach', str(reach), '--at', ';'.join(','.join('%.4f' % x for x in c) for c in pool[k::parts])], env=dict(os.environ, MM_NO_POST='1'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    [j.wait() for j in jobs]; V = [None] * len(pool)
    for k in range(parts):
        for v in json.load(open('%s/p%d/views.json' % (a.out, k))): V[k + v['k'] * parts] = t.View('%s/p%d' % (a.out, k), v)
    P, W, N = [], [], []; rng = np.random.default_rng(0); mid = np.mean(st, 0)
    for v in V[named:]:                                         # what can be seen from where we stand, each patch once
        p = v.points(); n = v.normals(p); i = rng.random((v.h, v.w)) < .02; i &= v.z < .98 * reach; P.append(p[i]); N.append(n[i])
    P, N = np.concatenate(P), np.concatenate(N); d = np.linalg.norm(P - mid, axis=1); c = np.maximum(.35, d * .025); key = np.round(P / c[:, None]).astype(np.int64); _, i = np.unique(np.c_[key, np.round(N * 1.3).astype(int)], axis=0, return_index=True); P, N, d = P[i], N[i], d[i]
    near = d < 30; S = np.zeros((len(V), len(P)), bool)
    for j, v in enumerate(V):
        x, y, z = v.look(P); ins = (z > .2) & (x > 2) & (y > 2) & (x < v.w - 3) & (y < v.h - 3); xi, yi = np.round(np.where(ins, x, 0)).astype(int), np.round(np.where(ins, y, 0)).astype(int); ray = v.pos - P; r = np.linalg.norm(ray, axis=1); face = (N * ray).sum(1) / r
        S[j] = ins & (np.abs(v.z[yi, xi] - z) < .08 + .03 * z) & (face > np.where(z > 40, .02, .12)) & (r < np.maximum(22, 1.6 * np.linalg.norm(P - mid, axis=1)))
    can = S.any(0); w = np.where(near, 1., .25) * can; have = np.zeros(len(P), bool); order = []; share = lambda m: 100 * (have & m & can).sum() / max(1, (m & can).sum())
    for j in range(named): have |= S[j]; order.append(j)
    print('%d patches; the %d named angles see %.0f%% of what is near, %.0f%% of what is far' % (len(P), named, share(near), share(~near)))
    while share(near) < 100 * a.near and len(order) < a.most:
        gain = (S & ~have) @ w; j = int(gain.argmax()); order.append(j); have |= S[j]; print('  + %s   near %.0f%%  far %.0f%%' % (pool[j], share(near), share(~near)))
    left = P[near & can & ~have]; print('still open near:', len(left), 'about', np.round(np.median(left, 0), 1) if len(left) else ''); json.dump([pool[j] for j in order], open(a.out + '/angles.json', 'w'))


if __name__ == '__main__': main()
