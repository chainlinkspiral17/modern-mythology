#!/usr/bin/env python3
"""mend_hood.py — the stranger's hood, sewn whole (draft 1, 2026-12-24).

Andy: "stranger's hood on his model also needs to be fixed, it looks broken and
frayed around the edge, even if that's a problem with the original model." It
was: only the front left of it was ever a hood; the rest was strands of hair in
the hood's color. This cuts the strands away and lays a new hood over the head:
two panels on arches that hinge at the collar bones, a hem at the opening, folds
where it falls on the collar, dyed with the cloth of the coat's own back.

  python3 godot/tools/figure/mend_hood.py FIGURE_live.glb [--out FILE]
"""
import argparse, io, json, os, struct, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_body import read

PIVOT = np.array([1.440, .028]); RIM, BACK = np.radians(66), np.radians(180); NU, NV, TEX = 97, 73, 1024      # height, depth of the hinge; the arches' first and last lean
EASE = .013
TY = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--out'); a = ap.parse_args(); J, B = read(a.glb)
    if any(m.get('name') == 'Hood' for m in J['meshes']): raise SystemExit('this one has its new hood already')
    def get(i): c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; k = NC[c['type']]; return np.frombuffer(bytes(B), TY[c['componentType']], c['count'] * k, v.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, k).copy()
    def blob(b, **k): B.extend(b'\0' * (-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **k)); B.extend(b); return len(J['bufferViews']) - 1
    def put(x, kind, ct, target=None):
        c = dict(bufferView=blob(x.tobytes(), **({'target': target} if target else {})), componentType=ct, count=len(x), type=kind)
        if kind == 'VEC3' and ct == 5126: c['min'], c['max'] = x.min(0).tolist(), x.max(0).tolist()
        J['accessors'].append(c); return len(J['accessors']) - 1
    prim = J['meshes'][0]['primitives'][0]; at = prim['attributes']; P, UV, F = get(at['POSITION']), get(at['TEXCOORD_0']), get(prim['indices']).reshape(-1, 3).astype(np.int64)
    im = J['images'][J['textures'][J['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; bv = J['bufferViews'][im['bufferView']]; I = np.array(Image.open(io.BytesIO(bytes(B)[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGB')).astype(float)
    h, w = I.shape[:2]; C = I[(UV[:, 1] % 1 * h).astype(int).clip(0, h - 1), (UV[:, 0] % 1 * w).astype(int).clip(0, w - 1)]; lum = C @ [.3, .59, .11]; cloth = (C[:, 1] > C[:, 0] + 1) & (lum > 34)

    # ── the form ──
    from scipy.interpolate import PchipInterpolator, CubicSpline
    vs = np.linspace(0, 1, NV); ph = RIM + (BACK - RIM) * vs
    H = CubicSpline(np.radians([66, 90, 115, 140, 160, 180]), [.334, .364, .338, .252, .190, .150])(ph); W = PchipInterpolator(np.radians([66, 90, 120, 150, 180]), [.133, .147, .149, .136, .110])(ph)
    us = np.linspace(-1, 1, NU); T, V = np.meshgrid(us * np.pi / 2, vs); n = 2.25                      # t: -90 at his right collar bone, 0 over the crown, 90 at his left
    def form(T, V, out=0.0):
        p = RIM + (BACK - RIM) * V; hh = np.interp(V, vs, H); ww = np.interp(V, vs, W); s, c = np.abs(np.sin(T)) ** (2 / n), np.cos(T).clip(0, 1) ** (2 / n)
        # falls and gathers: long folds that start at the collar and die on the way up, deeper toward the nape; the crown sinks a little
        low = np.exp(-(c / .38) ** 2); fold = .0065 * low * (.25 + V) * np.sin(V * 21 + 3.1 * c + np.sign(T) * .7) + .0045 * np.exp(-((V - .72) / .20) ** 2) * np.sin(np.abs(T) * 7.5 + 1.2) * c
        fold += .0035 * np.exp(-(V / .10) ** 2) * np.sin(T * 5.2 + .6)                                # the hem never hangs quite even
        ww = ww * (.80 + .20 * np.minimum(c / .45, 1) ** .7)                                          # in at the neck, into the collar
        d = hh * c; x = np.sign(T) * ww * s; r = 1 + (fold + out) / np.maximum(np.hypot(d, x), .08)
        bow = .016 * np.exp(-(V / .16) ** 2) * c ** 2                                                  # the opening leans forward over the brow
        return np.stack([x * r, PIVOT[0] + np.sin(p) * d * r - bow * .25, PIVOT[1] + np.cos(p) * d * r + bow], -1)
    def polar(q): y, z = q[:, 1] - PIVOT[0], q[:, 2] - PIVOT[1]; p = np.arctan2(y, z); p = np.where(p < -np.pi / 2, p + 2 * np.pi, p); return (p - RIM) / (BACK - RIM), np.hypot(y, z)
    def depth(q):                                                                                     # 1 on the hood, less inside
        v, d = polar(q); vv = v.clip(0, 1); return v, ((np.abs(q[:, 0]) / np.interp(vv, vs, W)) ** n + (d / np.interp(vv, vs, H)) ** n) ** (1 / n)

    # ── what goes: the strands inside and above the hood; the coat is cut along the hood's own line, not along its triangles ──
    N, JO, WE = get(at['NORMAL']), get(at['JOINTS_0']), get(at['WEIGHTS_0']); skin = (C[:, 0] > C[:, 1] + 7) & (lum > 30); dark = lum < 22
    def cut(F, f, where):                                                                             # keeps f > 0 among the faces of `where`, splitting those the line crosses
        nonlocal P, UV, N, JO, WE, cloth, skin, dark
        side = f[F] > 0; k = side.sum(1); go = where & (k < 3); out = [F[~go]]; add = len(P); pa, pb, pt = [], [], []
        for num in (1, 2):
            G = F[go & (k == num)]; S = side[go & (k == num)]; lone = S if num == 1 else ~S; r = lone.argmax(1); G = np.stack([G[np.arange(len(G)), (r + q_) % 3] for q_ in range(3)], 1)
            e1 = add + sum(map(len, pa)) + np.arange(len(G)); e2 = e1 + len(G)
            for o_ in (1, 2): pa.append(G[:, 0]); pb.append(G[:, o_]); pt.append(f[G[:, 0]] / (f[G[:, 0]] - f[G[:, o_]] + 1e-12))
            out += [np.stack([G[:, 0], e1, e2], 1)] if num == 1 else [np.stack([e1, G[:, 1], G[:, 2]], 1), np.stack([e1, G[:, 2], e2], 1)]
        A_, B_, t_ = np.concatenate(pa), np.concatenate(pb), np.concatenate(pt)[:, None].astype('f'); mix = lambda x: np.concatenate([x, (x[A_] * (1 - t_) + x[B_] * t_).astype(x.dtype)]); same = lambda x: np.concatenate([x, np.where(t_[:, 0:1] < .5, x[A_], x[B_]) if x.ndim > 1 else np.where(t_[:, 0] < .5, x[A_], x[B_])])
        P, UV, N = mix(P), mix(UV), mix(N); JO, WE, cloth, skin, dark = map(same, (JO, WE, cloth, skin, dark)); return np.concatenate(out)
    F0 = F; v, r = depth(P); mv = v[F].mean(1); mr = r[F].mean(1); my = P[F][..., 1].mean(1); face = (skin | dark)[F].sum(1) >= 2; ahead = P[F][..., 2].mean(1) > .02
    green = (cloth[F].sum(1) >= 2) & ~face; front = P[F][..., 2].mean(1) > -.045; F = F[~((mr < .96) & (my > 1.47) & (mv > -.6) & np.where(my < 1.60, (green & (my > np.where(ahead, 1.515, 1.47))) | ~front, ~(face & ahead)))]                 # inside: only face, throat and the hair over the brow stay
    f = depth(P)[1] - .975; mv, my = v[F].mean(1), P[F][..., 1].mean(1); inside = f[F].min(1) < -.06; F = cut(F, f, (my > 1.455) & (mv > .02) & ~inside)
    top = 1.522 - P[:, 1]; v, r = depth(P); F = cut(F, top, (v[F].mean(1) > .03) & (r[F].mean(1) > .96))
    v, r = depth(P); m3 = P[F].mean(1); F = cut(F, 1.522 + .55 * (np.abs(P[:, 0]) - .075).clip(-.02, .05) - P[:, 1], (skin[F].sum(1) < 2) & (np.abs(m3[:, 0]) > .066) & (r[F].mean(1) < .975) & (m3[:, 1] < 1.64))      # the old lining
    v, r = depth(P); F = F[~((v[F].mean(1) < .03) & (r[F].mean(1) > .9) & (P[F][..., 1].mean(1) > 1.56) & (np.abs(P[F][..., 0].mean(1)) > .085))]
    gone = np.zeros(len(F), bool)
    # nothing left hanging by itself
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, weld = np.unique((P * 5000).round().astype(np.int64), axis=0, return_inverse=True); weld = weld.ravel(); keep = F[~gone]; e = weld[keep]; m_ = weld.max() + 1
    _, lab = connected_components(coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (m_, m_)), False); size = np.bincount(lab[e[:, 0]], minlength=lab.max() + 1); keep = keep[size[lab[e[:, 0]]] > 700]; print('%d of %d faces cut away' % (len(F0) - len(keep), len(F0)))
    for k_, x_, kd, ct in (('POSITION', P, 'VEC3', 5126), ('NORMAL', N, 'VEC3', 5126), ('TEXCOORD_0', UV, 'VEC2', 5126), ('JOINTS_0', JO, 'VEC4', J['accessors'][at['JOINTS_0']]['componentType']), ('WEIGHTS_0', WE, 'VEC4', 5126)): at[k_] = put(np.ascontiguousarray(x_), kd, ct, 34962)
    prim['indices'] = put(keep.astype('<u4').ravel(), 'SCALAR', 5125, 34963)

    # ── the cloth: the coat's back, seen straight on, laid along the arches ──
    back = (P[:, 2] < -.02) & (P[:, 1] > .95) & (P[:, 1] < 1.38) & (np.abs(P[:, 0]) < .19) & cloth; import trimesh; tm = trimesh.Trimesh(P, F0, process=False); g = 640; X, Y = np.meshgrid(np.linspace(-.15, .15, g), np.linspace(1.19, .93, g)); o = np.stack([X, Y, np.full_like(X, -1.0)], -1).reshape(-1, 3)
    loc, ray, tri = tm.ray.intersects_location(o, np.tile([0, 0, 1.0], (len(o), 1)), multiple_hits=False); ba = trimesh.triangles.points_to_barycentric(tm.triangles[tri], loc); uv = (UV[F0[tri]] * ba[..., None]).sum(1); cl = np.zeros((g * g, 3)); cl[ray] = np.stack([map_coordinates(I[..., k], [uv[:, 1] % 1 * h - .5, uv[:, 0] % 1 * w - .5], order=1, mode='wrap') for k in range(3)], -1); cl = cl.reshape(g, g, 3)
    soft = np.stack([gaussian_filter(cl[..., k], 9, mode='nearest') for k in range(3)], -1); hue = np.median(C[back[:len(C)]], 0); hood_was = np.median(C[((P[:, 1] > 1.6) & cloth & (P[:, 0] > .05) & (P[:, 2] > 0))[:len(C)]], 0); print('coat', hue.round(), 'old hood', hood_was.round()); cl = (cl - soft) * 1.3 + (hue * .55 + hood_was * .45)
    U2, V2 = np.meshgrid((np.arange(TEX) + .5) / TEX, (np.arange(TEX) + .5) / TEX); T2 = (U2 * 2 - 1) * np.pi / 2
    mir = lambda x: np.abs((x + 1) % 2 - 1); px = np.stack([map_coordinates(cl[..., k], [mir(V2 * 1.25) * (g - 1), mir(np.abs(T2) * 1.02) * (g - 1)], order=1) for k in range(3)], -1)
    Z = form(T2, V2); base = form(T2, V2, 0.0); e = 1e-2; nrm = np.cross(form(T2 + e, V2) - Z, form(T2, V2 + e) - Z); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-9; nrm *= np.sign((nrm * (Z - [0, 1.58, .02])).sum(-1, keepdims=True))
    # what a painter puts in: light on the ridges, dark in the folds and at the collar, a hem, a seam over the crown
    flat = np.stack([gaussian_filter(Z[..., k], 26, mode='nearest') for k in range(3)], -1); bump = ((Z - flat) * nrm).sum(-1); bump = gaussian_filter(bump - gaussian_filter(bump, 90, mode='nearest'), 3); c2 = np.cos(T2)
    tone = 1 + np.clip(bump / .004, -1, 1) * .16 + .10 * nrm[..., 1] - .42 * np.exp(-(c2 / .22) ** 2)
    hem = V2 * 1.0; tone *= 1 - .30 * np.exp(-((hem - .058) / .0045) ** 2) + .10 * np.exp(-((hem - .03) / .016) ** 2) - .35 * np.exp(-(hem / .006) ** 2)
    st = np.exp(-((hem - .050) / .0022) ** 2) * (np.sin(T2 * 150) > -.2); tone *= 1 - .16 * st
    seam = T2 * np.interp(V2, vs, H) / .003; tone *= 1 - .30 * np.exp(-seam ** 2) + .07 * np.exp(-((np.abs(seam) - 3.2) / 1.6) ** 2)
    px = (px * tone[..., None]).clip(0, 255); inner = np.stack([gaussian_filter(px[..., k], 5) for k in range(3)], -1) * .42
    tex = np.concatenate([px, inner], 0)[::1]; b = io.BytesIO(); Image.fromarray(tex.astype('u1')).resize((1024, 1024), Image.LANCZOS).save(b, 'JPEG', quality=93)

    # ── the sheet: outside, inside, and the hem's edge between ──
    outer = form(T, V); q = outer.reshape(-1, 3); idx = np.arange(NU * NV).reshape(NV, NU)
    dt = form(T + 1e-3, V) - form(T - 1e-3, V); dv = form(T, V + 1e-3) - form(T, V - 1e-3); nn = np.cross(dt, dv); nn[:, [0, -1]] = nn[:, [2, -3]]; nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-12; nn *= np.sign((nn * (outer - [0, 1.58, .02])).sum(-1, keepdims=True))
    thick = .0045 + .0035 * np.exp(-((V - .03) / .03) ** 2); ins = outer - nn * thick[..., None]; ins[0] += [0, 0, 0.0]
    quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); tr = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]); fn = np.cross(q[tr[:, 1]] - q[tr[:, 0]], q[tr[:, 2]] - q[tr[:, 0]])
    tr = tr if (fn * nn.reshape(-1, 3)[tr[:, 0]]).sum() > 0 else tr[:, ::-1]; m = NU * NV
    # the rolled edge: outside, a bulge, inside
    fwd = outer[0] - outer[1]; fwd /= np.linalg.norm(fwd, axis=-1, keepdims=True); roll = [outer[0], outer[0] + fwd * .0035 - nn[0] * .001, (outer[0] + ins[0]) / 2 + fwd * .005, ins[0] + fwd * .0035 + nn[0] * .001, ins[0]]; rn = [nn[0], nn[0] * .7 + fwd * .7, fwd, fwd * .7 - nn[0] * .7, -nn[0]]; k = 2 * m; re = np.arange(5 * NU).reshape(5, NU) + k
    rq = np.stack([re[:-1, :-1], re[:-1, 1:], re[1:, 1:], re[1:, :-1]], -1).reshape(-1, 4); rt = np.concatenate([rq[:, [0, 1, 2]], rq[:, [0, 2, 3]]])
    pos = np.concatenate([q, ins.reshape(-1, 3), np.concatenate(roll)]); nor = np.concatenate([nn.reshape(-1, 3), -nn.reshape(-1, 3), np.concatenate(rn)]); nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-9
    fnr = np.cross(pos[rt[:, 1]] - pos[rt[:, 0]], pos[rt[:, 2]] - pos[rt[:, 0]]); rt = rt if (fnr * nor[rt[:, 0]]).sum() > 0 else rt[:, ::-1]
    uu = (T / np.pi + .5).ravel(); uv = np.concatenate([np.stack([uu, V.ravel() * .496 + .002], 1), np.stack([uu, V.ravel() * .496 + .502], 1), np.stack([np.tile(uu[:NU], 5), np.repeat([.004, .008, .012, .505, .51], NU)], 1)])
    tri = np.concatenate([tr, tr[:, ::-1] + m, rt]).astype('<u4')
    # ── it goes with the head, and sits in the collar ──
    names = [J['nodes'][j].get('name') for j in J['skins'][0]['joints']]; ih, ik, ic = (names.index(x) for x in ('head', 'neck', 'chest')); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(((x - a) / (b - a)).clip(0, 1)); y = pos[:, 1]; wh = ss(1.475, 1.60, y); wc = (1 - ss(1.445, 1.51, y)) * (1 - wh); wn = 1 - wh - wc
    jt = np.tile([ih, ik, ic, 0], (len(pos), 1)); we = np.stack([wh, wn, wc, 0 * wh], 1).astype('<f4'); jc = J['accessors'][at['JOINTS_0']]['componentType']
    J['images'].append(dict(bufferView=blob(b.getvalue()), mimeType='image/jpeg', name='Hood')); J['textures'].append(dict(sampler=0, source=len(J['images']) - 1)); J['materials'].append(dict(name='Hood', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(J['textures']) - 1), metallicFactor=0.0, roughnessFactor=.92)))
    J['meshes'].append(dict(name='Hood', primitives=[dict(attributes=dict(POSITION=put(pos.astype('<f4'), 'VEC3', 5126, 34962), NORMAL=put(nor.astype('<f4'), 'VEC3', 5126, 34962), TEXCOORD_0=put(uv.astype('<f4'), 'VEC2', 5126, 34962), JOINTS_0=put(jt.astype('<' + {5121: 'u1', 5123: 'u2'}[jc]), 'VEC4', jc, 34962), WEIGHTS_0=put(we, 'VEC4', 5126, 34962)), indices=put(tri.ravel(), 'SCALAR', 5125, 34963), material=len(J['materials']) - 1)]))
    body = next(i for i, n_ in enumerate(J['nodes']) if n_.get('mesh') == 0); J['nodes'].append(dict(name='Hood', mesh=len(J['meshes']) - 1, skin=J['nodes'][body]['skin'])); new = len(J['nodes']) - 1
    par = next((n_ for n_ in J['nodes'] if body in n_.get('children', [])), None); (par['children'] if par else J['scenes'][J.get('scene', 0)]['nodes']).append(new)
    v, r = depth(P[np.unique(keep)]); s = (P[np.unique(keep)][:, 1] > 1.52) & (v > .02) & (r > .97); print('%d points of the head still show through' % s.sum())
    J['buffers'][0]['byteLength'] = len(B); B.extend(b'\0' * (-len(B) % 4)); t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
    with open(a.out or a.glb, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))


if __name__ == '__main__':
    main()
