#!/usr/bin/env python3
"""takes.py — recorded people for BodyPlay (draft 1, 2026-12-24).

Andy: "Walk could use some work, nothing feels very natural." So the figures
stand, walk, sit and talk the way somebody once really did. The recordings are
the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu; free for use in
research and commercial projects; "The database was created with funding from
NSF EIA-0196217", which the credits should say), in Bruce Hahn's BVH form.

  python3 godot/tools/figure/takes.py CMU_FOLDER godot/assets/3d/motion

Writes takes.json (what there is) and takes.bin (16-bit). A take is 30 frames a
second; every frame holds, for each bone in BONES, how it has turned in space
since the T-pose (a quaternion), then the middle of the hips, both ankles (in
leg lengths, ankles measured from where they rest on the ground) and which feet
carry. Heading and travel are taken out; "speed" (leg lengths a second) says
how fast it went.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bvh

BONES = {'hips': 'Hips', 'spine': 'Spine', 'chest': 'Spine1', 'neck': 'Neck1', 'head': 'Head', 'clav_l': 'LeftShoulder', 'arm_l': 'LeftArm', 'fore_l': 'LeftForeArm', 'hand_l': 'LeftHand', 'clav_r': 'RightShoulder', 'arm_r': 'RightArm', 'fore_r': 'RightForeArm', 'hand_r': 'RightHand',
         'thigh_l': 'LeftUpLeg', 'shin_l': 'LeftLeg', 'foot_l': 'LeftFoot', 'thigh_r': 'RightUpLeg', 'shin_r': 'RightLeg', 'foot_r': 'RightFoot'}
# name: (recording, from, to in seconds, kind). "go" walks: whole strides are cut out of it. "stay": the ends are matched
TAKES = {
    'stand': ('82_08', 0.6, 8.6, 'stay'), 'stand_listen': ('18_08', 2.6, 9.4, 'stay'), 'stand_wait': ('40_10', 0.3, 11.0, 'stay'), 'stand_wait2': ('40_11', 0.4, 14.0, 'stay'), 'stand_lean': ('22_18', 1.5, 3.8, 'stay'),
    'talk': ('19_08', 1.0, 17.3, 'stay'), 'talk_small': ('18_08', 9.2, 17.2, 'stay'),
    'sit': ('14_27', 5.6, 8.6, 'stay'), 'sit_talk': ('86_15', 16.0, 36.0, 'stay'), 'sip': ('79_41', 0.2, 9.1, 'stay'), 'clean': ('62_11', 15.0, 29.5, 'stay'),
    'walk': ('82_08', 9.2, 13.6, 'go'), 'walk_easy': ('104_19', 2.2, 5.6, 'go'), 'walk_heavy': ('82_10', 1.4, 4.4, 'go'), 'walk_plain': ('35_01', 0.1, 9.0, 'go')}
# how far an arm may leave the way it hangs, for hands that talk too big for a diner
FPS = 30
# frames of smoothing each way, and how much of the movement stays
CALM = {'stand': (26, .45), 'stand_listen': (26, .40), 'stand_wait': (26, .40), 'stand_wait2': (26, .40), 'stand_lean': (22, .4), 'sit': (22, .45), 'sip': (6, .9), 'clean': (6, .9), 'talk': (7, .62), 'talk_small': (7, .70), 'sit_talk': (7, .62)}


def quat(R):
    q = np.empty(R.shape[:-2] + (4,)); m = R; t = np.stack([1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]], -1); k = t.argmax(-1); s = lambda a, b: m[..., a, b] + m[..., b, a]; d = lambda a, b: m[..., a, b] - m[..., b, a]
    al = [np.stack(v, -1) for v in ([t[..., 0], s(0, 1), s(0, 2), d(2, 1)], [s(0, 1), t[..., 1], s(1, 2), d(0, 2)], [s(0, 2), s(1, 2), t[..., 2], d(1, 0)], [d(2, 1), d(0, 2), d(1, 0), t[..., 3]])]
    for i in range(4): q[k == i] = al[i][k == i]
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def yaw(a): c, s = np.cos(a), np.sin(a); z, o = np.zeros_like(c), np.ones_like(c); return np.moveaxis(np.array([[c, z, s], [z, o, z], [-s, z, c]]), (0, 1), (-2, -1))


def soft(x, n):                                              # a little smoothing over n frames each way
    k = np.hanning(2 * n + 3)[1:-1]; k /= k.sum(); p = np.pad(x, [(n, n)] + [(0, 0)] * (x.ndim - 1), 'edge'); return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, p)


def take(folder, rec, a, b, kind, name=''):
    N, par, off, dt, R, P = bvh.load(os.path.join(folder, 'data', '%03d' % int(rec.split('_')[0]), rec + '.bvh'), 4); j = {k: N.index(v) for k, v in BONES.items()}
    R0, P0 = R[0], P[0]; leg = np.mean([P0[j['thigh_l'], 1], P0[j['thigh_r'], 1]]) - np.mean([P0[j['foot_l'], 1], P0[j['foot_r'], 1]])
    s = slice(1 + int(a / dt), 1 + int(b / dt)); D = np.stack([R[s, j[k]] @ R0[j[k]].T for k in BONES], 1); mid = (P[s, j['thigh_l']] + P[s, j['thigh_r']]) / 2; ank = np.stack([P[s, j['foot_l']], P[s, j['foot_r']]], 1)
    d0 = {k: P0[[i for i, p in enumerate(par) if p == j[k]][0]] - P0[j[k]] for k in BONES}; dirs = {k: (v / np.linalg.norm(v)).round(4).tolist() if np.linalg.norm(v) > 0 else [0, 1, 0] for k, v in d0.items()}
    x = P[s, j['thigh_l']] - P[s, j['thigh_r']]; h = np.unwrap(np.arctan2(-x[:, 2], x[:, 0]))        # which way the hips face
    if kind == 'go': v = mid[-1] - mid[0]; h0 = np.arctan2(v[0], v[2])
    else: h0 = np.median(h)
    Y = yaw(np.array(-h0)); D = np.einsum('ij,tbjk->tbik', Y, D); mid = mid @ Y.T; ank = ank @ Y.T
    n = len(D); low = np.percentile(ank[..., 1], 8, axis=0); vel = np.linalg.norm(np.gradient(soft(ank, 1), axis=0), axis=-1) / dt / leg; on = (ank[..., 1] - low < .055 * leg) & (vel < .55)
    # which way a flat foot lies: what the carrying frames have in common, heading aside
    for i, k in enumerate(('foot_l', 'foot_r')):
        b_ = list(BONES).index(k)
        if on[:, i].sum() > 8:
            f = D[on[:, i], b_] @ np.array([0, 1.0, 0]); f = np.median(f, 0); f /= np.linalg.norm(f); ax = np.cross(f, [0, 1, 0]); sn = np.linalg.norm(ax); 
            if sn > 1e-6 and sn < .7: K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); fix = np.eye(3) + K + K @ K / (1 + f[1]); D[:, b_] = np.einsum('ij,tjk->tik', fix, D[:, b_])
    Q = quat(D)
    for t in range(1, n): Q[t][(Q[t] * Q[t - 1]).sum(-1) < 0] *= -1
    # Andy, 2026-12-24: "characters tremble like they're infirmed", "they seem agitated and restless and can't stay still".
    # Close up a millimetre is three pixels: somebody who stands or sits keeps only the slow half of what was recorded, and less of it
    slow, keep = CALM.get(name, (1, 1.0))
    Q = soft(Q, slow); mid = soft(mid, slow) if kind == 'stay' else mid
    if kind == 'stay':
        ank = soft(ank, slow); mean = Q / np.linalg.norm(Q, axis=-1, keepdims=True); mean = np.median(mean, 0); Q = mean + (Q - mean) * keep; mid = np.median(mid, 0) + (mid - np.median(mid, 0)) * keep; ank = np.median(ank, 0) + (ank - np.median(ank, 0)) * keep; on[:] = True
    Q /= np.linalg.norm(Q, axis=-1, keepdims=True); speed = 0.0; ground = low.mean()
    if kind == 'go':
        t = np.arange(n) * dt; vz = np.polyfit(t, mid[:, 2], 1); vx = np.polyfit(t, mid[:, 0], 1); speed = vz[0]
        for p in (mid, ank[:, 0], ank[:, 1]): p[:, 2] -= np.polyval(vz, t); p[:, 0] -= np.polyval(vx, t)
    else:
        c = np.median(ank.mean(1), 0); mid[:, [0, 2]] -= c[[0, 2]]; ank[..., [0, 2]] -= c[[0, 2]]
    mid = (mid - [0, ground, 0]) / leg; ank = (ank - [0, ground, 0]) / leg
    # the suit's markers sit so that hips ride well ahead of the ankles: brought back over the middle of the foot
    if kind == 'go': mid[:, 2] -= .05; mid[:, 1] += .02
    elif np.median(mid[:, 1]) > .9: mid[:, 2] -= max(0.0, np.median(mid[:, 2]) - .045); mid[:, 1] += .995 - np.median(mid[:, 1])      # and their knees looked bent when they stood straight
    if kind == 'once': return dict(rec=rec, n=n, speed=0.0, once=True, lead=round(a, 3)), Q, mid, ank, on, dt      # a move from beginning to end, as it was made (moves.py)
    F = np.concatenate([Q.reshape(n, -1), mid * 4, ank.reshape(n, -1) * 4], 1); G = np.gradient(soft(F, 2), axis=0) * 6
    # the best place to begin and end, so the end runs into the beginning
    w = 8 if kind == 'go' else 18; best = (1e9, 0, n - w)
    for i in range(0, n - w - 20, 1 if kind == 'go' else 3):
        for e in range(i + (24 if kind == 'go' else n // 2), n - w):
            c = np.abs(F[i:i + w:4] - F[e:e + w:4]).mean() + np.abs(G[i] - G[e]).mean(); c *= 1.0 if kind != 'go' else (1 + .25 / ((e - i) * dt)) ; c -= 0.0 if kind == 'go' else .02 * (e - i) / n
            if c < best[0]: best = (c, i, e)
    c, i, e = best; u = np.linspace(0, 1, w + 2)[1:-1, None]; u = u * u * (3 - 2 * u); q, m_, k_ = Q[i:e].copy(), mid[i:e].copy(), ank[i:e].copy()
    A = Q[e:e + w]; B = Q[i:i + w].copy(); B[(A * B).sum(-1) < 0] *= -1; q[:w] = A * (1 - u[..., None]) + B * u[..., None]; q /= np.linalg.norm(q, axis=-1, keepdims=True); m_[:w] = mid[e:e + w] * (1 - u) + mid[i:i + w] * u; k_[:w] = ank[e:e + w] * (1 - u[..., None]) + ank[i:i + w] * u[..., None]
    return dict(rec=rec, n=e - i, speed=round(speed / leg, 4), dirs=dirs, seam=round(float(c), 4)), q, m_, k_, on[i:e], dt


def main():
    folder, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); J = {'fps': FPS, 'bones': list(BONES), 'source': 'CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu (NSF EIA-0196217)', 'takes': {}}; raw = b''; only = sys.argv[3:]
    for name, (rec, a, b, kind) in TAKES.items():
        if only and name not in only: continue
        o, q, m, k, on, dt = take(folder, rec, a, b, kind, name); n = o['n']; assert abs(dt - 1 / FPS) < 1e-3, dt
        row = np.concatenate([(q * 32767).reshape(n, -1), m * 8192, k.reshape(n, -1) * 8192, on * 1.0], 1).round().clip(-32767, 32767).astype('<i2'); o['at'] = len(raw) // 2; o['wide'] = row.shape[1]; raw += row.tobytes(); J['takes'][name] = o
        print('%-13s %s %5.1f s  seam %.3f  speed %.2f  feet carry %s' % (name, rec, n / FPS, o['seam'], o['speed'], on.mean(0).round(2)))
    json.dump(J, open(os.path.join(out, 'takes.json'), 'w')); open(os.path.join(out, 'takes.bin'), 'wb').write(raw); print(len(raw), 'bytes')


if __name__ == '__main__':
    main()
