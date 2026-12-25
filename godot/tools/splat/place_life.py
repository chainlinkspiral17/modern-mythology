#!/usr/bin/env python3
"""place_life.py — where the rain lands in a painted place, and which painting each lit window wears (draft 1, 2026-12-25).

  python3 tools/splat/place_life.py --life vol5_life_riverfront --plan vol5_open_riverboat [--shot dock]

Run it after pack_place.py, whenever a shot is laid again or its camera moves.
Reads assets/3d/splats/PLACE.SHOT.laid.bin and PLACE.paints.bin, and writes
PLACE.SHOT.life.bin beside them: up to --drops places a drop can hit, thick near
the camera's path and thin far off, each with the colour of the paint round it
(scripts/vn/PlaceLife.gd turns them into splashes), and for each window of the
life file the painting that shows it there, so a silhouette can keep to the lit
glass. No painting is copied out."""
import argparse, gzip, io, json, os, struct
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE)); AT = GODOT + '/assets/3d/splats/'; ST = GODOT + '/resources/stages/'


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
    for name, size, whole in h['parts']: raw = b[o:o + size]; h[name] = gzip.decompress(raw) if whole else raw; o += size
    return h


def write(path, head, parts):
    body = b''; h = dict(head); h['parts'] = []
    for name, raw in parts: z = gzip.compress(raw, 9, mtime=0); h['parts'].append([name, len(z), len(raw)]); body += z
    j = json.dumps(h).encode(); open(path, 'wb').write(b'MML1' + struct.pack('<I', len(j)) + j + body); print(os.path.basename(path), '%.0f KB' % ((len(body) + len(j)) / 1e3))


def eyes(plan, shot):
    """the camera along the way in this shot: at, and the way it looks, with half its lens"""
    out = []
    for s in plan['shots']:
        if s['set'] != shot: continue
        way = [s[k] for k in ('from', 'mid', 'to') if k in s] + list(s.get('path', []))
        for a, b in zip(way, way[1:]):
            for u in (0, .5, 1): out.append([p + (q - p) * u for p, q in zip(a, b)])
    return out


def project(c, p):
    v = p - np.array(c[:3]); R = np.array(c[3:12]).reshape(3, 3); q = v @ R; z = np.maximum(-q[:, 2], 1e-3); return .5 + q[:, 0] / z / c[12] * .5, .5 - q[:, 1] / z / c[13] * .5, -q[:, 2]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--life', required=True); ap.add_argument('--plan', required=True); ap.add_argument('--shot'); ap.add_argument('--drops', type=int, default=3200); ap.add_argument('--river', type=int, default=900); a = ap.parse_args()
    life = json.load(open(ST + a.life + '.json')); plan = json.load(open(ST + a.plan + '.json')); place = plan['place']; g = np.random.default_rng(7)
    P = read(AT + place + '.paints.bin'); pics = [cv2.imdecode(np.frombuffer(P[p[0]], np.uint8), 1)[..., ::-1] for p in P['parts'] if p[0] != 'mirror']
    near = [cv2.GaussianBlur(p, (0, 0), 7).astype(np.float32) / 255 for p in pics]; wide = [cv2.GaussianBlur(cv2.dilate(p, np.ones((9, 9))), (0, 0), 26).astype(np.float32) / 255 for p in pics]
    for shot in sorted({s['set'] for s in plan['shots']}):
        if a.shot and shot != a.shot: continue
        h = read(AT + '%s.%s.laid.bin' % (place, shot)); V = np.frombuffer(h['at'], np.float32).reshape(-1, 3); K = np.frombuffer(h['paint'], np.float32).reshape(-1, 4); U = np.frombuffer(h['uv'], np.float32).reshape(-1, 2); I = np.frombuffer(h['index'], np.int32).reshape(-1, 3); T = V[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); size = np.linalg.norm(n, axis=1) + 1e-12; up = np.abs(n[:, 1]) / size; size = size / 2
        w = K[I[:, 0], 0].round().astype(int); first = w % 256; anew = first == 254; wet = np.where(anew, 0, np.floor((U[I[:, 0], 0] + .5) / 4)).astype(int); mid = T.mean(1); E = eyes(plan, shot); far = np.full(len(T), 1e9); seen = np.zeros(len(T), bool)
        for e in E:
            v = mid - np.array(e[:3]); cy, sy, cp, sp = np.cos(e[4]), np.sin(e[4]), np.cos(e[3]), np.sin(e[3]); f = np.array([-sy * cp, sp, -cy * cp]); r = np.array([cy, 0, -sy]); u = np.cross(r, f); z = v @ f; t = np.tan(np.radians(e[5]) / 2); ok = (z > .15) & (np.abs(v @ u) < z * t * 1.08 + .1) & (np.abs(v @ r) < z * t * 1.92 + .1); seen |= ok; far = np.where(ok, np.minimum(far, z), far)
        dry = np.zeros(len(T), bool)
        for lo, hi in life.get('dry', []): dry |= ((mid > lo) & (mid < hi)).all(1)
        rows = []
        for kind, m, most, reach, thin in ((0, (wet == 1) & (up > .8), a.drops, 24, 1.35), (1, (wet == 0) & ~anew & (up > .9) & (mid[:, 1] < 3.2), a.drops // 4, 12, 1.2), (2, wet == 2, a.river, 60, 1.25)):
            m = m & seen & ~dry & (far < reach); i = np.where(m)[0]
            if len(i) == 0: continue
            q = size[i] / np.maximum(far[i], 1.1) ** thin; room = {0: 230, 1: 130, 2: 16}[kind] * q.sum(); k = int(min(most, max(room, 30))); j = i[g.choice(len(i), k, p=q / q.sum())]; b = g.random((k, 2)); b[b.sum(1) > 1] = 1 - b[b.sum(1) > 1]; p = T[j, 0] + (T[j, 1] - T[j, 0]) * b[:, :1] + (T[j, 2] - T[j, 0]) * b[:, 1:]; c = np.full((k, 3), .08, np.float32)
            for l in np.unique(first[j]):
                if l >= len(h['cams']): continue
                s = first[j] == l; x, y, _ = project(h['cams'][l], p[s].astype(float)); H, W = near[l].shape[:2]; X = np.clip((x * W).astype(int), 0, W - 1); Y = np.clip((y * H).astype(int), 0, H - 1); c[s] = (near[l][Y, X] * .55 + wide[l][Y, X] * .6) * np.clip(K[I[j[s], 0], 1:], .4, 2)
            rows.append(np.concatenate([p, np.full((k, 1), kind), c], 1).astype(np.float32)); print(shot, ('ground', 'tops', 'river')[kind], k)
        D = np.concatenate(rows) if rows else np.zeros((0, 7), np.float32); panes = []
        for x, y0, y1, z0, z1 in life.get('windows', []):
            m = (np.abs(mid[:, 0] - x) < .12) & (mid[:, 1] > y0) & (mid[:, 1] < y1) & (mid[:, 2] > z0) & (mid[:, 2] < z1) & (first < 250); panes.append(int(np.bincount(first[m], weights=size[m]).argmax()) if m.any() else -1)
        write(AT + '%s.%s.life.bin' % (place, shot), {'drops': len(D), 'panes': panes}, [('drop', D.tobytes())]); print(shot, 'panes', panes)


if __name__ == '__main__': main()
