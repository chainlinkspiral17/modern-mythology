"""a hand lying flat on an open page, near its outer edge: palm heel, finger pads and thumb all just on the paper"""
from where import *
import json,numpy as np,itertools,grips,rig,holds
R_=json.load(open(GODOT+'/resources/figures/real_hands.json')); q0=dict(R_['poses']['flat']); V=grips.V0; W=grips.W0; S=lambda q:rig.skin(V,W,grips.r_.pose(q)); best=None
PD={f:grips.PAD[f,3] for f in('index','middle','ring','pinky','thumb')}
for t0,t1,t2 in itertools.product((-45,-30,-20,-8,6,20),(-40,-25,-10,5,20),(-15,0,15)):
  for fl in(8,):
    q=json.loads(json.dumps(q0)); q['thumb'][0]=t0; q['thumb'][1]=t1; q['thumb'][2]=t2
    for f in('index','middle','ring','pinky'): q[f][0]=q0[f][0]+fl
    F=S(q); X=F[::2]; tips=np.mean([F[PD[f]].mean(0) for f in('index','middle','ring')],0); heel=F[(F[:,1]>.02)&(F[:,1]<.05)&(F[:,0]<.02)]; h=heel[heel[:,2].argmax()]; d=tips-h; a=np.arctan2(d[2],d[1]); n=np.array([0,-np.sin(a),np.cos(a)]); off=(X@n)[X[:,1]>.005]; lvl=max(tips@n,h@n)+.001; deep=max(0,off.max()-lvl); th=F[PD['thumb']]@n; k=deep*1e3+abs(th.max()-lvl)*300+abs(a)*2+abs(t1)*.01
    if best is None or k<best[0]: best=(k,q,n,lvl,a,deep,(t0,t1,t2,fl))
k,q,n,lvl,a,deep,t=best; print('tilt %.0f deep %.1f mm'%(np.degrees(a),deep*1e3),t)
f=np.array([-.42,0,-.91]); f/=np.linalg.norm(f); up=np.array([0,1.,0]); y=np.cross(n,[1.,0,0]); y=y if y[1]>0 else -y      # in the hand: n into the page, y along it
H=np.stack([np.cross(y,n),y,n],1); Pg=np.stack([np.cross(f,-up),f,-up],1); R=H@Pg.T; top=.0075; hi=.2159/2; pt=np.array([hi-.020,top,.045]); tgt=n*lvl+y*.085+np.cross(y,n)*.005; c=tgt-R@pt
B=json.load(open(WORK+'/things/holds.json')); B['page_flat']=dict(pose=q,pos=[round(float(v),4) for v in c],axes=[[round(float(v),4) for v in R[:,i]] for i in range(3)],kind='tray'); json.dump(B,open(WORK+'/things/holds.json','w'),indent=0)
d=json.load(open(WORK+'/things/page_l.json')); json.dump(d,open(WORK+'/things/page_flat.json','w'))
