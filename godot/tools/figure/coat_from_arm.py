"""coat_from_arm.py — lets a coat go of the arm that swings in front of it (draft 1, 2026-12-25).

A figure sculpted in one piece has the sleeve, the hand and the coat behind them
sharing their skin: when the stranger swung his arm, a sheet of his coat went out
with it. This finds, with a cut through the skin where it costs least (near the
line of the bones, facing outward, along a crease), which spots are arm and which
are cloth, works out what the cloth should follow instead, and writes that to
resources/figures/WHO.skin.json. scripts/vn/Fingers.gd puts it on when the figure is
loaded. The model stays as it is.

    python3 tools/figure/coat_from_arm.py the_stranger      (numpy, scipy)

The numbers under 'stranger' are his: where his sleeves lie beside the bones and
where his thumbs are. Another coat needs its own; look at it from four sides.
"""
import base64, json, os, struct, sys, zlib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components, maximum_flow

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = ROOT + '/assets/3d/characters/heroes/'
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4',5122:'<i2',5120:'i1'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,m):
        b=open(H+m+'.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.b=b[28+n:]; j=s.j
        s.nodes=j['nodes']; s.sk=j['skins'][0]; s.names=[s.nodes[i]['name'] for i in s.sk['joints']]
        s.ibm=s.acc(s.sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); s.bind=np.linalg.inv(s.ibm)
        s.at={n:s.bind[i][:3,3] for i,n in enumerate(s.names)}
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); c=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',t.itemsize*c)
        if st==t.itemsize*c: r=np.frombuffer(s.b,t,a['count']*c,o).reshape(-1,c)
        else: r=np.lib.stride_tricks.as_strided(np.frombuffer(s.b,'u1',st*a['count'],o),(a['count'],st))[:, :t.itemsize*c].copy().view(t).reshape(-1,c)
        return r/np.iinfo(t).max if a.get('normalized') else r
    def body(s,name='Body'):
        P,F,J,W,U=[],[],[],[],[]; o=0
        for me in s.j['meshes']:
            if me['name']!=name: continue
            for p in me['primitives']:
                q=s.acc(p['attributes']['POSITION']).astype(float); P.append(q); F.append(s.acc(p['indices']).reshape(-1,3).astype(int)+o); o+=len(q); J.append(s.acc(p['attributes']['JOINTS_0']).astype(int)); W.append(s.acc(p['attributes']['WEIGHTS_0']).astype(float)); U.append(s.acc(p['attributes']['TEXCOORD_0']))
        return np.concatenate(P),np.concatenate(F),np.concatenate(J),np.concatenate(W),np.concatenate(U)
def frame(g,side):
    a,b=g.at['hand_'+side],g.at['fing2_'+side]; y=b-a; y/=np.linalg.norm(y); x_=1 if side=='l' else -1; z=np.array([-x_,0,-.1]); z=z-y*(z@y); z/=np.linalg.norm(z); return a,np.stack([np.cross(y,z),y,z])   # rows: across, along, out of palm
ARM=('arm','fore','twist','hand','fing1','fing2','thumb','arma','armb','elba','elbb','elbc','forea','twista')
def shares(g,J,W,s): return (W*np.isin(J,[i for i,x in enumerate(g.names) if x.endswith('_'+s) and x.split('_')[0] in ARM])).sum(1)


def seg(q,a,b): d=b-a; t=np.clip((q-a)@d/(d@d),0,1); c=a+d*t[:,None]; return np.linalg.norm(q-c,axis=1),q-c
def split(m,s):
    g=G(m); P,F,J,W,U=g.body(); a=shares(g,J,W,s); q,inv=np.unique(P.round(5),axis=0,return_inverse=True); inv=inv.ravel(); f=inv[F]; n=len(q)
    aq=np.zeros(n); np.maximum.at(aq,inv,a); N=np.zeros((n,3)); fn=np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]); [np.add.at(N,f[:,i],fn) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    pts=[g.at['arm_'+s],g.at['fore_'+s],g.at['hand_'+s],g.at['fing1_'+s],g.at['fing2_'+s]+(g.at['fing2_'+s]-g.at['fing1_'+s])*1.2]
    if 'stranger' in m: t={'r':[(.031,.004),(.031,.004),(.024,.016),(.028,.018),(.02,.015)],'l':[(-.021,.004),(-.021,.004),(-.014,.016),(-.017,.018),(-.012,.015)]}[s]; pts=[p+[u,0,v] for p,(u,v) in zip(pts,t)]      # the bones run nearer to the sleeve's outer side
    D=np.full(n,9.); O=np.zeros((n,3))
    for i,(u,v) in enumerate(zip(pts,pts[1:])):
        d,o=seg(q,u,v); k=d<D; D[k]=d[k]; O[k]=o[k]
    out=(O*N).sum(1)/(D+1e-9); 
    # how much a spot is arm
    e=1.3*(aq-.45)+np.where(D<.078,1.5*np.clip(out,-.8,.8)+.25,0)-np.clip((D-.066)/.015,0,3); e[aq>.985]+=1.5; e[D>.10]=-3; e[aq<.05]=-9; e[(D<.05)&(out>.3)]+=1; e[(out<-.35)&(aq<.985)]-=2.5; e[(D>np.where(q[:,1]>1.09,.08,.064))&(aq<.9)]-=1.2
    if 'stranger' in m: A,B=dict(r=([-.23,.858,.09],[-.22,.797,.1]),l=([.245,.843,.095],[.237,.795,.1]))[s]; d,o=seg(q,np.array(A),np.array(B)); no=(o*N).sum(1)/(d+1e-9); e[(d<(.0165 if s=='r' else .0145))&(no>.3)]=4; e[(d>.0145)&(d<.03)&(no<.1)&(q[:,2]>.075)&(D>.03)]-=2
    if 'stranger' in m: o_,R_=frame(g,s); h=(q-o_)@R_.T; e[(h[:,2]>(.086 if s=='r' else .067))&(h[:,1]>0)&(aq<.995)]=-4
    if 'stranger' in m and s=='l': e[(h[:,2]>.044)&(h[:,0]*-1<.036)&(h[:,1]>.05)&(h[:,1]<.14)&(aq<.93)]=-4
    top=g.at['fore_'+s][1]+.04; low=q[:,1]<top; 
    ids=np.where(low&(aq>.02))[0]; L=np.full(n,-1); L[ids]=np.arange(len(ids)); E=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0); E=L[E[(L[E]>=0).all(1)]]
    el=np.linalg.norm(q[ids[E[:,0]]]-q[ids[E[:,1]]],axis=1); cos=(N[ids[E[:,0]]]*N[ids[E[:,1]]]).sum(1); w=(700*np.clip(.012/np.maximum(el,.002),.15,2)*np.clip(.55+.5*cos,.12,1)).astype(np.int32)+1
    M=len(ids); S,T=M,M+1; u=(e[ids]*1000*.5).astype(int); r=np.concatenate([E[:,0],E[:,1],np.full((u>0).sum(),S),np.where(u<0)[0]]); c=np.concatenate([E[:,1],E[:,0],np.where(u>0)[0],np.full((u<0).sum(),T)]); v=np.concatenate([w,w,u[u>0],-u[u<0]]).astype(np.int32)
    C=coo_matrix((v,(r,c)),(M+2,M+2)).tocsr(); fl=maximum_flow(C,S,T); R=C-fl.flow; R.data[R.data<0]=0; R.eliminate_zeros(); reach=breadth_first_order(R,S,return_predecessors=False); is_arm=np.zeros(M+2,bool); is_arm[reach]=True
    lab=np.full(n,2); lab[ids]=is_arm[:M]
    k,c=connected_components(coo_matrix((np.ones(len(E0:=np.concatenate([f[:,[0,1]],f[:,[1,2]]]))),(E0[:,0],E0[:,1])),(n,n))); z=np.bincount(c)
    for i in np.where(z<90)[0]:
        w_=np.where(c==i)[0]
        if (lab[w_]==0).any() and D[w_].min()<.09: lab[w_]=1; print(s,'sliver',len(w_),q[w_].mean(0).round(3))
    m_=lab[E0[:,0]]==lab[E0[:,1]]; k,c=connected_components(coo_matrix((np.ones(m_.sum()),(E0[m_,0],E0[m_,1])),(n,n))); z=np.bincount(c)
    for i in np.where(z<90)[0]:
        w_=np.where(c==i)[0]
        if lab[w_[0]]!=2 and q[w_,1].max()<1.05: lab[w_]=1-lab[w_]; print(s,'spot',len(w_),q[w_].mean(0).round(3),'now',lab[w_[0]])
    return g,P,F,inv,a,lab,q       # 1 arm, 0 cloth, 2 not asked


who=sys.argv[1] if len(sys.argv)>1 else 'the_stranger'; M=who+'_live'; rec=[]
for s in 'lr':
    g,P,F,inv,a,lab,q=split(M,s); nb=len(g.names); n=len(q); first=np.zeros(n,int); first[inv[::-1]]=np.arange(len(inv))[::-1]
    _,_,J,W,_=g.body(); w=np.zeros((n,nb)); np.add.at(w,(np.arange(n)[:,None],J[first]),W[first])
    arm=np.array([x.endswith('_'+s) and x.split('_')[0] in ARM for x in g.names]); top=g.at['fore_'+s][1]+.04; f=inv[F]
    E=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0); 
    new=w.copy()
    c=lab==0; r=w*~arm; conf=r.sum(1); E0=E[c[E].all(1)]; A=coo_matrix((np.ones(len(E0)*2),(np.r_[E0[:,0],E0[:,1]],np.r_[E0[:,1],E0[:,0]])),(n,n)).tocsr(); free=c.copy()
    x=r.copy()
    pin=np.clip((conf-.15)/.5,0,1)[:,None]*.6; base=r/np.maximum(conf,1e-6)[:,None]; x=base*(conf>.15)[:,None]
    for _ in range(60):
        y=A@x; t=y.sum(1,keepdims=True); y=np.where(t>1e-9,y/np.maximum(t,1e-9),x); x=np.where(c[:,None],pin*base+(1-pin)*y,x)
    x/=np.maximum(x.sum(1,keepdims=True),1e-9); lost=c&(x.sum(1)<.5); print(s,'lost',lost.sum())
    k=np.clip((top-q[:,1])/.10,0,1); k=(k*k*(3-2*k))[:,None]
    new[c&~lost]=(w*(1-k)+x*k)[c&~lost]
    b=lab==1; y=w*arm; y/=np.maximum(y.sum(1,keepdims=True),1e-9); new[b]=(w*(1-k)+y*k)[b]
    ids=np.where(lab<2)[0]; o=np.argsort(-new[ids],1)[:,:4]; v=np.take_along_axis(new[ids],o,1); v/=v.sum(1,keepdims=True)
    cut=(lab[f]==1).any(1)&(lab[f]==0).any(1)&(q[f][...,1].max(1)<top-.10); print(s,'cut',cut.sum(),'kept cross',((lab[f]==1).any(1)&(lab[f]==0).any(1)&~cut).sum())
    rec.append((q[ids],o,np.round(v*255).astype(int),lab[ids]))
q=np.concatenate([r[0] for r in rec]); B=np.concatenate([r[1] for r in rec]); V=np.concatenate([r[2] for r in rec]); L=np.concatenate([r[3] for r in rec])
i=np.lexsort((q[:,0],q[:,2].round(2),q[:,1].round(2))); q,B,V,L=q[i],B[i],V[i],L[i]
p=np.round(q/5e-5).astype('<i2'); raw=p.T.tobytes()+B.astype('u1').T.tobytes()+V.astype('u1').T.tobytes()+L.astype('u1').tobytes(); z=zlib.compress(raw,9); print(len(q),len(raw),len(z))
json.dump({"_note":"Which of this figure's skin is arm and which is the coat behind it, so that the coat does not go where the hand goes (tools/figure/fingers.md). Fingers.gd puts it on at load; the model stays as it is. Columns: x, y, z in 0.05 mm, four bones, four shares, 1 for arm.","count":len(q),"size":len(raw),"cut_below":round(float(top-.10),4),"bones":g.names,"skin":base64.b64encode(z).decode()},open(ROOT+'/resources/figures/%s.skin.json'%who,'w'))
