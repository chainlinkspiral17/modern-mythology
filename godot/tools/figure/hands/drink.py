"""python drink.py STAGE WHO THING MOUTH_Y [--write]: whoever lifts a bottle or can to the lips really has its mouth there, its foot up in the air"""
from where import *
import sys,json,numpy as np
f,who,thing,my=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]); raw=open(f).read(); d=json.loads(raw)
fmt=[dict(indent=i,ensure_ascii=e,separators=s) for i in(None,0,1,2,'\t') for e in(True,False) for s in(None,(',',':'),(', ',': '))]; how=next((k for k in fmt if json.dumps(d,**k).strip()==raw.strip()),None); print('written like',how)
n=0
def unit(v): v=np.array(v,float); return v/np.linalg.norm(v)
def go(o):
    global n
    if isinstance(o,dict):
        if o.get('who')==who:
            for h,s in(('r',1),('l',-1)):
                q=o.get(h)
                if isinstance(q,dict) and q.get('pose')=='glass' and 'lips' in q:
                    D=unit([.10,-.42,-.90]); F=np.array([.62,.72,.15]); F=unit(F-D*(F@D)); P=np.cross(D,F); m=np.array([s,1,1]); q.update(lips=[0,-.008,.034],fingers=[round(float(v),3) for v in F*m],palm=[round(float(v),3) for v in P*m],puts=[thing,[0,my,0]],elbow=[-.8*s,-.75,.1]); n+=1
        for v in o.values(): go(v)
    elif isinstance(o,list):
        for v in o: go(v)
go(d); print(n,'lifts')
if '--write' in sys.argv: open(f,'w').write(json.dumps(d,**how)+('\n' if raw.endswith('\n') else ''))
