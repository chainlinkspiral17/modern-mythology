"""set_read.py — the corners of a NAME.set.bin, whichever way they are kept (draft 1, 2027-01-01).

Most sets keep a corner as five whole numbers (10 bytes). A set with a street and a
sky round it keeps them exact ("exact" in its head, paint_set.py save()): first all the places as
3 x f32, then all the texture places as 2 x f32 (20 bytes a corner). Every tool that opens a set asks here.

  python3 set_read.py FILE…    how far apart the steps are that its corners are rounded to; fails past .3 mm
"""
import gzip, json, struct, sys
import numpy as np

COARSE = .0003      # metres. Paper on a desk is .5 mm, a coat of plaster on brick 16 mm: a set rounded to a centimetre flickers and breaks into shards


def corners(h, raw):
    """(places in metres, texture places 0..1, bytes a corner takes)"""
    n = h['points']
    if h.get('exact'):
        return np.frombuffer(raw, '<f4', n * 3).reshape(-1, 3).astype('f8'), np.frombuffer(raw, '<f4', n * 2, n * 12).reshape(-1, 2).astype('f8'), 20
    v = np.frombuffer(raw, '<u2', n * 5).reshape(-1, 5).astype('f8') / 65535
    return np.array(h['low']) + np.array(h['span']) * v[:, :3], v[:, 3:], 10


def head(path):
    with open(path, 'rb') as f:
        assert f.read(4) == b'MMP1', path
        return json.loads(f.read(struct.unpack('<I', f.read(4))[0]))


def step(h):
    """the coarsest step, in metres"""
    return 0. if h.get('exact') else max(h['span']) / 65535


if __name__ == '__main__':
    bad = 0
    for p in sys.argv[1:]:
        s = step(head(p)); bad += s > COARSE
        print('%-6s %6.2f mm  %s' % ('COARSE' if s > COARSE else 'ok', s * 1000, p))
    sys.exit(bad > 0)
