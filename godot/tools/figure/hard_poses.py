#!/usr/bin/env python3
"""hard_poses.py — does a body hold when it is really used? (draft 1, 2026-12-27)

Andy, Dec 26: "when characters lean their heads down to look at something, their
jaws/necks collapse … their joints and seams aren't breaking on the regular."
check_character.py had passed those same figures: it asked whether the chin went
along with the skull, which it did, while the sides of the jaw stayed with the
neck and the skin under it folded into the throat. So here every body does what people do in a scene and more: looks at a
table, at a thing in its hand, up, over both shoulders, bows, leans, talks with
its head down, sits, reaches, grips, lifts both arms. The game's own BodyPlay
moves it, StageFilm.gd writes down where every bone went, and the skin is worked
out from that, piece by piece:

  jaw     how far the line of the jaw, all the way back to the ears, stays behind the skull
  collar  how far shirt and coat round the neck go along with the head instead of staying on the shoulders
  tears   pieces of skin or cloth drawn out into threads and webs
  seams   places that are one at rest and come apart
  sheet   cloth of the breast or the back that is carried off by an arm: a flap at the shoulder, a cardigan torn open

check_character.py calls this; alone it needs what a film wrote down:

  python3 hard_poses.py FIGURE.glb POSES.jsonl
"""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solid_body as sb
ME, LINE = 'frasier', 'vol5_ch0_frasier/012'
LIMIT = {'jaw': 4., 'collar': 30., 'tears': 45, 'seams': 25, 'sheet': 50}      # millimetres; millimetres; pieces; points. On Dec 26 the bodies in the game had: jaw 56, collar 40 to 82, tears up to 614, seams 174
cue = lambda **k: dict({'who': ME, 'at': [0, 0, 0], 'yaw': 0, 'do': 'stand', 'look': [0, 1.55, 6], 'now': True}, **k)
hand = lambda at, f, p, c=.2: {'at': at, 'fingers': f, 'palm': p, 'curl': c}


def shots(tall=1.75):
    """what everybody has to be able to do, as shots for StageFilm.gd. Names that start with "head" are looked at for jaw and collar"""
    k = float(tall) / 1.75; up = lambda v: [v[0], round(v[1] * k, 3), v[2]]; H = lambda at, f, p, c=.2: hand(up(at), f, p, c)
    def shot(name, frm, look, fov, cues, t=2.4): return dict(name=name, **{'from': up(frm)}, look=up(look), fov=[fov, fov], t=t, hand=0, fx={'lens': 0}, cues=cues)
    P = {'table': [cue(look=up([0, .80, .50]))], 'something in the hand': [cue(do='hands', look=up([-.08, 1.22, .30]), r=H([-.10, 1.16, .30], [.5, .2, .8], [.1, 1, -.1], .35))], 'up': [cue(look=up([0, 3.4, 1.3]))], 'left': [cue(look=up([4, 1.5, .6]))],
         'right': [cue(look=up([-4, 1.5, .6]))], 'left and down': [cue(look=up([.7, .75, .35]))], 'right and up': [cue(look=up([-2, 3, 1.2]))], 'bow': [cue(lean=.55, look=up([0, .3, 1.2]))], 'lean over': [cue(lean=.35, side=.06, look=up([.1, .8, .6]))], 'talking, head down': [cue(look=up([0, .8, .5])), {'at_s': .1, 'say': LINE}]}
    out = [shot('head: ' + n, *{'bow': ([1.35, 1.25, 1.35], [0, 1.22, .42], 34), 'lean over': ([1.05, 1.5, 1.35], [.03, 1.42, .30], 30)}.get(n, ([.85, 1.62, .95] if n not in ('up', 'left and down') else [1.25, 1.60, .25], [0, 1.52, .08], 27)), c) for n, c in P.items()]
    out.append(shot('head: sitting, head lifted', [.75, 1.02, .95], [0, 1.10, .05], 27, [cue(do='sit', seat=.46, look=up([.9, 2.6, 2.4]))]))      # Maya, node 62: head down she was fine
    front, side, back = [1.7, 1.1, 2.4], [2.6, 1.1, .2], [-1.4, 1.4, -2.2]; both = lambda r, l: dict(do='hands', r=r, l=l)
    return out + [shot('arms up', [.9, 1.7, 2.4], [0, 1.45, 0], 34, [cue(**both(H([-.30, 1.98, .10], [0, 1, 0], [0, 0, 1]), H([.30, 1.98, .10], [0, 1, 0], [0, 0, 1])))]), shot('arms out', [0, 1.5, 2.6], [0, 1.35, 0], 36, [cue(**both(H([-.70, 1.44, .10], [-1, 0, .1], [0, -1, 0]), H([.70, 1.44, .10], [1, 0, .1], [0, 1, 0])))]),
        shot('reach forward', [1.8, 1.4, 1.5], [0, 1.3, .2], 34, [cue(**both(H([-.18, 1.35, .62], [0, 0, 1], [0, -1, 0]), H([.18, 1.35, .62], [0, 0, 1], [0, -1, 0])))]), shot('across', [.3, 1.4, 2.2], [0, 1.25, .05], 34, [cue(**both(H([.24, 1.36, .26], [1, .2, -.1], [0, 0, -1]), H([-.2, 1.10, .26], [-1, .1, 0], [0, 0, -1])))]),
        shot('hand to face', [.5, 1.6, 1.5], [0, 1.5, .05], 30, [cue(do='hands', look=[0, 1.2, 2], r=H([-.07, 1.50, .17], [.1, 1, -.2], [.2, 0, -1], .4))]), shot('hands on hips', [.9, 1.3, 2.3], [0, 1.2, 0], 32, [cue(**both(H([-.24, 1.02, .03], [.6, -.4, .6], [1, 0, -.2], .3), H([.24, 1.02, .03], [-.6, -.4, .6], [-1, 0, -.2], .3)))]),
        shot('grip', [-.05, 1.35, 1.15], [-.12, 1.12, .3], 24, [cue(**both(H([-.20, 1.12, .34], [.5, 0, 1], [1, 0, -.3], .85), H([.16, 1.12, .34], [-.4, .1, 1], [-1, 0, -.2], 0)))]), shot('palm up', [-.05, 1.45, 1.15], [-.02, 1.12, .3], 26, [cue(**both(H([-.18, 1.12, .34], [.2, 0, 1], [0, 1, 0], .1), H([.16, 1.12, .34], [-.2, 0, 1], [0, -1, 0], .1)))]),
        shot('hand in the back pocket', back, [0, 1.1, 0], 32, [cue(do='hands', r=H([-.20, .98, -.20], [.2, -1, 0], [0, 0, 1], .2))]), shot('sit', front, [0, .75, .1], 34, [cue(do='sit', seat=.46)]), shot('sit low', side, [0, .6, .15], 36, [cue(do='sit', seat=.28)]),
        shot('bent over the lap', [-1.5, 1.35, -1.3], [0, .80, .1], 36, [cue(do='sit', seat=.46, lean=.6, look=[0, .55, .55], r=H([-.05, .74, .40], [.3, -.3, 1], [.6, .3, 0], .5), l=H([.05, .74, .40], [-.3, -.3, 1], [-.6, .3, 0], .5))]), shot('hang something up', [-1.6, 1.5, .9], [0, 1.35, .12], 32, [cue(**both(H([-.12, 1.66, .36], [.3, .6, 1], [.7, 0, -.2], .5), H([.10, 1.66, .36], [-.3, .6, 1], [-.7, 0, -.2], .5)))]), shot('sit and lean', [1.8, 1.3, 1.6], [0, .85, .25], 36, [cue(do='sit', seat=.46, lean=.35, look=[0, .72, .6], r=H([-.18, .80, .50], [.2, 0, 1], [0, -1, 0], .1), l=H([.18, .80, .50], [-.2, 0, 1], [0, -1, 0], .1))]), shot('stride', [2.4, 1.0, 0], [0, .85, 0], 36, [cue(at=[0, 0, -1.2], do='walk', to=[0, 0, 1.6], speed=1.1, look=None)], 1.6)]


class Body:
    """a figure's skin, put where a film's bones were"""
    def __init__(s, glb):
        s.path = glb; s.g = g = sb.Glb(glb); s.sh = sh = sb.Shell(g); s.m = sb.marks(sh, {}); s.kind = sb.kinds(sh, s.m); s.P, s.J, s.W, s.F, s.own = [], [], [], [], []; at = 0
        for name, q, o, c in sh.parts:
            A = q['attributes']; W = g.full(q); j = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, j, 1); s.P.append(g.get(A['POSITION']).astype(float)); s.J.append(j); s.W.append(w / w.sum(1, keepdims=True)); s.F.append(g.get(q['indices']).reshape(-1, 3).astype(int) + at); s.own.append(sh.inv[o:o + c]); at += c
        s.P, s.J, s.W, s.F, s.own = (np.concatenate(x) for x in (s.P, s.J, s.W, s.F, s.own)); m = s.m; k = m['k']; P = s.P; kind = s.kind[s.own]; x = np.abs(P[:, 0] - m['E'][0])
        s.rest = s.length(P); s.pair = cKDTree(P).query_pairs(1e-5, output_type='ndarray'); limb = [sb.arm_bones(g, x) for x in ('_l', '_r')] + [[i for n, i in g.id.items() if n.endswith(x) and n.startswith(('thigh', 'shin', 'foot', 'toe', 'kne'))] for x in ('_l', '_r')]; full = np.concatenate([g.full(q) for _, q, _, _ in sh.parts])
        for z in limb: u = full[:, z].sum(1); s.pair = s.pair[np.abs(u[s.pair[:, 0]] - u[s.pair[:, 1]]) < .5]      # an arm cut free of the coat on purpose is no seam
        line = np.interp(P[:, 2], *m['up'].T); s.jaw = np.where((kind == sb.SKIN) & (P[:, 1] > line + .002) & (P[:, 1] < line + .035 * k) & (P[:, 2] > m['ao'][2] + .03 * k) & (x < .05 * k))[0]; s.band = np.where((kind == sb.CLOTH) & (sh.like[s.own, 2] < sh.like[s.own, 1]) & (P[:, 1] > m['c7'][1] - .05 * k) & (P[:, 1] < m['c7'][1] + .05 * k) & (x < .1 * k))[0]
        hair = kind == sb.HAIR; s.loose = s.sheets()
        if m['long'] > 200 and len(s.band): s.band = s.band[cKDTree(P[hair]).query(P[s.band])[0] > .02 * k]                      # the inside of long hair, dark as a collar, is no collar

    def sheets(s):
        """cloth of the breast or the back that hangs further off an arm than any sleeve does (in front or behind: the slack under a wide sleeve is the sleeve's) and still belongs to the arm alone: with the arm it goes up as a flap, or the back of a cardigan is torn open. [(points, square centimetres of each)]"""
        g, sh, out = s.g, s.sh, []; hold = sb.holding(s.path); T = s.P[s.F]; area = np.bincount(s.F.ravel(), np.repeat(np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 6, 3), minlength=len(s.P)) * 1e4
        for side in ('_l', '_r'):
            if side == hold or 'arm' + side not in g.id: continue
            A = [g.at[g.id[b + side]] for b in ('arm', 'fore', 'hand')]; k = np.linalg.norm(A[1] - A[0]) / .305; x = 1 if side == '_l' else -1; w = (s.W * np.isin(s.J, sb.arm_bones(g, side))).sum(1); r = np.full(len(s.P), 9.); t = np.zeros(len(s.P)); q = np.zeros(len(s.P)); fb = np.zeros(len(s.P))
            for i, (a, b) in enumerate(zip(A[:-1], A[1:])):
                L = np.linalg.norm(b - a); v = (s.P - a) @ (b - a) / L; o = s.P - a - np.clip(v, -.01, L)[:, None] * (b - a) / L; d = np.linalg.norm(o, axis=1); z = d < r; r[z] = d[z]; t[z] = v[z] + (0 if i == 0 else 9); q[z] = np.abs(np.degrees(np.arctan2(o[z, 2], o[z, 0] * x))); fb[z] = np.abs(o[z, 2]) / d[z]
            rim = r[(w > .7) & (q < 40) & (t > .05 * k) & (t < .20 * k)]; z = np.where((w > .7) & (q > 60) & (fb > .5) & (r > max(.10 * k, 1.25 * np.percentile(rim, 85) if len(rim) else 0)) & (t > .03 * k) & (t < .30 * k))[0]; out.append((z, area[z] / k ** 2))
        if sb.sleeves(s.path) == 'wide': return []                             # looked at: a loose sleeve
        return out

    def length(s, X): return np.linalg.norm(X[s.F] - X[s.F[:, [1, 2, 0]]], axis=2)

    def posed(s, pose):
        g = s.g; n = len(g.names); R = np.tile(np.eye(3), (n, 1, 1)); T = np.zeros((n, 3))
        for b, i in g.id.items():
            if b in pose: R[i] = Ro.from_quat(pose[b][3:7]).as_matrix(); T[i] = np.array(pose[b][:3]) - R[i] @ g.at[i]
        X = np.zeros_like(s.P)
        for c in range(4): r, w = R[s.J[:, c]], s.W[:, c]; X += w[:, None] * (np.einsum('nij,nj->ni', r, s.P) + T[s.J[:, c]])
        return X

    def judge(s, pose, head):
        """one pose: the numbers"""
        X = s.posed(pose); out = {}; L = s.length(X); d = (L - s.rest).max(1); out['tears'] = np.where((d > .12) & (L.max(1) > 5 * np.maximum(s.rest.max(1), .002)))[0]
        D = np.linalg.norm(X[s.pair[:, 0]] - X[s.pair[:, 1]], axis=1); out['seams'] = np.unique(s.pair[D > .004][:, 0])
        R, T = Ro.from_quat(pose['chest'][3:7]).as_matrix(), np.array(pose['chest'][:3]); out['sheet'] = max([float(a[np.linalg.norm(X[z] - (s.P[z] - s.g.at[s.g.id['chest']]) @ R.T - T, axis=1) > .05].sum()) for z, a in s.loose] or [0.])
        if head and len(s.jaw): h = s.g.id['head']; R, T = Ro.from_quat(pose['head'][3:7]).as_matrix(), np.array(pose['head'][:3]); out['jaw'] = 1000 * float(np.percentile(np.linalg.norm((X[s.jaw] - T) @ R - (s.P[s.jaw] - s.g.at[h]), axis=1), 95))
        if head and len(s.band): h = s.g.id['chest']; R, T = Ro.from_quat(pose['chest'][3:7]).as_matrix(), np.array(pose['chest'][:3]); out['collar'] = 1000 * float(np.percentile(np.linalg.norm((X[s.band] - T) @ R - (s.P[s.band] - s.g.at[h]), axis=1), 95))
        return out


def judge(glb, rows, names):
    """rows: what StageFilm.gd wrote down with --poses; names: the shots in their order"""
    b = Body(glb); worst = {k: (0., '') for k in LIMIT}; all_ = {}
    for r in rows:
        n = names[int(r['node'])]; v = b.judge({k: v for k, v in r['who'][ME].items() if isinstance(v, list) and len(v) == 7}, n.startswith('head')); v = {k: len(x) if isinstance(x, np.ndarray) else float(x) for k, x in v.items()}; all_.setdefault(n, []).append(v)
        for k, x in v.items():
            if x > worst[k][0]: worst[k] = (x, n)
    return worst, all_


WORDS = {'jaw': ('jaw', 'chin and jaw go with the skull (%.0f mm at most)', 'the jaw stays %.0f mm behind the head at "%s"'), 'collar': ('collar', 'shirt and coat stay on the shoulders (%.0f mm at most)', 'the collar goes %.0f mm along with the head at "%s"'),
         'tears': ('skin and cloth', 'nothing is drawn out into threads (%.0f pieces at most)', '%.0f pieces are drawn out into threads or webs at "%s"'), 'seams': ('seams', 'nothing comes apart (%.0f points at most)', '%.0f points that belong together come apart at "%s"'), 'sheet': ('loose cloth', 'breast and back stay where they are when an arm moves (%.0f square centimetres at most)', '%.0f square centimetres of breast or back go off with an arm at "%s"')}


def tell(worst):
    """[(what, passed, words)] for check_character.py"""
    return [(WORDS[k][0], v <= LIMIT[k], WORDS[k][1] % v if v <= LIMIT[k] else WORDS[k][2] % (v, n) + ': run solid_body.py on the figure') for k, (v, n) in worst.items()]


if __name__ == '__main__':
    rows = [json.loads(l) for l in open(sys.argv[2]) if l.endswith('}\n')]; w, a = judge(sys.argv[1], rows, [s['name'] for s in shots()])
    for x in tell(w): print('ok   ' if x[1] else 'MEND ', x[0] + ':', x[2])
