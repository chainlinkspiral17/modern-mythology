"""build.py: the street's own set, dressed. The 3D set as it stands (assets/3d/locales/meadowlark_circle.glb), every piece of it told what it is made of; lawns, bushes and
trees become splats. Out: solid.npz (corners with colour, surface, gloss), splats.npz (leaves), grass.npz, lamps.json"""
import sys,json,numpy as np,cv2,math
from scipy.spatial import cKDTree
G=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','..'))+'/'; sys.path.insert(0,G+'tools/splat'); import set_mesh as S
T,C,W,N=S.glb(G+'assets/3d/locales/meadowlark_circle.glb'); C=C[:,:3]; import fine_house as FH
_n=np.array(N)[W]; T=T.copy(); T[np.char.startswith(_n.astype(str),'Henderson_Light_Post')]+=np.array([1.15,0,-1.55])       # the yard lamp stood in the mailbox beside it: onto the lawn, clear of the drive
MOVED_TREE={-69.0:-5.5}                                 # an oak that grew in a drive: (x of its foot: how far it moves)
_t=(np.char.startswith(_n.astype(str),'Yard_Trees'))
for _x,_d in MOVED_TREE.items(): _q=_t&(np.abs(T.mean(1)[:,0]-_x)<4.5)&(T.mean(1)[:,2]<0); T[_q]+=np.array([_d,0,0])
import plan as PL,yards as YD
HISCAR={'Caldwell':('Home_Caldwell_Suv_Body',)}
for _h in PL.FLIPPED:                                   # a mirrored house: every piece of it goes over its middle line, its faces turned to look out again
    _q=np.isin(_n.astype(str),(_h,_h+'_Yard',_h+'_Mailbox')+HISCAR.get(_h,())); _u=PL._ax(_h)[0]; _x,_z=PL.HOMES[_h]['c']; T[_q]=(T[_q]-2*((T[_q]-np.array([_x,0,_z]))@_u)[...,None]*_u)[:,::-1]
DROP=('Corolla_Body','Patrol','Ben_Truck_Body','White_Sedan','Vigil','Maya_Bike','Bike_Chain','Driveway_Puddle','Don_','Black_Cat','Wear_','Home_Corolla','Miller_Arc_Splash','Ground_Far','Sidewalk_Etch','Meadowlark_Gutter')      # (the gutter lay half under the asphalt, a pale line along the road that he never paints)
keep=np.array([not any(n.startswith(d) for d in DROP) for n in N]); FOL=np.array([n in('Yard_Trees','FarTrees_Far','FarTrees_Near','Yard_Bushes') or n.endswith('_Yard') for n in N])
srgb_to=lambda c: np.where(np.asarray(c,float)<=.04045,np.asarray(c,float)/12.92,((np.asarray(c,float)+.055)/1.055)**2.4)
srgb=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
s=srgb(C); r,g,b=s.T; big=s.max(1)
near=lambda c,t: np.abs(s-np.array(c)).max(1)<t
def like(c,lo=.7,hi=1.15,t=.03):                        # the same colour, lighter or darker
    c=np.array(c); k=(s@c)/(c@c); return (np.abs(s-k[:,None]*c).max(1)<t)&(k>lo)&(k<hi)
nm=np.array(N,object)[W]; has=lambda *p: np.array([any(q in n for q in p) for n in N])[W]; st=lambda *p: np.array([any(n.startswith(q) for q in p) for n in N])[W]
house=st('Lot1','Miller','Kowalski','Salinas','Caldwell','Bulb_','Geller','Block_','Next_Streets')&~has('Mailbox','Lawn','Driveway','Car','_Walk','Cracked','Sprinkler','Head')
car=has('_Body')&st('Home_','Dawn_Miller','Salinas_Car')|has('NexCorp_Van'); mail=has('Mailbox')
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
# 0 brick 1 slate 2 painted 3 concrete 4 asphalt 5 fence 6 bark 7 earth 8 plain 9 glass 10 lit 11 curtain lit 12 lawn 13 car paint 14 metal 15 lamp 16 curtain
K=np.full(len(T),8)
warm=near((.98,.80,.50),.025); lampg=near((.98,.84,.54),.02); clit=like((.98,.88,.66),.84,1.03,.02)&~warm&~lampg
K[house]=2
K[house&like((.62,.55,.49),.80,1.2,.022)]=0
K[house&(b>r*1.02)&(big<.42)]=1; K[house&like((.62,.61,.58),.8,1.1,.012)]=3
K[house&near((.26,.29,.34),.02)]=9; K[house&near((.24,.28,.33),.02)]=9; K[house&like((.80,.78,.72),.84,1.03,.015)&(np.abs(nrm[:,1])<.1)&(ar<.3)]=2
K[house&near((.20,.20,.22),.02)]=14; K[house&clit]=11; K[house&warm]=10; K[house&warm&(ar<.02)]=15
K[has('Driveway','_Walk','Curb','Gutter','Tower_Lot_Pad')]=3; K[has('Asphalt','Meadowlark_Bulb')]=4; K[has('Lawn','Tower_Lot_Ground')]=12; K[has('Fences')]=5; K[has('Center_Dash')]=17
K[mail]=14; K[has('Streetlamp','Light_Post')]=14; K[has('Streetlamp')&(r>.8)]=15; K[has('Light_Post_Head')&(r>.6)]=15
K[has('Water_Tower')]=18; K[car]=13; K[car&(big<.16)]=8; K[car&like((.24,.28,.33),.8,1.15,.03)&(b>r)]=9; K[has('Sprinkler_Head','Cracked_Head')]=14; K[has('NexCorp_Fence')]=8
keepT=keep[W]&~FOL[W]
FINE=('Dawn_Miller_Suv_Body','Home_Jim_Truck_Body','Home_Ben_Truck_Body','Salinas_Mailbox','Caldwell_Mailbox','Kowalski_Mailbox','Home_1402_Car_Body','Home_1408_Car_Body','Salinas_Car_Body','Home_1420_Car_Body','Home_Caldwell_Suv_Body','Lot1402_Mailbox','Lot1408_Mailbox','Lot1414_Mailbox','Lot1420_Mailbox'); keepT&=~np.isin(nm,FINE)          # drawn again in fine_car.py, same place and outline
# every house by the one plan (plan.py): the old doors, stoops, porches and drives go, the windows close up beside the door, the front wall is laid anew round its openings
import underfoot
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def pieces(q):
    k=np.unique(np.round(q.reshape(-1,3)/.001).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1,3); m=k.max()+1; return connected_components(coo_matrix((np.ones(2*len(k)),(np.r_[k[:,0],k[:,1]],np.r_[k[:,1],k[:,2]])),(m,m)),directed=False)[1][k[:,0]]
MORE=[]                                                 # (triangles, colour, name, surface) drawn here and light, grass and all follow
def quads(P): P=np.asarray(P,float); a,b,c,d=P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]; return np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)])
def facing(t,n): g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); f=(g*np.asarray(n,float)).sum(-1)<0; t[f]=t[f][:,::-1]; return t
def facing_out(t,o): c_=t.mean(1)-o; c_[:,1]=np.where(t[...,1].mean(1)>.27,.2,0); return facing(t,c_)
def sheet(n,e,h,f,face): E,H,Fz=np.broadcast_arrays(np.asarray(e,float),np.asarray(h,float),np.asarray(f,float)); return facing(quads(PL.out(n,np.stack([E,H,Fz],-1))),PL.turn(n,np.array([face],float))[0])
up_=nrm[:,1]>.3; WALKT=T[(nm=='Meadowlark_Walk')&up_]; CONCRETE=S.lin((.62,.61,.58)) if hasattr(S,'lin') else np.array((.62,.61,.58))**2.2
def ring():                                             # the curb and the walk round the bulb, in one piece and without the gaps the old one had; both dip where a drive comes over them
    q=T[(nm=='Meadowlark_Bulb')&up_].reshape(-1,3)[:,[0,2]]; q=np.unique(q.round(3),axis=0); c=np.array([46.,0.]); r=np.hypot(*(q-c).T); q=q[r>8.9]; o=np.argsort(-np.arctan2(q[:,1],q[:,0]-46)); q=q[o]
    q=np.r_[[[34.33,3.5]],q[(q[:,0]>34.4)],[[34.33,-3.5]]]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; k=l>-1; k[1:]=np.diff(l)>1e-3; q,l=q[k],l[k]; u=np.linspace(0,l[-1],int(l[-1]/.16)); Q=np.stack([np.interp(u,l,q[:,j]) for j in (0,1)],1); d=np.gradient(Q,axis=0)
    for _ in range(6): d[1:-1]=(d[:-2]+d[1:-1]*2+d[2:])/4
    d[0]=[1,0]; d[-1]=[-1,0]; d/=np.linalg.norm(d,axis=1,keepdims=True); nn=np.stack([-d[:,1],d[:,0]],1); nn*=np.sign(((Q-c)*nn).sum(1).mean()); far=np.full(len(Q),9.)
    if ((Q+nn*.5-c)**2).sum(1).mean()<((Q-c)**2).sum(1).mean(): nn=-nn
    at=lambda o: np.stack([Q[:,0]+nn[:,0]*o,0*u,Q[:,1]+nn[:,1]*o],1)
    for n in ('Miller','Bulb_NE','Bulb_SE'):
        w=PL.inn(n,at(.1)); g=PL.HOMES[n]['drive']; far=np.minimum(far,np.where((w[:,2]>5)&(w[:,2]<16),np.abs(w[:,0]-g)-PL.DRIVE,9.))
    lift=np.clip((far-.12)/.6,0,1); lift=lift*lift*(3-2*lift); put=lambda prof: np.stack([at(o)+np.outer(h,[0,1,0]) for o,h in prof],1)
    globals().update(RINGQ=np.concatenate([Q+(np.roll(Q,-1,0)-Q)*t_ for t_ in (0,.25,.5,.75)])[:-1],RINGU=np.concatenate([u+t_*(u[1]-u[0]) for t_ in (0,.25,.5,.75)])[:-1])
    curb=quads(put([(0.,-.06+0*u),(.004,.018+.082*lift),(.03,.026+.104*lift),(.2,.032+.098*lift),(.203,.030+.04*lift)])); walk=quads(put([(.2,.032+.038*lift),(.5,.050+.020*lift),(.80,.070+0*u),(1.15,.070+0*u),(1.5,.070+0*u)])); back=quads(put([(1.5,.07+0*u),(1.5,-.06+0*u)]))
    old=np.isin(nm,('Meadowlark_Curb','Meadowlark_Walk'))&(mid[:,0]>34.39)
    return old,[(facing(curb,(0,1,0)),CONCRETE,'Meadowlark_Curb',3),(facing(walk,(0,1,0)),CONCRETE,'Meadowlark_Walk',3)]
def straight():                                         # the straight curb and walk on both sides, drawn anew: they dip at the drives there are now
    r=[]
    for sg in (-1,1):
        D_=[PL.out(n,np.array([H['drive'],0,10.]))[0] for n,H in PL.HOMES.items() if H['drive'] and H['yaw'] in (0,180) and np.sign(H['c'][1])==sg]; x=np.unique(np.r_[np.arange(-130,34.3,1.5),34.33,*[d+np.r_[np.arange(-2.4,-1.5,.1),np.linspace(-1.5,1.5,7),np.arange(1.6,2.45,.1)] for d in D_]].round(3)); x=x[(x<=34.33)]; far=np.min([np.abs(x-d) for d in D_],0)-PL.DRIVE
        lift=np.clip((far-.12)/.6,0,1); lift=lift*lift*(3-2*lift); u=0*x; put=lambda prof: np.stack([np.stack([x,h,u+sg*(3.5+o)],1) for o,h in prof],1)
        r+=[(facing(quads(put([(0.,-.06+u),(.004,.018+.082*lift),(.03,.026+.104*lift),(.2,.032+.098*lift),(.203,.030+.04*lift)])),(0,1,0)),CONCRETE,'Meadowlark_Curb',3),(facing(quads(put([(.2,.032+.038*lift),(.5,.050+.020*lift),(.80,.070+u),(1.15,.070+u),(1.5,.070+u)])),(0,1,0)),CONCRETE,'Meadowlark_Walk',3)]
    return r
ring_old,_r=ring(); _s=straight(); ring_old=np.isin(nm,('Meadowlark_Curb','Meadowlark_Walk')); MORE+=_r+_s; WALKT=np.concatenate([_r[1][0],_s[1][0],_s[3][0]])
def edge(n,e):                                          # how far it is from the wall to the public walk, at e
    f=np.arange(4,14,.01); r=[]
    for x in np.atleast_1d(e): q=underfoot.height(WALKT,PL.out(n,np.stack([0*f+x,0*f,f],1))[:,[0,2]]); r.append(f[q>-1].min()+.004)
    return np.array(r)
def lay(n,name,e0,e1,f0):                               # a drive or a walk: from the house to the public walk, whatever way that one runs
    e=np.linspace(e0,e1,max(3,int((e1-e0)/.4)+1)); en=edge(n,e); t=np.linspace(0,1,26)[:,None]; f=f0+(en-f0)*t; E=np.broadcast_to(e,f.shape); top=.07
    MORE.append((sheet(n,E,top,f,(0,1,0)),CONCRETE,name,3))
    for i,sg in ((0,-1),(-1,1)): MORE.append((sheet(n,np.stack([E[:,i]]*2),np.array([[-.06],[top]]),np.stack([f[:,i]]*2),(sg,0,0)),CONCRETE,name,3))
def houses_by_plan():
    gone=np.zeros(len(T),bool); green=(s[:,1]>s[:,0]*1.1)&(s[:,1]>s[:,2]*1.1)
    for n,H in PL.HOMES.items():
        ix=np.where(nm==n)[0]; L=PL.inn(n,T[ix]); l=pieces(L); W2,d,g=H['W'],H['door'],H['drive']; lamps=[]; win=[]; brick=None; big=0
        for c in np.unique(l):
            j=l==c; p=L[j].reshape(-1,3); lo,hi=p.min(0),p.max(0); k=K[ix[j[:]]][0]; sz=hi-lo
            if green[ix[j]].mean()>.5 and lo[1]<.5:
                if sz.max()>5: K[ix[j]]=12              # a lawn that came with its house
                else: gone[ix[j]]=True; BUSH.append(ix[j])
                continue
            if k==0 and sz[0]>6: brick=(ix[j],L[j],hi[1]); continue
            if lo[2]>5:                                 # the mailbox, or the drive's end
                if sz[2]<2: gone[ix[j]]=False; post.setdefault(n,[]).append(ix[j])
                else: gone[ix[j]]=True
                continue
            if n=='Geller' and lo[1]>2.7 and hi[1]<4.1 and (2<sz[0]<5 and hi[2]>-1.2 or sz.max()<1.2 and abs((lo[0]+hi[0])/2-GABLE)<.5): Q=PL.inn(n,T[ix[j]]); Q[...,0]+=d-GABLE; T[ix[j]]=PL.out(n,Q); continue
            if hi[2]<-.2 or lo[2]<-1 or lo[1]>2.74 or hi[1]<.13 and sz[0]>6 or abs(lo[0])>W2-.2 and abs(hi[0])>W2-.2: 
                if sz[2]>5 and k==3 and hi[2]>5: gone[ix[j]]=True
                continue
            if sz[2]>5: gone[ix[j]]=True; continue       # the old drive
            if 1.9<lo[1] and hi[1]<2.3 and sz[0]<.2: lamps.append(((lo[0]+hi[0])/2,ix[j])); continue
            if hi[2]<.1 and .4<lo[1] and hi[1]<2.5 and not (sz[0]<.75 and g and lo[1]>1.5 and np.abs(s[ix[j]]-np.array([.98,.80,.50])).max(1).min()<.03 and lo[0]>d-1.2 and k in(10,15)):
                win.append((lo[0],hi[0],lo,hi,ix[j])); continue
            gone[ix[j]]=True
        # windows: pieces that stand together are one window with its shutters
        win.sort(key=lambda a:a[0]); G_=[]
        for w in win:
            if G_ and w[0]<G_[-1][1]+.03: G_[-1][1]=max(G_[-1][1],w[1]); G_[-1][2].append(w)
            else: G_.append([w[0],w[1],[w]])
        old=[]; keepw=[]
        for a,b_,q in G_:
            hole=[w for w in q if abs(w[2][2]+.11)<.015 and w[3][2]<-.03 and w[1]-w[0]>.4 and w[3][1]-w[2][1]>.8]
            if not hole or (g and a>1.6) or (a<d+.8 and b_>d-.8 and b_-a<1.1): [gone.__setitem__(w[4],True) for w in q]; continue
            keepw.append((a,b_,q,hole[0]))
        lim=d-PL.ROOF+.02; left=[w for w in keepw if w[0]<d]; wide=sum(w[1]-w[0] for w in left); start=-W2+.28; k_=1.; at=[w[0] for w in left]
        if left and max(w[1] for w in left)>lim: gap=.40; k_=min(1.,(lim-start-gap*(len(left)-1))/wide); slack=(lim-start-wide*k_)/(len(left)-1) if len(left)>1 else 0
        if left and max(w[1] for w in left)>lim:
            x=start; at=[]
            for w in left: at.append(x); x+=(w[1]-w[0])*k_+slack
        holes=[]
        for w in keepw:
            t0,k2=(at[left.index(w)],k_) if w in left else (w[0],1.)
            for q in w[2]: M=PL.inn(n,T[q[4]]); M[...,0]=t0+(M[...,0]-w[0])*k2; T[q[4]]=PL.out(n,M)
            o=w[3]; holes.append((t0+(o[0]-w[0])*k2,t0+(o[1]-w[0])*k2,o[2][1],o[3][1]))
        PLAN[n]=dict(windows=[(round(at[i],2),round(at[i]+(w[1]-w[0])*k_,2)) for i,w in enumerate(left)],scale=round(k_,3))
        # the wall
        bi,BL,top=brick; fr=(BL[...,2]>-.2).all(1); gone[bi[fr]]=True; col=C[bi[0]].copy(); full=list(holes)+[(d-PL.DOOR,d+PL.DOOR,.10,2.15)]+([(g-PL.GAR,g+PL.GAR,.10,PL.GTOP)] if g else [])
        ce=sorted({-W2,W2,*[x for o in full for x in o[:2]]}); ch=sorted({.10,top,*[x for o in full for x in o[2:]]})
        for a,b_ in zip(ce,ce[1:]):
            for u,v in zip(ch,ch[1:]):
                m=((a+b_)/2,(u+v)/2)
                if b_-a>1e-4 and v-u>1e-4 and not any(o[0]<m[0]<o[1] and o[2]<m[1]<o[3] for o in full): MORE.append((sheet(n,np.array([[a,a],[b_,b_]]),np.array([[u,v],[u,v]]),0.,(0,0,1)),col,n,0))
        for a,b_,u,v in holes:                          # painted boards turn in from the casing to the sash, a hair inside the opening
            a,b_,u,v=a+.003,b_-.003,u+.003,v-.003; f_=np.array([.0245,-.058]); hs,es=np.linspace(u,v,9)[:,None],np.linspace(a,b_,7)[:,None]
            for P_,fc in (((a,hs,f_),(1,0,0)),((b_,hs,f_),(-1,0,0)),((es,u,f_),(0,1,0)),((es,v,f_),(0,-1,0))): MORE.append((sheet(n,*P_,fc),np.array((.672,.604,.462)),n,2))
        # lamps: one between door and garage, one beyond the garage; at the end house one on either side of the door
        lamps.sort(key=lambda a:a[0]); want=[d+PL.LAMP[0],d+PL.LAMP[1]] if g else [d-.72+.0,d+.72]
        assert len(lamps)>=2,(n,'lamps',len(lamps))
        for i,(a,j) in enumerate(lamps):
            if not YD.YARDS[n]['lamp']: K[j[K[j]==15]]=9       # nobody left the light on
            if i<2: Q=PL.inn(n,T[j]); Q[...,0]+=want[i]-a; T[j]=PL.out(n,Q)
            else: gone[j]=True
        lay(n,'Front_Walk_'+n,d-PL.WALK,d+PL.WALK,PL.STEPF-.03)
        if g: lay(n,'Front_Drive_'+n,g-PL.DRIVE,g+PL.DRIVE,.06); lay(n,'Front_Pour_'+n,d+PL.WALK,g-PL.DRIVE,.06)      # and between the two: one pour
        # the mailbox beyond the drive, at the public walk's edge
        mb=np.concatenate(post[n]) if n in post else np.where(nm==n+'_Mailbox')[0]
        if len(mb) and g:
            q=PL.inn(n,T[mb]); lo,hi=q.reshape(-1,3).min(0),q.reshape(-1,3).max(0)
            if not n.startswith(('Lot','Miller','Kow','Sal','Cald')): e_=d+PL.BOX; q=q+np.array([e_-(lo[0]+hi[0])/2,0,float(edge(n,e_)[0])-.05-(lo[2]+hi[2])/2]); T[mb]=PL.out(n,q)
    return gone
GABLE=-3.05                                             # where the end house's gable stood, over a window: it belongs over the door
BUSH=[]; post={}; PLAN={}
gone=houses_by_plan(); keepT&=~(gone|ring_old); keepT&=~(has('_Driveway')|(nm=='Geller_Walk')); mid=T.mean(1)
for n_ in N:                                            # the heads that stood where the front walks run now: beside them, and their water with them
    if n_.startswith('Sprinkler_Head_') and n_.split('_')[3]=='1': T[nm==n_]+=np.array([-.95,0,0])
RUNS=[]                                                 # the short fences between the houses, board by board
sf=(nm=='Side_Fences')&(np.abs(np.abs(mid[:,2])-20.03)<.12)&(mid[:,0]>-52)&(mid[:,0]<30); keepT&=~sf
for sg_ in (-1,1):
    x_=np.sort(T[sf&(np.sign(mid[:,2])==sg_)][...,0].ravel()); cut_=np.r_[0,np.where(np.diff(x_)>.7)[0]+1,len(x_)]; RUNS+=[(sg_,x_[a],x_[b-1]) for a,b in zip(cut_,cut_[1:])]
# the bark and the mulch of what is left out
fol=keep[W]&FOL[W]; yard=has('_Yard'); mulch=fol&yard&like((.36,.27,.21),.7,1.2,.03); bark=fol&~yard&st('Yard_Trees')&like((.36,.30,.25),.7,1.2,.04)&(r>g); pot=fol&near((.30,.24,.21),.03); WOODS=keep[W]&np.isin(nm,('FarTrees_Near','FarTrees_Far')); vn=np.zeros_like(T); T[WOODS]-=(nrm[WOODS]*np.where(nm[WOODS]=='FarTrees_Far',.9,.45)[:,None])[:,None]*np.where(nrm[WOODS][:,1:2]<-.3,0,1)[:,None]; C[WOODS]=(.012,.018,.010); K[WOODS]=8; K[mulch]=7; K[bark]=6; K[pot]=8; keepT|=mulch|bark|pot|WOODS
def cut(t,n,e):                                         # what of the triangles lies on the far side of e from the door
    r=[]
    for q in t:
        x=PL.inn(n,q)[:,0]-e; o=[]
        for i in range(3):
            j=(i+1)%3
            if x[i]<=0: o.append(q[i])
            if (x[i]<=0)!=(x[j]<=0): o.append(q[i]+(q[j]-q[i])*(x[i]/(x[i]-x[j])))
        r+=[(o[0],o[i],o[i+1]) for i in range(1,len(o)-1)]
    return np.array(r).reshape(-1,3,3)
MULCH=np.array((.106,.060,.037))
for n_,H_ in PL.HOMES.items():                          # a bed along the wall of every house, up to the door's slab: bark or gravel, its edge drawn by hand
    m=(nm==n_+'_Yard')&(mulch|pot); keepT[m]=False
    for sd_ in ((1,-1) if H_['drive'] is None else (1,)):
        e0=-H_['W']-.05; e1=H_['door']*sd_-PL.ROOF-.05; e=np.linspace(e0,e1,34); t=np.sqrt(np.clip((e-e0)/.55,0,1)*(2-np.clip((e-e0)/.55,0,1)))*np.sqrt(np.clip((e1-e)/.35,0,1)*(2-np.clip((e1-e)/.35,0,1))*.75+.25); dp=(1.22+.09*np.sin(e*1.9+H_['c'][0]))*np.maximum(t,.06); f=np.array([0,.25,.6,.86,.96,1.])[:,None]*dp; h=np.array([.085,.105,.095,.075,.045,-.04])[:,None]+.012*np.sin(e*3.1)[None]*np.array([0,1,1,.6,0,0])[:,None]
        E=np.broadcast_to(e,f.shape)*sd_; bd=YD.YARDS[n_]['bed']; MORE.append((sheet(n_,E,h,f,(0,1,0)),MULCH if bd is None else srgb_to(bd),n_+'_Yard',7)); MORE.append((sheet(n_,np.array([[e1*sd_]*2]*2),np.array([[-.04]*4,[.09]*4])[:,:2],np.array([[0,dp[-1]]]*2),(sd_,0,0)),MULCH if bd is None else srgb_to(bd),n_+'_Yard',7))
keepT&=~((mid[:,0]<-121)&~has('Asphalt','Lawns','Bulb'))
# under all of it, out to the woods: dark ground, so that no gap between lawns shows the sky
_g=np.array([[(x_,-.12,z_) for z_ in (-190.,-60.,0.,60.,190.)] for x_ in (-230.,-150.,-60.,0.,60.,150.,230.)]); MORE.append((facing(quads(_g),(0,1,0)),np.array((.018,.022,.012)),'Ground_Under',7))
# a small lamp on the lawn by each front walk, as he paints it, and never lit by day: a post, a cap
for n_,H_ in PL.HOMES.items():
    if not n_.startswith('Lot'): continue
    o_=PL.out(n_,np.array([H_['door']-.86,0,9.3])); a_=np.linspace(0,2*np.pi,13); ring_=np.array([(.016,-.05),(.016,.20),(.050,.205),(.052,.262),(.105,.268),(.100,.285),(.030,.318),(.0,.322)]); MORE.append((facing_out(quads(np.stack([o_[0]+np.outer(ring_[:,0],np.cos(a_)),np.repeat(ring_[:,1:],13,1),o_[2]+np.outer(ring_[:,0],np.sin(a_))],-1)),o_),np.array((.02,.02,.022)),'Path_Lamp_'+n_,14))
_t=np.concatenate([a for a,_,_,_ in MORE]); _c=np.concatenate([np.broadcast_to(np.asarray(b)[:3],(len(a),3)) for a,b,_,_ in MORE]); _n=np.concatenate([np.full(len(a),c,object) for a,_,c,_ in MORE]); _k=np.concatenate([np.full(len(a),k) for a,_,_,k in MORE])
N=list(N)+sorted((set(_n)|set(YD.names()))-set(N)); keep=np.r_[keep,np.ones(len(N)-len(keep),bool)]; W=np.r_[W,[N.index(x) for x in _n]]; T=np.concatenate([T,_t]); C=np.concatenate([C,_c]); nm=np.r_[nm,_n]; K=np.r_[K,_k]; keepT=np.r_[keepT,np.ones(len(_t),bool)]; s=srgb(C)
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)

PATH=np.array([[-43.5,-9.6],[-40,-10.6],[-36.8,-9.2],[-34.6,-7.2],[-31,-7.0],[-27,-7.6],[-22,-6.6],[-18,-5.4],[-14.8,-4.35],[-10,-3.6],[-4,-2.6],[4,-1.8],[12,-1.6]],float)
def off(p):                                             # how far from the way the camera goes (x, z)
    a,b=PATH[:-1],PATH[1:]; d=b-a; t=np.clip(((p[:,None]-a)*d).sum(-1)/(d*d).sum(-1),0,1); return np.linalg.norm(p[:,None]-(a+d*t[...,None]),axis=-1).min(1)
def refine(T,I,limit,most=1600000):
    for _ in range(14):
        a,b,c=T[:,0],T[:,1],T[:,2]; big=np.stack([np.linalg.norm(q-p,axis=1)>limit((p+q)/2,I) for p,q in ((a,b),(b,c),(c,a))],1); n=big.sum(1)
        if not n.any() or len(T)>most: break
        out=[T[n==0]]; src=[I[n==0]]; m=n>0; t=T[m]; B=big[m]; L=np.stack([np.linalg.norm(t[:,(k+1)%3]-t[:,k],axis=1)*B[:,k] for k in range(3)],1); k=L.argmax(1); j=np.arange(len(t)); p,q,o=t[j,k],t[j,(k+1)%3],t[j,(k+2)%3]; h=(p+q)/2; out+=[np.stack([p,h,o],1),np.stack([h,q,o],1)]; src+=[I[m],I[m]]; T=np.concatenate(out); I=np.concatenate(src)
    return T,I
def frame(n):                                           # along the wall and up it; along a floor: east and south
    flat=np.abs(n[:,1])>.97; u=np.stack([n[:,2],0*n[:,0],-n[:,0]],1); u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-6); sg=np.where(np.abs(u[:,0])>np.abs(u[:,2]),np.sign(u[:,0]),np.sign(u[:,2])); u*=np.where(sg==0,1,sg)[:,None]; v=np.cross(n,u); v*=np.sign(v[:,1:2]+1e-9); u[flat]=[1,0,0]; v[flat]=[0,0,-1]; return u,v
def solids():
    ix=np.where(keepT&(ar>1e-9))[0]; fine={0:.2,2:.3,3:.3,12:.35,4:.5,1:.5}
    fk=np.full(20,.5); 
    for k,x in fine.items(): fk[k]=x
    under_=np.array([[*T[nm==c_].reshape(-1,3)[:,[0,2]].min(0)-.45,*T[nm==c_].reshape(-1,3)[:,[0,2]].max(0)+.45] for c_ in sorted(set(nm)) if str(c_).endswith('_Body') and np.ptp(T[nm==c_].reshape(-1,3)[:,0])+np.ptp(T[nm==c_].reshape(-1,3)[:,2])>5])      # under a parked car the ground is dark: fine enough there to say so, or the car hovers
    def shade(m,I): return np.isin(K[I],(3,4))&(off(m[:,[0,2]])<45)&((m[:,None,0]>under_[None,:,0])&(m[:,None,0]<under_[None,:,2])&(m[:,None,2]>under_[None,:,1])&(m[:,None,2]<under_[None,:,3])).any(1)
    print('parked:',len(under_))
    def limit(m,I): d=off(m[:,[0,2]]); k=K[I]; return np.minimum(np.where(shade(m,I),np.where(d<20,.17,.3),99.),np.minimum(np.where(front_[I],.45,99.),np.where((d<8)&np.isin(k,(2,3)),.15,np.where(d<11,fk[k],np.where(d<26,fk[k]*3,np.where(d<60,4.,14.))))*np.where(np.isin(k,(8,13,14,18,5,10,11,15)),3,1)))
    front_=np.zeros(len(T),bool)                        # the fronts of the houses farther off: fine enough for a lamp's light to fall off along them
    for n_ in PL.HOMES: m_=np.where((nm==n_)&np.isin(K,(0,2)))[0]; q_=PL.inn(n_,T[m_])[...,2]; front_[m_[(q_>-.05).all(1)]]=True
    P,I=refine(T[ix].astype(np.float64),ix,limit); k=K[I]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); n/=np.maximum(a,1e-12)[:,None]
    ok=(P.mean(1)[:,0]>-124)|(P[...,1].max(1)<-.1); P,I,k,n,a=P[ok],I[ok],k[ok],n[ok],a[ok]; u,v=frame(n); UV=np.stack([(P*u[:,None]).sum(-1),(P*v[:,None]).sum(-1)],-1)
    # drives, walks and the ring round the bulb: their joints run with them, not with the compass. u along the street, v from the middle of the road
    for n_,H_ in PL.HOMES.items():
        if H_['yaw'] in (0,180): continue
        m_=np.isin(nm[I],('Front_Walk_'+n_,'Front_Drive_'+n_,'Front_Pour_'+n_))&(n[:,1]>.9)
        if m_.any(): q_=PL.inn(n_,P[m_]); end_=edge(n_,H_['door'])[0]; UV[m_]=np.stack([q_[...,0],5.03+end_-q_[...,2]],-1)
    m_=np.isin(nm[I],('Meadowlark_Curb','Meadowlark_Walk'))&(P[:,:,0].min(1)>34.38)&(n[:,1]>.5); q_=P[m_][...,[0,2]].reshape(-1,2); dd_,ii_=cKDTree(RINGQ).query(q_); UV[m_]=np.stack([RINGU[ii_],3.5+np.minimum(dd_,1.49)],-1).reshape(-1,3,2)
    # corners that lie together and face nearly the same way are one corner
    q=np.round(P.reshape(-1,3)/.002).astype(np.int64); key=np.unique(q@np.array([73856093,19349663,83492791]),return_inverse=True)[1].reshape(-1,3); fn=np.repeat(n[:,None],3,1).reshape(-1,3); kk=np.repeat(k,3); w=np.repeat(np.minimum(a,1.),3)
    order=np.argsort(key.ravel(),kind='stable'); sm=np.zeros((len(fn),3)); K2=key.ravel()[order]; cuts=np.r_[0,np.where(np.diff(K2))[0]+1,len(K2)]
    big=np.diff(cuts).max(); cosmin=math.cos(math.radians(38))
    for o in range(big):                                # each corner gathers its neighbours of the same place
        pos=np.arange(len(K2)); start=np.repeat(cuts[:-1],np.diff(cuts)); size=np.repeat(np.diff(cuts),np.diff(cuts)); has_=o<size; j=order[start[has_]+o]; i=order[pos[has_]]; ok=((fn[i]*fn[j]).sum(1)>cosmin); np.add.at(sm,i[ok],fn[j[ok]]*w[j[ok]][:,None])
        if o>60: break
    sm/=np.maximum(np.linalg.norm(sm,axis=1,keepdims=True),1e-9); col=np.repeat(C[I],3,0)
    full=np.column_stack([q,np.round(sm*40).astype(int),kk,np.round(col*255).astype(int)[:,:3],np.round(UV.reshape(-1,2)*200).astype(int)]); _,first,inv=np.unique(full.astype(np.int32),axis=0,return_index=True,return_inverse=True)
    PP,NN,UU,KK_,CC_,II,FF=[P.reshape(-1,3)[first]],[sm[first]],[UV.reshape(-1,2)[first]],[kk[first]],[col[first]],[W[np.repeat(I,3)[first]]],[inv.reshape(-1,3)]; FN_=[W[I]]; base=len(first); import fine_car
    fences={}; PROPS={k_:FH.flip(*v_) for k_,v_ in YD.things().items()}
    for i_,(sg_,x0,x1) in enumerate(RUNS):
        a_,b_,c_,d_=FH.picket(x1-x0,1.83,40+i_); fl=1. if sg_<0 else -1.; fences['Side_Fences|%d'%i_]=FH.flip(np.stack([x0+a_[...,0],a_[...,1],sg_*20.02+fl*a_[...,2]],-1),np.stack([b_[...,0],b_[...,1],fl*b_[...,2]],-1),c_,d_)
    for n_,(p_,m_,c_,k_) in {**fine_car.cars(),**fine_car.boxes(),**FH.houses(),**fences,**PROPS}.items():
        p_,m_,c_=p_.reshape(-1,3),m_.reshape(-1,3),c_.reshape(-1,3); k3=np.repeat(k_,3); _,f1,i1=np.unique(np.column_stack([np.round(p_/.0002),np.round(m_*60),np.round(c_*400),k3]).astype(np.int64),axis=0,return_index=True,return_inverse=True); PP.append(p_[f1]); NN.append(m_[f1]); uf,vf=frame(m_[f1]/np.maximum(np.linalg.norm(m_[f1],axis=1,keepdims=True),1e-9)); UU.append(np.where((k3[f1]<8)[:,None],np.stack([(p_[f1]*uf).sum(-1),(p_[f1]*vf).sum(-1)],-1),0)); KK_.append(k3[f1]); CC_.append(c_[f1]); II.append(np.full(len(f1),N.index(n_.split('|')[0]))); FF.append(i1.reshape(-1,3)+base); FN_.append(np.full(len(FF[-1]),N.index(n_.split('|')[0]))); base+=len(f1); print(n_,len(f1),'corners')
    c0=np.concatenate; np.savez('solid.npz',P=c0(PP).astype(np.float32),N=c0(NN).astype(np.float32),UV=c0(UU).astype(np.float32),K=c0(KK_).astype(np.uint8),C=c0(CC_).astype(np.float32),F=c0(FF).astype(np.int32),I=c0(II),FN=c0(FN_)); print('solid',base,'corners',sum(len(f) for f in FF),'triangles')
if __name__=='__main__': solids()

