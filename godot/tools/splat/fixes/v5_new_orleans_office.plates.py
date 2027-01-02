"""The three flat things on and behind Antonio's desk, whole (2027-01-01): python3 v5_new_orleans_office.plates.py PAINTED OUT
Every painting has other things lying on the desk, so the desk's wood comes from the window sill that one of them sees close up, the plaster under the window from the
wall beside it, both without the light that was painted on them, and the plan of the dining room he looks at is drawn: a plan, with its tables, at the size it lies there."""
import sys, os, cv2, numpy as np
P, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True); R = np.random.default_rng(5)
def square(n, q, w, h): return cv2.warpPerspective(cv2.imread('%s/v%03d.png' % (P, n)), cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [w, 0], [w, h], [0, h]])), (w, h), flags=cv2.INTER_AREA).astype('f')
def even(a, s, much=.92): b = cv2.GaussianBlur(a, (0, 0), s); return a / (b + 4) * (b.mean((0, 1)) * much + b * (1 - much))
def tone(a, c): return np.clip(a / a.mean((0, 1)) * np.array(c), 0, 255)
def over(a, w, h):
    a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0); a = np.tile(a, (3, 3, 1)); return a[:h, :w]
# the desk: 1.42 x .78 m at 900 to the metre
s = even(square(7, [(650, 1064), (975, 1000), (1010, 1120), (660, 1148)], 460, 150), 30); w, h = 1278, 702; d = np.zeros((h, w, 3), 'f')
for k in range(3): y0 = k * 234; b = over(s, w + 400, 300)[20 * k:20 * k + 234, 130 * k:130 * k + w]; d[y0:y0 + 234] = b * R.uniform(.92, 1.06); d[y0:y0 + 2] *= .45
Y, X = np.mgrid[0:h, 0:w].astype('f'); e = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); d = tone(d, (40, 66, 104)) * (1 + .5 * np.exp(-(e / 9) ** 2))[..., None] * (1.12 - .22 * X / w)[..., None]; cv2.imwrite(O + '/desk_top.png', np.clip(d, 0, 255))
# the plaster under the window: 2.2 x .96 m at 560
s = even(square(9, [(1760, 60), (2030, 60), (2030, 820), (1700, 800)], 330, 620), 40); w, h = 1232, 538; cv2.imwrite(O + '/wall_n_low.png', tone(over(s, w, h), (66, 108, 150)) * (.80 + .30 * np.linspace(1, 0, h))[:, None, None])
# the plan: .92 x .63 m at 1800
w, h = 1656, 1134; a = np.ones((h, w, 3), 'f') * np.array((126, 166, 194), 'f'); n = lambda g, k: (cv2.resize(R.random((g, g)).astype('f'), (w, h), interpolation=cv2.INTER_CUBIC)[..., None] - .5) * k; a *= 1 + n(5, .16) + n(40, .05) + n(300, .05); L = np.zeros((h, w), 'f')
def line(p, q, t=2, c=.72): cv2.line(L, tuple(map(int, p)), tuple(map(int, q)), c, t, cv2.LINE_AA)
def box(x0, y0, x1, y1, t=2, c=.72): [line(p, q, t, c) for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))]
def wall(p, q): (x0, y0), (x1, y1) = p, q; u = (0, 7) if y0 == y1 else (7, 0); line((x0 - u[0], y0 - u[1]), (x1 - u[0], y1 - u[1]), 3, .85); line((x0 + u[0], y0 + u[1]), (x1 + u[0], y1 + u[1]), 3, .85); [line((x0 + (x1 - x0) * t - 6, y0 + (y1 - y0) * t + 6), (x0 + (x1 - x0) * t + 6, y0 + (y1 - y0) * t - 6), 1, .5) for t in np.arange(.01, 1, 14 / max(abs(x1 - x0), abs(y1 - y0)))]
for x in range(60, w, 69): line((x, 40), (x, h - 40), 1, .10)
for y in range(60, h, 69): line((40, y), (w - 40, y), 1, .10)
box(40, 40, w - 40, h - 40, 3); wall((150, 160), (1180, 160)); wall((150, 160), (150, 900)); wall((150, 900), (560, 900)); wall((700, 900), (1180, 900)); wall((1180, 160), (1180, 420)); wall((1180, 560), (1180, 900)); wall((760, 160), (760, 430)); wall((760, 560), (760, 620)); wall((760, 620), (1180, 620))
cv2.ellipse(L, (560, 900), (140, 140), 0, 270, 360, .6, 2, cv2.LINE_AA); line((560, 900), (560, 760), 2, .6); cv2.ellipse(L, (1180, 560), (140, 140), 0, 180, 270, .6, 2, cv2.LINE_AA)
for x in (240, 400, 560, 680):
    for y in (270, 430, 600, 760):
        if x == 680 and y > 600: continue
        cv2.circle(L, (x, y), 34, .7, 2, cv2.LINE_AA); [cv2.circle(L, (int(x + 52 * np.cos(t)), int(y + 52 * np.sin(t))), 12, .6, 2, cv2.LINE_AA) for t in (.6, 2.2, 3.7, 5.3)]
box(830, 220, 1110, 300); [box(840 + 68 * i, 228, 896 + 68 * i, 292, 1, .5) for i in range(4)]; box(830, 380, 1110, 440); [cv2.circle(L, (860 + 55 * i, 410), 16, .6, 2, cv2.LINE_AA) for i in range(5)]; box(820, 690, 1120, 740); [cv2.circle(L, (845 + 62 * i, 780), 15, .6, 2, cv2.LINE_AA) for i in range(5)]
def words(t, x, y, k, c=.75, th=2): b = np.zeros((h, w), np.uint8); cv2.putText(b, t, (x, y), cv2.FONT_HERSHEY_SIMPLEX, k, 255, th, cv2.LINE_AA); np.maximum(L, b / 255. * c, out=L)
words('KITCHEN', 890, 350, .8); words('BAR', 930, 850, .8); words('DINING ROOM', 300, 530, .9)
for x0, x1, y, t in ((150, 760, 100, "31'-6\""), (760, 1180, 100, "21'-8\"")): line((x0, y), (x1, y), 1, .6); [line((x - 8, y + 8), (x + 8, y - 8), 2, .7) for x in (x0, x1)]; words(t, (x0 + x1) // 2 - 40, y - 10, .6, .7, 1)
box(1260, 800, w - 60, h - 60, 3); words('EMBER & ASH', 1280, 860, 1.05, .9, 3); words('GROUND FLOOR', 1280, 910, .75); words('SCALE 1/4" = 1\'-0"', 1280, 955, .6, .7, 1); line((1260, 980), (w - 60, 980)); words('A-101', 1280, 1045, 1.3, .9, 3); [line((1265, 210 + 34 * i), (1265 + R.integers(180, 330), 210 + 34 * i), 2, .42) for i in range(14)]
L = np.clip(L * (1 + n(60, .5)[..., 0]), 0, 1)[..., None]; a = a * (1 - L) + np.array((72, 62, 58), 'f') * L; cv2.ellipse(a, (1010, 960), (58, 58), 0, 0, 340, (96, 132, 160), 5, cv2.LINE_AA); Y, X = np.mgrid[0:h, 0:w].astype('f')
for x in (w * .33, w * .66): a *= (1 - .10 * np.exp(-((X - x) / 3) ** 2) + .05 * np.exp(-((X - x - 7) / 5) ** 2))[..., None]
cv2.imwrite(O + '/blueprint.png', np.clip(a * (.88 + .2 * X / w)[..., None], 0, 255)[::-1, ::-1])      # it lies the right way up for him, behind the desk
