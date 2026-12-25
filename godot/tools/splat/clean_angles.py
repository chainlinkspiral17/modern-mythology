#!/usr/bin/env python3
"""clean_angles.py — a place's painted angles ready to be laid on its set (draft 1, 2026-12-25).

An early step of the painting tool laid stretched paint back over the sharp
pictures (Andy: "smeared"). Those are made again here from what the painter
sent (or its patched copy, patch.py), as Hero Studio's own "again, for nothing" button does. It buys nothing and
writes only into --work; the ANGLES folder stays as it is.

  python3 clean_angles.py --angles FOLDER --plan plans/v5_riverfront.json --work FOLDER [--most 16]
leaves --work/painted/v000.png …"""
import argparse, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import angle_tool as t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--angles', required=True); ap.add_argument('--plan', required=True); ap.add_argument('--work', required=True); ap.add_argument('--most', type=int, default=99); ap.add_argument('--model', help='the 3D set it is laid on: built first if it is not here yet, or older than its builder'); a = ap.parse_args(); out = os.path.abspath(a.work); at = os.path.abspath(a.angles)
    if a.model: t.built(a.model, True)
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out + '/painted'); os.makedirs(out + '/ask')
    for f in os.listdir(at):
        if os.path.isfile(at + '/' + f) and f.endswith(('.png', '.json', '.txt')): os.symlink(at + '/' + f, out + '/' + f)
    ks = [k for k in range(a.most) if os.path.exists('%s/painted/v%03d.png' % (at, k))]; old = []
    for k in ks:
        n = '%s/painted/v%03d.json' % (at, k); note = json.load(open(n)) if os.path.exists(n) else {}; back = '%s/ask/v%03d.back.png' % (at, k)
        for e in ('png', 'json', 'fits.png'):
            if os.path.exists('%s/painted/v%03d.%s' % (at, k, e)): shutil.copy('%s/painted/v%03d.%s' % (at, k, e), out + '/painted/')
        if note.get('take', 1) < 2 and os.path.exists(back): old.append(k)
    if old and os.path.exists(out + '/views.json'):
        views = json.load(open(out + '/views.json')); plan = t.read_plan(a.plan); old.sort(key=lambda k: (k > 0, os.path.getmtime('%s/ask/v%03d.back.png' % (at, k)), k))
        for k in old: os.remove('%s/painted/v%03d.png' % (out, k))
        for k in old:
            try: t.take(out, k, t.sent(at, k), views, plan, write=False)
            except Exception as e: print('painting %d stays as it is (%s)' % (k + 1, e)); shutil.copy('%s/painted/v%03d.png' % (at, k), out + '/painted/')
    print('%d paintings, %d of them made again from the painter\'s own pictures' % (len(ks), len(old)))


if __name__ == '__main__': main()
