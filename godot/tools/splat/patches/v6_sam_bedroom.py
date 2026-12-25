"""v6_sam_bedroom — palms out of the window and out of the pictures (draft 2, 2026-12-25). The room's set was built again round these paintings the same
night (plan "once", fixes/v6_sam_bedroom.json): the river poster by the side door, three photos under it, the small cork board over the bed. So nothing
is moved here: the palms in them become live oaks."""
from touch import *
OF = {0: 'a86496f70b98a227c9deb0f722f5d815', 1: '4bfbac505f5af89be3b87c6ce996a3b5', 2: '66e279e85060e1a423a1ac29761a2c35', 3: 'fa9c6c492271b7cd384b18a046339c2d',
      4: '2afc29b6a592978905cd926df6aa5238', 5: '418518b483621903b11c8a9e31a4b5ad', 6: '6a102f27cc4a5dc6d5f5dfe01529da39', 7: 'edf6bb353e2cc2f7de013486340b64c7'}




def clone(p, m, dx, dy, soft=1.5, src=None):
    """lay the paint from dx,dy away over m, with a soft rim"""
    s, ok = shifted(p.im if src is None else src, dx, dy); p.put(s, cv2.GaussianBlur((m & ok).astype(np.float32), (0, 0), soft))


# ---- the poster over the bed: the river at sundown. Its three palms become one live oak, in the same place in every angle ----------------------------
FW, FH = 400, 420
def quadM(q, w=FW, h=FH): return cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32), np.array(q, np.float32))
def flat(im, q, w=FW, h=FH): return np.clip(cv2.warpPerspective(im, quadM(q, w, h), (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), 0, 255)
def back(p, F, m, q):
    """lay the flat picture F back on its four corners, only where m"""
    H, W = p.o.shape[:2]; h, w = m.shape; lay, _ = warp_to(F, q, p.o.shape); a = cv2.warpPerspective(m.astype(np.float32), quadM(q, w, h), (W, H), flags=cv2.INTER_LINEAR); p.put(lay, a)
def river(F, edge=8, seed=2, line=None):
    """palms out, oak in, on the straightened poster. edge = width of its white border; line = rows of a stray white line across it"""
    H, W = F.shape[:2]; X = np.arange(W)[None]; Y = np.arange(H)[:, None]; F = F.copy(); M = np.zeros((H, W), np.float32)
    if line:
        y0, y1 = line; q = rect(F, edge, y0, W - edge, y1); F = fill(F, [(q, 0, y1 - y0 + 3)]); n = y1 - y0 + 8
        for x0, x1 in ((0, edge + 7), (W - edge - 9, W)): F[y0 - 6:y1 + 6, x0:x1] = F[y1 + 8:y1 + 20 + y1 - y0, x0:x1]
        M[y0 - 6:y1 + 6] = 1
    L = lum(F); R = poly(F, [(36, 62), (150, 62), (150, 262), (112, 276), (edge, 268), (edge, 138), (30, 130)]); S = cv2.medianBlur(np.clip(L, 0, 255).astype(np.uint8), 91).astype(np.float32)
    dark = cv2.morphologyEx((R & (L < .78 * S)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool); m = dil(dark, 4) & R
    v = ~m & poly(F, [(edge, 20), (190, 20), (190, 262), (112, 262), (edge, 240)]) & (L > .8 * S); S, _ = smooth(F, v, 13); hp = F - cv2.GaussianBlur(F, (0, 0), 9); hp = np.clip(lum(hp), -5, 5)[..., None] * np.array([.85, .9, 1.05], np.float32) * .8
    G = fill(F, [(m & (X < 78), 150, 6), (m & (X >= 78), 110, -4)], block=rect(F, 0, 262, W, H) | rect(F, 0, 0, edge, H), src=hp, tgt=S, lam=.03)
    c, a = fulloak(seed=seed); bank = F[300:345, 15:90].reshape(-1, 3).mean(0); inside = rect(F, edge, 0, W, H).astype(np.float32)
    G, A = place(G, c, a, -64, 112, 268, 190, recol=bank * .62 + 3, contrast=.55, blur=.7, clip=inside)
    B = leafrim((H, W), [(-9, 256), (20, 246), (44, 254), (70, 250), (96, 262), (120, 276), (142, 290), (138, 298), (112, 322), (70, 338), (-9, 340)], seed + 3, leaf=3.2, n=900, spread=6)
    B *= np.clip((340 - Y) / 26., 0, 1) * inside; T, _ = shifted(F, 12, 62); T = T * np.clip(.62 + (Y - 262) / 200., .6, 1)[..., None].astype(np.float32)
    G = over(G, T.astype(np.float32), B)
    return G, np.maximum.reduce([M, m.astype(np.float32), cv2.GaussianBlur((np.maximum(A, B) > .02).astype(np.float32), (0, 0), .8)])


# ---- new pictures: what hung twice, or had a palm in it, gets a subject of its own. Paper white is 235 -------------------------------------------
def paint(a, seed, amp=5., ink=.35):
    """the painting's hand: brushy speckle and darker edges"""
    r = np.random.default_rng(seed); h, w = a.shape[:2]; n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.6, sigmaY=.8); n = n / n.std() * amp
    L = lum(a); e = np.clip(cv2.GaussianBlur(L, (0, 0), 1.8) - L, 0, 40); return np.clip(a * (1 + (n / 70.))[..., None] - ink * e[..., None], 0, 255).astype(np.float32)
def strokes(a, box, n, col, var, size, seed, lean=.25):
    """short upright grass strokes, longer towards the bottom"""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box; b = np.clip(a, 0, 255).astype(np.uint8)
    for y in np.sort(r.uniform(0, 1, n) ** .8):
        x = r.uniform(x0, x1); Y = y0 + y * (y1 - y0); l = size * (.25 + y) * r.uniform(.5, 1.3); c = np.array(col, np.float32) * (1 + r.normal(0, var))
        cv2.line(b, (int(x * 8), int(Y * 8)), (int((x + r.normal(0, lean) * l) * 8), int((Y - l) * 8)), tuple(float(max(0, k)) for k in c), 1, cv2.LINE_AA, 3)
    return b.astype(np.float32)
_art = {}
def moonfield():
    """the big one between the photos: the moon over a pasture and a windmill"""
    if 'm' in _art: return _art['m'].copy()
    im = load('chapter_v6_ch23.jpg'); W, H = 400, 420; k = 2.02
    s = cv2.resize(im[0:132, 1000:1196], (int(196 * k), int(132 * k)), interpolation=cv2.INTER_CUBIC); s = s + .9 * (s - cv2.GaussianBlur(s, (0, 0), 2.2)); a = np.zeros((H, W, 3), np.float32)
    a[:s.shape[0], :s.shape[1]] = s; a[:, s.shape[1]:] = a[:, s.shape[1] - 1:s.shape[1]]; hz = 292; Y = np.arange(H, dtype=np.float32)[:, None]; X = np.arange(W, dtype=np.float32)[None]
    glow = a[215:255].mean((0, 1)); t = np.clip((Y - 215) / 50, 0, 1)[..., None]; low = glow * (1.12 + .18 * np.exp(-((X - 280) / 120.) ** 2) * np.clip((Y - 215) / 75, 0, 1))[..., None]; a = a * (1 - t) + low * t
    r = np.random.default_rng(12); n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 26, sigmaY=4); n /= n.std(); a *= (1 + .07 * np.clip((Y - 190) / 40, 0, 1) * n)[..., None]
    # far trees, then the pasture with the moon on it
    top = hz - 14 - 10 * np.interp(X[0], [0, 60, 120, 170, 230, 300, 350, 400], [1.6, 1.0, .3, .5, .2, .4, 1.3, 1.8]); q = [(-6, hz + 6)] + [(x, float(top[min(int(x), W - 1)]) + r.normal(0, 2.5)) for x in range(0, W + 1, 9)] + [(W + 6, hz + 6)]
    c = leafrim((H, W), q, 5, leaf=2.6, n=1500, spread=4); a = over(a, np.ones_like(a) * np.array([44, 34, 30], np.float32), c)
    g = np.clip((Y - hz) / (H - hz), 0, 1); f = np.array([62, 56, 46], np.float32) * (1.15 - .62 * g)[..., None] * (1 + .75 * np.exp(-((X - 285) / (46 + 70 * g)) ** 2) * (1 - g))[..., None]; m = np.clip((Y - hz) / 2., 0, 1)[..., None]; a = a * (1 - m) + f * m
    a = strokes(a, (0, hz + 4, W, H + 14), 2600, (58, 56, 46), .45, 13, 7); a = strokes(a, (0, hz + 40, W, H + 20), 900, (26, 24, 22), .3, 24, 8)
    # a fence going off, and the windmill
    d = np.zeros((H * 4, W * 4), np.float32); P = lambda x, y: (int(x * 4), int(y * 4)); post = [(392, 392, 60), (330, 360, 42), (286, 339, 31), (254, 325, 23), (231, 315, 17), (214, 308, 13)]
    for x, y, h in post: cv2.line(d, P(x, y), P(x + h * .03, y - h), 1., max(4, int(h * .36)))
    for u in (.35, .8): cv2.polylines(d, [np.array([P(x, y - h * u) for x, y, h in post], np.int32)], False, .8, 3, cv2.LINE_AA)
    cx, cy, by = 98, 128, 322
    for s_ in (-1, -.35, .35, 1): cv2.line(d, P(cx + 4 * s_, cy), P(cx + 27 * s_, by), 1., 8 if abs(s_) == 1 else 4, cv2.LINE_AA)
    lv = [cy + 26 + j * j * 5.2 + j * 17 for j in range(5)] + [by - 2]
    for j, y in enumerate(lv):
        w = 4 + 23 * (y - cy) / (by - cy); cv2.line(d, P(cx - w, y), P(cx + w, y), 1., 5, cv2.LINE_AA)
        if j + 1 < len(lv): w2 = 4 + 23 * (lv[j + 1] - cy) / (by - cy); cv2.line(d, P(cx - w, y), P(cx + w2, lv[j + 1]), .9, 3, cv2.LINE_AA); cv2.line(d, P(cx + w, y), P(cx - w2, lv[j + 1]), .9, 3, cv2.LINE_AA)
    for j in range(18):
        t = 2 * np.pi * (j + .3) / 18; e = np.array([np.cos(t) * .93, np.sin(t)]); v = np.array([-e[1], e[0]]); o = np.array([cx, cy]); cv2.fillPoly(d, [np.array([P(*(o + e * 11 - v * 1.3)), P(*(o + e * 11 + v * 1.3)), P(*(o + e * 37 + v * 4.6)), P(*(o + e * 37 - v * 3.4))], np.int32)], .92)
    cv2.ellipse(d, P(cx, cy), (int(25 * 3.8), 25 * 4), 0, 0, 360, 1., 3, cv2.LINE_AA); cv2.circle(d, P(cx, cy), 16, 1., -1); cv2.fillPoly(d, [np.array([P(cx - 4, cy - 1), P(cx - 46, cy - 5), P(cx - 66, cy - 15), P(cx - 66, cy + 13), P(cx - 46, cy + 4), P(cx - 4, cy + 2)], np.int32)], .95)
    d = cv2.resize(d, (W, H), interpolation=cv2.INTER_AREA); a = over(a, np.ones_like(a) * np.array([30, 23, 21], np.float32), d * .97)
    tuft = leafrim((H, W), [(60, 326), (72, 318), (100, 315), (128, 320), (138, 328)], 9, leaf=2.4, n=260, spread=4); a = over(a, np.ones_like(a) * np.array([34, 31, 27], np.float32), tuft)
    a = grey(a) * .3 + a * .7; _art['m'] = paint(a * np.array([1.08, 1.1, 1.2], np.float32), 21, 4); return _art['m'].copy()
def dock():
    """the photo under it: a marsh with an old dock (from the picture on the wall of chapter 7)"""
    im = load('chapter_v6_ch07.jpg')[62:168, 736:842]; a = cv2.resize(im, (212, 212), interpolation=cv2.INTER_CUBIC); a = a + .8 * (a - cv2.GaussianBlur(a, (0, 0), 2.4)); return paint(np.clip(a * 2.0 * np.array([.92, 1., 1.06], np.float32), 0, 255), 22, 4)


def cut(n, x0, y0, x1, y1, w, h, sharp=.8, white=None):
    """a piece of a title picture, enlarged; white = how bright its paper is there"""
    a = cv2.resize(load(n)[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_CUBIC); a = a + sharp * (a - cv2.GaussianBlur(a, (0, 0), 2.2)); return np.clip(a if white is None else a * 235. / np.array(white, np.float32), 0, 255)
def heron():
    """a print of a heron (from the refrigerator of chapter 3)"""
    return paint(cut('chapter_v6_ch03.jpg', 167, 83, 231, 183, 200, 292, .7, (150, 142, 140)), 31, 4)
def lights():
    """the ball field at dusk, its lights and the water tower (chapter 13)"""
    a = cut('chapter_v6_ch13.jpg', 1032, 96, 1194, 296, 260, 280, .5); return paint(a * 1.25, 32, 4)
def noise(shape, seed, sx, sy): n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, shape).astype(np.float32), (0, 0), sx, sigmaY=sy); return n / n.std()
def stars():
    """the milky way over flat land and one oak"""
    H, W = 230, 290; r = np.random.default_rng(41); Y = np.arange(H, dtype=np.float32)[:, None]; X = np.arange(W, dtype=np.float32)[None]; t = Y / H
    a = np.array([62, 34, 22], np.float32) * (1 - t)[..., None] + np.array([104, 78, 70], np.float32) * t[..., None] * np.ones((H, W, 1), np.float32); d = (X - 30 - Y * .95) / 34.; band = np.exp(-d ** 2) * np.clip(1.1 + .55 * noise((H, W), 42, 9, 9) + .3 * noise((H, W), 43, 3, 3), 0, 2.4); rift = np.exp(-((d + .15 + .3 * noise((H, W), 44, 14, 14)) * 2.6) ** 2)
    a = a + (band * (1 - .6 * rift))[..., None] * np.array([92, 78, 88], np.float32); s = np.zeros((H * 2, W * 2), np.float32)
    for _ in range(620):
        x, y = r.uniform(0, W), r.uniform(0, H)
        if r.random() < .35 + .65 * np.exp(-((x - 30 - y * .95) / 40.) ** 2): cv2.circle(s, (int(x * 2), int(y * 2)), 1 if r.random() < .93 else 2, float(r.uniform(.25, 1.)), -1)
    a = a + 190 * cv2.resize(s, (W, H), interpolation=cv2.INTER_AREA)[..., None]
    c = leafrim((H, W), [(-5, 200), (60, 197), (120, 199), (180, 195), (240, 198), (295, 194), (295, 240), (-5, 240)], 45, leaf=2., n=700, spread=2.5); a = over(a, np.ones_like(a) * np.array([26, 20, 18], np.float32), c)
    o, m = fulloak(seed=6); a, _ = place(a, o, m, 160, 112, 124, 94, recol=(24, 19, 17), contrast=.4, blur=.5); return paint(a, 46, 4)
def lake():
    """hills and a lake in the evening"""
    H, W = 190, 270; Y = np.arange(H, dtype=np.float32)[:, None]; X = np.arange(W, dtype=np.float32)[None]; hz = 104; t = np.clip(Y / hz, 0, 1)
    a = np.array([128, 104, 96], np.float32) * (1 - t)[..., None] + np.array([128, 158, 206], np.float32) * t[..., None] * np.ones((H, W, 1), np.float32); a = a * (1 + .10 * noise((H, W), 51, 22, 3) * np.clip(1.3 - t, 0, 1))[..., None]; a += np.exp(-((X - 176) ** 2 + (Y - 84) ** 2) / 14. ** 2)[..., None] * np.array([60, 80, 60], np.float32); a = over(a, np.ones_like(a) * np.array([170, 214, 246], np.float32), np.clip(8 - np.hypot(X - 176, Y - 84), 0, 1))
    r = np.random.default_rng(52); sky = a.copy()
    for j, (y, amp, c) in enumerate(((92, 15, (122, 112, 124)), (99, 10, (92, 82, 84)), (105, 6, (54, 50, 48)))):
        l = y - amp * np.abs(cv2.GaussianBlur(r.normal(0, 1, (1, W)).astype(np.float32), (0, 0), 26 - 6 * j)) * 9; k = np.clip(Y - l, 0, 1) * (Y < hz + 1); a = over(a, np.ones_like(a) * np.array(c, np.float32), k)
    m = a[np.clip(2 * hz - np.arange(H), 0, H - 1)]; w = np.clip(Y - hz, 0, 1); q = m * .78 + np.array([12, 6, 2], np.float32); q = np.stack([cv2.remap(q[..., k], (X + 2.2 * noise((H, W), 53, 9, .8) * (Y - hz) / 30).astype(np.float32), (Y * np.ones_like(X)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in range(3)], -1); a = over(a, q * (1 + .07 * noise((H, W), 54, 10, .7))[..., None], w * np.ones_like(X))
    c = leafrim((H, W), [(-5, 150), (30, 156), (66, 170), (104, 182), (120, 195), (-5, 195)], 55, leaf=3, n=500, spread=4); a = over(a, np.ones_like(a) * np.array([30, 28, 26], np.float32), c); return paint(a, 56, 4)
def road():
    """a road between live oaks"""
    H, W = 200, 210; Y = np.arange(H, dtype=np.float32)[:, None]; X = np.arange(W, dtype=np.float32)[None]; hz = 112; a = cv2.resize(load('chapter_v6_ch13.jpg')[98:206, 1106:1228], (W, 150), interpolation=cv2.INTER_CUBIC) * 1.12; a = np.vstack([a, np.repeat(a[-1:], 50, 0)]).astype(np.float32)
    g = np.clip((Y - hz) / (H - hz), 0, 1); f = np.array([44, 74, 72], np.float32) * (1.1 - .45 * g)[..., None] * (1 + .16 * noise((H, W), 61, 3, 1.4))[..., None] * np.array([.95, .8, .8], np.float32); a = over(a, f, np.clip(Y - hz, 0, 1) * np.ones_like(X))
    e = np.abs(X - 104 - 4 * g) - (2.5 + 62 * g); k = np.clip(.5 - e, 0, 1) * (Y > hz); a = over(a, np.array([92, 88, 86], np.float32) * (1.1 - .4 * g)[..., None] * (1 + .05 * noise((H, W), 62, 4, 1))[..., None], k); dash = (np.abs(X - 104 - 4 * g) < .5 + 2.2 * g) & (Y > hz + 2) & (np.sin(26 / (g + .16)) > -.1); a = over(a, np.ones_like(a) * np.array([120, 176, 190], np.float32), cv2.GaussianBlur(dash.astype(np.float32), (0, 0), .5))
    c = leafrim((H, W), [(-5, 104), (50, 100), (90, 107), (120, 107), (160, 101), (215, 103), (215, 116), (-5, 116)], 63, leaf=2.4, n=500, spread=3); a = over(a, np.ones_like(a) * np.array([46, 44, 40], np.float32), c * (Y < hz + 3))
    o, m = fulloak(seed=8); a, _ = place(a, o, m, -46, 28, 134, 104, recol=(34, 38, 36), contrast=.7, blur=.4); a, _ = place(a, o, m, 128, 44, 112, 84, recol=(38, 42, 40), contrast=.7, blur=.4, flip=True); return paint(a, 64, 4)
def storm():
    """a storm going over the plain"""
    H, W = 240, 200; Y = np.arange(H, dtype=np.float32)[:, None]; X = np.arange(W, dtype=np.float32)[None]; hz = 186; a = cv2.resize(load('chapter_v6_ch23.jpg')[30:128, 1003:1098], (W, 200), interpolation=cv2.INTER_CUBIC); a = grey(a) * np.array([1.02, .98, .92], np.float32) * .85 + a * .15; a = np.vstack([a, np.repeat(a[-1:], 40, 0)]).astype(np.float32); a = a * (1.5 - .5 * np.clip(Y / 90, 0, 1))[..., None]
    a = a + (np.exp(-((X - 128) / 34.) ** 2) * np.clip((Y - 60) / 120, 0, 1))[..., None] * np.array([92, 72, 70], np.float32); a = over(a, np.ones_like(a) * np.array([112, 140, 160], np.float32), .55 * np.exp(-((Y - hz) / 11.) ** 2) * np.ones_like(X)); r = np.random.default_rng(71); d = np.zeros((H * 4, W * 4), np.float32); p = [(132., 74.)]
    while p[-1][1] < hz: p.append((p[-1][0] + r.normal(-.6, 5), p[-1][1] + r.uniform(5, 11)))
    P = lambda q: (int(q[0] * 4), int(q[1] * 4))
    for u, v in zip(p, p[1:]): cv2.line(d, P(u), P(v), 1., 6, cv2.LINE_AA)
    for i, sx in ((3, -1), (6, 1)):
        q = p[i]
        for _ in range(4): n = (q[0] + sx * r.uniform(3, 8), q[1] + r.uniform(4, 10)); cv2.line(d, P(q), P(n), .8, 3, cv2.LINE_AA); q = n
    d = cv2.resize(d, (W, H), interpolation=cv2.INTER_AREA); a = a + cv2.GaussianBlur(d, (0, 0), 6)[..., None] * 170 + np.clip(d, 0, 1)[..., None] * 170; g = np.clip((Y - hz) / (H - hz), 0, 1); a = over(np.clip(a, 0, 255), np.array([40, 62, 66], np.float32) * (1.1 - .5 * g)[..., None] * (1 + .15 * noise((H, W), 72, 5, 1.2))[..., None], np.clip(Y - hz, 0, 1) * np.ones_like(X)); return paint(a, 73, 4)


# ---- hanging them ---------------------------------------------------------------------------------------------------------------------------------
def inset(q, x0, y0, x1, y1, w=FW, h=FH):
    """the four corners of a part of a sheet that hangs on the corners q"""
    return [tuple(k) for k in cv2.perspectiveTransform(np.array([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], np.float32), quadM(q, w, h))[0]]
def light(p, m, sig=22):
    """the light on the wall, as a smooth picture, from the clean wall pixels m"""
    return smooth(p.im, m, sig)[0]
def art(p, a, q, white, amp=1.6, seed=4, soft=.55, shade=None):
    """a picture without its paper, on the corners q; white = what white paper looks like there (BGR)"""
    lay, m = warp_to(a * np.array(white, np.float32) / 235., q, p.o.shape); lay = cv2.GaussianBlur(lay, (0, 0), soft)
    if shade is not None: lay = lay * shade
    p.put(lay + grain(p.o.shape, amp, seed), cv2.GaussianBlur(m, (0, 0), .45))
def sheet(a, b, seed=6, tacks=True, tint=(214, 222, 230)):
    """the picture on its paper: a white rim b wide, a little worn, a brass tack in each corner"""
    h, w = a.shape[:2]; H, W = h + 2 * b, w + 2 * b; r = np.random.default_rng(seed); n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 3); n /= n.std()
    s = np.ones((H, W, 3), np.float32) * np.array(tint, np.float32) * (1 + .03 * n)[..., None]; s[b:b + h, b:b + w] = a; e = np.zeros((H, W), np.float32); cv2.rectangle(e, (b - 1, b - 1), (b + w, b + h), 1., 1); s *= (1 - .35 * cv2.GaussianBlur(e, (0, 0), .8))[..., None]
    if tacks:
        for x, y in ((b * .95, b * .95), (W - b * .95, b * .95), (W - b * .95, H - b * .95), (b * .95, H - b * .95)):
            k = max(3, int(b * .62)); c = (int(x), int(y)); t = np.zeros((H, W), np.float32); cv2.circle(t, c, k, 1., -1, cv2.LINE_AA); s = over(s, np.ones_like(s) * np.array([52, 78, 104], np.float32), t); t *= 0; cv2.circle(t, (c[0] - k // 3, c[1] - k // 3), max(1, k // 3), 1., -1, cv2.LINE_AA); s = over(s, np.ones_like(s) * np.array([150, 185, 215], np.float32), t)
    return s
def hang(p, s, q, white, amp=1.6, seed=4, soft=.55, drop=(3, 4), dark=.38, shade=None):
    """a whole sheet on the wall, with its shadow"""
    lay, m = warp_to(s * np.array(white, np.float32) / 235., q, p.o.shape); lay = cv2.GaussianBlur(lay, (0, 0), soft)
    if shade is not None: lay = lay * shade
    g, _ = shifted(cv2.GaussianBlur(m, (0, 0), 2.2), -drop[0], -drop[1]); p.put(p.im * (1 - dark * g)[..., None], (g > .01).astype(np.float32)); p.put(lay + grain(p.o.shape, amp, seed), cv2.GaussianBlur(m, (0, 0), .45))
_pl = {}
def plaster(im, clean, sig=9, seed=1, n=9, patch=64):
    """the plaster's grain from a clean piece of wall, laid in torn pieces so that no figure comes back"""
    if (clean, sig) in _pl: return _pl[clean, sig]
    r = np.random.default_rng(seed); T = tile(im, *clean, sig=sig); H, W = im.shape[:2]; w, h = clean[2] - clean[0], clean[3] - clean[1]; best = None
    X = np.minimum(np.arange(W) % w, w - np.arange(W) % w)[None]; Y = np.minimum(np.arange(H) % h, h - np.arange(H) % h)[:, None]; S = np.maximum(np.exp(-(X / 16.) ** 2), np.exp(-(Y / 16.) ** 2)).astype(np.float32)      # keep off the mirror lines
    for k in range(n):
        at = (int(r.integers(2 * h)), int(r.integers(2 * w))); t = np.roll(T, at, (0, 1)); f = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), patch / 16), (W, H), interpolation=cv2.INTER_CUBIC); f = f / f.std() - 4 * np.roll(S, at, (0, 1))
        if best is None: best, out = f, t.copy()
        else: q = f > best; out[q] = t[q]; best = np.maximum(f, best)
    _pl[clean, sig] = out; return out
def wallfill(p, m, clean, block=None, sig=9, gain=1., lam=0., tgt=None, soft=.8):
    """plain wall over m: the tone from its rim, the plaster from the clean piece of wall clean = (x0, y0, x1, y1). block = what stands in front"""
    T = plaster(p.o, clean, sig) * gain; b = p.keep if block is None else (p.keep | block); g = dil(m, 2) & ~p.keep
    F = fill(p.im, [(g, 0, 0, T)], b, tgt=tgt, lam=lam); p.put(F, np.clip(cv2.GaussianBlur((m & ~p.keep).astype(np.float32), (0, 0), soft) * 1.0, 0, 1) * g)


def skirting(p, x0, x1, top, bot, sx0, sx1, stop, sbot, seed=9, gain=(1., 1.), soft=.6, m=None):
    """the skirting board carried on from x0 to x1 between the lines top and bot (each two points), its profile taken from a clean stretch sx0..sx1"""
    ln = lambda q, x: q[0][1] + (q[1][1] - q[0][1]) * (x - q[0][0]) / (q[1][0] - q[0][0]); n = 80; t = np.linspace(-.06, 1.06, n); xs = np.arange(sx0, sx1); H, W = p.o.shape[:2]
    P = np.median(np.stack([cv2.remap(p.o, np.full((n, 1), x, np.float32), (ln(stop, x) + t * (ln(sbot, x) - ln(stop, x))).astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0] for x in xs]), 0)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); T = (Y - ln(top, X)) / (ln(bot, X) - ln(top, X)); q = np.clip((T + .06) / 1.12 * (n - 1), 0, n - 1).astype(np.float32); L = cv2.remap(P[None], q, np.zeros_like(q), cv2.INTER_LINEAR)
    g = gain[0] + (gain[1] - gain[0]) * np.clip((X - x0) / max(1, x1 - x0), 0, 1); a = ((T > 0) & (T < 1) & (X >= x0) & (X <= x1)).astype(np.float32)
    if m is not None: a = a * m
    p.put(L * g[..., None] + grain((H, W), 1.4, seed), cv2.GaussianBlur(a, (0, 0), soft))
def smalloak(p, crowns, box, dark, light, seed=3, block=None, blur=.5, trunk=False, amp=1.2):
    """in a small photo: the palm crowns out (sky from the rim), one small oak in"""
    m = np.zeros(p.keep.shape, bool)
    for q in crowns: m |= poly(p.o, q)
    m &= ~p.keep; b = p.keep if block is None else (p.keep | block); F = fill(p.im, [(m, 0, 0, np.zeros_like(p.im))], b); p.put(F + grain(p.o.shape, amp, seed + 20), cv2.GaussianBlur(m.astype(np.float32), (0, 0), .5))
    p.oak(*box, dark, light, seed=seed, blur=blur, trunk=trunk, leaf=1.5, holes=.35, density=1.2, keep=block)


def poster(p, q, front=None, seed=2):
    """the river poster where it hangs: palms out, one live oak in. q = corners that bring its palms to the same place of the sheet; front = what hangs before it"""
    F = flat(p.im, q); G, m = river(F, seed=seed); k = p.keep.copy()
    if front is not None: p.keep |= front
    back(p, G, m, q); p.keep = k


def v000(p):
    im = p.o; glass = poly(im, [(1431, 283), (1598, 264), (1597, 405), (1431, 408)]) | poly(im, [(1431, 417), (1597, 413), (1597, 441), (1431, 441)])
    p.keep = rect(im, 1420, 255, 1660, 460) & ~glass
    palm = dil(poly(im, [(1532, 322), (1545, 306), (1557, 298), (1568, 296), (1580, 300), (1597, 312), (1597, 360), (1580, 366), (1573, 370), (1573, 410), (1564, 410), (1563, 370), (1550, 362), (1540, 356), (1533, 345)]), 2)
    p.fill([(palm & rect(im, 0, 0, 2048, 380), -62, -8), (palm & rect(im, 0, 380, 2048, 412), -18, 0)])
    clone(p, rect(im, 1560, 411, 1580, 441), -44, 0, 1.6)
    c, a = grab(im, [(1285, 403), (1285, 352), (1300, 345), (1318, 325), (1345, 325), (1370, 338), (1392, 358), (1404, 372), (1404, 390), (1396, 403)], sig=30)
    p.place(c, a, 1520, 350, 122, a.shape[0] - 20, flip=True, clip=glass); p.keep[:] = False
    poster(p, [(367, 150), (615, 192), (617, 403), (370, 404)])
    # the truck's photo under it
    truck = poly(im, [(471, 466), (478, 464), (490, 461), (501, 448), (521, 446), (531, 450), (532, 460), (550, 461), (551, 492), (471, 492)])
    smalloak(p, [[(474, 449), (477, 443), (487, 441), (493, 446), (492, 455), (487, 459), (486, 466), (478, 466), (478, 456)]], (469, 446, 27, 22), (8, 10, 11), (24, 28, 28), 3, truck)
    smalloak(p, [[(515, 441), (516, 432), (526, 423), (538, 424), (547, 434), (548, 446), (541, 450), (538, 461), (530, 461), (530, 448), (520, 447)]], (511, 428, 44, 36), (7, 9, 9), (22, 26, 25), 4, truck)
    # a photo on the cork board
    p.keep = poly(im, [(742, 322), (778, 328), (780, 387), (744, 384)]) | ell(im, 731, 370, 4, 5)
    art(p, road(), [(714.5, 371.5), (753, 375), (753.5, 419.5), (715, 420)], (92, 96, 112)); p.keep[:] = False


def v001(p):
    im = p.o
    # by the window: the deer (it hangs on the board too), the palms by the water and the truck (on the board too)
    art(p, heron(), [(868.5, 338.5), (923.5, 328.5), (928.5, 464.5), (875.5, 468.5)], (62, 72, 96))
    art(p, lights(), [(945.5, 221), (1023.5, 208.5), (1021.5, 340.5), (944, 343.5)], (62, 68, 90))
    art(p, stars(), [(949.5, 360), (1019.5, 358), (1018, 443), (950.5, 441.5)], (76, 88, 114))
    # the board by the desk
    p.keep = ell(im, 1342, 256, 3, 7) | ell(im, 1226, 371, 4, 10) | poly(im, [(1196, 376), (1202, 378), (1206, 388), (1202, 398), (1196, 400)])
    art(p, road(), [(1312, 261), (1371, 254.5), (1370.5, 314.5), (1311.5, 317.5)], (88, 95, 112))
    art(p, storm(), [(1201.5, 377.5), (1251, 375.5), (1249, 445), (1199.5, 445)], (78, 92, 118))
    p.keep = poly(im, [(1346, 336), (1366, 336), (1366, 386), (1351, 386), (1347, 362)])
    truck = poly(im, [(1277, 402), (1279, 398), (1286, 394.6), (1298, 394), (1299, 388), (1303, 383), (1309, 381), (1334, 381), (1338, 386), (1340, 396), (1350, 398), (1352, 420), (1277, 420)])
    smalloak(p, [[(1320, 362), (1328, 356), (1338, 358), (1345, 367), (1344, 382), (1321, 382)]], (1315, 361, 36, 32), (17, 18, 20), (42, 42, 45), 3, truck)
    smalloak(p, [[(1282, 379), (1286, 374), (1292, 374), (1297, 384), (1297, 396), (1282, 396)]], (1277, 383, 19, 16), (22, 23, 26), (44, 44, 48), 4, truck)
    p.keep = poly(im, [(1373, 158), (1376, 148), (1384, 142.5), (1403, 138.5), (1414, 138), (1414, 168), (1373, 168)])
    art(p, lake(), [(1326, 109.5), (1411.5, 94.5), (1407, 146), (1320.5, 160.5)], (74, 80, 94))


def v002(p):
    im = p.o; frame = rect(im, 1335, 300, 1420, 560); p.keep = frame
    crown = dil(poly(im, [(1265, 390), (1272, 372), (1284, 362), (1300, 356), (1317, 361), (1329, 374), (1331, 395), (1328, 412), (1318, 420), (1311, 429), (1306, 432), (1306, 460), (1295, 460), (1295, 430), (1285, 421), (1274, 417), (1267, 405)]), 2)
    p.fill([(crown & rect(im, 0, 0, 2048, 436), -72, -4), (crown & rect(im, 0, 436, 2048, 470), -12, 0)])
    clone(p, rect(im, 1291, 452, 1311, 500), -46, 0, 1.6)
    c, a = grab(im, [(1004, 498), (1004, 440), (1007, 405), (1030, 385), (1055, 390), (1073, 405), (1093, 420), (1107, 438), (1105, 462), (1092, 478), (1082, 498)], sig=30)
    p.place(c, a, 1258, 404, 98, 100, flip=True, clip=poly(im, [(1158, 300), (1334, 300), (1336, 520), (1318, 500), (1158, 506)]).astype(np.float32)); p.keep[:] = False
    q = [(148, 68), (401, 203), (390, 426), (128, 362)]; F = flat(im, q); G, m = river(F); back(p, G, m, q)
    # the flag in the corner: no other angle but the eighth has it, and there it hangs elsewhere. Two walls meet behind it
    flag = dil(poly(im, [(503, 192), (512, 186), (530, 202), (577, 222), (588, 232), (600, 253), (620, 274), (644, 283), (653, 295), (655, 420), (660, 500), (659, 545), (648, 561), (636, 548), (633, 514), (590, 497), (570, 488), (545, 480), (533, 450), (523, 370), (510, 260), (503, 212)]), 6)
    left = poly(im, [(0, 0), (640.0, 0), (639, 225), (635, 580), (634, 700), (0, 700)]); things = poly(im, [(440, 485), (508, 485), (527, 552), (440, 556)]) | rect(im, 535, 520, 585, 700) | rect(im, 670, 300, 850, 520)
    wallfill(p, flag & left, (412, 165, 496, 275), block=~left | things, soft=.7); wallfill(p, flag & ~left, (412, 165, 496, 275), block=left | things, soft=.7)
    # the three by the bookshelf, as in the second angle
    p.keep = rect(im, 1960, 212, 1974, 228) & (im.max(2) < 60)
    art(p, heron(), [(1880, 272), (1933, 242.5), (1940, 392), (1887, 413.5)], (72, 74, 90))
    art(p, lights(), [(1957, 73), (2060, 2), (2059, 166), (1957.5, 210.5)], (70, 73, 89))
    art(p, stars(), [(1970.5, 226), (2045.4, 188), (2046.4, 286.5), (1972, 314)], (78, 82, 98))


def v003(p):
    im = p.o
    # the board by the desk
    p.keep = ell(im, 334, 266, 3, 5) | ell(im, 226, 420, 4, 11) | poly(im, [(178, 405), (196, 410), (197, 440), (190, 450), (178, 446)])
    art(p, road(), [(304.5, 259.5), (360.5, 274), (361.5, 342), (307, 335)], (92, 95, 110))
    art(p, storm(), [(193.5, 423), (250.5, 425), (253.5, 499), (197, 504)], (92, 104, 126)); p.keep[:] = False
    truck = poly(im, [(280, 447), (282, 440.5), (303, 436), (306, 428), (309, 421.5), (313, 419.5), (334, 420), (337, 424), (339, 436), (348, 437), (350, 452), (280, 452)])
    smalloak(p, [[(321, 402), (328, 396), (337, 396), (345, 404), (345, 422), (322, 422)]], (315, 402, 37, 30), (19, 20, 22), (44, 45, 48), 3, truck)
    smalloak(p, [[(284, 414), (289, 409), (297, 412), (299, 436), (284, 438)]], (279, 420, 21, 17), (22, 24, 27), (44, 46, 50), 4, truck)
    art(p, lake(), [(349.6, 121.8), (397, 139.5), (406.4, 192), (355, 176)], (70, 72, 80))
    # the river poster by the side door, and the truck's photo under it, left of the plant
    plant = poly(im, [(1996, 238), (2012, 215), (2048, 190), (2048, 640), (1930, 640), (1931, 585), (1938, 540), (1932, 520), (1931, 485), (1930, 455), (1938, 425), (1938, 385), (1948, 350), (1958, 322), (1962, 300), (1978, 280), (1996, 262)])
    poster(p, [(1857.6, 97.7), (2144, 34.7), (2040, 372), (1820.5, 408.7)], plant)
    t = poly(im, [(1888, 485), (1894, 482), (1911, 480), (1921, 468), (1941, 468), (1945, 500), (1888, 500)])
    smalloak(p, [[(1894, 466), (1899, 459), (1908, 459), (1912, 466), (1911, 473), (1907, 476), (1906, 483), (1896, 483), (1896, 474)]], (1889, 461, 28, 22), (7, 8, 9), (20, 23, 24), 3, t | plant)


def v004(p):
    im = p.o; band = line(im, [(1284, 124), (1516, 91.5)], 13) | ell(im, 1518, 92, 7, 8); p.fill([(band, 6, 17)])      # a white line across the poster, as if two hung there
    clone(p, rect(im, 1272, 116, 1286, 136), -2, 34, 1.); clone(p, rect(im, 1520, 82, 1534, 104), -2, 34, 1.)
    poster(p, [(1274, -6), (1545, -52), (1510, 325), (1271, 311)])


def v005(p):
    im = p.o; leaf = poly(im, [(257, 296), (268, 292), (280, 294), (290, 303), (294, 331), (291, 356), (287, 347), (275, 331), (262, 317)])
    p.keep = leaf | ell(im, 298, 327, 4, 8) | poly(im, [(240, 380), (256, 380), (252, 460), (240, 460)])
    art(p, storm(), [(249.5, 323), (355, 328.5), (358, 450), (253, 455)], (100, 108, 130)); p.keep = ell(im, 503, 103, 5, 11)
    art(p, road(), [(452.5, 94), (554, 115), (552, 214), (454, 201)], (104, 108, 126)); p.keep[:] = False
    truck = poly(im, [(394, 382), (396, 368), (425, 357), (437, 345), (462, 343), (490, 344), (497, 361), (520, 364), (520, 400), (394, 400)]); sheet_ = poly(im, [(374, 100), (440, 122), (443, 309), (363, 304)])
    sky = lambda *q: poly(im, q)
    p.fill([(dil(sky((458, 290), (470, 286), (481, 293), (483, 306), (475, 312), (474, 338), (467, 338), (466, 312), (458, 306)), 1), 26, -4), (dil(sky((487, 305), (498, 297), (512, 300), (517, 313), (512, 326), (504, 326), (503, 344), (497, 344), (496, 326), (488, 318)), 1), -30, -22), (dil(sky((440, 316), (450, 310), (460, 318), (459, 332), (454, 342), (443, 342)), 1), 24, -26)], block=truck | sheet_)
    p.oak(440, 306, 80, 52, (9, 11, 11), (28, 32, 30), seed=5, blur=.6, trunk=True, leaf=2., holes=.35, density=1.2, keep=truck | sheet_)


def v006(p):
    im = p.o; poster(p, [(1629, 90), (1939, 101), (1861, 430), (1590, 372)])
    plant = poly(im, [(1366, 90), (1392, 68), (1430, 68), (1430, 380), (1326, 380), (1330, 345), (1331, 310), (1330, 280), (1338, 262), (1337, 215), (1334, 190), (1340, 165), (1342, 145), (1350, 122), (1366, 118)])
    poster(p, [(1270, 6), (1463, -6), (1440, 263), (1250, 231)], plant)
    t = poly(im, [(1300, 304), (1305, 300), (1318, 297), (1325, 291), (1345, 292), (1350, 320), (1300, 320)])
    smalloak(p, [[(1306, 288), (1310, 282), (1316, 282), (1319, 289), (1316, 293), (1315, 301), (1307, 301), (1308, 293)]], (1301, 284, 24, 18), (7, 8, 9), (20, 23, 24), 3, t)


def v007(p):
    im = p.o; poster(p, [(676, 629), (800, 668.5), (793.5, 831), (656, 813)])
    # the window: the palm goes, the tree beside it stands a little taller
    glass = poly(im, [(1386, 700), (1562, 700), (1568, 806), (1390, 820)]) | poly(im, [(1392, 836), (1568, 822), (1574, 880), (1394, 880)]); p.keep = ~glass & rect(im, 1370, 690, 1600, 900)
    palm = dil(poly(im, [(1422, 745), (1430, 728), (1444, 718), (1456, 718), (1470, 726), (1480, 744), (1478, 762), (1466, 772), (1461, 784), (1463, 822), (1452, 822), (1450, 784), (1444, 774), (1432, 768), (1422, 758)]), 2)
    p.fill([(palm & rect(im, 0, 0, 2048, 806), 62, -3)]); p.keep[:] = False
    c, a = grab(im, [(1238, 830), (1238, 800), (1246, 786), (1262, 780), (1270, 764), (1292, 758), (1308, 768), (1328, 780), (1342, 796), (1342, 812), (1326, 820)], sig=30)
    p.place(c, a, 1404, 770, 98, 62, flip=True, clip=(poly(im, [(1386, 700), (1562, 700), (1568, 804), (1390, 818)]) & rect(im, 0, 0, 1497, 1152)).astype(np.float32))
    plant = poly(im, [(493, 578), (505, 560), (530, 540), (680, 540), (680, 900), (440, 900), (446, 868), (450, 840), (462, 815), (463, 770), (472, 745), (478, 715), (476, 690), (484, 655), (492, 628), (490, 605)])
    poster(p, [(338.5, 513), (599, 588), (556, 767), (286, 735)], plant)
    t = poly(im, [(370, 815), (375, 806), (388, 805), (400, 803), (412, 796), (433, 796), (437, 808), (456, 812), (456, 845), (370, 845)])
    smalloak(p, [[(382, 797), (384, 790), (391, 787), (398, 790), (399, 797), (395, 800), (396, 809), (384, 809), (387, 800)]], (375, 790, 30, 22), (7, 9, 9), (22, 25, 25), 3, t)
    smalloak(p, [[(424, 788), (430, 776), (443, 772), (454, 780), (455, 792), (448, 797), (446, 812), (434, 812), (434, 797), (426, 794)]], (420, 778, 44, 38), (6, 8, 8), (20, 24, 23), 4, t | plant)
