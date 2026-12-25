#!/usr/bin/env python3
"""check_mouths.py — nobody speaks in a staged scene with a still mouth.

DRAFT 1 (2026-12-24). Andy: "stranger not lip synced. That'll need to be on
models going forward that are speaking." For every scene in resources/stages:
each voiced line needs its mouth track (tools/voice/lipsync.py), and each
speaker who stands in the set needs a model with the nine mouth shapes that is
not told to keep its face still. A character with lines is ready when this is
quiet. Exit code 1 when anything is missing.

  python3 godot/tools/voice/check_mouths.py [scene …]
"""
import glob, json, os, struct, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
NEED = ['v_aa', 'v_eh', 'v_ee', 'v_oh', 'v_oo', 'v_mm', 'v_ff', 'v_ll', 'v_ss']


def shapes(glb):
    b = open(glb, 'rb').read(); J = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    return {n for m in J['meshes'] for n in m.get('extras', {}).get('targetNames', [])}


def main():
    at = lambda *p: os.path.normpath(os.path.join(ROOT, *p)); bad = 0
    names = sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(at('resources/stages/vol*.json')))
    for s in names:
        st = json.load(open(at('resources/stages', s + '.json'))); sc = at('resources/scenes', s.split('_')[0], s + '.json')
        if 'set' not in st or not os.path.exists(sc): continue
        cast = json.load(open(at('resources/stages/sets', st['set'] + '.json')))['cast']; tr = at('resources/lipsync', s + '.json'); T = json.load(open(tr)) if os.path.exists(tr) else {}
        said, off = {}, {}
        for i, n in enumerate(json.load(open(sc))['nodes']):
            if n.get('t') != 'say' or not n.get('voice'): continue
            who = n.get('char') or '?'; key = who.lower().split(' ')[0]; k = os.path.basename(n['voice']).rsplit('.', 1)[0]
            if key not in cast: off[who] = off.get(who, 0) + 1; continue
            said[key] = said.get(key, 0) + 1
            if not max((max(c) for c in T.get(k, {}).get('curves', {}).values()), default=0): bad += 1; print('  %s line %d: %s speaks (%s) and there is no mouth track' % (s, i, who, k))
        for key in said:
            c = cast[key]; miss = [v for v in NEED if v not in shapes(at('assets/3d/characters/heroes', c['model'] + '.glb'))]
            if miss: bad += 1; print('  %s: %s has no mouth that moves (%s): tools/figure/wrap_hero.py' % (s, key, c['model']))
            if c.get('face', True) is False: bad += 1; print('  %s: %s is told to keep a still face in sets/%s.json' % (s, key, st['set']))
        print('%-24s %s%s' % (s, ', '.join('%s %d' % x for x in said.items()) or 'nobody in the set speaks', '; heard only: ' + ', '.join('%s %d' % x for x in off.items()) if off else ''))
    print('every speaker has a mouth' if not bad else '%d to mend' % bad); sys.exit(bad > 0)


if __name__ == '__main__':
    main()
