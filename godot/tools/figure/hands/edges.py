"""a flat thing between finger and thumb, by the edge somebody says: a photograph's side, an envelope's corner
   python3 edges.py            fits everything in EDGE and puts it into holds.json (then putholds.py)
Spots and turns are told with the thing's face to its holder: x to the right, y up, and how far the fingers lean to the left of straight up."""
from where import *
import sys,json,numpy as np
import holds as H
from holds import grips,rig,REAL
grips.TIPS=grips.W0[:,[grips.idx[f'fi_{f}{k}'] for f in('index','middle','ring','pinky') for k in(2,3)]].sum(1)>.5      # all four fingers stay behind it
EDGE=dict(      # width, height, thickness, where it is held, how far the fingers lean, turned round afterwards
 photo_side=(.108,.0864,.0026,(.034,-.010),48,0),      # the right edge, from below: in the left hand it is the left one
 photo_far=(.108,.0864,.0012,(.026,-.026),14,180),      # the edge that is the far one for whoever holds it, so the near one for who takes it
 photo_turn=(.108,.0864,.0030,(.030,-.027),28,0),      # one hand alone, that can turn it over with the wrist: the right edge with its face up, the left one with its back up
 photo_back=(.108,.0864,.0048,(.034,-.010),48,1),
 envelope_turn=(.150,.108,.0050,(.049,-.034),34,0),
 envelope_back=(.150,.108,.0070,(.055,-.016),48,1),      # by its side too, with its back to who holds it
 envelope_side=(.150,.108,.0050,(.055,-.016),48,0),
)
def fit(a):
    n,dx,dy,dl=a; w,h,t,pt,lean,back=EDGE[n]; pt=(pt[0]+dx,pt[1]+dy); lean+=dl; told=[]; say=lambda *v:told.append(v); start={'index':[34,26,15,2],'middle':[36,28,16,0],'ring':[40,30,17,-3],'pinky':[44,32,18,-6],'thumb':[-14,22,30,-8,0],'cup':6}      # the fingers together behind it, the thumb flat before it
    p,_,_=grips.solve(n+' empty',dict(start=start,n=120,meet=[('thumb',3,'index',3,1.),('thumb',3,'middle',3,.7)],stiff={'thumb':.2}),lambda *a:None)[:3]
    p={k:list(v) if k!='cup' else v for k,v in p.items()}
    M=grips.r_.pose(p); S=rig.skin(grips.V0,grips.W0,M); a_=(S[grips.PAD['index',3]].mean(0)+S[grips.PAD['middle',3]].mean(0))/2; th=S[grips.PAD['thumb',3]].mean(0); tch=(a_+th)/2
    nz=(th-a_); nz/=np.linalg.norm(nz); y=S[grips.PAD['index',3]].mean(0)-S[grips.PAD['index',1]].mean(0); y=y-nz*(y@nz); y/=np.linalg.norm(y); x=np.cross(y,nz); R=np.stack([x,y,nz],1)@rig.ax(np.array([0,0,1.]),-np.radians(lean))      # the fingers lean to the left of the thing's own up
    q=np.array([*pt,0.]); e=np.array([w,h,t])/2
    def side(s):
        def f(P):
            u=np.maximum(np.abs(P[:,:2])-e[:2],0); o=np.linalg.norm(u,axis=1); v=(np.abs(P[:,2]) if not s else np.maximum(P[:,2]*s,-.012))-e[2]; return np.where(o>0,np.hypot(o,np.maximum(v,0)),v)
        return f
    grips.THINGS.update(it=side(0),it_f=side(-1),it_t=side(1)); g=dict(thing='it',n=90,keep=1.,at=tch-R@q,axes=R.T,start=p,touch=[('index',3,1.),('thumb',3,1.),('middle',3,.7)],free=[1,1,1,1,1,.4],stiff={"thumb":.15},sides=('it_f','it_t','it'))
    pose,Xh,pl=grips.solve(n,g,say); R,c=pl
    if back: R=R@np.diag([-1.,-1,1] if back==180 else [-1.,1,-1])
    i=told[-1][2]; bad=sum(abs(i[k]-.6) for k in('index3','thumb3','middle3'))+max(0,-i['near']*1000-.5)*3+max(0,i['deep']*1000-.6)*5; return bad,a,i,dict(pose=pose,pos=[round(float(v),4) for v in c],axes=[[round(float(v),4) for v in R[:,i]] for i in range(3)],kind='sheet')
if __name__=='__main__':
    from multiprocessing import Pool
    f=WORK+'/things/holds.json'; B=json.load(open(f)); N=sys.argv[1].split(',') if len(sys.argv)>1 else list(EDGE)
    for n in N:      # from a few places close by: the one where thumb and fingers all touch
        with Pool(4) as q: L=q.map(fit,[(n,dx,dy,dl) for dx,dy,dl in((0,0,0),(-.003,0,0),(.003,-.002,0),(0,-.004,-5),(0,.004,5),(-.003,.003,-4),(.002,.003,8),(.003,-.004,-9))],chunksize=1)
        bad,a,i,h_=min(L,key=lambda v:v[0]); print(n,'%.2f'%bad,a[1:],i); B[n]=h_; w,h,t=EDGE[n][:3]; c=[[x*w/2,y*h/2,z*t/2] for z in(1,-1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; q=[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)]
        json.dump(dict(side='r',tris=[[c[i] for i in tr] for a_,b_,c_,d_ in q for tr in((a_,b_,c_),(a_,c_,d_))]),open(WORK+'/things/%s.json'%n,'w')); json.dump(B,open(f,'w'),indent=0)
