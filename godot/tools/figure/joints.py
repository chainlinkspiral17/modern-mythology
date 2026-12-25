#!/usr/bin/env python3
"""joints.py — does a figure keep its flesh when it bends? (draft 1, 2026-12-24)

Andy: "I am seeing characters lose mass and deflate and twist like paper at the
joints." This puts a figure into the poses it really takes in the chapters
(StageFilm --poses) and measures how thick each limb is around every joint, as a
share of how thick it is standing still: 100 is whole, 0 is flat paper. It also
says how far each joint is bent and turned, against what a person can do.

  python3 godot/tools/figure/joints.py FIGURE_live.glb POSES.jsonl… --who john [--worst 6]
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_body import read
TY = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
LIMBS = {'arm': (['arm', 'fore', 'hand', 'fing1'], {'shoulder': (0, 0), 'upper arm': (0, .5), 'elbow': (1, 0), 'forearm': (1, .5), 'wrist': (2, 0)}, ('clav', 'delt', 'deltb', 'arm', 'arma', 'armb', 'elba', 'elbb', 'elbc', 'fore', 'forea', 'twist', 'twista', 'hand')),
         'leg': (['thigh', 'shin', 'foot'], {'hip': (0, .12), 'thigh': (0, .5), 'knee': (1, 0), 'shin': (1, .5), 'ankle': (2, 0)}, ('thigh', 'groin', 'groinb', 'knea', 'kneb', 'knec', 'shin', 'foot'))}
ABLE = {'shoulder turn': 95, 'elbow bend': 150, 'forearm turn': 112, 'wrist bend': 80, 'knee bend': 150, 'hip bend': 125}


def qmat(q):
    x, y, z, w = q.T; return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)


class Figure:
    def __init__(s, glb):
        J, B = read(glb)
        def get(i): c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; k = NC[c['type']]; return np.frombuffer(bytes(B), TY[c['componentType']], c['count'] * k, v.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, k).copy()
        m = next(m for m in J['meshes'] if m['name'] == 'Body'); P, JO, W = [], [], []
        for p in m['primitives']: q = p['attributes']; P.append(get(q['POSITION'])); JO.append(get(q['JOINTS_0']).astype(int)); W.append(get(q['WEIGHTS_0']))
        P, JO, W = map(np.concatenate, (P, JO, W)); _, k = np.unique(P.round(4), axis=0, return_index=True); s.P, s.J, s.W = P[k].astype(float), JO[k], W[k] / W[k].sum(1, keepdims=True)
        s.names = [J['nodes'][j]['name'] for j in J['skins'][0]['joints']]; s.at = -get(J['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4)[:, 3, :3].astype(float); s.id = {n: i for i, n in enumerate(s.names)}
        s.full = np.zeros((len(s.P), len(s.names))); np.add.at(s.full, (np.arange(len(s.P))[:, None], s.J), s.W)

    def pose(s, row, k):
        R = qmat(np.array([row[n][3:] for n in s.names])); T = np.array([row[n][:3] for n in s.names]); d = s.P[k, None] - s.at[s.J[k]]
        return ((np.einsum('nbij,nbj->nbi', R[s.J[k]], d) + T[s.J[k]]) * s.W[k][..., None]).sum(1)


def along(X, line):
    """nearest point on a bent line: how far along, how far off, whether past its ends"""
    a, b = line[:-1], line[1:]; d = b - a; L = np.linalg.norm(d, axis=1); t = ((X[:, None] - a) * d).sum(2) / L ** 2; tc = t.clip(0, 1); off = np.linalg.norm(X[:, None] - a - tc[..., None] * d, axis=2); i = off.argmin(1); n = np.arange(len(X))
    return np.r_[0, np.cumsum(L)][i] + tc[n, i] * L[i], off[n, i]


def turn(q, ax):                                                      # how much of a rotation goes about an axis, degrees
    return np.degrees((2 * np.arctan2(q[:3] @ ax, q[3]) + np.pi) % (2 * np.pi) - np.pi)


def mul(a, b): return np.r_[a[3] * b[:3] + b[3] * a[:3] + np.cross(a[:3], b[:3]), a[3] * b[3] - a[:3] @ b[:3]]
def inv(a): return a * [-1, -1, -1, 1]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('poses', nargs='+'); ap.add_argument('--who', required=True); ap.add_argument('--worst', type=int, default=0); ap.add_argument('--every', type=int, default=1); ap.add_argument('--save'); a = ap.parse_args()
    f = Figure(a.glb); rows = [(r['node'], r['who'][a.who], os.path.basename(p)) for p in a.poses for r in (json.loads(l) for l in open(p) if l.endswith('}\n')) if a.who in r['who']][::a.every]
    if not rows: raise SystemExit('nobody called %s in there' % a.who)
    out, bends = {}, {}; print('%s: %d poses' % (a.who, len(rows)))
    for sd in '_l', '_r':
        for limb, (chain, sites, own) in LIMBS.items():
            ch = [c + sd for c in chain]; mine = f.full[:, [i for i, n in enumerate(f.names) if n.endswith(sd) and n.split('_')[0].rstrip('0123456789') in own]].sum(1); rest = f.at[[f.id[c] for c in ch]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rest, axis=0), axis=1))]; t0, r0 = along(f.P, rest); seg = {}
            for site, (i, u) in sites.items():
                c = L[i] + u * (L[i + 1] - L[i]) if u else L[i]; k = np.where((np.abs(t0 - c) < .022) & (mine > (.45 if site in ('shoulder', 'hip') else .9)) & (r0 < .16) & (r0 > .012))[0]; seg[site] = k
            for fr, (node, row, src) in enumerate(rows):
                line = np.array([row[c][:3] for c in ch])
                for site, k in seg.items():
                    if len(k) < 12: continue
                    r1 = along(f.pose(row, k), line)[1]; out.setdefault(site, []).append((100 * np.median(r1 / r0[k]), node, src, sd, fr))
                q = {n: np.array(row[n][3:]) for n in row}; ax = lambda x, y: (lambda d: d / np.linalg.norm(d))(f.at[f.id[y + sd]] - f.at[f.id[x + sd]])
                ang = lambda x, y, z: np.degrees(np.arccos(np.clip((lambda u_, v_: u_ @ v_ / np.linalg.norm(u_) / np.linalg.norm(v_))(np.array(row[y + sd][:3]) - row[x + sd][:3], np.array(row[z + sd][:3]) - row[y + sd][:3]), -1, 1)))
                add = lambda n, v: bends.setdefault(n, []).append((abs(v), node, src, sd))
                if limb == 'arm': add('shoulder turn', turn(mul(inv(q['clav' + sd]), q['arm' + sd]), ax('arm', 'fore'))); add('elbow bend', ang('arm', 'fore', 'hand')); add('forearm turn', turn(mul(inv(q['fore' + sd]), q['hand' + sd]), ax('fore', 'hand'))); add('wrist bend', ang('fore', 'hand', 'fing1'))
                else: add('knee bend', ang('thigh', 'shin', 'foot'))
    for site in out: x = np.array([o[0] for o in out[site]]); w = min(out[site]); print('  %-10s usual %3.0f%%  thinnest twentieth %3.0f%%  worst %3.0f%% (%s node %s%s)' % (site, np.median(x), np.percentile(x, 5), w[0], w[2].split('.')[0], w[1], w[3]))
    for n in bends: x = np.array([b[0] for b in bends[n]]); w = max(bends[n]); print('  %-13s usual %3.0f  most %3.0f of %d degrees (%s node %s%s)%s' % (n, np.median(x), w[0], ABLE[n], w[2].split('.')[0], w[1], w[3], '  NOBODY CAN' if w[0] > ABLE[n] + 5 else ''))
    if a.save: json.dump({s: sorted(o)[:40] for s, o in out.items()}, open(a.save, 'w'))


if __name__ == '__main__':
    main()
