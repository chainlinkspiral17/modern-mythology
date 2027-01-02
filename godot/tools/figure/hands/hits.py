"""hits.py DIR..: free hands that lie in a cup, a plate or a lamp (from StageMoves' tracks). What a hand takes in the same shot is left out"""
from where import *
import json,sys,glob,collections,numpy as np
for D in sys.argv[1:]:
    for idx in sorted(glob.glob(D+'/index_*.txt')):
        act=idx.split('index_')[1][:-4]; name={int(l.split()[0]):' '.join(l.split()[1:3]) for l in open(idx)}; W=collections.defaultdict(list); held=collections.defaultdict(set)
        for f in glob.glob('%s/moves_%s_*.jsonl'%(D,act)):
            for l in open(f):
                r=json.loads(l); T=[p for p in r[2:] if p[0]=='#']
                for t in T:
                    if t[2]: held[(r[0],t[2])].add(t[1].split('#')[0])
                for p in r[2:]:
                    if p[0]=='#' : continue
                    q=np.array(p[2:29]).reshape(9,3)
                    for side,e,h in(('left',5,7),('right',6,8)):
                        d=(q[h]-q[e]); d/=max(np.linalg.norm(d),1e-6)
                        for t in T:
                            if t[2]: continue
                            o=np.array(t[3:6])
                            for s in(-.10,-.05,0,.05,.10):      # from the forearm's end to the fingers
                                c=q[h]+d*s-o
                                if np.hypot(c[0],c[2])<.055 and -.03<c[1]<.10: W[(r[0],p[0],side,t[1])].append(r[1]); break
        for (s,a,b,c),v in sorted(W.items()):
            if len(v)>3 and c.split('#')[0] not in held[(s,a)]: print('%s act %s shot %d (%s) %s %s in %s, %.1f to %.1f s'%(D.split('mv_')[-1],act,s,name.get(s,''),a,b,c,min(v),max(v)))
