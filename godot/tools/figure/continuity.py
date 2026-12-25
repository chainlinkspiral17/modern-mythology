#!/usr/bin/env python3
"""continuity.py — does one picture agree with the next? (draft 1, 2026-12-24)

Andy: "FT isn't holding the phone, his hand is pushing through it unnaturally,
hard cuts with him not holding it from the same camera angle. Basic continuity
errors." This reads what StageFilm --joins wrote (who and what is in the
picture, step by step) and names:
  pops      a thing or a person that comes, goes or jumps while we are looking
  vanished  a thing in the picture before a cut that is gone or elsewhere after
            it, though the place it was is still in the picture
  jump cut  two shots in a row from nearly the same camera with people moved
  returned  a camera we come back to, with a thing in the picture that was not
            there last time (or the other way round) and nobody seen moving it
  holding   a hand that is told to hold, and the thing too far from it

  python3 godot/tools/figure/continuity.py JOINS.jsonl… [--scene NAME]
"""
import argparse, json
import numpy as np
IN = lambda s, m=0.0: -m < s[0] < 1 + m and -m < s[1] < 1 + m and s[2] > 0
far = lambda a, b: float(np.linalg.norm(np.array(a) - np.array(b)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('joins', nargs='+'); a = ap.parse_args(); total = 0
    for path in a.joins:
        rows = [json.loads(l) for l in open(path) if l.endswith('}\n')]; says = []; last = {}; shots = []
        for r in rows:
            if not shots or (shots[-1][0]['node'], shots[-1][0]['shot']) != (r['node'], r['shot']): shots.append([])
            shots[-1].append(r)
        tell = lambda r, kind, what: says.append('  %-9s node %s shot %d (%s) %.1f s: %s' % (kind, r['node'], r['shot'], r['id'] or 'own camera', r['t'], what))
        for n, S in enumerate(shots):
            for p, q in zip(S[1:], S[2:]):                                     # while we look (the first step belongs to the cut)
                for id in sorted(set(p['props']) | set(q['props'])):
                    x, y = p['props'].get(id), q['props'].get(id)
                    if not y and IN(x['see']): tell(q, 'pops', '%s goes from the picture%s' % (id, ' (hidden against a body?)' if x['held'] else ''))
                    elif not x and IN(y['see']): tell(q, 'pops', '%s comes into the picture%s' % (id, ' (hidden against a body?)' if y['held'] else ''))
                    elif x and y and far(x['at'], y['at']) > .06 and (IN(x['see']) or IN(y['see'])): tell(q, 'pops', '%s jumps %.0f cm' % (id, 100 * far(x['at'], y['at'])))
                for id in sorted(set(p['who']) | set(q['who'])):
                    x, y = p['who'].get(id), q['who'].get(id)
                    if bool(x) != bool(y): 
                        if IN((x or y)['see_head']): tell(q, 'pops', '%s %s' % (id, 'comes' if y else 'goes'))
                    elif far(x['at'], y['at']) > .25 and (IN(x['see_head']) or IN(y['see_head'])): tell(q, 'pops', '%s jumps %.1f m' % (id, far(x['at'], y['at'])))
            for r in S[::15]:
                for id, x in r['props'].items():
                    if x['held'] and IN(x['see']):
                        d = min([far(x['at'], w[h]) for w in r['who'].values() for h in ('hand_l', 'hand_r')] or [9])
                        if d > .24: tell(r, 'holding', '%s is %.0f cm from the hand that has it' % (id, 100 * d)); break
            if n:
                p, q = shots[n - 1][-1], S[min(2, len(S) - 1)]
                same = p['id'] and p['id'] == q['id']
                for id, x in p['props'].items():
                    y = q['props'].get(id)
                    if IN(x['see'], -.03) and same and (not y or far(x['at'], y['at']) > .08): tell(q, 'vanished', '%s was in this same picture a moment ago and is %s' % (id, 'gone' if not y else 'elsewhere'))
                for id, y in q['props'].items():
                    if same and id not in p['props'] and IN(y['see'], -.03): tell(q, 'vanished', '%s was not in this same picture a moment ago' % id)
                both = [i for i in p['who'] if i in q['who']]
                for id in both:
                    x, y = p['who'][id], q['who'][id]
                    if not (IN(x['see_head']) and IN(y['see_head'])): continue
                    if same and far(x['at'], y['at']) > .15: tell(q, 'jump cut', '%s has moved %.1f m in the same picture' % (id, far(x['at'], y['at'])))
                    for h in ('hand_l', 'hand_r'):
                        if IN(x['see_' + h]) and IN(y['see_' + h]) and far(x['at'], y['at']) < .15 and far(x[h], y[h]) > .16: tell(q, 'vanished', "%s's %s is %.0f cm from where it was before the cut" % (id, 'left hand' if h[-1] == 'l' else 'right hand', 100 * far(x[h], y[h])))
                if same and set(p['who']) != set(q['who']):
                    for id in set(p['who']) ^ set(q['who']):
                        if IN((p['who'].get(id) or q['who'].get(id))['see_head']): tell(q, 'jump cut', '%s %s in the same picture' % (id, 'appears' if id in q['who'] else 'is gone'))
            cam = S[0]['id']
            if cam and cam in last and shots[n - 1][0]['id'] != cam:           # we were here before
                was = last[cam]; now = S[min(3, len(S) - 1)]
                for id in sorted(set(was['props']) | set(now['props'])):
                    x, y = was['props'].get(id), now['props'].get(id)
                    if bool(x) != bool(y) and IN((x or y)['see'], -.05): tell(now, 'returned', '%s is %s; the last time we saw this picture (node %s) it was%s' % (id, 'here' if y else 'gone', was['node'], ' not' if y else ''))
            if cam: last[cam] = S[-1]
        print('%s: %d cuts, %s' % (path.split('/')[-1], len(shots) - 1, '%d things to look at' % len(says) if says else 'nothing out of place')); print('\n'.join(says)); total += len(says)
    return total


if __name__ == '__main__': main()
