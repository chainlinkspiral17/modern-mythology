"""The painted water of the sprinklers, taken out of the paintings an opening shot leans on: it moves in the film (PlaceLife's "sprays")."""
import numpy as np, cv2

# as painted, in a picture 2048 wide, counted from 0: the way of the water, how thick with its mist, and what stands there that stays
ARC = [(1336, 657), (1290, 639), (1230, 616), (1170, 596), (1110, 582), (1050, 578), (990, 580), (930, 590), (870, 607), (800, 638), (735, 672), (670, 710), (610, 750), (552, 783)]
WATER = {
    22: [(ARC, 30), ([(x, y + 18) for x, y in ARC[:6]], 52), ([(x - 4, y - 4) for x, y in ARC[8:]], 84)],
    8: [([(1254, 852), (1190, 806), (1120, 754), (1040, 706), (960, 676), (880, 660), (800, 655)], 46), ([(1150, 790), (1060, 730), (960, 700), (850, 685)], 70), ([(136, 636), (190, 604), (250, 582), (330, 562)], 34)],
    15: [([(925, 612), (965, 578), (1034, 546), (1090, 560), (1118, 590)], 46), ([(0, 582), (60, 552), (130, 540), (200, 556), (286, 602)], 58), ([(1984, 752), (1900, 700), (1820, 662), (1740, 636)], 64)],
}
WATER[3] = [([(362, 915), (320, 868), (270, 815)], 46), ([(300, 850), (240, 790), (170, 735)], 110), ([(200, 770), (110, 700), (20, 650)], 170), ([(330, 905), (240, 860), (130, 830), (10, 800)], 110)]
STAYS = {3: (356, 905, 408, 990), 22: (1308, 663, 1400, 800), 8: (1244, 846, 1290, 890)}


def better(P):
    from lay_paint import without
    P = np.array(P); h, w = P.shape[1:3]; k = w / 2048
    for n, ways in WATER.items():
        if n >= len(P): continue
        m, head = np.zeros((h, w), np.uint8), np.zeros((h, w), bool)
        for way, wide in ways: cv2.polylines(m, [(np.array(way, np.float32) * k).round().astype(np.int32)], False, 255, max(1, int(wide * k)), cv2.LINE_AA)
        if n in STAYS: a, b, c, d = (int(v * k) for v in STAYS[n]); head[max(0, b - int(23 * k)):d, a - 8:c] = True; m[b:d, a:c] = 0
        if n == 22: m[:, int(1336 * k):] = 0
        P[n] = without(P[n], m > 60, ways=(0, 70, -70, 110, -110, 160, -160, 220, -220, 300, -300), never=head)
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from harmony_creek_sign import onto
    return onto(P)      # HARMONY CREEK on the tank, wherever a painting has a tree there


def shape(T, W, names):
    """the painted crowns are leafier than the set's: each is made a little larger, so that a whole painted tree, with a rim of the sky behind it, moves as one"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    T = np.array(T, np.float32)
    for n, name in enumerate(names):
        at = np.where(W == n)[0]
        if name == 'Yard_Trees':
            t = T[at]; q = np.unique(np.round(t.reshape(-1, 3) * 200).astype(int), axis=0, return_inverse=True)[1].reshape(-1, 3); k = q.max() + 1
            c = connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (k, k)), directed=False)[1][q[:, 0]]
            for i in np.where(np.bincount(c) >= 200)[0]:
                v = t[c == i]; lo, hi = v.reshape(-1, 3).min(0), v.reshape(-1, 3).max(0)
                if lo[1] > 1.5: mid, half = (lo + hi) / 2, (hi - lo) / 2; t[c == i] = mid + (v - mid) * ((half + (.75, .7, .75)) / half * 1.06)
            T[at] = t
        elif name.startswith('land_ball_'): v = T[at]; mid = (v.reshape(-1, 3).min(0) + v.reshape(-1, 3).max(0)) / 2; T[at] = mid + (v - mid) * 1.3
        elif name.startswith('FarTrees'): v = T[at]; y = v[..., 1]; v[..., 1] = y + np.clip((y - 2.5) / 4, 0, 1) * (2.6 if name.endswith('Near') else 4.); T[at] = v
    return T
