"""python nudge.py NAME: a flat thing eased off the palm until nothing of the hand is in it, and the thumb closed on it again"""
from where import *
import sys,json,numpy as np,itertools,hm,rig,grips,holds
n=sys.argv[1]; f=WORK+'/things/holds.json'; B=json.load(open(f)); g=B[n]; L,G=grips.L_,grips.G; V=grips.V0; W=grips.W0; r=grips.r_; R=np.array(g['axes']).T; p0=np.array(g['pos'])
d_=json.load(open(WORK+'/things/%s.json'%n)); T=holds.mesh(n,d_['side']=='l',True).reshape(-1,3); lo,hi=T.min(0),T.max(0); th=int(np.argmin(hi-lo)); print('box',lo.round(4),hi.round(4),'thin',th)
pad=grips.PAD['thumb',3]; M0=rig.skin(V,W,r.pose(g['pose'])); thumb=np.zeros(len(V),bool)
q=dict(g['pose']); q['thumb']=[a+25*(i>0 and i<4) for i,a in enumerate(q['thumb'])]; thumb=np.linalg.norm(rig.skin(V,W,r.pose(q))-M0,axis=1)>.0008
def inside(X,c):
    Y=(X-c)@R; return np.minimum(Y-lo,hi-Y).min(1)
side=np.sign(((M0[~thumb].mean(0)-p0)@R)[th]-(lo+hi)[th]/2); best=None
for off in np.arange(0,.0101,.0008):
    c=p0-R[:,th]*side*off; rest=inside(M0[~thumb],c).clip(0).max()
    for a,b,e in itertools.product((0,-8,-16,-24),(0,-8,-16,8),(0,-10,10)):
        q=dict(g['pose']); t=list(q['thumb']); t[1]+=a; t[2]+=b; t[3]+=e; q['thumb']=t; X=rig.skin(V,W,r.pose(q)); Y=(X[pad]-c)@R; gap=(Y[:,th].min()-hi[th]) if side<0 else (lo[th]-Y[:,th].max()); deep=inside(X[thumb],c).clip(0).max(); k=rest*2000+deep*900+abs(gap+.0006)*700+(abs(a)+abs(b)+abs(e))*.01; 
        if best is None or k<best[0]: best=(k,off,(a,b,e),c,q,rest,deep,gap)
k,off,t,c,q,rest,deep,gap=best; print('off %.1f mm thumb %s: rest in it %.1f, thumb in it %.1f, pad gap %.1f mm'%(off*1e3,t,rest*1e3,deep*1e3,gap*1e3)); g['pos']=[round(float(v),4) for v in c]; g['pose']=q; json.dump(B,open(f,'w'),indent=0)
