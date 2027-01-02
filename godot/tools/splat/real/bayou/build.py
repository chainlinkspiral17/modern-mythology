"""build.py (bayou): what lies outside Elicia's bungalow (Major Arcana 2 and 3), really there: a deck with steps, a yard that slopes to a crooked bank, live oaks with their moss, cypresses that stand in the
water on spread feet, a dock with a boat, the far shore, and the river (WATER: real_water.gdshader). Measures are the bungalow's own (tools/splat/bungalow/build.py): x east, z south, floor 0, windows at z -.1.
Run in its own folder with PLACE_DIR set to it (run.sh). Out: solid.npz"""
import sys,os,numpy as np,math
H_=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(os.path.join(H_,'..','..','..','..'))+'/'; sys.path[:0]=[H_,os.path.join(H_,'..'),G+'tools/splat']
from common import *
import plan as PL,yards as YD
SUN=dict(way=[-.40*math.cos(.27),math.sin(.27),.915*math.cos(.27)],light=[1.,.56,.24],strength=4.4); DRY=False; TOWER=[0.,0.,0.,0.]; WATER_=True; RIVER=dict(flow=[.10,-.02]); LEVEL=-1.62
AIR=dict(haze=[.90,.50,.24,.0019],wet=0.,dew=0.,along_z=False,bright=[-.3,.45,.55],calmer=.08,dawn=1.25,lamps=1.,exposure=1.)
PATH=np.array([[-2.5,1.5],[-.3,2.],[.6,9.],[3.5,2.5],[7.5,.5],[9.,-1.5]],float); off=way(PATH); LAWN=np.array([1.65,1.22,.66])
def lawn_tones(n): q=np.random.default_rng(3); a=np.array([[.33,.34,.13],[.40,.37,.17],[.28,.30,.11],[.50,.43,.22],[.38,.35,.14]]); return a[q.integers(0,5,n)]*q.uniform(.7,1.2,(n,1))
def shore(x,z):
    """how far inland: meters from the water's edge, more or less; the river bends round to the east"""
    x,z=np.asarray(x,float),np.asarray(z,float); return 12.6+1.5*np.sin(.23*x+1.)+.8*np.sin(.57*x+.4)+.35*np.sin(1.3*x+2.)+.30*np.sin(.8*z)*(x>9)-z-.62*np.log1p(np.exp((x-9.5)*.9))/.9*1.25
def far_(x,z): return np.asarray(z,float)*.90+np.asarray(x,float)*.44-88.+7.*np.sin(.021*np.asarray(x,float)+1.)+3.*np.sin(.06*np.asarray(x,float))      # > 0: on the far shore
def rough(x,z): return .035*np.sin(x*.9+np.sin(z*.7)*1.3)*np.sin(z*1.1+.4)+.018*np.sin(x*2.7+z*1.3)+.010*np.sin(x*5.1-z*4.3)
def ground(x,z):
    d=shore(x,z); t=np.clip(d/8.5,0,1); up=LEVEL+.05+(1.17)*(1-(1-t)**2.1)+.16*np.clip(d/.55,0,1)**.7*(1-t); low=LEVEL+.04+np.maximum(d,-9)*.28; f=far_(x,z); h=np.where(d>0,up,low)+rough(x,z)*np.clip(d/1.5+.3,0,1); h=np.where(f>-3,np.maximum(h,LEVEL-.5+np.clip(f+3,0,1e3)*.17+np.clip(f,0,12)*.07),h); return np.where(f>0,np.minimum(h,LEVEL+3.5),h)
PARTS=[]                                                # (triangles, colour, name, kind)
def add(t,c,n,k): t=np.asarray(t,float); PARTS.append((t,np.broadcast_to(np.asarray(c,float),(len(t),3)).copy(),n,np.full(len(t),k)))
def box(lo,hi,c,n,k=20):
    a,b=np.array(lo,float),np.array(hi,float); v=np.array([[a[0] if i&1==0 else b[0],a[1] if i&2==0 else b[1],a[2] if i&4==0 else b[2]] for i in range(8)]); q=[(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(2,6,7,3),(0,1,5,4)]; t=np.array([[v[f[0]],v[f[1]],v[f[2]]] for f in q]+[[v[f[0]],v[f[2]],v[f[3]]] for f in q]); m=v.mean(0); nn=t.mean(1)-m; add(facing(t,nn),c,n,k)
def tube_(p,r,c,n,k=20,seg=10):
    p=np.array(p,float); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); a=np.cross(d,[.31,.2,.93]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); t=np.linspace(0,2*np.pi,seg+1); r=np.broadcast_to(np.asarray(r,float),len(p)); V=p[:,None]+(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None])*r[:,None,None]; q=quads(V); ax=np.repeat((p[:-1]+p[1:])[:,None]/2,seg,1).reshape(-1,3); add(facing(q,q.mean(1)-np.concatenate([ax,ax])),c,n,k)
rng=np.random.default_rng(8)
def terrain():
    def patch(x,z,n,k,c):
        X,Z=np.meshgrid(x,z); P=np.stack([X,ground(X,Z),Z],2); q=quads(P); q=facing(q,[0,1,0]); m=q.mean(1); d=shore(m[:,0],m[:,2]); keep=~((m[:,0]>-4.2)&(m[:,0]<5.8)&(m[:,2]>-2.9)&(m[:,2]<-.2)); q,d,m=q[keep],d[keep],m[keep]; mud=(d<1.1+.5*np.sin(m[:,0]*1.9)+.3*np.sin(m[:,0]*4.3))|(far_(m[:,0],m[:,2])>-20)&(far_(m[:,0],m[:,2])<1.); path=(np.abs(m[:,0]-(-.3+.55*np.clip((m[:,2]-2.5)/7,0,1)+.25*np.sin(m[:,2]*.6)))<.42+.12*np.sin(m[:,2]*2.1))&(m[:,2]>2.6)&(d>.8); e=mud|path
        for s_,k_,c_ in ((e,7,(.110,.075,.048)),(~e,12,c)):
            if s_.any(): add(q[s_],c_,n+('_Mud' if k_==7 else ''),k_)
    fx=np.r_[-46:-14:1.6,-14:16:.34,16:46.1:1.6]; fz=np.r_[-30:-4:1.6,-4:17:.34,17:30.1:1.6]; patch(fx,fz,'Ground_Yard',12,(.06,.075,.02))
    X,Z=np.meshgrid(np.r_[-260:261:6.],np.r_[30:330:5.]); P=np.stack([X,ground(X,Z),Z],2); q=facing(quads(P),[0,1,0]); m=q.mean(1); q=q[(far_(m[:,0],m[:,2])>-8)]; add(q,(.045,.050,.018),'Ground_Far',7)
    X,Z=np.meshgrid(np.r_[46:330:6.],np.r_[-240:31:6.]); P=np.stack([X,ground(X,Z),Z],2); q=facing(quads(P),[0,1,0]); m=q.mean(1); q=q[(far_(m[:,0],m[:,2])>-8)]; add(q,(.045,.050,.018),'Ground_Far',7)
WD=(.175,.112,.056); WD2=(.135,.085,.043)
def deck():
    for i in range(12): z=.02+i*.143; box((-2.2+rng.uniform(-.02,.02),-.075,z),(1.05+rng.uniform(-.03,.03),-.040+rng.uniform(-.004,.004),z+.134),np.array(WD)*rng.uniform(.72,1.2),'Deck_Board_%d'%i)
    for x in (-2.12,-.6,.95):
        for z in (.15,1.62): box((x-.05,-.75,z-.05),(x+.05,-.076,z+.05),WD2,'Deck_Posts')
    box((-2.2,-.20,1.66),(1.05,-.076,1.70),WD2,'Deck_Rim'); box((-2.2,-.20,.02),(-2.16,-.076,1.70),WD2,'Deck_Rim'); box((1.01,-.20,.02),(1.05,-.076,1.70),WD2,'Deck_Rim')
    for i,(y,z) in enumerate(((-.20,1.74),(-.34,2.02))): box((-.9,y-.035,z),(.3,y,z+.27),np.array(WD)*rng.uniform(.8,1.1),'Deck_Step_%d'%i)
    for x in (-.88,.24): tri=np.array([[x,-.08,1.70],[x,-.55,1.70],[x,-.55,2.45]]); add(np.array([tri,tri[::-1]+[.04,0,0]]),WD2,'Deck_String',20)
    def rail(x0,x1,z0,z1):
        L=max(x1-x0,z1-z0); n=int(L/.115); box((x0-.035,.80,z0-.035),(x1+.035,.845,z1+.035),WD2,'Deck_Rail'); box((x0-.02,.06,z0-.02),(x1+.02,.11,z1+.02),WD2,'Deck_Rail')
        for i in range(1,n): t=i/n; x,z=x0+(x1-x0)*t,z0+(z1-z0)*t; box((x-.014,.11,z-.014),(x+.014,.80,z+.014),np.array(WD2)*rng.uniform(.8,1.15),'Deck_Rail')
    for x in (-2.14,-1.0,.40,.98): box((x-.042,-.08,1.60),(x+.042,.90,1.684),WD2,'Deck_Newel')
    rail(-2.14,-1.0,1.64,1.64); rail(.40,.98,1.64,1.64); rail(-2.14,-2.14,.10,1.64)
    # the house seen from out there or past a window's edge: siding, a corner board, the eaves
    SD=(.34,.30,.235)
    for i in range(22):
        y=-.35+i*.14
        for x0,x1 in ((-4.5,-2.14),(-.82,-.75),(.11,2.54),(3.73,6.1)): box((x0,y,-.03),(x1,y+.135,-.008),np.array(SD)*rng.uniform(.9,1.05),'House_Siding',2)
    box((-5.0,2.72,-.25),(6.6,2.86,.48),(.10,.085,.07),'House_Eaves',20); box((-5.0,2.70,.44),(6.6,2.90,.50),(.30,.26,.20),'House_Fascia',2)
def dock():
    n=34
    for i in range(n): z=9.5+i*.255; y=LEVEL+.50; box((-.05+rng.uniform(-.05,.03),y,z),(1.15+rng.uniform(-.03,.05),y+.035,z+.235),np.array(WD)*rng.uniform(.62,1.15)*.9,'Dock_Board_%d'%i)
    for z in (9.7,11.6,13.5,15.4,17.3,18.0):
        for x in (-.10,1.18): tube_([[x,LEVEL-1.1,z],[x+.01,LEVEL+.2,z],[x+rng.uniform(-.02,.02),LEVEL+rng.uniform(.75,1.25),z]],[.075,.070,.066],WD2,'Dock_Pile',20); tube_([[x,LEVEL+.0,z],[x,LEVEL+.001,z]],[.0,.07],WD2,'Dock_Pile')
    for x in (.05,1.02): box((x-.03,LEVEL+.34,9.4),(x+.03,LEVEL+.49,18.1),WD2,'Dock_Beam')
    # the boat: a flat-bottomed one, tied to the last pile
    c=np.array([2.15,LEVEL-.07,15.2]); s=np.linspace(0,1,15); half=.52*np.clip(np.sin(np.clip(s*.86+.14,0,1)*np.pi)**.55,.0,1); half[-1]=.06; rise=.10*(s-.35)**2*3; secs=[]
    for i,t in enumerate(s): z=(t-.5)*3.5; w=half[i]; y=rise[i]; secs.append([[-w,.42+y*1.5,z],[-w*.80,.02+y,z],[w*.80,.02+y,z],[w,.42+y*1.5,z]])
    V=np.array(secs)+c; B=(.10,.155,.135)
    for off_,sg in ((0.,1),(.030,-1)): W_=V.copy(); m=V.mean(1,keepdims=True); W_[...,0]=m[...,0]+(V[...,0]-m[...,0])*(1-off_*1.6); W_[:,1:3,1]+=off_; q=quads(W_); add(facing(q,(q.mean(1)-(c+[0,.3,0]))*sg),np.array(B)*(1 if sg>0 else .8),'Boat_Hull',2)
    for z in (-.9,.15,1.0): w=np.interp(z/3.5+.5,s,half)*.93; box((c[0]-w,c[1]+.27,c[2]+z-.12),(c[0]+w,c[1]+.30,c[2]+z+.12),WD,'Boat_Seat')
    tr=np.array([V[0,0],V[0,1],V[0,2]]),np.array([V[0,0],V[0,2],V[0,3]]); add(np.array([*tr,*[t[::-1] for t in tr]]),B,'Boat_Stern',2); tube_(np.stack([np.linspace(1.2,2.1,9),LEVEL+.62-.28*np.sin(np.linspace(0,np.pi,9)),np.linspace(17.3,16.85,9)],1),.012,(.30,.24,.15),'Boat_Rope',20,6)
def odds():
    for x,z,r,h in ((-1.75,.45,.16,.30),(-1.35,.34,.11,.21),(.72,.42,.14,.26)):      # pots on the deck
        t=np.linspace(0,1,7); pr=np.interp(t,[0,.8,.86,1],[.66,.96,1.1,1.08])*r; a=np.linspace(0,2*np.pi,21); V=np.stack([x+pr[:,None]*np.cos(a),np.repeat(-.04+h*t[:,None],21,1),z+pr[:,None]*np.sin(a)],2); q=quads(V); add(facing(q,q.mean(1)-[x,h/2,z]),(.36,.15,.075),'Pot',8); d=np.stack([np.stack([x+f*r*np.cos(a),0*a-.04+h*.9,z+f*r*np.sin(a)],1) for f in (0,1.)]); q=quads(d); add(facing(q,[0,1,0]),(.03,.02,.014),'Pot_Soil',7)
    box((3.6,-.42,1.55),(3.68,.75,1.63),WD2,'Line_Post'); box((7.9,-.55,4.9),(7.98,.75,4.98),WD2,'Line_Post')
terrain(); deck(); dock(); odds()
far0=np.array([-.02,-30.,0]); [add(far0+np.array([[[0,0,0],[.01,0,0],[0,.01,0]]]),(.5,.5,.5),'Nothing_Lit',k) for k in (11,15)]      # (the reckoning wants one of each: they lie under the ground)
N=[]; W=[]
for t,_,n,_ in PARTS:
    if n not in N: N.append(n)
    W.append(np.full(len(t),N.index(n)))
T=np.concatenate([p[0] for p in PARTS]); C=np.concatenate([p[1] for p in PARTS]); K=np.concatenate([p[3] for p in PARTS]); W=np.concatenate(W); keep=np.array([True]*len(N)); UNDER=(); FINE=(); GLASS=None; YAW=0
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm/=np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
def water():
    """the river's skin: how far off the shore each corner lies goes with it"""
    X,Z=np.meshgrid(np.r_[-260:-40:12.,-40:-14:2.,-14:24:.5,24:60:2.,60:330:12.],np.r_[-240:-20:12.,-20:8:2.,8:30:.5,30:60:2.,60:330:12.]); d=-shore(X,Z); P=np.stack([X,np.full_like(X,LEVEL),Z],2); q=quads(P); m=q.mean(1); d_=np.stack([-shore(q[:,i,0],q[:,i,2]) for i in range(3)],1); f=far_(m[:,0],m[:,2]); k=(d_.max(1)>-1.2)&(f<14); return facing(q[k],[0,1,0]),np.minimum(np.stack([-shore(q[:,i,0],q[:,i,2]) for i in range(3)],1)[k],40.)
def solids():
    ix=np.where(ar>1e-9)[0]; print(len(ix),'triangles')
    def limit(m,I): d=off(m[:,[0,2]]); k=K[I]; g=np.isin(k,(7,12)); return np.where(g,np.where(d<9,.36,np.where(d<20,.9,8.)),np.where(d<12,.34,.9))
    P,I=refine(T[ix],ix,limit,900000); k=K[I]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); q=a>1e-12; P,I,k,n,a=P[q],I[q],k[q],n[q],a[q]; n/=a[:,None]; u,v=frame(n); UV=np.stack([(P*u[:,None]).sum(-1),(P*v[:,None]).sum(-1)],-1)
    p,nn,uv,kk,col,own,f=weld(P,n,a,k,C[I],UV,W[I]); np.savez('solid.npz',P=p.astype(np.float32),N=nn.astype(np.float32),UV=uv.astype(np.float32),K=kk.astype(np.uint8),C=col.astype(np.float32),F=f.astype(np.int32),I=own,FN=W[I]); print('solid',len(p),'corners',len(f),'triangles')
if __name__=='__main__': solids()
