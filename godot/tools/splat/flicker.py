#!/usr/bin/env python3
"""flicker.py — what flickers in a staged scene, measured (draft 1, 2027-01-01).

Andy: "Chapter 5 at Ember and Ash is full of flickering textures." Every check we had looked at one picture
at a time, and one picture cannot flicker. This looks at two with the camera turned by a pixel or so and nobody moving
(turned, not moved aside: what stands near would slide past what stands far, and that is not flicker):

  godot … res://tools/StageFilm.tscn -- --scene S --screen ultrawide --stills DIR --at .5 --near 1.5
  python3 flicker.py DIR [--worst 400]

A spot flickers when its colour in one picture is nowhere within two pixels of it in the other (an edge that
slides is not flicker). Writes flicker_NODE.png (the spots in red) and fails past --worst in a million.
Draft 2 targets: people who breathe between the two; long thin far things (wires) want their own measure.
"""
import argparse, glob, os, re, sys
import cv2, numpy as np

K = np.ones((5, 5), np.uint8)


def flips(a, b, lim):
    lo, hi = cv2.erode(b, K).astype(np.int16) - lim, cv2.dilate(b, K).astype(np.int16) + lim
    a = a.astype(np.int16)
    return ((a < lo) | (a > hi)).any(-1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('--worst', type=float, default=400); ap.add_argument('--lim', type=int, default=24)
    a = ap.parse_args(); bad, every = [], []
    for f in sorted(glob.glob(a.dir + '/*_near0.png')):
        x, y = cv2.imread(f), cv2.imread(f.replace('_near0', '_near1')); m = flips(x, y, a.lim) | flips(y, x, a.lim); v = m.mean() * 1e6; name = os.path.basename(f)[:-10]; every.append(v)
        if v > a.worst:
            bad.append((v, name)); o = x // 3; o[cv2.dilate(m.astype(np.uint8), K) > 0] = (60, 60, 255); cv2.imwrite('%s/flicker_%s.png' % (a.dir, name), o)
    print('%d shots, in a million spots %.0f flicker on average, %.0f at worst' % (len(every), np.mean(every), max(every)))
    for v, n in sorted(bad, reverse=True): print('  %-10s %6.0f' % (n, v))
    sys.exit(bool(bad))


if __name__ == '__main__': main()
