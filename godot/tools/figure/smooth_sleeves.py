"""smooth_sleeves.py — takes the turned-up corners off John's sleeves (draft 1, 2026-12-25).

His sleeves were sculpted rolled, with the points of the cuffs standing off his
elbows and his right forearm; bent, they stuck out as spikes. This lays a smooth
sleeve round the middle of each arm and lets the folds stand off it by a few
millimetres only. It writes where each spot goes to
resources/figures/john_frank.skin.json; scripts/vn/Fingers.gd puts it on when the
figure is loaded. The model stays as it is.

    python3 tools/figure/smooth_sleeves.py                  (numpy, scipy)
"""
import base64, json, os, struct, zlib
import numpy as np
from scipy.ndimage import gaussian_filter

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


def smooth(m,s,lo=.955,hi=1.27,keep=.22):
    g=G(m); P,F,J,W,U=g.body(); a=shares(g,J,W,s); q,inv=np.unique(P.round(5),axis=0,return_inverse=True); inv=inv.ravel(); aq=np.zeros(len(q)); np.maximum.at(aq,inv,a)
    x=1 if s=='l' else -1; A=(aq>.9)&(q[:,1]<hi+.05)&(q[:,1]>lo-.04)&(q[:,0]*x>.1)
    # the middle of the sleeve at each height, then a smooth sleeve round it
    HH=np.arange(lo-.04,hi+.06,.01); f=inv[F]; f=f[A[f].all(1)]; r_=np.random.default_rng(0).random((12,2)); r_[r_.sum(1)>1]=1-r_[r_.sum(1)>1]; B=(q[f[:,0]][:,None]*(1-r_.sum(1))[None,:,None]+q[f[:,1]][:,None]*r_[None,:,:1]+q[f[:,2]][:,None]*r_[None,:,1:]).reshape(-1,3)
    C=[]
    for h in HH:
        z=B[np.abs(B[:,1]-h)<.008]; t=np.linspace(0,np.pi,24,endpoint=False); u=np.stack([np.cos(t),np.sin(t)],1); pr=z[:,[0,2]]@u.T; mid=(np.percentile(pr,8,0)+np.percentile(pr,92,0))/2; C.append(np.linalg.lstsq(u,mid,rcond=None)[0])
    C=gaussian_filter(np.array(C),[2.5,0],mode='nearest'); mid=lambda y: np.stack([np.interp(y,HH,C[:,0]),np.interp(y,HH,C[:,1])],1)
    def pol(p): d=p[:,[0,2]]-mid(p[:,1]); return np.hypot(d[:,0],d[:,1]),np.arctan2(d[:,1],d[:,0])
    rb,tb=pol(B); nt=24; R=np.full((len(HH),nt),np.nan)
    for i,h in enumerate(HH):
        for k in range(nt):
            dt=np.abs((tb-(k+.5)*2*np.pi/nt+np.pi*3)%(2*np.pi)-np.pi); w=(np.abs(B[:,1]-h)<.009)&(dt<.2)
            if w.sum()>3: R[i,k]=np.percentile(rb[w],45)
    k=np.isnan(R); print(m,s,'empty',k.sum()); R[k]=np.nanmedian(R)
    R=gaussian_filter(R,[1.8,1.3],mode=['nearest','wrap'])
    r,t=pol(q); fi=np.clip((q[:,1]-HH[0])/.01,0,len(HH)-1.001); ti=(t/(2*np.pi)*nt-.5)%nt; i0=fi.astype(int); k0=ti.astype(int)%nt; a_=fi-i0; b_=ti-np.floor(ti); g_=lambda i,k: R[i,k%nt]
    rs=(g_(i0,k0)*(1-b_)+g_(i0,k0+1)*b_)*(1-a_)+(g_(i0+1,k0)*(1-b_)+g_(i0+1,k0+1)*b_)*a_
    ex=r-rs; new=rs+np.where(ex>0,.006*np.tanh(ex*keep/.006),.010*np.tanh(ex*.5/.010))
    fade=np.clip(np.minimum((q[:,1]-lo)/.03,(hi-q[:,1])/.05),0,1); fade=fade*fade*(3-2*fade)*A; rn=r+(new-r)*fade
    o=q.copy(); c=mid(q[:,1]); sc=(rn/np.maximum(r,1e-6))[:,None]; o[:,[0,2]]=np.where(A[:,None],c+(q[:,[0,2]]-c)*sc,q[:,[0,2]])
    print(' moved',(np.linalg.norm(o-q,axis=1)>2e-4).sum(),'most',np.linalg.norm(o-q,axis=1).max().round(3)); return g,P,F,inv,q,o,A


who='john_frank'; Q=[];O=[];N=[]
for s in 'rl':
    g,P,F,inv,q,o,A=smooth(who+'_live',s); f=inv[F]; mv=np.linalg.norm(o-q,axis=1)>1e-4
    def nor(p):
        n=np.zeros_like(p); fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); [np.add.at(n,f[:,i],fn) for i in range(3)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    n0,n1=nor(q),nor(o); c=np.zeros_like(o)
    ax=o[A][:,[0,2]]; h=np.round(o[:,1]/.012).astype(int)
    for k in np.unique(h[A]): z=A&(np.abs(h-k)<=1); lo_,hi_=np.percentile(o[z],5,0),np.percentile(o[z],95,0); m=A&(h==k); c[m]=(lo_+hi_)/2
    rad=o-c; rad[:,1]=0; rad/=np.linalg.norm(rad,axis=1,keepdims=True)+1e-9
    lean=(n1*rad).sum(1,keepdims=True); k=np.clip(np.linalg.norm(o-q,axis=1)/.003,0,1)[:,None]*.6*(lean>.1); n=n1*(1-k)+rad*k; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    ring=mv.copy(); E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); ring[E[mv[E[:,0]],1]]=True; ring[E[mv[E[:,1]],0]]=True
    print(s,ring.sum()); Q.append(q[ring]);O.append(o[ring]);N.append(n[ring])
Q,O,N=map(np.concatenate,(Q,O,N)); i=np.lexsort((Q[:,0],Q[:,2].round(2),Q[:,1].round(2))); Q,O,N=Q[i],O[i],N[i]
raw=np.round(Q/5e-5).astype('<i2').T.tobytes()+np.round(O/5e-5).astype('<i2').T.tobytes()+np.round(N*32767).astype('<i2').T.tobytes(); z=zlib.compress(raw,9)
json.dump({"_note":"John's rolled sleeves, smoothed: the turned-up corners at his elbows and on his right forearm stood out as spikes when he bent an arm (tools/figure/smooth_sleeves.py). Fingers.gd puts it on at load; the model stays as it is. Columns: where a spot is, where it goes (0.05 mm), and which way it faces.","shape_count":len(Q),"shape_size":len(raw),"shape":base64.b64encode(z).decode()},open(ROOT+'/resources/figures/%s.skin.json'%who,'w')); print(len(Q),len(z))
