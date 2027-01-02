"""leftover.py [STAGE..]: things that were in a hand when a shot ended and that the next shots never name again: they stay stuck in that hand"""
from where import *
import sys,json,glob,os; R=os.environ.get('GAME',GODOT+''); sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
for f in sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(R+'/resources/stages/vol*.json')):
    for act,spec,sh in sp.acts(R,f):
        held={}; told=set()
        for i,(n,x) in enumerate(sh):
            cu=sorted((q for q in x.get('cues',[]) if q.get('prop')),key=lambda q:q.get('at_s',0)); named={q['prop'] for q in cu}
            for p,(h,j,m) in held.items():
                if p not in named and p not in told: told.add(p); print('%-28s %-5s %-18s in %s %s since node %s %s, unnamed from node %s %s on (%d shots left)'%(f,act,p,h.get('by'),h.get('side'),m,sh[j][1]['id'],n,x['id'],len(sh)-i))
            for q in cu:
                if q.get('gone') or 'at' in q: held.pop(q['prop'],None)
                if 'held' in q: held[q['prop']]=(q['held'],i,n)
            hands={}
            for p,(h,j,m) in held.items(): hands.setdefault((h.get('by'),h.get('side')),[]).append(p)
            for k,v in hands.items():
                if len(v)>1 and (k,tuple(v)) not in told: told.add((k,tuple(v))); print('TWO IN ONE HAND',f,act,k,v,'node',n,x['id'],i)
