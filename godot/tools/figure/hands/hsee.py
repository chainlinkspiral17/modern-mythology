"""python hsee.py NAMES OUT: the fitted hand round the real thing, from four sides"""
from where import *
import sys,json,numpy as np,cv2,hm,rig,look,grips,holds
names=sys.argv[1].split(','); B=json.load(open(WORK+'/things/holds.json')); rows=[]; L,G=grips.L_,grips.G; V=hm.S1@L; W=rig.halves(rig.weights(hm.S1)); r=rig.Rig(G)
for n in names:
    if n not in B: print('none',n); continue
    g=B[n]; X=rig.skin(V,W,r.pose(g['pose'])); d_=json.load(open(WORK+'/things/%s.json'%n)); T=holds.mesh(n,d_['side']=='l',True); R=np.array(g['axes']).T; T=(T.reshape(-1,3)@R.T+np.array(g['pos'])); F=np.arange(len(T)).reshape(-1,3); row=[]
    for d in([.15,.1,1],[-.1,.2,-1],[1,.1,.35],[-.9,.3,.5],[.2,1,.4]):
        d=np.array(d,float); d/=np.linalg.norm(d); c=np.array([0,.085,.03]); look.scene(); look.add(X,hm.F1,(.62,.33,.24)); look.add(T,F,(.15,.3,.5)); look.add(T,F[:,::-1],(.15,.3,.5))
        up=(0,1,0) if abs(d[1])<.8 else (0,0,1); look.sun(-d+np.array([.5,-.5,.3]),3); look.cam(c+d*.9,c,up,fov=20,size=(330,330)); p=WORK+'/g/_h.png'; look.shoot(p); row.append(cv2.imread(p))
    cv2.putText(row[0],n,(8,24),0,.8,(255,255,255),2); rows.append(np.hstack(row))
k=(len(rows)+1)//2; L_=np.vstack(rows[:k]); R_=rows[k:]; 
if len(rows)>3: R_=np.vstack(R_+[np.zeros_like(rows[0])]*(k-len(R_))); L_=np.hstack([L_,R_])
else: L_=np.vstack(rows)
cv2.imwrite(sys.argv[2],L_)
