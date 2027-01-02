"""python edge.py NAME [INSET]: a flat thing held by its edge: fingers flat beneath, thumb on top, the palm outside it. Slides the thing out of the palm until nothing is in it."""
from where import *
import sys,json,numpy as np,itertools,grips,holds
n=sys.argv[1]; want=float(sys.argv[2]) if len(sys.argv)>2 else .017; f=WORK+'/things/holds.json'; B=json.load(open(f)); g=B[n]; V=grips.V0; W=grips.W0; r=grips.r_; R=np.array(g['axes']).T; p0=np.array(g['pos'])
d_=json.load(open(WORK+'/things/%s.json'%n)); T=holds.mesh(n,d_['side']=='l',True).reshape(-1,3); lo,hi=T.min(0),T.max(0); skin=lambda q:rig_skin(q)
import rig
S=lambda q:rig.skin(V,W,r.pose(q)); PT=grips.PAD['thumb',3]; PF=[grips.PAD[a,3] for a in('index','middle','ring')]
def turned(q,t,c):
    q=dict(q); a=list(q['thumb']); a[1]+=t[0]; a[2]+=t[1]; a[3]+=t[2]; a[0]+=t[3]; q['thumb']=a
    for k in('index','middle','ring','pinky'): v=list(q[k]); v[0]+=c; q[k]=v
    return q
best=None
for c_ in(0,6,12,18):
  for t in itertools.product((-15,0,15,30),(-10,0,15,30),(-10,0,15),(-10,0,10)):
    q=turned(g['pose'],t,c_); X=S(q)[::3]; full=None; Y0=(X-p0)@R; tp=((S(q)[PT].mean(0)-p0)@R) if False else None
    Z=(S(q)-p0)@R; th=Z[PT].mean(0); fi=[Z[a].mean(0) for a in PF]
    # slide so the thumb's pad lies WANT inside the edge; height so that the thumb's pad touches the top
    dx=(hi[0]-want)-th[0]; dy=hi[1]-Z[PT][:,1].min()-.0008; Y=Z[::2]+[dx,dy,0]; ins=np.minimum(Y-lo,hi-Y).min(1).clip(0,None); deep=ins.max(); many=(ins>.0008).sum(); gap=np.mean([max(0,lo[1]-(a[1]+dy)-.006) for a in fi]); k=deep*900+many*.01+gap*250+sum(abs(v) for v in t)*.004+c_*.01
    if best is None or k<best[0]: best=(k,t,c_,dx,dy,deep,many,gap,q)
k,t,c_,dx,dy,deep,many,gap,q=best; c=p0-R@np.array([dx,dy,0]); print('cost %.2f thumb %s fingers %d slid %.0f mm lifted %.1f: deepest %.1f mm (%d points), fingers off it %.1f mm'%(k,t,c_,dx*1e3,dy*1e3,deep*1e3,many,gap*1e3)); g['pos']=[round(float(v),4) for v in c]; g['pose']=q; json.dump(B,open(f,'w'),indent=0)
