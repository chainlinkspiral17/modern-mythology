"""build.py: the street's own set, dressed. The 3D set as it stands (assets/3d/locales/meadowlark_circle.glb), every piece of it told what it is made of; lawns, bushes and
trees become splats. Out: solid.npz (corners with colour, surface, gloss), splats.npz (leaves), grass.npz, lamps.json"""
import sys,json,numpy as np,cv2,math
from scipy.spatial import cKDTree
G=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','..'))+'/'; sys.path.insert(0,G+'tools/splat'); import set_mesh as S
T,C,W,N=S.glb(G+'assets/3d/locales/meadowlark_circle.glb'); C=C[:,:3]; import fine_house as FH
_n=np.array(N)[W]; T=T.copy(); T[np.char.startswith(_n.astype(str),'Henderson_Light_Post')]+=np.array([1.15,0,-1.55])       # the yard lamp stood in the mailbox beside it: onto the lawn, clear of the drive
DROP=('Corolla_Body','Patrol','Ben_Truck_Body','White_Sedan','Vigil','Maya_Bike','Bike_Chain','Driveway_Puddle','Don_','Black_Cat','Wear_','Home_Corolla','Miller_Arc_Splash','Ground_Far','Sidewalk_Etch')
keep=np.array([not any(n.startswith(d) for d in DROP) for n in N]); FOL=np.array([n in('Yard_Trees','FarTrees_Far','FarTrees_Near','Yard_Bushes') or n.endswith('_Yard') for n in N])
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
FINE=('Home_Jim_Truck_Body','Home_Ben_Truck_Body','Salinas_Mailbox','Caldwell_Mailbox','Kowalski_Mailbox','Home_1402_Car_Body','Home_1408_Car_Body','Salinas_Car_Body','Home_1420_Car_Body','Home_Caldwell_Suv_Body','Lot1402_Mailbox','Lot1408_Mailbox','Lot1414_Mailbox','Lot1420_Mailbox'); keepT&=~np.isin(nm,FINE)          # drawn again in fine_car.py, same place and outline
# the fronts of the ten-meter houses: the old garage door, stoop and porch go; the door and its lamps move along the wall
def fronts():
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    gone=np.zeros(len(T),bool)
    for n in FH.HOMES:
        ix=np.where(nm==n)[0]; q=np.unique(np.round(T[ix].reshape(-1,3)/.001).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1,3); m=q.max()+1; _,l=connected_components(coo_matrix((np.ones(2*len(q)),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),(m,m)),directed=False); l=l[q[:,0]]; L=FH.inn(n,T[ix]); lamps=[]; doors=[]
        for c in np.unique(l):
            j=l==c; p=L[j].reshape(-1,3); lo,hi=p.min(0),p.max(0)
            if lo[0]<.16 or hi[0]>4.99 or lo[2]<-.12 or lo[1]>2.75: continue
            if 1.9<lo[1] and hi[1]<2.3 and hi[0]-lo[0]<.2: lamps.append((lo[0],ix[j])); continue
            isdoor=(hi[2]<.12)&(hi[0]-lo[0]<1.05)&(np.abs(s[ix[j]]-np.array([.30,.32,.30])).max(1).min()<.02 or np.abs(s[ix[j]]-np.array([.36,.38,.36])).max(1).min()<.02 or (hi[1]-lo[1]<.5 and lo[1]>1.5 and np.abs(s[ix[j]]-np.array([.98,.80,.50])).max(1).min()<.03))
            (doors if isdoor else [None]).append((lo[0],ix[j])) if isdoor else gone.__setitem__(ix[j],True)
        d0=min(a for a,_ in doors); lamps.sort(key=lambda a:a[0]); mid=(lamps[0][0]+lamps[-1][0])/2
        for a,j in doors: gone[j]=True
        for a,j in lamps: Q=FH.inn(n,T[j]); Q[...,0]+=(.36-lamps[0][0]) if a<mid else (4.745-lamps[-1][0]); T[j]=FH.out(n,Q)
    return gone
gone=fronts(); keepT&=~gone; mid=T.mean(1)
RUNS=[]                                                 # the short fences between the houses, board by board
sf=(nm=='Side_Fences')&(np.abs(np.abs(mid[:,2])-20.03)<.12)&(mid[:,0]>-52)&(mid[:,0]<30); keepT&=~sf
for sg_ in (-1,1):
    x_=np.sort(T[sf&(np.sign(mid[:,2])==sg_)][...,0].ravel()); cut_=np.r_[0,np.where(np.diff(x_)>.7)[0]+1,len(x_)]; RUNS+=[(sg_,x_[a],x_[b-1]) for a,b in zip(cut_,cut_[1:])]
# the bark and the mulch of what is left out
fol=keep[W]&FOL[W]; yard=has('_Yard'); mulch=fol&yard&like((.36,.27,.21),.7,1.2,.03); bark=fol&~yard&st('Yard_Trees')&like((.36,.30,.25),.7,1.2,.04)&(r>g); pot=fol&near((.30,.24,.21),.03); WOODS=keep[W]&np.isin(nm,('FarTrees_Near','FarTrees_Far')); vn=np.zeros_like(T); T[WOODS]-=(nrm[WOODS]*np.where(nm[WOODS]=='FarTrees_Far',.9,.45)[:,None])[:,None]*np.where(nrm[WOODS][:,1:2]<-.3,0,1)[:,None]; C[WOODS]=(.012,.018,.010); K[WOODS]=8; K[mulch]=7; K[bark]=6; K[pot]=8; keepT|=mulch|bark|pot|WOODS
keepT&=~((mid[:,0]<-75)&~has('Asphalt','Lawns','Bulb'))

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
    def limit(m,I): d=off(m[:,[0,2]]); k=K[I]; return np.where((d<8)&np.isin(k,(2,3)),.15,np.where(d<11,fk[k],np.where(d<26,fk[k]*3,np.where(d<60,4.,14.))))*np.where(np.isin(k,(8,13,14,18,5,10,11,15)),3,1)
    P,I=refine(T[ix].astype(np.float64),ix,limit); k=K[I]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); n/=np.maximum(a,1e-12)[:,None]
    ok=P.mean(1)[:,0]>-78; P,I,k,n,a=P[ok],I[ok],k[ok],n[ok],a[ok]; u,v=frame(n); UV=np.stack([(P*u[:,None]).sum(-1),(P*v[:,None]).sum(-1)],-1)
    # corners that lie together and face nearly the same way are one corner
    q=np.round(P.reshape(-1,3)/.002).astype(np.int64); key=np.unique(q@np.array([73856093,19349663,83492791]),return_inverse=True)[1].reshape(-1,3); fn=np.repeat(n[:,None],3,1).reshape(-1,3); kk=np.repeat(k,3); w=np.repeat(np.minimum(a,1.),3)
    order=np.argsort(key.ravel(),kind='stable'); sm=np.zeros((len(fn),3)); K2=key.ravel()[order]; cuts=np.r_[0,np.where(np.diff(K2))[0]+1,len(K2)]
    big=np.diff(cuts).max(); cosmin=math.cos(math.radians(38))
    for o in range(big):                                # each corner gathers its neighbours of the same place
        pos=np.arange(len(K2)); start=np.repeat(cuts[:-1],np.diff(cuts)); size=np.repeat(np.diff(cuts),np.diff(cuts)); has_=o<size; j=order[start[has_]+o]; i=order[pos[has_]]; ok=((fn[i]*fn[j]).sum(1)>cosmin); np.add.at(sm,i[ok],fn[j[ok]]*w[j[ok]][:,None])
        if o>60: break
    sm/=np.maximum(np.linalg.norm(sm,axis=1,keepdims=True),1e-9); col=np.repeat(C[I],3,0)
    full=np.column_stack([q,np.round(sm*40).astype(int),kk,np.round(col*255).astype(int)[:,:3],np.round(UV.reshape(-1,2)*200).astype(int)]); _,first,inv=np.unique(full.astype(np.int32),axis=0,return_index=True,return_inverse=True)
    PP,NN,UU,KK_,CC_,II,FF=[P.reshape(-1,3)[first]],[sm[first]],[UV.reshape(-1,2)[first]],[kk[first]],[col[first]],[np.repeat(I,3)[first]],[inv.reshape(-1,3)]; base=len(first); import fine_car
    fences={}
    for i_,(sg_,x0,x1) in enumerate(RUNS):
        a_,b_,c_,d_=FH.picket(x1-x0,1.83,40+i_); fl=1. if sg_<0 else -1.; fences['Side_Fences|%d'%i_]=FH.flip(np.stack([x0+a_[...,0],a_[...,1],sg_*20.02+fl*a_[...,2]],-1),np.stack([b_[...,0],b_[...,1],fl*b_[...,2]],-1),c_,d_)
    for n_,(p_,m_,c_,k_) in {**fine_car.cars(),**fine_car.boxes(),**FH.houses(),**fences}.items():
        p_,m_,c_=p_.reshape(-1,3),m_.reshape(-1,3),c_.reshape(-1,3); k3=np.repeat(k_,3); _,f1,i1=np.unique(np.column_stack([np.round(p_/.0002),np.round(m_*60),np.round(c_*400),k3]).astype(np.int64),axis=0,return_index=True,return_inverse=True); PP.append(p_[f1]); NN.append(m_[f1]); uf,vf=frame(m_[f1]/np.maximum(np.linalg.norm(m_[f1],axis=1,keepdims=True),1e-9)); UU.append(np.where((k3[f1]<8)[:,None],np.stack([(p_[f1]*uf).sum(-1),(p_[f1]*vf).sum(-1)],-1),0)); KK_.append(k3[f1]); CC_.append(c_[f1]); II.append(np.full(len(f1),N.index(n_.split('|')[0]))); FF.append(i1.reshape(-1,3)+base); base+=len(f1); print(n_,len(f1),'corners')
    c0=np.concatenate; np.savez('solid.npz',P=c0(PP).astype(np.float32),N=c0(NN).astype(np.float32),UV=c0(UU).astype(np.float32),K=c0(KK_).astype(np.uint8),C=c0(CC_).astype(np.float32),F=c0(FF).astype(np.int32),I=c0(II)); print('solid',base,'corners',sum(len(f) for f in FF),'triangles')
if __name__=='__main__': solids()

