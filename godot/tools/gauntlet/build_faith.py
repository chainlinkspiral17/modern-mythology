#!/usr/bin/env python3
"""build_faith.py — Faith, the diner's dog, as a real body with bones (draft 1, 2027-01-01).

Modelled here by hand, not generated: the body is a sum of soft round cones
along her bones (a distance field), walked into a mesh, coated with a coarse
strand pattern, coloured by vertex and skinned to the same bones. The bones
have no turn of their own at rest, so FaithDog.gd poses her by saying where
each joint is.

    python3 godot/tools/gauntlet/build_faith.py [out.glb] [voxel_mm]

Needs numpy, scipy and scikit-image. Writes assets/3d/characters/heroes/faith_dog.glb
(gitignored: models are on the Drive).
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import marching_cubes

OUT = Path(__file__).resolve().parents[2] / "assets/3d/characters/heroes/faith_dog.glb"

# ── her bones, standing: metres, y up, looking down +z. name: (parent, where) ──
J = {
    "pelvis": (None, (0, .475, -.235)), "spine": ("pelvis", (0, .490, -.06)), "chest": ("spine", (0, .470, .10)),
    "neck": ("chest", (0, .535, .215)), "head": ("neck", (0, .665, .325)), "nose": ("head", (0, .635, .500)),
    "tail1": ("pelvis", (0, .505, -.325)), "tail2": ("tail1", (0, .490, -.420)), "tail3": ("tail2", (0, .520, -.510)), "tail4": ("tail3", (0, .590, -.570)),
}
for s, n in ((-1, "r"), (1, "l")):
    J.update({
        f"ear_{n}": ("head", (s * .052, .722, .300)), f"eartip_{n}": (f"ear_{n}", (s * .104, .655, .322)),
        f"shoulder_{n}": ("chest", (s * .070, .420, .165)), f"elbow_{n}": (f"shoulder_{n}", (s * .082, .285, .115)),
        f"wrist_{n}": (f"elbow_{n}", (s * .080, .115, .145)), f"toe_{n}": (f"wrist_{n}", (s * .082, .026, .175)),
        f"hip_{n}": ("pelvis", (s * .070, .430, -.235)), f"knee_{n}": (f"hip_{n}", (s * .092, .285, -.150)),
        f"hock_{n}": (f"knee_{n}", (s * .086, .145, -.285)), f"heel_{n}": (f"hock_{n}", (s * .088, .028, -.255)),
    })
P = {k: np.array(v[1], float) for k, v in J.items()}
NAMES = list(J)


def cone(p, a, b, ra, rb):
    """distance to a round cone from a (radius ra) to b (rb)"""
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    q = p - (a + t[..., None] * ab)
    return np.sqrt((q * q).sum(-1)) - (ra + (rb - ra) * t)


def egg(p, c, r):
    q = (p - c) / r
    k = np.sqrt((q * q).sum(-1))
    return (k - 1) * min(r)


def join(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def v(*a):
    return np.array(a, float)


def pieces():
    """(bone, distance function, how softly it joins)"""
    o = []
    add = lambda bone, f, k=.045: o.append((bone, f, k))
    add("pelvis", lambda p: egg(p, v(0, .455, -.235), (.092, .100, .125)))
    add("spine", lambda p: cone(p, v(0, .462, -.17), v(0, .452, .04), .088, .104), .06)
    add("chest", lambda p: egg(p, v(0, .425, .105), (.104, .138, .155)), .06)
    add("chest", lambda p: egg(p, v(0, .395, .195), (.066, .092, .070)), .05)                 # the breast
    add("neck", lambda p: cone(p, v(0, .490, .165), v(0, .645, .290), .086, .060), .05)
    add("neck", lambda p: cone(p, v(0, .440, .205), v(0, .590, .295), .060, .046), .05)       # the ruff under it
    add("head", lambda p: egg(p, v(0, .682, .322), (.073, .064, .078)), .03)
    add("head", lambda p: egg(p, v(0, .706, .352), (.052, .032, .044)), .02)                  # brow
    add("head", lambda p: cone(p, v(0, .655, .372), v(0, .638, .466), .048, .029), .022)      # muzzle
    add("head", lambda p: cone(p, v(0, .628, .365), v(0, .614, .446), .035, .018), .016)      # jaw
    for s in (-1, 1):
        add("head", lambda p, s=s: egg(p, v(s * .020, .636, .443), (.021, .023, .035)), .012)     # the lips
        add("head", lambda p, s=s: egg(p, v(s * .040, .660, .350), (.030, .034, .040)), .02)      # cheeks
        n = "l" if s > 0 else "r"
        a, b = P[f"ear_{n}"], P[f"eartip_{n}"]

        def ear(p, a=a, b=b, s=s):
            m = (a + b) / 2 + v(s * .012, .010, .004)
            x = (b - a) / np.linalg.norm(b - a)
            z = np.cross(x, v(0, 0, 1)) * -s; z /= np.linalg.norm(z)           # outwards, on both sides
            y = np.cross(z, x)
            q = np.stack([(p - m) @ x, (p - m) @ y, (p - m) @ z], -1)
            q[..., 2] += 8.0 * (q[..., 0] ** 2)                                                # it folds over
            return egg(q, v(0, 0, 0), (.060, .038, .0095))
        add(f"ear_{n}", ear, .012)
        add(f"shoulder_{n}", lambda p, n=n, s=s: egg(p, P[f"shoulder_{n}"] + v(-s * .006, .002, -.006), (.046, .092, .066)), .045)
        add(f"shoulder_{n}", lambda p, n=n: cone(p, P[f"shoulder_{n}"], P[f"elbow_{n}"], .054, .036), .035)
        add(f"elbow_{n}", lambda p, n=n: cone(p, P[f"elbow_{n}"], P[f"wrist_{n}"], .034, .0215), .022)
        add(f"wrist_{n}", lambda p, n=n: cone(p, P[f"wrist_{n}"], P[f"toe_{n}"] + v(0, .012, -.012), .0225, .021), .018)
        add(f"wrist_{n}", lambda p, n=n: egg(p, P[f"toe_{n}"] + v(0, -.003, .010), (.030, .023, .042)), .014)
        add(f"hip_{n}", lambda p, n=n, s=s: egg(p, P[f"hip_{n}"] + v(s * .006, -.050, .018), (.050, .112, .088)), .045)
        add(f"hip_{n}", lambda p, n=n: cone(p, P[f"hip_{n}"] + v(0, -.05, .02), P[f"knee_{n}"], .066, .040), .035)
        add(f"knee_{n}", lambda p, n=n: cone(p, P[f"knee_{n}"], P[f"hock_{n}"], .040, .0205), .024)
        add(f"hock_{n}", lambda p, n=n: cone(p, P[f"hock_{n}"], P[f"heel_{n}"] + v(0, .012, -.008), .0215, .0195), .016)
        add(f"hock_{n}", lambda p, n=n: egg(p, P[f"heel_{n}"] + v(0, -.004, .014), (.029, .022, .042)), .014)
        for toe in (-1, 0, 1):                                                                # toes
            add(f"wrist_{n}", lambda p, n=n, t=toe: egg(p, P[f"toe_{n}"] + v(t * .0165, -.008, .042 - abs(t) * .006), (.0100, .0135, .017)), .005)
            add(f"hock_{n}", lambda p, n=n, t=toe: egg(p, P[f"heel_{n}"] + v(t * .0160, -.009, .046 - abs(t) * .006), (.0098, .0130, .017)), .005)
    add("tail1", lambda p: cone(p, v(0, .500, -.30), P["tail2"], .038, .034), .03)
    add("tail2", lambda p: cone(p, P["tail2"], P["tail3"], .036, .038), .02)
    add("tail3", lambda p: cone(p, P["tail3"], P["tail4"], .038, .026), .02)
    add("tail4", lambda p: cone(p, P["tail4"], P["tail4"] + v(0, .045, -.022), .026, .008), .02)
    return o


def noise(shape, seed, sm):
    r = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    r = gaussian_filter(r, sm, mode="wrap")
    return r / r.std()


def strands(p, n_dir):
    """a strand pattern that runs back and down the coat: noise stretched along the way the hair lies"""
    vol = strands.vol
    flow = np.stack([np.sign(p[:, 0]) * .15, np.full(len(p), -.55), np.full(len(p), -.80)], -1)
    low = p[:, 1] < .30
    flow[low] = (0, -1, -.12)
    headish = p[:, 2] > .30
    flow[headish] = (0, .25, -1)
    flow /= np.linalg.norm(flow, axis=1, keepdims=True)
    out = np.zeros(len(p), np.float32)
    for t in np.linspace(-.011, .011, 9):                       # smear it along the hair
        q = (p + flow * t) * 260.0
        out += map_coordinates(vol, q.T % vol.shape[0], order=1, mode="wrap")
    return out / out.std()


strands.vol = noise((96, 96, 96), 7, .8)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    h = float(sys.argv[2]) / 1000 if len(sys.argv) > 2 else .0048
    lo, hi = v(-.16, -.006, -.66), v(.16, .79, .56)
    ax = [np.arange(lo[i], hi[i], h) for i in range(3)]
    g = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    ps = pieces()
    d = None
    for bone, f, k in ps:
        e = f(g)
        d = e if d is None else join(d, e, k)
    print("field", d.shape)
    V, F, N, _ = marching_cubes(d.astype(np.float32), 0, spacing=(h, h, h))
    V += lo
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    if ((V[F[:, 1]] - V[F[:, 0]])[0:1] is not None):
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if (fn * V[F].mean(1)).sum() < 0:                         # outwards, for a body about its own middle
            F = F[:, ::-1]
    c = V[F].mean(1)
    outw = np.einsum("ij,ij->i", np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), N[F[:, 0]])
    if outw.sum() < 0:
        N = -N
    eyes = []                                                     # just proud of her face, wherever that is
    for s_ in (-1, 1):
        line = v(s_ * .036, .692, .34) + np.linspace(0, .09, 200)[:, None] * v(s_ * .18, 0, 1)
        f = None
        for bone, fn_, k in ps:
            if bone == "head":
                e = fn_(line); f = e if f is None else join(f, e, k)
        eyes.append(line[np.argmax(f > 0)] - v(s_ * .0015, 0, .0070))
    # ── the coat ──
    s = strands(V, N)
    ears = np.zeros(len(V))
    muzzle = np.exp(-(np.linalg.norm((V - v(0, .630, .455)) / v(.05, .045, .075), axis=1)) ** 2)
    paws = np.clip((.11 - V[:, 1]) / .07, 0, 1)
    smooth = np.clip(1 - 1.3 * muzzle - .7 * paws, .12, 1)
    body = np.clip(1 - np.abs(V[:, 0]) * 0, 0, 1)
    long_ = .45 + .9 * np.exp(-((V[:, 2] - .20) / .10) ** 2) * (V[:, 1] > .30) + 1.2 * (V[:, 2] < -.34) + .5 * np.exp(-((V[:, 2] + .27) / .07) ** 2) * (V[:, 1] > .24)
    V2 = V + N * (s * .0017 * smooth * long_ * body)[:, None] + v(0, -1, -.6) * (np.clip(s, 0, 3) * .0012 * smooth * long_)[:, None]
    # colours, linear-ish sRGB values
    sand, dark, cream, grey = v(.69, .52, .35), v(.30, .205, .145), v(.90, .82, .69), v(.72, .69, .64)
    up = np.clip((V[:, 1] - .44) / .09 + N[:, 1] * .45, 0, 1)
    back = up * (V[:, 2] < .26) * np.clip((.27 - V[:, 2]) / .08, 0, 1)
    belly = np.clip((.40 - V[:, 1]) / .10, 0, 1) * (V[:, 2] > -.20) * (V[:, 2] < .30) * (np.abs(V[:, 0]) < .075) * (V[:, 1] > .25)
    breast = np.exp(-((V[:, 2] - .25) / .085) ** 2) * np.exp(-((V[:, 1] - .42) / .14) ** 2) * np.clip(N[:, 2] + .25, 0, 1)
    blaze = np.exp(-(V[:, 0] / .012) ** 2) * (V[:, 2] > .33) * (V[:, 1] > .655)
    wob = noise((64, 64, 64), 3, 3.0)
    w = map_coordinates(wob, (V * 60 % 64).T, order=1, mode="wrap")
    C = np.repeat(sand[None], len(V), 0)
    mix = lambda C, c, t: C + (c - C) * np.clip(t, 0, 1)[:, None]
    C = mix(C, dark, back * (.72 + .22 * w))
    C = mix(C, cream, np.maximum(belly, breast * 1.15) * (.9 + .15 * w))
    C = mix(C, cream, paws * 1.1 * (np.abs(V[:, 2] + .05) < .6))
    C = mix(C, cream, blaze * .8)
    C = mix(C, grey, muzzle * 1.15 * (V[:, 2] > .39))                                       # she isn't young
    tail_tip = np.clip((V[:, 1] - .575) / .04, 0, 1) * (V[:, 2] < -.45)
    C = mix(C, cream, tail_tip)
    for s_ in (-1, 1):
        n = "l" if s_ > 0 else "r"
        e = np.linalg.norm((V - (P[f"ear_{n}"] + P[f"eartip_{n}"]) / 2) / v(.055, .055, .045), axis=1)
        C = mix(C, dark, np.clip(1.55 - e, 0, 1) * (np.abs(V[:, 0]) > .048))
        C = mix(C, v(.10, .065, .05), np.clip(1.5 - np.linalg.norm((V - eyes[(s_ + 1) // 2]) / v(.0165, .0135, .016), axis=1), 0, 1) * .8)      # the rims of her eyes
    C = mix(C, v(.10, .07, .06), np.clip(1.6 - np.linalg.norm((V - v(0, .619, .440)) / v(.030, .0035, .045), axis=1), 0, 1) * .8 * (V[:, 2] > .40))      # the line of her mouth
    C *= (1 + .085 * s * np.clip(smooth + .1, 0, 1))[:, None]
    C *= (.80 + .20 * np.clip(.5 + .5 * N[:, 1] + .3, 0, 1))[:, None]                       # a little dark underneath
    nose = np.clip(1.5 - np.linalg.norm((V - v(0, .650, .490)) / v(.016, .013, .014), axis=1), 0, 1)
    C = mix(C, v(.055, .045, .045), nose * 2)
    # ── who each point goes with ──
    bones = [n for n in NAMES]
    D = np.full((len(V), len(bones)), 9.0)
    for bone, f, k in ps:
        i = bones.index(bone)
        D[:, i] = np.minimum(D[:, i], f(V))
    W = np.exp(-np.clip(D + .0, -.05, 9) / .016)
    # nothing of the left goes with the right
    for i, n in enumerate(bones):
        if n.endswith("_l"):
            W[:, i] *= np.clip(.5 + V[:, 0] / .03, 0, 1)
        if n.endswith("_r"):
            W[:, i] *= np.clip(.5 - V[:, 0] / .03, 0, 1)
    W = W / W.sum(1, keepdims=True)
    adj = F
    for _ in range(14):                                          # soft where two bones meet
        S, cnt = np.zeros_like(W), np.zeros(len(V))
        for a, b in ((0, 1), (1, 2), (2, 0)):
            np.add.at(S, adj[:, a], W[adj[:, b]]); np.add.at(cnt, adj[:, a], 1)
        W = .5 * W + .5 * S / np.maximum(cnt, 1)[:, None]
    top = np.argsort(-W, 1)[:, :4]
    wt = np.take_along_axis(W, top, 1)
    wt /= wt.sum(1, keepdims=True)
    # ── her eyes and nose, their own small shells ──
    parts = [(V2, N, C, F, top, wt)]

    def ball(c, r, col, bone, squash=(1, 1, 1), n=12):
        a = np.linspace(0, np.pi, n); b = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False)
        A, B = np.meshgrid(a, b, indexing="ij")
        q = np.stack([np.sin(A) * np.cos(B), np.cos(A), np.sin(A) * np.sin(B)], -1).reshape(-1, 3)
        f = []
        for i in range(n - 1):
            for j in range(2 * n):
                k, l = i * 2 * n + j, i * 2 * n + (j + 1) % (2 * n)
                f += [(k, l, k + 2 * n), (l, l + 2 * n, k + 2 * n)]
        cc = np.repeat(np.array(col, float)[None], len(q), 0) if not callable(col) else col(q)
        ww = np.zeros((len(q), 4)); ww[:, 0] = 1
        jj = np.zeros((len(q), 4), int); jj[:, 0] = bones.index(bone)
        return (c + q * r * np.array(squash), q, cc, np.array(f), jj, ww)

    def eye(q):
        toward = q @ (v(0, .05, 1) / np.linalg.norm(v(0, .05, 1)))
        c = np.repeat(v(.20, .10, .045)[None], len(q), 0)                                    # brown
        c[toward > .90] = (.02, .015, .015)
        c[toward < .45] = (.09, .06, .05)
        glint = q @ (v(-.30, .52, .80) / np.linalg.norm(v(-.30, .52, .80)))
        c[glint > .965] = (.95, .90, .80)
        return c
    for c in eyes:
        parts.append(ball(c, .0135, eye, "head", n=20))
    parts.append(ball(v(0, .6500, .4890), .0118, (.045, .038, .040), "head", (1.12, .84, .80)))
    write(out, parts, bones)


def write(path, parts, bones):
    V = np.concatenate([p[0] for p in parts]).astype("<f4")
    N = np.concatenate([p[1] for p in parts]).astype("<f4")
    C = np.clip(np.concatenate([p[2] for p in parts]), 0, 1)
    C = np.where(C <= .04045, C / 12.92, ((C + .055) / 1.055) ** 2.4)                        # glTF's colours are linear
    C = np.concatenate([C, np.ones((len(C), 1))], 1)
    C = np.round(C * 65535).astype("<u2")
    Jn = np.concatenate([p[4] for p in parts]).astype("u1")
    W = np.concatenate([p[5] for p in parts]).astype("<f4")
    F, at = [], 0
    for p in parts:
        F.append(p[3] + at); at += len(p[0])
    F = np.concatenate(F).astype("<u4").reshape(-1)
    ibm = np.repeat(np.eye(4)[None], len(bones), 0)
    for i, n in enumerate(bones):
        ibm[i, 3, :3] = -P[n]
    blobs = [V, N, C, Jn, W, F, ibm.astype("<f4")]
    fmt = [(5126, "VEC3"), (5126, "VEC3"), (5123, "VEC4"), (5121, "VEC4"), (5126, "VEC4"), (5125, "SCALAR"), (5126, "MAT4")]
    buf, views, acc = b"", [], []
    for i, (b, (ct, ty)) in enumerate(zip(blobs, fmt)):
        raw = b.tobytes()
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(raw), **({"target": 34963 if i == 5 else 34962} if i < 6 else {})})
        a = {"bufferView": i, "componentType": ct, "count": len(b), "type": ty}
        if i == 0:
            a["min"], a["max"] = V.min(0).tolist(), V.max(0).tolist()
        if i == 2:
            a["normalized"] = True
        acc.append(a)
        buf += raw + b"\0" * (-len(raw) % 4)
    nodes = [{"name": "Faith", "children": [1, 2]}, {"name": "coat", "mesh": 0, "skin": 0}]
    at = {n: i + 2 for i, n in enumerate(bones)}
    for n in bones:
        par = J[n][0]
        nodes.append({"name": n, "translation": (P[n] - (P[par] if par else 0)).tolist()})
        kids = [at[m] for m in bones if J[m][0] == n]
        if kids:
            nodes[-1]["children"] = kids
    g = {"asset": {"version": "2.0", "generator": "build_faith.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": nodes,
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, "JOINTS_0": 3, "WEIGHTS_0": 4}, "indices": 5, "material": 0}]}],
         "materials": [{"name": "coat", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1}}],
         "skins": [{"joints": [at[n] for n in bones], "inverseBindMatrices": 6, "skeleton": 2}],
         "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(buf), b"BIN\0") + buf)
    print(path, len(V), "points", len(F) // 3, "faces", path.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
