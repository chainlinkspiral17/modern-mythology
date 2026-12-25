#!/usr/bin/env python3
"""check_character.py — is this character ready for a scene?

DRAFT 1 (2026-12-24). Every check here is a fault Andy found by eye: the chin
that stayed behind when John's head turned, the stranger's half a hood, the
mouth that did not move, the limbs that lost mass and twisted like paper. The
figure stands in a plain room and is put through it: seen from all sides, head
each way, hands turned, sitting, walking, saying a recorded line. Out come
check.json (what was measured, what to mend) and sheet.jpg (what it looks like),
which the Hero Tool shows before anybody puts the figure into a scene.

  python3 godot/tools/figure/check_character.py john_frank_live --out DIR [--godot godot]
"""
import argparse, glob, json, os, shutil, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, HERE)
import joints as jt
from rig_body import read
NEED = ['v_aa', 'v_eh', 'v_ee', 'v_oh', 'v_oo', 'v_mm', 'v_ff', 'v_ll', 'v_ss']; LINE = 'vol5_ch0_frasier/012'; ME = 'frasier'          # one line for everybody; the track says who speaks it


def film(model):
    cue = lambda **k: dict({'who': ME, 'at': [0, 0, 0], 'yaw': 0, 'do': 'stand', 'look': [0, 1.55, 6], 'now': True}, **k)
    shot = lambda name, frm, look, fov, cues, t=3: dict(name=name, **{'from': frm}, look=look, fov=[fov, fov], t=t, hand=0, fx={'lens': 0}, cues=cues)
    hand = lambda x, at, f, p, c=.2: {'at': at, 'fingers': f, 'palm': p, 'curl': c}
    front, close = [0, 1.05, 4.6], [0, 1.6, 1.15]
    shots = [shot('front', front, [0, .92, 0], 27, [cue()]), shot('left', [4.6, 1.05, 0], [0, .92, 0], 27, [cue()]), shot('back', [0, 1.05, -4.6], [0, .92, 0], 27, [cue()]),
             shot('head left and right', close, [0, 1.6, 0], 24, [cue(look=[4, 1.55, 2.6], now=True), cue(look=[-4, 1.55, 2.6], now=False, at_s=1.6)]),
             shot('back of the head', [.7, 1.75, -1.1], [0, 1.6, 0], 26, [cue()]),
             shot('hands', [0, 1.3, 2.3], [0, 1.15, 0], 30, [cue(do='hands', r=hand(-1, [-.16, 1.15, .42], [.2, .1, 1], [0, 1, .1]), l=hand(1, [.16, 1.15, .42], [-.2, 0, 1], [0, -1, .1])), cue(do='hands', now=False, at_s=1.2, r=hand(-1, [-.24, 1.42, .30], [0, 1, .2], [0, -.2, 1]), l=hand(1, [.30, 1.02, .30], [0, .2, 1], [-1, 0, 0]))], 4),
             shot('reaching', [2.0, 1.4, 1.9], [0, 1.2, .1], 32, [cue(do='hands', r=hand(-1, [-.25, 1.35, .55], [0, 0, 1], [0, -1, 0]), l=hand(1, [.12, 1.62, .16], [-.4, .8, 0], [-.8, -.1, -.3]))]),
             shot('sitting', [1.7, 1.1, 2.6], [0, .75, 0], 32, [cue(do='sit', seat=.46)]), shot('walking', [2.6, 1.0, 2.6], [0, .9, 0], 32, [cue(at=[-1.3, 0, 0], yaw=1.5708, do='walk', to=[1.3, 0, 0], speed=.95, look=None)], 2.6),
             shot('speaking', close, [0, 1.58, 0], 17, [cue(), {'at_s': .1, 'say': LINE}], 4.4)]
    return {'splat': '', 'brush': False, 'light': {'ambient': [.75, .8, .9], 'ambient_energy': .55, 'lamps': [{'at': [1.6, 2.6, 2.6], 'energy': 2.2, 'range': 9, 'color': [1, .95, .88]}, {'at': [-2.2, 2.4, -2.4], 'energy': 1.2, 'range': 9, 'color': [.8, .88, 1]}]},
            'cast': {ME: {'model': model, 'at': [0, 0, 0], 'yaw': 0, 'key': [1.0, 1, .9, .8], 'lift': .3}}, 'shots': shots}


def shell(glb):
    """shapes for the mouth, and bones"""
    J, B = read(glb); names = [n.get('name', '') for n in J['nodes']]; shapes = {t for m in J['meshes'] for t in m.get('extras', {}).get('targetNames', [])}; f = jt.Figure(glb)
    fingers = sum(any(k in n.lower() for k in ('index', 'middle', 'ring', 'pinky', 'fing')) for n in names)
    return dict(shapes=sorted(shapes), bones=len(J['skins'][0]['joints']), fingers=fingers, fig=f)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('model'); ap.add_argument('--out', required=True); ap.add_argument('--godot', default=os.environ.get('GODOT', 'godot')); ap.add_argument('--size', default='960x960'); ap.add_argument('--keep', action='store_true'); ap.add_argument('--skin', help='measure this file in the same poses instead'); a = ap.parse_args()
    glb = os.path.join(GODOT, 'assets/3d/characters/heroes', a.model + '.glb'); os.makedirs(a.out, exist_ok=True); tell = []
    say = lambda what, ok, words: (tell.append(dict(what=what, ok=bool(ok), says=words)), print(('ok    ' if ok else 'MEND  ') + what + ': ' + words))
    J = json.loads(open(glb, 'rb').read()[20:20 + int.from_bytes(open(glb, 'rb').read(16)[12:16], 'little')]); names = [n.get('name') for n in J['nodes']]
    if 'arm_l' not in names: raise SystemExit('%s has no body bones the game knows: tools/figure/rig_body.py or adopt_rig.py first' % a.model)
    s = shell(a.skin or glb); f = s['fig']; name = '_check_' + a.model; spec = os.path.join(GODOT, 'resources/stages', name + '.json'); json.dump(film(a.model), open(spec, 'w')); tmp = os.path.join(a.out, 'stills'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); poses = os.path.join(a.out, 'poses.jsonl')
    cmd = a.godot.split() + ['--path', GODOT, '--rendering-driver', 'opengl3', '--audio-driver', 'Dummy', '--resolution', a.size, 'res://tools/StageFilm.tscn', '--', '--film', 'resources/stages/%s.json' % name, '--stills', os.path.abspath(tmp), '--poses', os.path.abspath(poses), '--room', '0']
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); os.remove(spec); pics = sorted(glob.glob(tmp + '/*.jpg'))
    if len(pics) < 10: print(r.stdout[-1500:]); raise SystemExit('Godot took no pictures')
    rows = [json.loads(l) for l in open(poses) if l.endswith('}\n')]

    miss = [v for v in NEED if v not in s['shapes']]; say('mouth', not miss, 'nine speech shapes, matched to the voice' if not miss else 'it cannot speak: no %s. wrap_hero.py gives it a mouth' % ', '.join(miss))
    # the jaw goes with the head: points round the mouth, seen from the head's bone, in every pose
    head, neck = f.at[f.id['head']], f.at[f.id['neck']]; top = f.P[:, 1].max(); near = f.P[(f.P[:, 1] > head[1] - .03) & (f.P[:, 2] > head[2] + .03) & (np.abs(f.P[:, 0]) < .06)]; chin = near[:, 1].min() if len(near) else head[1]; k = np.where((f.P[:, 1] > head[1] - .01) & (f.P[:, 1] < head[1] + .13) & (f.P[:, 2] > head[2] + .05) & (np.abs(f.P[:, 0] - head[0]) < .05))[0]
    lag = 1000 * max((np.linalg.norm((f.pose(row['who'][ME], k) - np.array(row['who'][ME]['head'][:3])) @ jt.qmat(np.array([row['who'][ME]['head'][3:]]))[0] - (f.P[k] - head), axis=1).max() for row in rows), default=0) if len(k) else 0
    say('jaw', lag < 6, 'chin and mouth stay with the skull (%.0f mm at most)' % lag if lag < 6 else 'part of the face stays behind by %.0f mm when the head turns: fix_neck.py' % lag)
    say('head and hood', True, 'yours to judge: look at the back of the head in the pictures, for frayed hair or half a hood')
    say('hands', True, '%d finger bones a hand%s' % (s['fingers'] // 2, '' if s['fingers'] > 8 else ': the fingers move together'))
    thin, far = {}, {}
    for row in rows:
        q = row['who'][ME]
        for sd in '_l', '_r':
            for limb, (chain, sites, own) in jt.LIMBS.items():
                ch = [c + sd for c in chain]; rest = f.at[[f.id[c] for c in ch]]; line = np.array([q[c][:3] for c in ch]); key = (sd, limb)
                if key not in thin:
                    mine = f.full[:, [i for i, n in enumerate(f.names) if n.endswith(sd) and n.split('_')[0] in own]].sum(1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rest, axis=0), axis=1))]; t0, r0 = jt.along(f.P, rest); thin[key] = {}
                    for site, (i, u) in sites.items(): kk = np.where((np.abs(t0 - (L[i] + u * (L[min(i + 1, len(L) - 1)] - L[i]))) < .022) & (mine > .8) & (r0 < .16) & (r0 > .012))[0]; thin[key][site] = (kk, r0[kk], [])
                for site, (kk, r_, seen) in thin[key].items():
                    if len(kk) > 11: seen.append(100 * np.median(jt.along(f.pose(q, kk), line)[1] / r_))
    worst = {}
    for (sd, _), sites in thin.items():
        for site, (_, _, seen) in sites.items():
            if seen: worst[site] = min(worst.get(site, 100), float(np.percentile(seen, 5)))
    bad = {k_: v for k_, v in worst.items() if v < (65 if k_ in ('shoulder', 'upper arm', 'hip', 'elbow') else 75)}
    say('joints', not bad, 'every limb keeps its thickness (thinnest: %s %.0f%%)' % min(((k_, v) for k_, v in worst.items()), key=lambda x: x[1]) if not bad else 'it deflates at the ' + ', '.join('%s (%.0f%%)' % x for x in bad.items()) + ': soft_joints.py')

    import cv2
    order = [json.loads(json.dumps(x))['name'] for x in film(a.model)['shots']]; tiles = []
    for i, nm in enumerate(order):
        for ab in ('ab' if nm in ('head left and right', 'hands', 'speaking') else 'b'):
            p = os.path.join(tmp, 'n%02d_0%s.jpg' % (i, ab)); im = cv2.resize(cv2.imread(p), (480, 480), interpolation=cv2.INTER_AREA); cv2.putText(im, nm, (12, 466), cv2.FONT_HERSHEY_SIMPLEX, .6, (235, 235, 235), 1, cv2.LINE_AA); tiles.append(im)
    while len(tiles) % 5: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(os.path.join(a.out, 'sheet.jpg'), np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); shutil.rmtree(tmp); a.keep or os.remove(poses)
    print('   thickness: ' + '  '.join('%s %.0f' % x for x in worst.items()))
    json.dump(dict(model=a.model, made=os.path.getmtime(glb), ready=all(x['ok'] for x in tell), checks=tell, thinnest={k_: round(v) for k_, v in worst.items()}), open(os.path.join(a.out, 'check.json'), 'w'), indent=1); print('ready for a scene' if all(x['ok'] for x in tell) else 'not ready yet')


if __name__ == '__main__':
    main()
