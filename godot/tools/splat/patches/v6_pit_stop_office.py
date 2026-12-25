"""The back office of the Pit Stop (volume 6). The street outside had a second Pit Stop with its sign lit; the corkboard and the calendar had more of the same
(the diner again, the old car again). Now: a shut shop with an awning over the road, a pier in the marsh on the corkboard, bluebonnets on the calendar.
The framed opening-day photo stays: that one is the diner."""
from touch import *
OF = {0: '91281b3ee84042d38f5e4facf652dd61', 2: 'cbf866dfc28e79ed172f9d53b3ef68be'}


def cut(n, quad, w, h):
    """a picture out of a title picture, its four corners made square"""
    im = load('chapter_v6_ch%s.jpg' % n); M = cv2.getPerspectiveTransform(np.array(quad, np.float32), np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32))
    return np.clip(cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 255)
def tone(a, mean, spread, sat=1.):
    """bring a picture to a mean colour and a spread of light and dark"""
    g = lum(a)[..., None]; a = g + (a - g) * sat; return np.clip((a - a.reshape(-1, 3).mean(0)) * spread / max(float(lum(a).std()), 1.) + np.array(mean, np.float32), 0, 255)
def noise(h, w, seed, sx, sy=None):
    n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32), (0, 0), sx, sigmaY=sy or sx); return n / n.std()
def soft(m, s): return cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)


# ---- over the road ---------------------------------------------------------------------------------------------------------------------------------
def shop(seed=7, W=960, H=760):
    """a low shop front with a dull awning, a shutter down, a dark door and a dark window; drawn 8 times too big. Roof line at y 60, pavement at 720"""
    A = np.zeros((H, W, 3), np.float32); A[:] = (52, 38, 42); r = np.random.default_rng(seed)
    A += noise(H, W, seed, 40, 14)[..., None] * 3 + noise(H, W, seed + 1, 9)[..., None] * 2.2
    for y in range(60, 230, 17): A[y:y + 2] *= .86                                                        # courses of brick
    A[60:74] = (66, 50, 50); A[74:84] *= .7                                                              # coping
    def box(x0, y0, x1, y1, c): A[y0:y1, x0:x1] = c
    # shutter
    box(70, 330, 470, 700, (56, 43, 40))
    for y in range(330, 700, 27): A[y:y + 10, 70:470] = (84, 64, 60); A[y + 19:y + 27, 70:470] = (34, 24, 25)
    A[330:700, 70:470] *= np.linspace(1.12, .84, 400)[None, :, None]
    A[330:700, 62:72] = (34, 25, 26); A[330:700, 468:478] = (34, 25, 26)
    # door in its recess, window
    box(515, 340, 625, 712, (30, 22, 24)); box(530, 360, 610, 560, (58, 40, 31)); box(530, 580, 610, 700, (40, 29, 31)); box(600, 556, 606, 580, (92, 78, 74))
    box(660, 345, 930, 610, (36, 26, 26)); box(672, 357, 918, 598, (56, 38, 28)); box(792, 357, 800, 598, (34, 25, 26))
    for x0, x1 in ((690, 740), (745, 760), (835, 890)): A[357:598, x0:x1] += np.linspace(16, 2, 241)[:, None, None] * np.array([1.2, .85, .6], np.float32)       # early sky in the glass
    box(660, 610, 930, 712, (44, 32, 36))
    # awning: broad dull stripes, a straight valance, dark under it
    A[318:380] *= np.linspace(.45, 1, 62)[:, None, None]
    pts = np.array([[60, 150], [920, 150], [945, 292], [36, 292]], np.int32); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [pts], 1); X, Y = np.meshgrid(np.arange(W), np.arange(H))
    t = (Y - 150) / 142.; u = (X - (60 - 24 * t)) / (860 + 49 * t) * 17; st = (np.floor(u) % 2)[..., None]
    aw = (np.array([60, 52, 40], np.float32) * (1 - st) + np.array([88, 74, 68], np.float32) * st) * (1.12 - .3 * t[..., None])
    A = np.where(m[..., None] > 0, aw + noise(H, W, seed + 2, 7, 16)[..., None] * 3, A); u2 = np.floor((X - 36) / 909. * 17) % 2
    A[292:322, 36:945] = (np.where(u2[..., None] > 0, np.array([74, 62, 57], np.float32), np.array([48, 41, 33], np.float32)))[292:322, 36:945]; A[288:293, 36:945] = (96, 80, 72)
    A[712:] = (46, 38, 40); A[708:714] = (30, 24, 26)
    A += noise(H, W, seed + 3, 9)[..., None] * 1.6
    return cv2.GaussianBlur(A, (0, 0), 6.5)


GAPS = {0: ([73, 130, 189, 247], [((386.4, 386.9, 387.9, 389.2), (400.5, 400.8, 400.8, 400.6)), ((409.2, 408.9, 408.6, 407.9), (430.8, 429.8, 428.3, 426.2)), ((437.6, 435.9, 433.3, 431.9), (458.8, 456.3, 453.3, 450.3)),
                                    ((465.6, 463.2, 460.2, 457.9), (487.4, 483.2, 479, 474.8)), ((494.6, 490.6, 486.6, 481.5), (505, 501.2, 496.2, 491.2))]),
        2: ([73, 130, 189, 247], [((336.4, 338.6, 343.4, 349.8), (353.2, 357, 359.8, 362.4)), ((363.4, 365.6, 367.8, 369.6), (383, 384.8, 386.2, 387.8)), ((392.8, 393.8, 394.2, 394.8), (413, 413.2, 412.9, 412.6)),
                                    ((421.2, 420.8, 420.4, 420), (441, 439.8, 438.6, 437.4)), ((451, 448.8, 446.6, 444.6), (464.6, 461.6, 459.8, 457.4))])}
def gaps(p, k, x0, x1, grow=.35):
    """how much of the road each pixel shows between the slats, x0..x1"""
    H, W = p.o.shape[:2]; X, G = GAPS[k]; a = np.zeros((H, W), np.float32); x = np.arange(W); Y = np.arange(H)[:, None] + .5
    for t, b in G:
        T = np.interp(x, X, t) - grow; B = np.interp(x, X, b) + grow; a = np.maximum(a, np.clip(Y - T + .5, 0, 1) * np.clip(B - Y + .5, 0, 1))
    return a * np.clip(np.minimum(x + .5 - x0, x1 - x - .5) + .5, 0, 1)


def street(p, k, quad, roof, arrow, hot, right=247.3):
    """quad: where the drawn shop front lies (its whole 960 x 760); roof: the roof line's height at x 140 and 247; arrow: the neon thing over the roof"""
    H, W = p.o.shape[:2]; g = gaps(p, k, 138, right); x = np.arange(W)
    # trees again where the neon arrow and the glow over the roof stood
    f = gaps(p, k, 74, right); m = arrow & (f > .55); p.fill([(m, -50, 0)], block=(f < .98) & ~m, bad=dil(f < .98, 1))
    # its light on the slats
    for x0, y0, x1, y1 in hot:
        b = p.im; h = rect(b, x0, y0, x1, y1) & (b[..., 2] - b[..., 0] > 34); v = (~dil(h, 1)).astype(np.float32); n = lambda q: cv2.GaussianBlur(q, (0, 0), 9, sigmaY=.45); q = n(b * v[..., None]) / np.maximum(n(v), 1e-4)[..., None]
        p.put(q, soft(dil(h, 1), .5) * 1.2)
    lay, a = warp_to(shop(), quad, p.o.shape); lay = lay + grain(p.o.shape, .6, 5)
    lamp = np.exp(-((x[None, :] - 138) / 26.) ** 2)[..., None] * np.array([2, 7, 13], np.float32); lay = lay + lamp                                       # the wall lamp next door
    top = np.interp(x, [140, 247], roof); a = np.clip(np.arange(H)[:, None] + .5 - top + .5, 0, 1); a = cv2.GaussianBlur(a, (0, 0), .8)
    p.put(lay, a * g * np.clip((x - 138) / 7., 0, 1))
    # the red neon glow further left goes grey
    c = p.im; red = np.clip((c[..., 2] - c[..., 1] - 9) / 10, 0, 1) * np.clip((130 - c[..., 2]) / 20, 0, 1); near = gaps(p, k, 9, 50, 0) + gaps(p, k, 74, right, 0) * (np.arange(H)[:, None] < roof[0] + 9 * (x < 138))
    d = lum(c)[..., None] * np.array([1.1, .92, 1.], np.float32) * .8; p.put(d, soft(red, .6) * np.clip(near, 0, 1))


# ---- on the walls ---------------------------------------------------------------------------------------------------------------------------------
def pier():
    a = cut('07', [(697.9, 33.5), (844, 22.6), (844, 168.6), (698.6, 169.4)], 420, 420); return cv2.resize(sharpen(a, np.ones(a.shape[:2]), .8, 2.)[0], (420, 440))
def bluebonnets(W=640, H=560, seed=3):
    """a field of bluebonnets under the evening sky of chapter 13, its trees behind"""
    A = np.zeros((H, W, 3), np.float32); hz = 262; A[:hz + 30] = cv2.resize(load('chapter_v6_ch13.jpg')[20:202, 1106:1256], (W, hz + 30), interpolation=cv2.INTER_CUBIC); r = np.random.default_rng(seed)
    c, al = fulloak(trunk=False, seed=5); c = np.minimum(c, 55); x = -60                                 # far trees: broad crowns, uneven
    while x < W:
        w = int(r.uniform(90, 190)); h = int(w * r.uniform(.42, .6)); A, _ = place(A, c, al, x, hz - h + 26, w, h, recol=(44, 40, 38), contrast=.9, flip=bool(r.integers(2)), blur=.7); x += int(w * r.uniform(.45, .8))
    c, al = fulloak(trunk=True, seed=2); c = np.minimum(c, 52); A, _ = place(A, c, al, 372, hz - 142, 246, 186, recol=(40, 42, 40), contrast=1.1, blur=.6)      # one live oak, nearer
    Y = np.arange(H)[:, None]; t = np.clip((Y - hz) / (H - hz), 0, 1)[..., None]; fld = np.array([70, 60, 54], np.float32) * (1 - t) + np.array([46, 52, 44], np.float32) * t
    e = hz + 4 * noise(1, W, 9, 40)[0] + 1.5 * noise(1, W, 10, 3)[0]; A = np.where(Y[..., None] > e[None, :, None], fld, A)
    for i in range(9000):                                                                                # flowers: small far away, spikes close by
        v = r.random() ** .8; y = hz + 6 + v * (H - hz); s_ = .8 + 6.5 * v ** 1.6; x = r.uniform(0, W); clump = np.sin(x * .02 + y * .05) + np.sin(x * .011 - y * .09 + 2)
        if clump < r.normal(-.2, .7): c_ = np.array([48, 66, 56]) * r.uniform(.6, 1.25); cv2.line(A, (int(x), int(y)), (int(x + r.normal(0, 2 + 2 * v)), int(y - s_ * 2.2)), c_.tolist(), max(1, int(s_ * .35)))
        else:
            c_ = np.array([168, 98, 84]) * r.uniform(.6, 1.2)
            for j in range(4 if v > .25 else 1): cv2.ellipse(A, (int(x + r.normal(0, .3 * s_)), int(y - j * s_ * .75)), (max(1, int(s_ * (.62 - .11 * j))), max(1, int(s_ * .42))), 0, 0, 360, c_.tolist(), -1)
            if v > .2: cv2.circle(A, (int(x), int(y - 4 * s_ * .75)), max(1, int(s_ * .22)), (196, 190, 184), -1)
    return cv2.GaussianBlur(A, (0, 0), .8) + noise(H, W, 12, 1.2)[..., None] * 2.5


def hang(p, art, quad, mean, spread, sat=1., over_=None, edge=.6, blur=.45, g=1.6, shade=None):
    """a picture laid on its four corners, in the light the old one had. over_: what stands in front of it"""
    lay, a = warp_to(tone(art, mean, spread, sat), quad, p.o.shape); lay = cv2.GaussianBlur(lay, (0, 0), blur) + grain(p.o.shape, g, 8)
    if shade is not None: lay = lay * shade
    if over_ is not None: a = a * (1 - soft(over_, .7))
    p.put(lay, a)


def v000(p):
    ar = rect(p.im, 156, 384, 206, 419)
    street(p, 0, [(138, 411), (258, 410), (258, 508), (138, 514)], (420.5, 418.5), ar, [(142, 427, 210, 433), (150, 498, 232, 502)])
    hang(p, pier(), [(532.7, 270.8), (624, 289.2), (623.5, 375.8), (531.5, 370.8)], (46, 47, 52), 23, .55, over_=ell(p.im, 583, 278, 4, 4))
    hang(p, bluebonnets(), [(1256.6, 251.4), (1351.5, 249.4), (1350.6, 332.6), (1256.4, 334)], (50, 42, 40), 18, .85)


def v002(p):
    ar = rect(p.im, 156, 334, 206, 377)
    street(p, 2, [(138, 374), (258, 374.5), (258, 466), (138, 469)], (377, 379.5), ar, [(142, 383, 210, 394), (142, 411, 210, 415), (142, 459, 232, 465)])
    hang(p, pier(), [(528, 214.3), (627.4, 234.4), (627, 337.2), (529.8, 333.4)], (41, 42, 47), 21, .55, over_=ell(p.im, 580.5, 223, 4, 4))
    hang(p, bluebonnets(), [(1388.6, 98.2), (1541.3, 86.2), (1541, 222.6), (1387.4, 229.2)], (50, 41, 38), 20, .85)
