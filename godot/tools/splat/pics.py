"""pics.py — pictures in and out with OpenCV alone, which every machine that paints has (2026-12-25). Red, green, blue."""
import cv2, numpy as np


def read(path):
    a = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
    if a is None: raise ValueError('not a picture: %s' % path)
    return a[..., ::-1].copy()


def coded(a, kind='.png', *how):
    ok, b = cv2.imencode(kind, np.ascontiguousarray(np.asarray(a)[..., ::-1]), list(how))
    if not ok: raise ValueError('could not write a ' + kind)
    return b.tobytes()


def save(path, a): open(path, 'wb').write(coded(a, path[path.rindex('.'):]))
def webp(a, q=93): return coded(a, '.webp', cv2.IMWRITE_WEBP_QUALITY, q)
