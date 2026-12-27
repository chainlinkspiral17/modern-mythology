#!/usr/bin/env python3
"""scene_poses.py — every pose the staged scenes really use, for hard_poses.py (draft 1, 2026-12-27)

hard_poses.py asks what a body must be able to do. This one asks what it is made to
do: Graciela bent over her rosary and Mr. Henderson hanging a print passed the 23
hard poses and tore in their own rooms. It plays every beat of a scene with nothing
drawn and no set (the things people hold and sit on stay), and writes down where
every bone was. No paintings and no packs are needed for it, only the bodies.

  python3 scene_poses.py OUT_FOLDER [--root GODOT_FOLDER] [--godot PROGRAM] [--jobs 5] [SCENE …]     -> OUT/SCENE.ACT.jsonl and OUT/index.json (who wore which body)
  python3 scene_poses.py OUT_FOLDER --judge FIGURE.glb …       the worst pose of each body in its own scenes
"""
import argparse, glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE))


def acts(root, scene):
    """[(act, set, [(node, shot), …])] of one stage file"""
    R = root + '/resources/stages/'; d = json.load(open(R + scene + '.json'))
    if 'shots' in d: return [('0', d, [(str(i), s) for i, s in enumerate(d['shots'])])]
    out = []
    for a in d.get('acts', [d]):
        if 'beats' in a and 'set' in a: out.append((str(a.get('from', 0)), json.load(open(R + 'sets/' + a['set'] + '.json')), [(n, s) for n in sorted(a['beats'], key=lambda x: int(''.join(c for c in x if c.isdigit()) or 0)) for s in a['beats'][n]]))
    return out


def bare(spec, shots):
    """the same people, things and light, with no place round them"""
    s = {k: v for k, v in spec.items() if k not in ('wings', 'rooms', 'sound', 'life', 'laid', 'city', 'outlook', 'relief', 'shots', 'sky', 'mirror')}
    s.update(splat='', brush=False, shots=[{**{k: v for k, v in q.items() if k not in ('wing', 'fx', 'sound')}, 't': q.get('t', 6.)} for _, q in shots]); return s


def play(root, godot, out, scene, act, spec, shots):
    n = '_poses_%s_%s' % (scene, act); p = root + '/resources/stages/%s.json' % n; f = '%s/%s.%s.jsonl' % (out, scene, act)
    json.dump(bare(spec, shots), open(p, 'w'))
    try: r = subprocess.run(['xvfb-run', '-a', godot, '--path', root, '--rendering-driver', 'opengl3', '--audio-driver', 'Dummy', '--resolution', '320x180', 'res://tools/StageFilm.tscn', '--', '--film', 'resources/stages/%s.json' % n, '--stills', out, '--dry', '1', '--poses', f], capture_output=True, text=True, timeout=1500)
    finally: os.remove(p)
    bad = [l for l in (r.stdout + r.stderr).splitlines() if 'SCRIPT ERROR' in l]
    return f, {i: c.get('model') for i, c in spec.get('cast', {}).items()}, [q[0] for q in shots], bad[:2]


def judge(out, glbs):
    import hard_poses as hp, numpy as np
    ix = json.load(open(out + '/index.json'))
    for g in glbs:
        name = os.path.basename(g)[:-4]; b = hp.Body(g); all_ = []
        for f, e in ix.items():
            who = [w for w, m in e['cast'].items() if m == name]
            if not who: continue
            last = None
            for l in open('%s/%s' % (out, f)):
                r = json.loads(l); w = next((r['who'][x] for x in who if x in r['who']), None)
                if not w: continue
                pose = {k: v for k, v in w.items() if isinstance(v, list) and len(v) == 7}; q = np.array([pose[k] for k in sorted(pose)])
                if last is not None and np.abs(q - last).max() < .06: continue      # nobody moved
                last = q; v = b.judge(pose, False); all_.append((len(v['tears']), len(v['seams']), round(v['sheet']), f.rsplit('.', 1)[0] + ' node ' + e['nodes'][int(r['node'])], round(r['t'], 1)))
        say = []
        for i, what in enumerate(('tears', 'seams', 'sheet')):
            if all_: w = max(all_, key=lambda x: x[i]); say.append('%s %d%s' % (what, w[i], ' (%s, limit %d: MEND)' % (w[3], hp.LIMIT[what]) if w[i] > hp.LIMIT[what] else ''))
        print('%-22s %4d poses  ' % (name, len(all_)), '; '.join(say) or 'in no scene', flush=True)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('out'); a.add_argument('scenes', nargs='*'); a.add_argument('--root', default=GODOT); a.add_argument('--godot', default='godot'); a.add_argument('--jobs', type=int, default=5); a.add_argument('--judge', action='store_true'); a = a.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.judge: return judge(a.out, a.scenes)
    S = a.scenes or [os.path.basename(p)[:-5] for p in sorted(glob.glob(a.root + '/resources/stages/vol*_ch*.json'))]; ix = json.load(open(a.out + '/index.json')) if os.path.exists(a.out + '/index.json') else {}
    with ThreadPoolExecutor(a.jobs) as ex:
        for f, cast, nodes, bad in ex.map(lambda j: play(a.root, a.godot, a.out, *j), [(s, *x) for s in S for x in acts(a.root, s)]):
            ix[os.path.basename(f)] = dict(cast=cast, nodes=nodes); print(os.path.basename(f), len(nodes), 'shots', *bad, flush=True); json.dump(ix, open(a.out + '/index.json', 'w'))


if __name__ == '__main__': main()
