"""build.py (Gallatin Avenue): its own set (assets/3d/locales/gallatin_water_tower.glb), every piece told what it is made of; trees, bushes, woods and weeds become splats (grow.py).
Run in its own folder with PLACE_DIR set to it, so that leaf.py, bake.py, cover.py and pack.py of the street work on it. Out: solid.npz"""
import sys,os,numpy as np,math
G=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','..','..'))+'/'; sys.path.insert(0,G+'tools/splat'); import set_mesh as S
from common import *
import plan as PL,yards as YD
T,C,W,N=S.glb(G+'assets/3d/locales/gallatin_water_tower.glb'); C=C[:,:3].copy(); T=T.astype(float).copy(); FINE=()
SUN=dict(way=[.497,.095,.862],light=[1.,.62,.30],strength=4.5); TOWER=[4.1,62.6,0.,0.]
AIR=dict(haze=[.62,.40,.27,.0016],wet=0.,along_z=True,bright=[0.,.45,.35],calmer=.25,dawn=1.35,lamps=.25,exposure=1.)
LAWN=np.array([1.9,1.65,1.25])
def lawn_tones(n): import leaf; leaf.Pn=G+'assets/concept/scenes/angles/v6_water_tower/painted/v%03d.png'; return leaf.palette(8,(60,920,1200,1130),n)
TREES=('Live_Oak',); WOODS=('Treeline','Creek_Wood','Street_Oaks_Far'); GREEN=('Yard_Shrubs','Weeds_Fence')
st=lambda *p: np.array([any(n.startswith(q) for q in p) for n in N])[W]; nm=np.array(N,object)[W]
keep=np.array([not n.startswith(GREEN+TREES+('Van_Glass',)) for n in N]); s=srgb(C); r,g,b=s.T; top=s.max(1)
near=lambda c,t: np.abs(s-np.array(c)).max(1)<t
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
def like(c,lo=.7,hi=1.15,t=.03): c=np.array(c); k=(s@c)/(c@c); return (np.abs(s-k[:,None]*c).max(1)<t)&(k>lo)&(k<hi)
# 0 brick 1 slate 2 painted 3 concrete 4 asphalt 5 fence 7 earth 8 plain 9 glass 10 lit 12 lawn 13 car paint 14 metal 15 lamp 17 yellow line 18 the tower 20 a wooden pole 21 the green screen, which the wind moves
K=np.full(len(T),8); house=st('House'); K[house]=2
K[house&like((.74,.64,.52),.70,1.12,.035)&(np.abs(nrm[:,1])<.98)]=0; K[house&(top<.40)&(r>=b*1.02)&(np.abs(nrm[:,1])>.2)]=1; K[house&like((.56,.52,.50),.9,1.1,.02)&(nrm[:,1]>.2)]=1
K[house&near((.24,.28,.32),.03)]=9; K[house&near((.66,.66,.62),.03)]=3; K[house&near((.22,.22,.24),.03)]=14; K[house&near((.98,.84,.54),.03)]=9
K[st('Sidewalks','Kerb','Lane_Kerbs','Fence_Foot','Culvert')]=3; K[st('Gallatin_Road')]=4; K[st('Road_Yellow')]=17; K[st('Lawn','Ground')]=12; K[st('Raw_Earth')]=7; K[st('Board_Fence')]=5
K[st('Chainlink','Gate')]=14; K[np.array([n.endswith('_Screen') for n in N])[W]]=21; K[st('Van')]=13; K[st('Van')&(top<.30)]=8; K[st('Van')&(top>.40)&(top<.72)&(np.abs(r-b)<.06)]=14; K[st('Van_Roof')]=8
K[st('Water_Tower')]=18; K[st('Loader','Dozer','Excavator')]=13; K[st('Loader','Dozer','Excavator')&(top<.30)]=8; K[st('Loader','Dozer','Excavator')&(top>=.30)&(np.abs(r-b)<.07)]=14; K[st('Dozer_Glass')]=9
K[st('Utility_Poles')&(r>b*1.2)&(top<.60)]=20; K[st('Utility_Poles')&(np.abs(r-b)<.07)&(top<.84)]=14; K[st('Utility_Wires')]=8; K[st('Site_Pole')]=14; K[st('Site_Pole')&near((1.,.94,.80),.03)]=15; K[st('Pipe_Stack')]=3; K[st('Road_Sign')]=14; K[st('Road_Signs')]=2; K[st('Site_Things')&(r>b*1.25)&(top<.75)]=20; K[st('Shed','Site_Box')]=2
green=st('Lawn','Ground')&(g>r*1.04); bare=st('Lawn','Ground')&~green; K[bare]=12; C[bare]*=np.array([1.15,1.0,.8]); K[bare&(top>.48)&(np.abs(r-b)<.10)]=3; far_=st('Ground')|(st('Lawn_North'))&(mid[:,2]<-60); K[far_&green]=8      # far off the lawn is a colour: no blade of it can be seen
C[K==12]*=.55; C[K==21]=srgb_to((.135,.215,.18)); C[K==4]=C[K==4]*1.7*np.array([1.06,1.,.95]); C[K==20]=C[K==20]*np.array([.62,.72,.86]); C[far_&green]=np.array([.036,.045,.016]); wood_=st(*WOODS)
v_=np.where(nm=='Van')[0]; k_=np.unique(np.round(T[v_].reshape(-1,3)/.0015).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1,3)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
l_=connected_components(coo_matrix((np.ones(2*len(k_)),(np.r_[k_[:,0],k_[:,1]],np.r_[k_[:,1],k_[:,2]])),(k_.max()+1,)*2),directed=False)[1][k_[:,0]]; INSIDE=np.zeros(len(T),bool)
for c_ in np.unique(l_):                                # the van's own bare seats, dash and partition: its cab is a finer piece of its own (props/van_cab.glb)
    p_=T[v_[l_==c_]].reshape(-1,3); a_,b_=p_.min(0),p_.max(0)
    if a_[0]>-8.60 and b_[0]<-6.24 and a_[2]>36.15 and b_[2]<38.1 and b_[1]>.05: INSIDE[v_[l_==c_]]=True
g_=T[nm=='Van_Glass']; f_=nrm[nm=='Van_Glass']; k_=np.unique(np.round(g_.reshape(-1,3)/.004).astype(int),axis=0,return_inverse=True)[1].ravel(); v_=np.zeros((k_.max()+1,3)); np.add.at(v_,k_,np.repeat(f_,3,0)); GLASS=(g_,(v_/np.maximum(np.linalg.norm(v_,axis=1,keepdims=True),1e-9))[k_].reshape(-1,3,3))      # the van's windows: panes one sees through
MORE=[]
def box(c,h,col,k,name,turn=0.):
    c,h=np.array(c,float),np.array(h,float); t=[]
    for a in range(3):
        for sg in (-1,1): o=np.zeros(3); o[a]=sg; u=np.roll(np.eye(3)[a],1); v=np.roll(u,1); P=np.array([[o+u*x+v*y for y in (-1,1)] for x in (-1,1)])*h; t.append(facing(quads(P),o))
    t=np.concatenate(t); q=math.radians(turn); R_=np.array([[math.cos(q),0,math.sin(q)],[0,1,0],[-math.sin(q),0,math.cos(q)]]); MORE.append((t@R_.T+c,srgb_to(col),name,k))
LT=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'letters.npz')); NAVY=srgb_to((.10,.17,.33))
def write(what,o,right,out,h,shift=0.,rise=0.): t=LT[what]*h+np.array([shift,rise]); right,out=np.array(right,float),np.array(out,float); t=np.array(o,float)+t[...,:1]*right+t[...,1:]*np.array([0,1.,0]); MORE.append((facing(t,out),NAVY,'NexCorp_Name',2))
vt_=T[nm=='Van']; vt_=vt_[np.abs(nrm[nm=='Van'][:,0])>.25]
def onto(t,sg):                                         # letters laid on the van's side as it is: each corner goes in along x until it meets the metal
    t=np.concatenate([refine(t,np.arange(len(t)),lambda m,I: np.full(len(m),.05))[0]]); p=t.reshape(-1,3); best=np.full(len(p),-1e9)
    for a_,b_,c_ in vt_:
        d=(b_[2]-a_[2])*(c_[1]-a_[1])-(c_[2]-a_[2])*(b_[1]-a_[1])
        if abs(d)<1e-9: continue
        u=((p[:,2]-a_[2])*(c_[1]-a_[1])-(c_[2]-a_[2])*(p[:,1]-a_[1]))/d; v=((b_[2]-a_[2])*(p[:,1]-a_[1])-(p[:,2]-a_[2])*(b_[1]-a_[1]))/d; k=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001); x=a_[0]+u*(b_[0]-a_[0])+v*(c_[0]-a_[0]); best[k]=np.maximum(best[k],x[k]*sg)
    p[:,0]=(best+.004)*sg; return p.reshape(-1,3,3)
for x_,sg in ((-6.114,1),(-8.726,-1)):                  # the van says whose it is, on both its sides
    o_=(x_,1.30,35.55 if sg>0 else 34.10); r_=(0,0,-sg); n0_=len(MORE); write('mark',o_,r_,(sg,0,0),.26,.14); write('name',o_,r_,(sg,0,0),.215,.34,.02); write('under',o_,r_,(sg,0,0),.060,.35,-.125)
    MORE[n0_:]=[(onto(t_,sg),c_,n_,k_) for t_,c_,n_,k_ in MORE[n0_:]]
box((-11.6,2.12,41.2),(1.62,.36,.025),(.90,.89,.86),2,'NexCorp_Board'); [box((-11.6+q,1.0,41.24),(.045,1.45,.045),(.62,.60,.56),2,'NexCorp_Board') for q in (-1.45,1.45)]; write('mark',(-10.35,1.92,41.17),(-1,0,0),(0,0,-1),.42,.2); write('name',(-10.35,1.92,41.17),(-1,0,0),(0,0,-1),.36,.52,.03)
for k_,y_,h_ in (('sign1',2.08,.165),('sign2',1.87,.100)): write(k_,(4.6,y_,33.628),(-1,0,0),(0,0,-1),h_)      # what the board at the avenue's end says
# the woods close the avenue's far end as well: the creek's wood, turned about and set across it
for n_,dz in (('Treeline_Creek',0.),('Creek_Wood',0.)):
    m=nm==n_; t=T[m]*np.array([1,1,-1.])+np.array([30.,0,-22.]); MORE.append((t[:,::-1],C[m],n_+'_North',8))
m=nm=='Treeline_Creek_East'; t0=T[m]-T[m].reshape(-1,3).mean(0)*np.array([1,0,1])
for a_ in np.arange(0,360,30):                          # and a ring of it all round, so that no gap shows the land's edge
    q=math.radians(a_+7); R_=np.array([[math.cos(q),0,math.sin(q)],[0,1,0],[-math.sin(q),0,math.cos(q)]]); MORE.append((t0@R_.T+np.array([math.sin(q)*138,0,math.cos(q)*138-8]),C[m],'Treeline_Ring',8))
_t=np.concatenate([a for a,_,_,_ in MORE]); _c=np.concatenate([np.broadcast_to(np.asarray(b_)[...,:3],(len(a),3)) for a,b_,_,_ in MORE]); _n=np.concatenate([np.full(len(a),c,object) for a,_,c,_ in MORE]); _k=np.concatenate([np.full(len(a),k) for a,_,_,k in MORE])
N=list(N)+sorted(set(_n)-set(N)); keep=np.r_[keep,np.ones(len(N)-len(keep),bool)]; W=np.r_[W,[N.index(x) for x in _n]]; T=np.concatenate([T,_t]); C=np.concatenate([C,_c]); nm=np.r_[nm,_n]; K=np.r_[K,_k]; nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
wood_=np.array([n.startswith(WOODS) for n in N])[W]; CROWN=T.copy()                                           # as the woods stand in the set: the leaves are laid on this
T[wood_]-=(nrm[wood_]*np.where(ar[wood_]>1.2,.7,.35)[:,None])[:,None]; C[wood_]=(.012,.018,.010); keepT=keep[W].copy(); keepT[:len(INSIDE)]&=~INSIDE
PATH=np.array([[2.,-6],[2.2,12],[2.3,28.8],[-2.75,31.7],[-3.95,33.3],[-9,32.6],[-12.8,32.3],[-10.45,36.45]],float); off=way(PATH); YAW=0
def solids():
    ix=np.where(keepT&(ar>1e-9))[0]; print(len(ix),'triangles of the set')
    def limit(m,I):
        d=off(m[:,[0,2]]); k=K[I]; ground=np.isin(k,(3,4,12,17,7)); wall=np.isin(k,(0,1,2,5,21,13,18)); up=np.abs(nrm[I][:,1])>.6; return np.where(ground,np.where(d<8,.19,np.where(d<16,.34,np.where(d<34,.8,np.where(d<60,3.,14.))))*np.where(up,1.,2.5),np.where(wall,np.where(d<14,.30,np.where(d<30,.6,np.where(d<60,2.5,14.))),np.where(d<30,1.2,14.)))
    P,I=refine(T[ix].astype(np.float64),ix,limit,1500000); k=K[I]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); n/=np.maximum(a,1e-12)[:,None]; u,v=frame(n); UV=np.stack([(P*u[:,None]).sum(-1),(P*v[:,None]).sum(-1)],-1)
    m_=np.isin(k,(3,))&(n[:,1]>.5); UV[m_]=np.stack([P[m_][...,2],np.abs(P[m_][...,0])-1.15],-1)          # along the avenue, and out from its middle
    p,nn,uv,kk,col,own,f=weld(P,n,a,k,C[I],UV,W[I]); np.savez('solid.npz',P=p.astype(np.float32),N=nn.astype(np.float32),UV=uv.astype(np.float32),K=kk.astype(np.uint8),C=col.astype(np.float32),F=f.astype(np.int32),I=own,FN=W[I]); print('solid',len(p),'corners',len(f),'triangles',{int(q):int((kk==q).sum()) for q in np.unique(kk)})
if __name__=='__main__': solids()
