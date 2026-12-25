#!/usr/bin/env python3
"""ANGLES: what hangs on which wall of a room (Andy, 2026-12-24: "it keeps repeating wall hangings", "maybe label each wall as NESW").

Reads the room's built model and the artwork laid in it (tools/meshy_roster.json) and writes stages/walls/<plan>.json: every hanging,
window and door, its wall (N is -z, E is +x, S is +z, W is -x, as the builders name them) and its box in metres. angle_tool.py tells each
angle only what hangs on the walls it sees. Needs the model built (assets/3d/locales/<name>.glb); run it again when a builder moves a hanging.

  python3 walls.py v6_diego_bedroom        one room        python3 walls.py --all        every plan that is a room
A line changed or added by hand stays when it says "by_hand": true; with "drawn": true the set does not have the thing (the painter hung it,
and it was liked), so an empty frame is drawn there for the painter to fill; "unless": "Name" leaves it out for a model that has a part of
that name. angle_tool.py reads the model on the machine it runs on (here), so that it never tells of a hanging which a newer model has."""
import glob, json, os, re, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'stages', 'walls')
HANG = {'poster': 'poster', 'posters': 'posters', 'print': 'print', 'prints': 'prints', 'photo': 'photograph', 'photograph': 'photograph', 'photos': 'photographs', 'picture': 'picture', 'pictures': 'pictures', 'painting': 'painting', 'portrait': 'portrait', 'calendar': 'calendar', 'periodic': 'periodic table',
        'chart': 'chart', 'corkboard': 'corkboard', 'pinboard': 'pinboard', 'whiteboard': 'whiteboard', 'blackboard': 'blackboard', 'chalkboard': 'chalkboard', 'map': 'map', 'flag': 'flag', 'banner': 'banner', 'tapestry': 'tapestry', 'mirror': 'mirror', 'clock': 'clock', 'sign': 'sign', 'neon': 'neon sign',
        'menuboard': 'menu board', 'menu': 'menu board', 'plaque': 'plaque', 'certificate': 'certificate', 'diploma': 'diploma', 'crucifix': 'crucifix', 'cross': 'cross', 'guadalupe': 'picture of the Virgin of Guadalupe', 'sacredheart': 'picture of the Sacred Heart', 'icon': 'icon', 'pennant': 'pennant', 'mural': 'mural',
        'flyer': 'flyer', 'flyers': 'flyers', 'postcard': 'postcard', 'canvas': 'canvas', 'artwork': 'picture', 'frame': 'framed picture', 'framed': 'framed picture', 'pegboard': 'pegboard', 'notice': 'notice', 'license': 'framed licence', 'dartboard': 'dartboard', 'jersey': 'jersey', 'antlers': 'antlers', 'scoreboard': 'scoreboard'}
OPEN = {'window': 'window', 'door': 'door', 'doorway': 'doorway', 'closet': 'closet door', 'hatch': 'hatch', 'porthole': 'porthole'}
NOT = re.compile(r'(?i)view_|neighbor|bezel|rearview|car_|vehicle|wheel|_npc_|fridge|oven|stove|cabinet|dresser_|locker|toilet|drawer|floor|ceil|rug|lamp|curtain|laptop|monitor|phone|sidewalk|street|lot_|truck|jeep|counter|desk_|nightstand|cooler|freezer|washer|dryer|microwave|cash|register|above|below|fill|lintel|spandrel|pier|_base$|casing|_wall$|frame_shadow|handle|knob|sideboard|reach_in|pocket|glass_case')
OUT_OF = [('Ground_Street|Front_Street', 'a quiet street'), ('Facade', 'plain low shop fronts across it, other people\'s shops'), ('Parked_Car', 'a parked car'), ('House_|Front_House', 'houses across the street'), ('Ground_Lawn', 'a lawn'), ('Ground_Patio', 'a small patio'), ('Fence', 'a board fence'), ('Neighbor', 'the neighbours\' houses behind it'), ('Tree', 'a live oak'), ('AC_', 'an air conditioner'), ('Lamp_|Street_Light', 'a street lamp'), ('Sprinkler', 'a lawn sprinkler')]
NAMELESS = set('the a an framed small smaller large larger round square oil hall foyer dining kitchen hutch shelf gallery group front back side corridor lobby office one other first second third poster print photograph picture painting calendar canvas postcard artwork'.split())      # words that say nothing of what a picture shows
OWN = ['a windmill', 'a heron in the reeds', 'a field of sunflowers', 'a red barn', 'a sailing boat', 'a covered bridge', 'a row of beach huts', 'a mountain lake', 'an old locomotive', 'two horses at a gate', 'a lighthouse', 'a bowl of pears', 'a country church', 'a stone arch', 'geese in flight', 'a desert road', 'a pier at low water', 'a snowy lane']      # what a picture shows that the set does not say: each gets one of its own
SIDE = {'north': 'N', 'east': 'E', 'south': 'S', 'west': 'W', 'n': 'N', 'e': 'E', 's': 'S', 'w': 'W'}


def nodes(f):
    """the named meshes of a model, each with its box in the game's metres"""
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); out = []
    def mat(d):
        if 'matrix' in d: return np.array(d['matrix'], float).reshape(4, 4).T
        M = np.eye(4); x, y, z, w = d.get('rotation', [0, 0, 0, 1]); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(d.get('scale', [1, 1, 1])); M[:3, 3] = d.get('translation', [0, 0, 0]); return M
    def walk(i, T):
        d = j['nodes'][i]; T = T @ mat(d)
        if 'mesh' in d:
            c = [np.array([[x, y, z, 1] for x in (a['min'][0], a['max'][0]) for y in (a['min'][1], a['max'][1]) for z in (a['min'][2], a['max'][2])]) @ T.T for a in (j['accessors'][p['attributes']['POSITION']] for p in j['meshes'][d['mesh']]['primitives']) if 'min' in a]
            if c: c = np.vstack(c)[:, :3]; out.append((d.get('name', ''), c.min(0), c.max(0)))
        for k in d.get('children', []): walk(k, T)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: walk(r, np.eye(4))
    return out


def model(plan):
    if 'glb' in plan: return plan['glb'], None
    bg = open(os.path.join(GODOT, 'scripts/vn/Background3D.gd')).read(); i = bg.find('"%s": {' % plan.get('preset', '?')); b = bg[i:i + 1500] if i >= 0 else ''
    g = re.search(r'"requires_glb": "res://assets/3d/((?:\w+/)*\w+)\.glb"', b); s = re.search(r'"scene": "res://scenes/(?:locales/)?(\w+)\.tscn"', b); return (g and re.sub('^locales/', '', g.group(1))), (s and s.group(1))


def built(g):
    """the model's file: most are in assets/3d/locales, the warehouse cathedral has a folder of its own"""
    return os.path.join(GODOT, 'assets/3d', g + '.glb' if '/' in str(g) else 'locales/%s.glb' % g)


def side_of(lo, hi, mid):
    """the wall a flat thing is on: thin across it, on that side of where the cameras stand"""
    d = hi - lo; c = (lo + hi) / 2
    if d[0] < d[2]: return 'E' if c[0] > mid[0] else 'W'
    return 'S' if c[2] > mid[2] else 'N'


def walls(name, file=False):
    plan = json.load(open(os.path.join(HERE, 'plans', name + '.json'))); g, scene = model(plan); f = built(g)
    if not g or not os.path.exists(f): return None
    eye = np.array([a['at'][:3] for a in plan['angles']], float); mid = np.median(eye, 0); near = lambda lo, hi: (hi > eye.min(0) - [9, 4, 9]).all() and (lo < eye.max(0) + [9, 4, 9]).all(); floor = 0. if eye[:, 1].min() > .2 and eye[:, 1].max() < 3 else float(np.median(eye[:, 1])) - 1.5
    out, hidden, looks = [], [], {}
    if scene:
        for e in json.load(open(os.path.join(GODOT, 'tools/meshy_roster.json')))['entries']:
            for a in e.get('apply') or []:
                if e.get('kind') != 'art' or not isinstance(a, dict) or a.get('locale') != scene or a.get('place') is False or e.get('place') is False: continue
                hidden += [h for h in a.get('hide', []) if e.get('art_cat') not in ('WINDOW',)]
                m = re.search(r'\bonto (.+)$', e['name']) if e.get('art_cat') == 'WINDOW' else None
                if m and a.get('facing') in ('+x', '-x', '+y', '-y'): looks.setdefault({'-x': 'E', '+x': 'W', '-y': 'N', '+y': 'S'}[a['facing']], m.group(1))
                if a.get('facing') not in ('+x', '-x', '+y', '-y') or e.get('art_cat') in ('WINDOW', 'SCREEN') or re.search(r'(?i)drape|curtain|sheer|laptop|screen|window view|the view ', e['name']): continue
                x, y, z = a['center']; w, h = a['size']; c = np.array([x, z, -y]); half = np.array([.04, h / 2, w / 2] if a['facing'][1] == 'x' else [w / 2, h / 2, .04])
                if near(c - half, c + half) and c[1] - h / 2 > floor + .8: out.append({'what': re.sub(r"\s+(?:in|on|over|above|at|by|under|from) (?:the |an? |her |his |their |[A-Z][\w.]*(?:'s)? )[\w' .-]+$", '', re.sub(r'\s*\(.*?\)', '', e['name']).split(';')[0].split(':')[0].strip()), 'wall': {'-x': 'E', '+x': 'W', '-y': 'N', '+y': 'S'}[a['facing']], 'box': [*(c - half), *(c + half)], 'kind': 'hangs'})
    group, beyond = {}, {}
    every = nodes(f)
    for n, lo, hi in every:
        if n.startswith('View_') and '__' not in n and near(lo - 30, hi + 30):
            T = n.split('_'); w = T[1] if T[1] in 'NESW' else side_of(np.array([0, 0, 0]) + (lo + hi) / 2 - [5, 0, .1], (lo + hi) / 2 + [5, 0, .1], mid); beyond.setdefault(w, set()).update(t for p, t in OUT_OF if re.search(p, n))
        if NOT.search(n) or not near(lo, hi) or any(n == h or (h.endswith('_') and n.startswith(h)) or n.startswith(h + '_') for h in hidden): continue
        own = n.split('__')[1:]
        if own and plan.get('preset') not in own: continue
        T = [t for t in re.sub(r'([a-z])([A-Z])', r'\1_\2', n.split('__')[0]).split('_') if t]; low = [re.sub(r'\d+$', '', t.lower()) for t in T]; at = next((i for i, t in enumerate(low) if t in HANG), None); kind, words = 'hangs', HANG
        if at is None: at = next((i for i, t in enumerate(low) if t in OPEN), None); kind, words = 'opening', OPEN
        if at is None or (kind == 'hangs' and low[at] in ('frame', 'sign') and any(t in OPEN for t in low)): continue
        key = T[:at + 1] + [t for t in T[at + 1:at + 3] if re.fullmatch(r'[+-]?\d+|[NESWnesw]|North|East|South|West', t)]
        k = '_'.join(key); r = group.setdefault(k, [kind, words[low[at]], [], low[:at]]); r[2].append((lo, hi))
    for k, (kind, word, parts, before) in group.items():
        lo = np.min([p[0] for p in parts], 0); hi = np.max([p[1] for p in parts], 0); d = hi - lo; thin = min(d[0], d[2]); wide = max(d[0], d[2])
        if thin > .45 or wide < .1 or wide > 9 or d[1] < .1 or (kind == 'hangs' and (lo[1] < floor + .8 or wide * d[1] < .015)): continue
        if kind == 'hangs' and word == 'framed picture' and re.search(r'(?i)win|door|bed|table|chair|sofa', k): continue
        extra = ' '.join(t for t in before if t not in SIDE and not re.fullmatch(r'[+-]?\d*', t) and t not in ('wall', 'the', 'big', 'main', 'room') and t not in word); out.append({'what': 'the ' + (extra + ' ' if extra else '') + word, 'wall': next((SIDE[t.lower()] for t in k.split('_') if t.lower() in SIDE and len(t) > 0), None) or side_of(lo, hi, mid), 'box': [*lo, *hi], 'kind': kind} if kind == 'hangs' else {'what': 'the ' + word, 'wall': next((SIDE[t.lower()] for t in k.split('_') if t.lower() in SIDE), None) or side_of(lo, hi, mid), 'box': [*lo, *hi], 'kind': kind})
    def meets(a, b, by):                                       # the same spot on the same wall, or a hand's breadth apart
        i = 2 if a['wall'] in 'EW' else 0; o = 0 if i else 2; A, B = a['box'], b['box']; return a['wall'] == b['wall'] and all(A[q] < B[q + 3] + by and B[q] < A[q + 3] + by for q in (i, 1)) and abs(A[o] + A[o + 3] - B[o] - B[o + 3]) < .7
    size = lambda o: (o['box'][4] - o['box'][1]) * max(o['box'][3] - o['box'][0], o['box'][5] - o['box'][2]); done = []
    for o in out:                                              # parts of one thing become one; the artwork laid on a stand-in speaks for it
        same = next((d for d in done if meets(d, o, .06) and (d['kind'] == o['kind']) and (d['what'].split()[-1] == o['what'].split()[-1] or meets(d, o, -.03))), None)
        if same is None: done.append(o)
        elif same['what'].split()[-1] != o['what'].split()[-1] and size(o) > 2.5 * size(same): done.append(o)      # a photograph tucked into a mirror leaves the mirror there
        elif same['what'].split()[-1] == o['what'].split()[-1]: same['box'] = [*np.minimum(same['box'][:3], o['box'][:3]), *np.maximum(same['box'][3:], o['box'][3:])]
    out = done
    tops = [(lo, hi) for n, lo, hi in every if min(hi[0] - lo[0], hi[2] - lo[2]) > .12 and floor + .3 < hi[1] < floor + 1.6 and max(hi[0] - lo[0], hi[2] - lo[2]) < 4]      # a photograph on the dresser stands there: called a wall hanging, it was painted on the wall, each time in another place
    for o in out:
        b = o['box']; x, z = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
        if o['kind'] == 'hangs' and b[4] - b[1] < .5 and any(-.07 < b[1] - hi[1] < .09 and lo[0] - .02 < x < hi[0] + .02 and lo[2] - .02 < z < hi[2] + .02 for lo, hi in tops): o['kind'] = 'stands'
    k = 0
    for o in out:
        if o['kind'] == 'opening' and 'window' in o['what']:
            see = [t for _, t in OUT_OF if t in beyond.get(o['wall'], ())] or ([looks[o['wall']]] if looks.get(o['wall']) else [])
            if see: o['out'] = ', '.join(see[:6])
        elif o['kind'] == 'hangs' and re.search(r'(?:poster|print|photograph|picture|painting|calendar|canvas|postcard|artwork)$', o['what']) and set(re.findall(r'\w+', o['what'])) <= NAMELESS: k += 1; o['shows'] = OWN[(sum(map(ord, name)) + 5 * k) % len(OWN)]
    for o in out: o['what'] = re.sub(r'(?<= )(?:[a-z]|bo|ext) (?=\w)', '', o['what'])
    for o in out: o['box'] = [round(float(v), 2) for v in o['box']]
    f = os.path.join(OUT, name + '.json'); hand = [o for o in json.load(open(f)) if o.get('by_hand')] if os.path.exists(f) else []; names = {o['what'] for o in hand}
    whole = hand; hand = [o for o in hand if not (o.get('unless') and any(n.startswith(o['unless']) for n, _, _ in every))]; names = {o['what'] for o in hand}      # "unless": a newer model that has the thing itself needs no line by hand
    return (whole if file else hand) + [o for o in out if o['what'] not in names]


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); every = sys.argv[1:] != ['--all']
    for n in (sys.argv[1:] if every else sorted(os.path.basename(f)[:-5] for f in glob.glob(HERE + '/plans/*.json'))):
        p = json.load(open(HERE + '/plans/%s.json' % n))
        if p.get('reach', 50) > 100 and not p.get('inside'): continue
        w = walls(n, True)
        if w is None: print(n, ': its model is not built here'); continue
        open(os.path.join(OUT, n + '.json'), 'w').write('[\n' + ',\n'.join(' ' + json.dumps(o, ensure_ascii=False) for o in w) + '\n]\n'); print(n, ':', '; '.join('%s %s' % (o['wall'], o['what']) for o in w))
