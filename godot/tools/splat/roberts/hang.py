#!/usr/bin/env python3
"""hang.py (RB=work folder): where angle 4's painter hung the three dining photos, told by hand, because thing_fit.py takes one frame for the next. Run after rims.py, before a fresh bake (2027-01-02)"""
import numpy as np, json, os, cv2
RB = os.environ.get('RB', '.'); T = RB + '/things.npz'; z = dict(np.load(T)); n = [str(x) for x in z['names']]; a = list(z['ks']).index(3); w = n.index('Partition')
SET = {0: [(156, 417), (214, 416), (222, 464), (164, 465)], 1: [(227, 396), (274, 395), (284, 460), (237, 461)], 2: [(295, 420), (339, 420), (347, 476), (303, 476)]}        # the frames' corners in the set's own picture of angle 4 (2048 wide)
ART = {0: [(103, 312), (179, 312), (183, 385), (106, 386)], 1: [(198, 282), (266, 282), (271, 379), (203, 379)], 2: [(287, 315), (348, 315), (352, 389), (292, 390)]}        # and in the painting
for o in ('own', 'own0'):
    for k in SET: z[o][a][z[o][a] == n.index('DPhoto%d' % k)] = w
for k in SET:
    i = n.index('DPhoto%d' % k); H = cv2.getPerspectiveTransform(np.float32(SET[k]), np.float32(ART[k])); z['score'][a, i] = .9
    for h in ('H', 'H0'): z[h][a, i] = H
    for o in ('own', 'own0'): m = np.ascontiguousarray(z[o][a]); cv2.fillConvexPoly(m, np.round(np.array(ART[k]) / 2).astype(np.int32), int(i)); z[o][a] = m
np.savez_compressed(T, **z)
