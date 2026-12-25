#!/usr/bin/env python3
"""image_to_splat.py — one painted background in, one small 3D splat scene out.

DRAFT 1 (2026-12-23). A homemade stand-in for World Labs' Martel, which is a
research post with nothing to download: picture -> depth -> layout -> Gaussian
splats (and, from the same points, voxels). Draft 2 targets: full objects
behind the near ones (the hidden layer is a soft fill now), more than one
picture per place, relightable colour.

What it does
  1. depth from the picture (Depth Anything V2 Small, Apache-2.0, ONNX)
  2. metres: the floor is a plane, so the horizon row and the eye height give
     the real scale of everything standing on it
  3. torn edges: a pixel half way between a lamp post and the house behind it
     belongs to one or the other, never to the air between
  4. a second layer BEHIND the near things (depth and colour filled in from
     what surrounds them), so a camera move uncovers something
  5. a quadtree: flat paint becomes big splats, detail becomes small ones
  6. far-to-near order baked for the picture's own viewpoint. A VN camera
     drifts, it does not walk: nothing is sorted at run time.

Output (<out>.splat.bin, little-endian): "MMSP", u32 version, u32 splats,
u32 voxels, f32 fov_y_deg, f32 aspect, f32 eye height; then, gzipped, per splat 16 f32
and per voxel 16 f32 — Godot's own MultiMesh buffer layout (3x4 transform,
colour), so the game hands it straight to the renderer. SplatScene.gd reads it.
<out>.ply (--ply) is the standard 3DGS layout for any splat viewer.

  pip install numpy opencv-python-headless onnxruntime
  python3 godot/tools/splat/image_to_splat.py --image godot/assets/backgrounds/X.jpg \
      --model depth_anything_v2_vits_dynamic.onnx --out godot/assets/3d/splats/X \
      --floor 700 1000 --horizon 500
"""
import argparse, gzip, struct
import numpy as np, cv2


def depth_map(rgb, model, short=756):
    import onnxruntime as ort
    h, w = rgb.shape[:2]
    hh, ww = short, int(round(short * w / h / 14)) * 14
    s = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
    name = s.get_inputs()[0].name

    def run(x):
        y = cv2.resize(x, (ww, hh), interpolation=cv2.INTER_AREA)
        y = (y - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        r = s.run(None, {name: y.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
        return cv2.resize(r, (w, h), interpolation=cv2.INTER_LINEAR)
    return (run(rgb) + run(rgb[:, ::-1])[:, ::-1]) / 2


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def tear_edges(inv, rgb, r=3, ratio=1.12):
    """no half-way depths: snap each edge pixel to the near or the far side,
    whichever side's colour it wears"""
    lo, hi = cv2.erode(inv, disk(r)), cv2.dilate(inv, disk(r))
    edge = hi > lo * ratio
    out = np.where(hi - inv < inv - lo, hi, lo)
    return np.where(edge, out, inv).astype(np.float32), edge


def diffuse(img, mask, levels=8):
    """push-pull: fill `mask` from what surrounds it"""
    m = (~mask).astype(np.float32)
    x = img.astype(np.float32) * (m[..., None] if img.ndim == 3 else m)
    pyr = [(x, m)]
    for _ in range(levels):
        x, m = cv2.pyrDown(x), cv2.pyrDown(m)
        pyr.append((x, m))
    fill = None
    for x, m in reversed(pyr):
        mm = m[..., None] if x.ndim == 3 else m
        here = x / np.maximum(mm, 1e-4)
        if fill is None:
            fill = here
        else:
            up = cv2.resize(fill, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR)
            a = np.clip(mm * 4, 0, 1)
            fill = here * a + up * (1 - a)
    keep = mask[..., None] if img.ndim == 3 else mask
    return np.where(keep, fill, img).astype(np.float32)


def paint_behind(rgb, mask):
    """colour for the hidden layer: carry the edges around the hole inward
    (Telea) at half size, soft enough to stay a background"""
    h, w = mask.shape
    small = cv2.resize((rgb * 255).astype(np.uint8), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    m = cv2.dilate(cv2.resize(mask.astype(np.uint8), (w // 2, h // 2), interpolation=cv2.INTER_NEAREST), disk(1))
    f = cv2.resize(cv2.inpaint(small, m, 6, cv2.INPAINT_TELEA), (w, h), interpolation=cv2.INTER_LINEAR)
    return np.where(mask[..., None], f.astype(np.float32) / 255, rgb).astype(np.float32)


class Cam:
    def __init__(s, w, h, fov_x):
        s.w, s.h = w, h
        s.f = w / 2 / np.tan(np.radians(fov_x) / 2)
        s.cx, s.cy = w / 2, h / 2

    def pad(s, n):
        """the picture mirrored past its own frame, for the camera to lean into"""
        s.w, s.h, s.cx, s.cy = s.w + 2 * n, s.h + 2 * n, s.cx + n, s.cy + n

    def lift(s, x, y, z):
        """picture + metres -> Godot axes (X right, Y up, -Z into the picture)"""
        return np.stack([(x - s.cx) / s.f * z, -(y - s.cy) / s.f * z, -z], -1)


def quadtree(rgb, inv, mask, col_tol, dep_tol, top=16):
    """leaves (x, y, size) covering mask"""
    h, w = inv.shape
    lum = cv2.GaussianBlur(rgb, (0, 0), 0.6)
    size = np.full((h, w), 1, np.int32)
    H, W = h // top * top, w // top * top
    done = np.zeros((h, w), bool)
    leaves = []
    s = top
    while s >= 2:
        hh, ww = h // s, w // s
        c = lum[:hh * s, :ww * s].reshape(hh, s, ww, s, 3)
        d = inv[:hh * s, :ww * s].reshape(hh, s, ww, s)
        m = mask[:hh * s, :ww * s].reshape(hh, s, ww, s)
        dn = done[:hh * s, :ww * s].reshape(hh, s, ww, s)
        # the eye sees a smaller step in the dark
        ok = ((c.max((1, 3)) - c.min((1, 3))).max(-1) < col_tol * np.clip(0.3 + 1.4 * c.mean((1, 3, 4)), 0.3, 1.0))
        ok &= (d.max((1, 3)) / np.maximum(d.min((1, 3)), 1e-6) < 1 + dep_tol)
        ok &= m.all((1, 3)) & ~dn.any((1, 3))
        yy, xx = np.nonzero(ok)
        leaves.append(np.stack([xx * s + s / 2, yy * s + s / 2, np.full(len(xx), s)], -1))
        done[:hh * s, :ww * s] |= np.repeat(np.repeat(ok, s, 0), s, 1)
        s //= 2
    yy, xx = np.nonzero(mask & ~done)
    leaves.append(np.stack([xx + .5, yy + .5, np.ones(len(xx))], -1))
    return np.concatenate(leaves).astype(np.float32)


def splats_from(cam, rgb, inv, mask, col_tol, dep_tol, cover, opacity):
    L = quadtree(rgb, inv, mask, col_tol, dep_tol)
    x, y, s = L.T
    xi, yi = np.clip(x.astype(int), 0, cam.w - 1), np.clip(y.astype(int), 0, cam.h - 1)
    # colour and depth of the leaf: its own box average
    col = np.zeros((len(L), 3), np.float32)
    iv = np.zeros(len(L), np.float32)
    for k in np.unique(s).astype(int):
        i = s == k
        if k == 1:
            col[i], iv[i] = rgb[yi[i], xi[i]], inv[yi[i], xi[i]]
        else:
            a = (k - 1) // 2
            col[i] = cv2.boxFilter(rgb, -1, (k, k), anchor=(k // 2, k // 2))[yi[i], xi[i]]
            iv[i] = cv2.boxFilter(inv, -1, (k, k), anchor=(k // 2, k // 2))[yi[i], xi[i]]
    z = 1 / iv
    p = cam.lift(x, y, z)
    # the surface under the leaf: slopes of inverse depth, measured well
    # inside one side of any edge
    sm = cv2.GaussianBlur(inv, (0, 0), 2.0)
    gx = cv2.Sobel(sm, cv2.CV_32F, 1, 0, scale=1 / 8)[yi, xi]
    gy = cv2.Sobel(sm, cv2.CV_32F, 0, 1, scale=1 / 8)[yi, xi]
    lim = 0.012 * iv                    # a slope steeper than this is an edge, not a wall
    ok = (np.abs(gx) < lim) & (np.abs(gy) < lim)
    gx, gy = np.where(ok, gx, 0), np.where(ok, gy, 0)
    dzdx, dzdy = -gx * z * z, -gy * z * z
    # tangents: how the point moves for one picture pixel right / down
    u = np.stack([z / cam.f + (x - cam.cx) / cam.f * dzdx, -(y - cam.cy) / cam.f * dzdx, -dzdx], -1)
    v = np.stack([(x - cam.cx) / cam.f * dzdy, -z / cam.f - (y - cam.cy) / cam.f * dzdy, -dzdy], -1)
    sig = (s * np.where(s >= 4, cover * 1.15, cover))[:, None]
    u, v = u * sig, v * sig
    n = np.cross(u, v)
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    n *= (z / cam.f * s * 0.08)[:, None]
    return dict(p=p, u=u, v=v, n=n, c=np.concatenate([col, np.full((len(L), 1), opacity, np.float32)], 1), z=z)


def voxels_from(cam, layers, px):
    """axis-aligned cubes, their size doubling with distance so each is about
    `px` picture pixels wide: a voxel world with its own level of detail"""
    P, C, Z = [], [], []
    for rgb, inv, mask in layers:
        yy, xx = np.nonzero(mask)
        z = 1 / inv[yy, xx]
        P.append(cam.lift(xx + .5, yy + .5, z)); C.append(rgb[yy, xx]); Z.append(z)
        # stand between two rows of a receding floor: fill the step in depth
        nxt = np.minimum(yy + 1, cam.h - 1)
        z2 = 1 / inv[nxt, xx]
        near = np.abs(z2 - z) < 0.06 * z
        for t in (0.33, 0.66):
            zz = z + (z2 - z) * t
            P.append(cam.lift(xx + .5, yy + .5 + t, zz)[near]); C.append(rgb[yy, xx][near]); Z.append(zz[near])
    P, C, Z = np.concatenate(P), np.concatenate(C), np.concatenate(Z)
    size = 2.0 ** np.round(np.log2(Z * px / cam.f))
    key = np.concatenate([np.floor(P / size[:, None]), np.log2(size)[:, None]], 1).astype(np.int32)
    k = np.ascontiguousarray(key).view([('', key.dtype)] * 4).ravel()
    _, first, idx, cnt = np.unique(k, return_index=True, return_inverse=True, return_counts=True)
    col = np.stack([np.bincount(idx, C[:, i]) for i in range(3)], -1) / cnt[:, None]
    # a cube walled in on all six sides is never seen
    K = key[first]
    have = set(map(tuple, K.tolist()))
    seen = np.array([not all((a + i, b + j, c + l, s) in have for i, j, l in
                             ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                     for a, b, c, s in K.tolist()])
    first, col = first[seen], col[seen]
    sz = size[first]
    return (np.floor(P[first] / sz[:, None]) + .5) * sz[:, None], sz, col.astype(np.float32)


def buf(p, ax, ay, az, c):
    """Godot MultiMesh TRANSFORM_3D + colour: rows of the 3x4, then rgba"""
    o = np.zeros((len(p), 16), np.float32)
    for r in range(3):
        o[:, r * 4 + 0], o[:, r * 4 + 1], o[:, r * 4 + 2], o[:, r * 4 + 3] = ax[:, r], ay[:, r], az[:, r], p[:, r]
    o[:, 12:16] = c
    return o


def trim(b):
    """round away the bits nobody can see, so the file packs small:
    15 of a position's 23, 7 of an axis's, 8 of a colour's"""
    q = b.astype('<f4').copy().view('<u4')
    for col, keep in ((slice(0, 16), 7), ([3, 7, 11], 15), (slice(12, 16), 8)):
        d = 23 - keep
        q[:, col] = (q[:, col] + (1 << (d - 1))) & ~np.uint32((1 << d) - 1)
    return q


def write_ply(path, S):
    n = len(S['p'])
    q, sc = np.zeros((n, 4), np.float32), np.zeros((n, 3), np.float32)
    ax = [S['u'], S['v'] - S['u'] * ((S['u'] * S['v']).sum(1) / (S['u'] ** 2).sum(1))[:, None], S['n']]
    R = np.stack([a / np.linalg.norm(a, axis=1, keepdims=True) for a in ax], -1)
    R[np.linalg.det(R) < 0, :, 2] *= -1
    for i, a in enumerate(ax):
        sc[:, i] = np.log(np.linalg.norm(a, axis=1))
    w = np.sqrt(np.maximum(0, 1 + R[:, 0, 0] + R[:, 1, 1] + R[:, 2, 2])) / 2
    xq = np.sqrt(np.maximum(0, 1 + R[:, 0, 0] - R[:, 1, 1] - R[:, 2, 2])) / 2 * np.where(R[:, 2, 1] < R[:, 1, 2], -1, 1)
    yq = np.sqrt(np.maximum(0, 1 - R[:, 0, 0] + R[:, 1, 1] - R[:, 2, 2])) / 2 * np.where(R[:, 0, 2] < R[:, 2, 0], -1, 1)
    zq = np.sqrt(np.maximum(0, 1 - R[:, 0, 0] - R[:, 1, 1] + R[:, 2, 2])) / 2 * np.where(R[:, 1, 0] < R[:, 0, 1], -1, 1)
    q[:] = np.stack([w, xq, yq, zq], -1)
    a = S['c'][:, 3]
    out = np.concatenate([S['p'], np.zeros((n, 3)), (S['c'][:, :3] - .5) / 0.28209479,
                          np.log(a / (1 - a))[:, None], sc, q], 1).astype('<f4')
    names = "x y z nx ny nz f_dc_0 f_dc_1 f_dc_2 opacity scale_0 scale_1 scale_2 rot_0 rot_1 rot_2 rot_3".split()
    with open(path, 'wb') as f:
        f.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\n" % n
                 + "".join("property float %s\n" % k for k in names) + "end_header\n").encode())
        f.write(out.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--image', required=True)
    ap.add_argument('--model', help='Depth Anything V2 ONNX (dynamic size)')
    ap.add_argument('--depth', help='a saved depth .npy instead of --model')
    ap.add_argument('--out', required=True)
    ap.add_argument('--fov', type=float, default=62.0, help='horizontal, degrees')
    ap.add_argument('--eye', type=float, default=1.6, help='eye height over the floor, metres')
    ap.add_argument('--horizon', type=float, required=True, help='picture row of the horizon')
    ap.add_argument('--floor', type=int, nargs=2, required=True, metavar=('X0', 'X1'),
                    help='columns where the bottom of the picture is bare floor')
    ap.add_argument('--floor-top', type=int, default=0, help='first row that is floor in those columns')
    ap.add_argument('--far', type=float, default=140.0)
    ap.add_argument('--behind', type=int, default=44, help='px: how far the hidden layer reaches behind near things')
    ap.add_argument('--pad', type=int, default=72, help='px mirrored past the frame')
    ap.add_argument('--col-tol', type=float, default=0.085)
    ap.add_argument('--dep-tol', type=float, default=0.05)
    ap.add_argument('--voxel-px', type=float, default=9.0)
    ap.add_argument('--width', type=int, default=0, help='work at this picture width (horizon and floor stay in picture pixels)')
    ap.add_argument('--no-voxels', action='store_true')
    ap.add_argument('--ply', action='store_true')
    a = ap.parse_args()

    rgb = cv2.cvtColor(cv2.imread(a.image), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    h, w = rgb.shape[:2]
    d = np.load(a.depth) if a.depth else depth_map(rgb, a.model)
    if a.width:
        k = a.width / w; w, h = a.width, int(round(h * k))
        rgb, d = (cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA) for q in (rgb, d))
        a.horizon, a.floor, a.floor_top = a.horizon * k, [int(q * k) for q in a.floor], int(a.floor_top * k)
        a.pad, a.behind = int(a.pad * k), int(a.behind * k)
    cam = Cam(w, h, a.fov)

    # metres: on the floor 1/z = (row - horizon) / (f * eye)
    top = a.floor_top or int(a.horizon + (h - a.horizon) * 0.35)
    rows = np.arange(top, h - 4)
    dm = np.median(d[top:h - 4, a.floor[0]:a.floor[1]], 1)
    want = (rows - a.horizon) / (cam.f * a.eye)
    k, b = np.polyfit(dm, want, 1)
    print("floor fit: worst row off by %.0f%%" % (100 * np.max(np.abs(k * dm + b - want) / want)))
    # the network's zero is the sky; keep it there and bend the fit to pass
    inv = np.maximum(k * d + max(b, 0) * np.clip(d / np.percentile(d, 40), 0, 1), 1 / a.far).astype(np.float32)
    inv, edge = tear_edges(inv, rgb)
    print("depth %.1f .. %.1f m" % (1 / inv.max(), 1 / inv.min()))

    pw = lambda x: cv2.copyMakeBorder(x, a.pad, a.pad, a.pad, a.pad, cv2.BORDER_REFLECT_101)
    rgb, inv = pw(rgb), pw(inv)
    fov_y = np.degrees(2 * np.arctan(h / 2 / cam.f)); aspect = w / h
    cam.pad(a.pad); h, w = inv.shape

    # the hidden layer
    r = a.behind
    back = cv2.erode(inv, disk(r))
    hid = inv > back * 1.18
    hid_c = cv2.dilate(hid.astype(np.uint8), disk(9)) > 0     # keep near colours out of the fill
    b_inv = np.minimum(diffuse(inv, hid_c), inv * 0.97)
    b_rgb = paint_behind(rgb, hid_c)
    front = splats_from(cam, rgb, inv, np.ones((h, w), bool), a.col_tol, a.dep_tol, 0.62, 0.985)
    rear = splats_from(cam, b_rgb, b_inv, hid, a.col_tol * 1.6, a.dep_tol * 1.6, 0.75, 0.97)
    S = {q: np.concatenate([rear[q], front[q]]) for q in front}
    o = np.argsort(-S['z'], kind='stable')
    S = {q: x[o] for q, x in S.items()}
    vp, vs, vc = (np.zeros((0, 3), np.float32), np.zeros(0, np.float32), np.zeros((0, 3), np.float32)) if a.no_voxels else voxels_from(cam, [(rgb, inv, np.ones((h, w), bool)), (b_rgb, b_inv, hid)], a.voxel_px)

    sb = buf(S['p'], S['u'], S['v'], S['n'], S['c'])
    e = np.zeros((len(vp), 3), np.float32)
    ex, ey, ez = e.copy(), e.copy(), e.copy()
    ex[:, 0] = ey[:, 1] = ez[:, 2] = vs
    vb = buf(vp, ex, ey, ez, np.concatenate([vc, np.ones((len(vc), 1), np.float32)], 1))
    with open(a.out + '.splat.bin', 'wb') as f:
        f.write(b'MMSP' + struct.pack('<III', 1, len(sb), len(vb)) + struct.pack('<fff', fov_y, aspect, a.eye))
        z = gzip.compress(trim(sb).tobytes() + trim(vb).tobytes(), 9, mtime=0)
        f.write(z)
    print("%d splats (%d behind), %d voxels, %.1f MB on disk, %.1f MB on the GPU"
          % (len(sb), len(rear['p']), len(vb), len(z) / 1e6, sb.nbytes / 1e6))
    if a.ply:
        write_ply(a.out + '.ply', S)


if __name__ == '__main__':
    main()
