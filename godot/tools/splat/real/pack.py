"""pack.py: the street for the game: one file, v6_meadowlark_circle.real.bin"""
import json,gzip,struct,numpy as np,math,sys,os
ELSE=os.environ.get('PLACE_DIR')                        # another place than the street: its own build.py, plan.py and yards.py stand in that folder
if ELSE: sys.path.insert(0,ELSE)
from build import off,PATH,G,N as BN
from scipy.spatial import cKDTree
OUT=sys.argv[1] if len(sys.argv)>1 else 'street.real.bin'; R=np.random.default_rng(3)
S=dict(np.load('solid.npz')); L=dict(np.load('leaf.npz')); WD=np.load('wood.npz')['T']; sk=dict(np.load('light_sky.npz')); lp=dict(np.load('light_lamp.npz')); cover=np.load('covered.npy')
# the woods beyond the east end stand beyond the west end too, turned about: whoever walks the street and looks back sees trees there, not where the land stops. The east lights their near side.
import build as PLACE_
ELSE=ELSE and not getattr(PLACE_,'STREET',False)          # the street itself at another hour: all that is said below of the street holds
SUN_=getattr(PLACE_,'SUN',None)                         # a morning with the sun up: {'way':, 'light':, 'strength':}; what of it reaches each corner is baked by itself (bake.py sun, bounce)
if SUN_:
    su=dict(np.load('light_sun.npz')); bo=dict(np.load('light_bounce.npz')); w_=np.array(SUN_['way'],float); w_/=np.linalg.norm(w_); full_=np.percentile(su['solid'][:,0],99.5); cs_=S['N']@w_; q_=(cs_>.6)&(su['solid'][:,0]>.3*full_); PEAK=float(np.percentile(su['solid'][q_,0]/cs_[q_],80)); print('the sun straight on:',PEAK); REACH=np.clip(su['solid'][:,0]/np.maximum(cs_,.04)/PEAK,0,1)*(cs_>.0); SC_=np.array(SUN_['light'],float)*SUN_['strength']
    for k_ in ('solid','leaf','wood'): sk[k_]=sk[k_]+bo[k_]/PEAK*SUN_['strength']
    for k_ in ('leaf','wood'): sk[k_]=sk[k_]+(su[k_][:,:1]/PEAK*.16+.015)*SC_
WEST=-8.; LIT=1.5
def west():
    global cover
    P,F,K=S['P'],S['F'],S['K']; c=P[F].mean(1); f_=F[(K[F[:,0]]==8)&(c[:,0]>108)&(c[:,0]<131)&(np.abs(c[:,2])<86)]; u,ix=np.unique(f_,return_inverse=True); n0=len(P)
    new={k:S[k][u].copy() for k in ('P','N','UV','K','C','I')}; new['P'][:,0]=WEST-new['P'][:,0]; new['N'][:,0]*=-1
    for k in new: S[k]=np.concatenate([S[k],new[k]])
    g=ix.reshape(-1,3)[:,::-1]+n0; own_=np.where((K[F[:,0]]==8)&(c[:,0]>108)&(c[:,0]<131)&(np.abs(c[:,2])<86))[0]; S['F']=np.concatenate([S['F'],g.astype(S['F'].dtype)]); S['FN']=np.concatenate([S['FN'],S['FN'][own_]])
    for d in (sk,lp): d['solid']=np.concatenate([d['solid'],d['solid'][u]*LIT])
    if SUN_: globals()['REACH']=np.concatenate([REACH,REACH[u]*0+.6])
    cover=np.concatenate([cover,cover[u]]); print('woods in the west:',len(g),'triangles')
if not ELSE: west()
import plan as PL_
def push_out(P,gap,m=None):                             # what grows or stands at a house's side ends at its wall: nothing pokes through into the rooms one looks into
    P=P.copy(); n_=0
    for h_,H_ in PL_.HOMES.items():
        ix_=np.where((np.abs(P[:,[0,2]]-np.array(H_['c'])).max(1)<12)&(P[:,1]<2.7)&(True if m is None else m))[0]
        if len(ix_)==0: continue
        q=PL_.inn(h_,P[ix_].astype(float)).reshape(-1,3); w_=H_['W']; d_=np.stack([w_-np.abs(q[:,0]),-q[:,2],q[:,2]+8.03],1); in_=(d_>-gap*.5).all(1); w1=d_.argmin(1); j=in_&(w1==0); q[j,0]=np.sign(q[j,0])*(w_+gap); j2=in_&(w1==1); q[j2,2]=gap; j3=in_&(w1==2); q[j3,2]=-8.03-gap; n_+=in_.sum(); P[ix_[in_]]=PL_.out(h_,q[in_]).astype(P.dtype)
    print('pushed out of the houses:',n_); return P
S['P']=push_out(S['P'],.004,S['K']==5); L['P']=push_out(L['P'],.10)
P,Nn,K,F=S['P'],S['N'],S['K'],S['F']; F=F[K[F[:,0]]!=6]      # the set's own plain trunks stood inside the new ones and came through
K[(K==1)&(Nn[:,1]<-.4)]=2; K[(K==2)&(Nn[:,1]>.97)&(np.abs(S['C']-np.array([.0953,.1779,.0545])).max(1)<.012)]=12      # the lawns of the side blocks
K[(K==5)&np.isin(S['I'],[i for i,q in enumerate(BN) if q.startswith('Yard_Prop_')])]=8      # benches and wicker have their own wood, not the fence's
q10=cKDTree(P[(K==10)|(K==11)]); q15=np.where((K==15)&(P[:,1]<4))[0]; rim=q15[q10.query(P[q15])[0]<.12]; K[rim]=11; print(len(rim),'corners of window rims')   # slivers of lit pane round the curtains are cloth, not lamps
def smooth(v,P,N,K):
    good=np.where(~cover)[0]; bad=np.where(cover)[0]; tg=cKDTree(P[good]); db,ib=tg.query(P[bad],k=14,workers=4); q=good[ib]; w=np.exp(-db/.25)*(np.einsum('ijk,ik->ij',N[q],N[bad])>.7)*(K[q]==K[bad][:,None])+1e-9*np.exp(-db); v=v.copy(); v[bad]=(v[q]*w[...,None]).sum(1)/w.sum(1)[:,None]                                    # the reckoning's grain, evened among neighbours that face alike
    q=np.where(np.isin(K,(0,2,14)))[0]; tq=cKDTree(P[q]); d,i=tq.query(P[q],k=28,workers=4); i=q[i]; ok=(np.einsum('ijk,ik->ij',N[i],N[q])>.8)&(K[i]==K[q][:,None])&(d<.30); m=v@np.array([.3,.5,.2]); mm=np.where(ok,m[i],np.nan); import warnings; warnings.simplefilter('ignore'); med=np.nanmedian(mm,1); low=(m[q]<.42*med)&(ok.sum(1)>8)      # a corner that lies in a joint sees nothing: it takes the light of what is round it
    lit=ok[low]&(m[i[low]]>.7*med[low][:,None]); w=lit/np.maximum(lit.sum(1),1)[:,None]; v[q[low]]=(v[i[low]]*w[...,None]).sum(1)
    t=cKDTree(P); d,i=t.query(P,k=9,workers=4); same=(np.einsum('ijk,ik->ij',N[i],N)>.8)&(K[i]==K[:,None]); near=np.minimum(d,1e9); h=np.maximum(np.median(d[:,1:5],1),.02)[:,None]; w=np.exp(-(d/(1.6*h))**2)*same; m=v@np.array([.3,.5,.2]); w*=np.where(m[i]>m[:,None]*6+.4,.15,1); return (v[i]*w[...,None]).sum(1)/w.sum(1)[:,None]
# panes: each lit pane gets its own corners for the painted room behind it, and which of the painted rooms
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
lf=F[(K[F]==10).all(1)]; qk=np.unique(np.round(P[lf.ravel()]/.01).astype(np.int64)@np.array([73856093,19349663,83492791]),return_inverse=True)[1].reshape(-1,3); nc,lab=(connected_components(coo_matrix((np.ones(2*len(qk)),(np.r_[qk[:,0],qk[:,1]],np.r_[qk[:,1],qk[:,2]])),shape=(qk.max()+1,)*2),directed=False)) if len(lf) else (0,np.zeros(0,int)); own=lab[qk[:,0]]
for c in range(nc):
    vi=np.unique(lf[own==c]); uv=S['UV'][vi]; lo,hi=uv.min(0),uv.max(0); wide=hi-lo; left=Nn[vi].mean(0); flip=(left[2]<0) if abs(left[2])>.5 else (left[0]>0); t=(uv-lo)/np.maximum(wide,1e-3); t[:,0]=1-t[:,0] if flip else t[:,0]; S['UV'][vi]=np.column_stack([t[:,0],1-t[:,1]]); S['C'][vi]=((0 if P[vi][:,0].mean()<-38 else (c*7+c//3)%4)/4+.05,min(wide[0]/4.,1.),0)
import os; mt=max(os.path.getmtime(x) for x in ('solid.npz','covered.npy')); key_=[float(sk['solid'].sum()),float(lp['solid'].sum()),mt]
if os.path.exists('smooth.npz') and np.allclose(np.load('smooth.npz')['key'],key_): sky,lam=(np.load('smooth.npz')[q] for q in ('sky','lam'))
else: sky=smooth(sk['solid'],P,Nn,K); lam=smooth(lp['solid'],P,Nn,K); np.savez('smooth.npz',sky=sky,lam=lam,key=key_)
# the curb's face: its foot lies in the road and is dark there; its light is the light of the face above it, even along the curb
cf=np.where((K==3)&(np.abs(Nn[:,1])<.6)&(np.abs(np.abs(P[:,2])-3.5)<.02))[0]
for sg in (() if ELSE else (-1,1)):
    q=cf[np.sign(P[cf,2])==sg]; src=q[(P[q,1]>.055)&~cover[q]]; tr=cKDTree(P[src][:,:1]); dq,iq=tr.query(P[q][:,:1],k=24,workers=4); w=np.exp(-(dq/.35)**2)+1e-6; fall=(.62+.38*np.clip((P[q,1]+.0)/.08,0,1))[:,None]
    for v in (sky,lam): v[q]=(v[src][iq]*w[...,None]).sum(1)/w.sum(1)[:,None]*fall
if SUN_:                                                # the sun's edge is kept; only its grain and the corners under frames are mended
    g_=np.where(~cover)[0]; b_=np.where(cover)[0]; _,i_=cKDTree(P[g_]).query(P[b_],k=4,workers=4); REACH[b_]=np.median(REACH[g_[i_]],1); d_,i_=cKDTree(P).query(P,k=6,workers=4); w_=np.exp(-(d_/.12)**2)*(np.einsum('ijk,ik->ij',Nn[i_],Nn)>.8); REACH=(REACH[i_]*w_).sum(1)/np.maximum(w_.sum(1),1e-9)
    if ELSE:                                             # a car's side is one light: a handle or a seam leaves no soot around it
        for sd_ in (-1,1):
            vn_=np.where((K==13)&(Nn[:,0]*sd_>.75)&(P[:,1]>.62))[0]
            if len(vn_)<50: continue
            d_,i_=cKDTree(P[vn_]).query(P[vn_],k=min(160,len(vn_)),workers=4); ok_=d_<.55
            for v in (sky,lam,REACH):
                m_=v[vn_].sum(1) if v.ndim>1 else v[vn_]; hi_=np.nanquantile(np.where(ok_,m_[i_],np.nan),.7,axis=1); q_=m_<.92*hi_; v[vn_[q_]]*=((hi_/np.maximum(m_,1e-4))[q_][:,None] if v.ndim>1 else (hi_/np.maximum(m_,1e-4))[q_])
    gr_=np.where(np.isin(K,(3,4,7,12,17))&(Nn[:,1]>.6))[0]; d_,i_=cKDTree(P[gr_]).query(P[gr_],k=14,workers=4); h_=np.clip(np.median(d_[:,1:7],1),.10,.6)[:,None]; w_=np.exp(-(d_/(1.25*h_))**2); REACH[gr_]=(REACH[gr_][i_]*w_).sum(1)/w_.sum(1)      # the sun grazes the ground: what one corner of it gets is mostly luck, what seven get is not
rimd=cKDTree(P[(K==10)|(K==11)]).query(P,workers=4)[0]; rq=np.isin(K,(2,14,8))&(rimd<.14); top_=lam[rq].max(1); lam[rq]*=np.minimum(1,.05/np.maximum(top_,1e-6))[:,None]                    # the frame right against a lit pane: warm, not burning
DOORS=True
# the bars of a window: where two cross, the corner lies buried in the other bar and is dark; along a bar the light is one light
wb=np.where((K==2)&(rimd<.95)&(np.abs(Nn[:,1])<.5))[0]; db,ib=cKDTree(P[wb]).query(P[wb],k=90,workers=4); ib=wb[ib]; okb=(np.einsum('ijk,ik->ij',Nn[ib],Nn[wb])>.7)&(db<.85)
for v in (sky,lam): q_=np.where(okb[...,None],v[ib],np.nan); hi_=np.nanmax(q_.sum(-1),1); q_[q_.sum(-1)<.12*hi_[:,None]]=np.nan; w_=np.nanmedian(q_,axis=1); dk_=v[wb].sum(1)<.30*np.nan_to_num(w_).sum(1); v[wb[dk_]]=np.nan_to_num(w_)[dk_]*.80
mu_=(K==7)&np.isin(S['I'],[i for i,q in enumerate(BN) if q.endswith('_Yard')]); br_=mu_&(S['C'][:,0]>S['C'][:,2]*2.2); S['C'][br_]=(.052,.036,.026)       # bark mulch, wet: brown, not red
# which lamp gives a corner most of its light
lm=(K==15)|(K==10); c=P[lm]; key=np.unique(np.round(c/.9).astype(int),axis=0,return_inverse=True)[1].ravel(); LP=np.stack([np.bincount(key,c[:,j])/np.bincount(key) for j in range(3)],1); pw=np.bincount(key,np.where(K[lm]==15,np.where(c[:,1]>5,6.,1.2),.8))/np.bincount(key); print(len(LP),'lights')
def toward(P,N):
    acc=np.zeros((len(P),3)); 
    for a in range(0,len(P),20000): q=LP[None]-P[a:a+20000,None]; d2=(q**2).sum(-1)+.05; u=q/np.sqrt(d2)[...,None]; w=pw/d2*np.maximum((u*N[a:a+20000,None]).sum(-1),.02)**1; w=w**1.5; acc[a:a+20000]=(u*w[...,None]).sum(1)
    return acc/np.maximum(np.linalg.norm(acc,axis=1,keepdims=True),1e-9)
import fine_house as FH_                               # a garage door: the light that falls on it is even; its panels turn toward the lamps or away
for hn in FH_.HOMES:
    gm=FH_.HOMES[hn]['drive']
    if gm is None: continue
    q=FH_.inn(hn,P); dv=np.where((S['I']==BN.index(hn))&(K==2)&(np.abs(q[:,0]-gm)<FH_.PL.GAR+.005)&(q[:,1]>.095)&(q[:,1]<2.135)&(q[:,2]>-.02)&(q[:,2]<.0215))[0]
    if len(dv)<50: continue
    flat=dv[(np.abs(q[dv,2]-.012)<.0015)|(q[dv,2]>.0185)]; tt=cKDTree(P[flat]); dq,iq=tt.query(P[dv],k=90,workers=4); wq=np.exp(-(dq/.16)**2)+1e-6; u=toward(P[dv],np.broadcast_to(Nn[flat].mean(0),(len(dv),3))); n0=Nn[flat].mean(0); n0/=np.linalg.norm(n0); up_=np.array([0,1.,0])
    for v in (sky,lam):
        way=u if v is lam else np.broadcast_to((up_*.8+n0*.6),u.shape); md=np.stack([np.median(v[flat[iq]][...,j],1) for j in range(3)],1); m_=(np.minimum(v[flat[iq]],md[:,None]*1.6)*wq[...,None]).sum(1)/wq.sum(1)[:,None]; v[dv]=m_*np.clip(((Nn[dv]*way).sum(1)+.25)/((way*n0).sum(1)+.25),.35,1.7)[:,None]*np.where(q[dv,2]<.006,.55,1.)[:,None]
def octa(n): n=n/np.maximum(np.abs(n).sum(1,keepdims=True),1e-9); o=n[:,:2].copy(); m=n[:,2]<0; o[m]=(1-np.abs(n[m][:,1::-1]))*np.where(n[m][:,:2]>=0,1,-1); return o
b8=lambda x: np.clip(np.round(x*255),0,255).astype(np.uint8); enc=lambda x,top: b8(np.sqrt(np.clip(x/top,0,1)))
parts={}; blob=[]
def add(k,a): a=np.ascontiguousarray(a); parts[k]=[sum(len(x) for x in blob),a.nbytes,str(a.dtype),list(a.shape)]; blob.append(a.tobytes())
fy=P[F][:,:,1]; fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); under=(Nn[F][:,:,1].max(1)<-.5)&(fy.max(1)<.12); fg=np.isin(K[F],(3,4,7,12,17)).all(1)&(fy.max(1)<.35)&~under; fs=~fg&~under
import wheels; ty=wheels.tyres() or [(np.zeros((1,3,3))-[0,9.,0],np.zeros((1,3,3))+[0,1.,0])]; tv=np.concatenate([a.reshape(-1,3) for a,_ in ty]); tn=np.concatenate([b.reshape(-1,3) for _,b in ty]);      # (tyres for the set's own cars; none are left)
JOINT=np.zeros(len(P)+len(tv))
for hn in FH_.HOMES:                                    # the joint between each drive and the pour beside it
    gm=FH_.HOMES[hn]['drive']
    if gm is None: continue
    m_=np.where(np.isin(S['I'],[BN.index(q+hn) for q in ('Front_Walk_','Front_Drive_','Front_Pour_')]))[0]; JOINT[m_]=np.maximum(.5+(FH_.inn(hn,P[m_])[:,0]-gm+FH_.PL.DRIVE)/4,.02)
ns=len(P); tk=np.where(K==8)[0]; d_,i_=cKDTree(P[tk]).query(tv,k=6,workers=4); i_=tk[i_]
REACH=np.concatenate([REACH,np.zeros(len(tv))]) if SUN_ else None; P=np.concatenate([P,tv]); Nn=np.concatenate([Nn,tn]); sky=np.concatenate([sky,sky[i_].mean(1)]); lam=np.concatenate([lam,lam[i_].mean(1)]); K=np.concatenate([K,np.full(len(tv),8,K.dtype)]); S['C']=np.concatenate([S['C'],np.full((len(tv),3),.010,np.float32)]); S['UV']=np.concatenate([S['UV'],np.zeros((len(tv),2),np.float32)]); FT=np.arange(len(tv)).reshape(-1,3)+ns; print(len(ty),'tyres')
W=WD.reshape(-1,3); wn=np.repeat(np.cross(WD[:,1]-WD[:,0],WD[:,2]-WD[:,0]),3,0); wn/=np.maximum(np.linalg.norm(wn,axis=1,keepdims=True),1e-9)
bk=np.zeros((len(W),3)); bk+=np.array([.108,.096,.086]); tw=cKDTree(sk['at']); dw,iw=tw.query(W,k=5,workers=4); wl=np.maximum(sk['wood'],sk['leaf'][iw].mean(1)*1.1); wp=np.maximum(lp['wood'],lp['leaf'][iw].mean(1)*1.1)
tq_=cKDTree(W); _,iq_=tq_.query(W,k=24,workers=4)       # a single corner of bark that glows is the reckoning's grain, no lamp
for v_ in (wl,wp): q_=v_.sum(1)[iq_]; m_=np.median(q_,1); t_=v_.sum(1); c_=t_>m_*1.8+1e-5; v_[c_]*=(m_[c_]*1.2/t_[c_])[:,None]
wn_=np.cross(W.reshape(-1,3,3)[:,1]-W.reshape(-1,3,3)[:,0],W.reshape(-1,3,3)[:,2]-W.reshape(-1,3,3)[:,0]); wn_=np.repeat(wn_/np.maximum(np.linalg.norm(wn_,axis=1,keepdims=True),1e-12),3,0)
_,iv_=tq_.query(W,k=160,distance_upper_bound=.30,workers=4); ok_=iv_<len(W); iv_=np.where(ok_,iv_,0); ok_&=np.einsum('ijk,ik->ij',wn_[iv_],wn_)>.80      # a corner that lies inside other wood was reckoned black: it takes the light of the bark round it that faces its way
for v_ in (wl,wp):
    q_=np.where(ok_,v_.sum(1)[iv_],np.nan); m_=np.nan_to_num(np.nanpercentile(q_,72,axis=1)); t_=v_.sum(1); c_=(t_<m_*.62)&(ok_.sum(1)>5); src=iv_[np.arange(len(W)),np.argmin(np.nan_to_num(np.abs(q_-m_[:,None]),nan=1e9),1)]; v_[c_]=v_[src[c_]]
def ways(name,P,N):
    f='way_%s.npz'%name; k=[len(P),float(P.sum()),float(N.sum()),len(LP)]
    if os.path.exists(f) and np.allclose(np.load(f)['k'],k): return np.load(f)['o']
    o=octa(toward(P,N)); np.savez(f,k=k,o=o); return o
CELLS={}; import ctypes,meshoptimizer as MO
import meshoptimizer.simplifier as MS
_f=MS.lib.meshopt_simplifyWithAttributes; _u,_z,_p=ctypes.c_uint,ctypes.c_size_t,ctypes.c_void_p; _f.argtypes=[_p,_p,_z,_p,_z,_z,_p,_z,_p,_z,_p,_z,ctypes.c_float,_u,_p]; _f.restype=_z
def lighter(ix,V,A,w,err,keep=None):                              # fewer corners, where neither the shape nor the light on it changes by more than err (metres; light counts as metres by its weight)
    ix=np.ascontiguousarray(ix,np.uint32); V=np.ascontiguousarray(V,np.float32); A=np.ascontiguousarray(A,np.float32); w=np.ascontiguousarray(w,np.float32); out=np.zeros(len(ix),np.uint32); n=_f(out.ctypes.data,ix.ctypes.data,len(ix),V.ctypes.data,len(V),12,A.ctypes.data,A.shape[1]*4,w.ctypes.data,len(w),None if keep is None else keep.ctypes.data,3,err,4,None); return out[:n].copy()      # 4: the error is in metres
def surf(name,P,N,UV,K,C,sky,lam,F,flat):
    g=P[F].mean(1); wide=np.ptp(P[F][:,:,0],1)>20; key=(np.floor(g[:,0]/9).astype(int)+500)*1000+np.floor(g[:,2]/12).astype(int)+500; key[g[:,0]>40]=(np.floor(g[g[:,0]>40,0]/36).astype(int)+500)*1000+np.floor(g[g[:,0]>40,2]/36).astype(int)+500; (key.__setitem__(np.abs(g).max(1)>40,(np.floor(g[np.abs(g).max(1)>40,0]/60).astype(int)+500)*1000+np.floor(g[np.abs(g).max(1)>40,2]/60).astype(int)+500) if ELSE else None); key[wide]=0; o=np.argsort(key,kind='stable'); F=F[o]; key=key[o]; cut=np.r_[0,np.where(np.diff(key))[0]+1,len(F)]; U_=[];I_=[[],[],[]];CELLS[name]=[]; nv=0; ni=[0,0,0]; before=len(F)
    es=np.sqrt(np.clip(sky/2,0,4)); el=np.sqrt(np.clip(lam/8,0,4)); W=[.35]*3+[.35]*3+[.12]*3
    for a,b in zip(cut,cut[1:]):
        u,i=np.unique(F[a:b],return_inverse=True); i=i.ravel(); V=P[u]; V=V-V.mean(0); A=np.column_stack([es[u],el[u],N[u]]); tq=V[i.reshape(-1,3)]; ln_=np.linalg.norm(tq-np.roll(tq,1,1),axis=2); fine_=(ln_.max(1)<.0014)|(np.abs(ln_.min(1)-.0003)<.00004)|(np.abs(ln_.min(1)-.0028)<.00025); kp=np.zeros(len(V),np.uint8); kp[i.reshape(-1,3)[fine_]]=1; L0=lighter(i,V,A,W,.0016,kp)      # (numbers and plates are little squares: they stay whole up close)
        if len(L0)<3: L0=i.astype(np.uint32)
        u2,j=np.unique(L0,return_inverse=True); j=j.ravel(); u=u[u2]; V=V[u2]; A=A[u2]; L1=lighter(j,V,A,W,.014); L2=lighter(j,V,A,W,.060); ls=[j,L1,L2]
        CELLS[name].append([nv,len(u)]+[x for q in range(3) for x in (ni[q],len(ls[q]))]); nv+=len(u); U_.append(u)
        for q in range(3): I_[q].append(ls[q]); ni[q]+=len(ls[q])
    u=np.concatenate(U_); print(name,len(cut)-1,'blocks, corners',len(u),'triangles',before,'->',[x//3 for x in ni])
    add(name+'.v',P[u].astype('<f4')); add(name+'.n',N[u].astype('<f4')); add(name+'.u',UV[u].astype('<f4')); add(name+'.o',ways(name,P[u],N[u]).astype('<f4')); add(name+'.a',np.column_stack([np.sqrt(np.clip(C[u],0,1)),K[u]/255.]).astype('<f4')); add(name+'.s',np.column_stack([es[u],JOINT[u] if name=='ground' else (CLOTH[u] if len(CLOTH)==len(P) else np.zeros(len(u)))]).astype('<f4')); add(name+'.l',np.column_stack([el[u],REACH[u] if SUN_ and name!='wood' else np.zeros(len(u))]).astype('<f4'))
    for q in range(3): add(name+'.f%d'%q,np.concatenate(I_[q]).astype('<i4'))
CLOTH=np.zeros(len(P)); q_=np.where(K==21)[0]                                    # a screen on a fence: how far up it a corner is, for the wind
if len(q_):
    b_=np.unique(np.round(P[q_][:,[0,2]]/.6).astype(int),axis=0,return_inverse=True)[1].ravel(); lo_,hi_=np.full(b_.max()+1,9.),np.full(b_.max()+1,-9.); np.minimum.at(lo_,b_,P[q_,1]); np.maximum.at(hi_,b_,P[q_,1]); CLOTH[q_]=(P[q_,1]-lo_[b_])/np.maximum(hi_[b_]-lo_[b_],.2)
lw_=K==12; t_=np.clip((np.concatenate([off(q_) for q_ in np.array_split(P[lw_][:,[0,2]],40)])-16)/16,0,1)[:,None]; S['C'][lw_]=np.array([.012,.016,.006])*(1-t_)+np.array([.024,.032,.011])*t_      # a lawn is dark under thick grass; where few blades stand, far from the camera's way, it has their green
surf('ground',P,Nn,S['UV'],K,S['C'],sky,lam,F[fg],None)
DOORS_=[]                                               # a garage door that opens is a piece of its own: it slides up behind the wall over it
for n_ in getattr(PLACE_,'OPENS',[]):
    g_=PL_.HOMES[n_]['drive']; q_=PL_.inn(n_,P); in_=(np.abs(q_[:,0]-g_)<PL_.GAR+.004)&(q_[:,1]>.096)&(q_[:,1]<PL_.GTOP+.002)&(q_[:,2]>-.018)&(q_[:,2]<.046); own_=np.zeros(len(P),bool); own_[:len(S['I'])]=S['I']==BN.index(n_); d_=fs&(in_&own_)[F].all(1); fs=fs&~d_; name_='door%d'%len(DOORS_); surf(name_,P,Nn,S['UV'],K,S['C'],sky,lam,F[d_],None); DOORS_.append([name_,n_,PL_.GTOP]); print('a door that opens:',n_,int(d_.sum()),'triangles')
surf('solid',P,Nn,S['UV'],K,S['C'],sky,lam,np.concatenate([F[fs],FT]),None)
ang=np.arctan2(wn[:,2],wn[:,0]); surf('wood',W,wn,np.column_stack([W[:,0]+W[:,2],W[:,1]]),np.full(len(W),6),bk,wl,wp,np.arange(len(W)).reshape(-1,3),None)
# splats of leaves, in blocks of the street so that what is behind the camera costs nothing
t=cKDTree(sk['at']); d,i=t.query(L['P'],k=6,workers=4); w=1/(d+.05); w/=w.sum(1,keepdims=True); ls=(sk['leaf'][i]*w[...,None]).sum(1); ll=(lp['leaf'][i]*w[...,None]).sum(1); up=np.clip(np.abs(L['N'][:,1]),0,1); C=L['C']*ls*(.55+.75*up)[:,None]*R.uniform(.7,1.35,len(ls))[:,None]; lt=(L['C']*ll)@np.array([.6,.35,.05])*1.6
def splats(name,P,N,S_,A,C,l,seed,cell,klass,tag=None):
    lo,hi=P.min(0),P.max(0); q=np.round((P-lo)/(hi-lo)*65535).astype(np.uint16); g=np.floor(P[:,0]/cell).astype(int)*1000+np.floor(P[:,2]/cell).astype(int)+klass*1000000; o=np.lexsort((R.random(len(g)),g)); g=g[o]; cut=np.r_[0,np.where(np.diff(g))[0]+1,len(g)]
    hi8=lambda x: (x>>8).astype(np.uint8); lo8=lambda x: (x&255).astype(np.uint8); on=b8(octa(N)*.5+.5); size=np.clip(np.round(np.log2(S_/.004)*32),0,255).astype(np.uint8); n=len(P); row=2048; hgt=-(-n//row)
    def pic(*c): a=np.zeros((hgt*row,4),np.uint8); a[:n]=np.column_stack(c)[o]; return a
    add(name+'.0',pic(hi8(q[:,0]),lo8(q[:,0]),hi8(q[:,1]),lo8(q[:,1]))); add(name+'.1',pic(hi8(q[:,2]),lo8(q[:,2]),on[:,0],on[:,1])); add(name+'.2',pic(*enc(C,.6).T,size)); add(name+'.3',pic(b8(A/(2*np.pi)%1),enc(l,.8),seed,(klass if tag is None else tag).astype(np.uint8)))
    head[name]={'n':n,'rows':int(hgt),'low':lo.tolist(),'span':(hi-lo).tolist(),'blocks':[[int(a),int(b-a),P[o[a:b]].min(0).tolist(),P[o[a:b]].max(0).tolist(),int(klass[o[a]])] for a,b in zip(cut,cut[1:])]}; print(name,n,len(cut)-1,'blocks')
head={}
tk_=(L['K']!=0)|(L['S']>=.075)|(R.random(len(L['S']))<.64); L['S']=np.where((L['K']==0)&(L['S']<.075),L['S']*1.20,L['S']); L={k_:v_[tk_] for k_,v_ in L.items()}; C=C[tk_]; lt=lt[tk_]            # the near oak: three leaves for five, each a quarter larger
we_=(not ELSE)&(L['P'][:,0]>108)&(L['P'][:,0]<131)&(np.abs(L['P'][:,2])<86); M3=np.array([-1,1,1.]); L={k_:np.concatenate([v_,(v_[we_]*M3+np.array([WEST,0,0]) if k_=='P' else v_[we_]*M3 if k_=='N' else v_[we_])]) for k_,v_ in L.items()}; C=np.concatenate([C,C[we_]*LIT]); lt=np.concatenate([lt,lt[we_]])      # the woods in the west
fine=np.where(L['K']==4,3,np.where(L['K']==3,2,np.where(L['S']<.092,0,1))); splats('leaf',L['P'],L['N'],L['S'],L['A'],C,lt,R.integers(0,256,len(C)).astype(np.uint8),12.,fine,np.where(L['K']==2,8+fine,np.where((L['K']==5)&bool(getattr(PLACE_,'WATER_',False)),4,fine)))      # 4: a strand of moss, a blade of reed: narrow (real_leaf.gdshader)
# grass: on every lawn, close where the camera goes, wider and fewer farther off
fl=F[(K[F]==12).all(1)&(Nn[F][:,:,1].min(1)>.7)]; tri=P[fl]; a=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2; m=tri.mean(1); THICK=lambda q: np.where(q<4.5,330,np.where(q<9,185,np.where(q<18,90,np.where(q<40,44,20)))); dd=np.minimum.reduce([off(q[:,[0,2]]) for q in (m,tri[:,0],tri[:,1],tri[:,2])]); vis=(tri[:,:,0].max(1)>-121)&(tri[:,:,0].min(1)<75)&(True if not ELSE else dd<62); 
import yards as YD_                                     # before the houses farther off the lawn is as thick as it looks from the street
FRONT=lambda q: np.max([(np.abs(l_[:,0])<9.2)&(l_[:,2]>-.5)&(l_[:,2]<10.8) for l_ in (YD_.PL.inn(h_,q) for h_ in YD_.YARDS)],0) if YD_.YARDS else np.zeros(len(q),bool)
dens=np.maximum(THICK(dd),np.where((dd>18)&(np.maximum.reduce([FRONT(q) for q in (m,tri[:,0],tri[:,1],tri[:,2])])|(np.ptp(tri[...,0],1)>6)),64,0))*vis; num=R.poisson(a*dens); X0,Z0,ST=(-125.,-60.,.05) if not ELSE else (-105.,-65.,.05); import cv2; M_=np.zeros((2600,4300),np.uint8); up_=(Nn[F][:,:,1].min(1)>.6)&(P[F][:,:,1].max(1)>(-3. if ELSE else -.03))&(P[F][:,:,1].max(1)<3.2)&np.isin(K[F[:,0]],(3,4,7,2,8,13))&~np.isin(S['I'][F[:,0]],[BN.index(q) for q in BN if q.endswith('_Mailbox') or q.startswith('Ground_') or q in getattr(PLACE_,'UNDER',())]); [cv2.fillPoly(M_,[q],1) for q in np.round((P[F[up_]][:,:,[0,2]]-[X0,Z0])/ST).astype(np.int32)]; M_=cv2.erode(cv2.dilate(M_,np.ones((3,3))),np.ones((3,3))); j=np.repeat(np.arange(len(fl)),num); u=np.sort(R.random((len(j),2)),1); bc=np.column_stack([u[:,0],u[:,1]-u[:,0],1-u[:,1]]); gp=(tri[j]*bc[...,None]).sum(1); gs=(sky[fl[j]]*bc[...,None]).sum(1); gs=gs if not SUN_ else gs+(REACH[fl[j]]*bc).sum(1)[:,None]*SC_*.42; gl=(lam[fl[j]]*bc[...,None]).sum(1); ok=M_[np.clip(((gp[:,2]-Z0)/ST).astype(int),0,2599),np.clip(((gp[:,0]-X0)/ST).astype(int),0,4299)]==0; gp,gs,gl,j=gp[ok],gs[ok],gl[ok],j[ok]; gd=np.concatenate([off(q[:,[0,2]]) for q in np.array_split(gp,40)]); fr_=FRONT(gp); ok=(R.random(len(gd))<np.maximum(THICK(gd),np.where(fr_&(gd>16),64,0))/dens[j])&(gp[:,0]>-121); gp,gs,gl,j,gd,fr_=gp[ok],gs[ok],gl[ok],j[ok],gd[ok],fr_[ok]; gk=np.where(gd<9,0,np.where(gd<40,1,2)); size=np.where(gd<4.5,.116,np.where(gd<9,.122,np.where(gd<18,.10,np.where(fr_,.132,np.where(gd<40,.135,.20)))))*R.uniform(.6,1.4,len(j))*(.8+.4*np.sin(gp[:,0]*2.1+np.sin(gp[:,2]*1.7)*2)*np.sin(gp[:,2]*2.6))
WILD=np.zeros(len(gp))
for h_,Y_ in YD_.YARDS.items():                          # mown short, let go, or anything between: height, how many blades, how much of it has gone to seed
    q=YD_.PL.inn(h_,gp); m_=(np.abs(q[:,0])<8.9)&(q[:,2]>-1)&(q[:,2]<10.6); a_,b_,c_=Y_['lawn']; r_=R.random(m_.sum()); size[m_]*=a_; WILD[m_]=(r_<c_); size[m_]=np.where(r_<c_,size[m_]*1.9,size[m_])
import leaf; pal=getattr(PLACE_,'lawn_tones',lambda n: leaf.palette(18,(60,620,800,1000),n))(len(j)); lum=pal@np.array([.3,.6,.1]); hue=pal/np.maximum(lum[:,None],1e-3); hue/=np.median(hue,0); patch=.5+.5*np.sin(gp[:,0]*.9+np.sin(gp[:,2]*1.3)*1.7)*np.sin(gp[:,2]*1.1+gp[:,0]*.4); ca=np.array([.056,.074,.022])*np.clip(lum,.35,2.6)[:,None]**.4*np.clip(hue,.6,1.6)**.5*(.8+.4*patch)[:,None]; ca=ca*getattr(PLACE_,'LAWN',1.); ca=np.where(WILD[:,None]>0,ca*np.array([2.3,1.7,1.5]),ca)
in_=(~YD_.PL.free(gp)); print('blades on a walk or a drive, taken out:',in_.sum()); keep_=~in_; gp,gs,gl,j,gd,gk,size,ca,WILD=gp[keep_],gs[keep_],gl[keep_],j[keep_],gd[keep_],gk[keep_],size[keep_],ca[keep_],WILD[keep_]
fence=0; splats('grass',gp,np.column_stack([np.zeros(len(j)),np.ones(len(j)),np.zeros(len(j))]),size,R.random(len(j))*6.28,ca*gs*1.25,(ca*gl)@np.array([.6,.35,.05])*1.6,R.integers(0,256,len(j)).astype(np.uint8),9.,gk)
import build as BB
lk=(K==15); q=P[lk]; key=np.unique(np.round(q/.45).astype(int),axis=0,return_inverse=True)[1].ravel(); cc=np.stack([np.bincount(key,q[:,j])/np.bincount(key) for j in range(3)],1); done=[]
for c in cc[np.argsort(-np.bincount(key))]:
    if all(np.linalg.norm(c-e)>.5 for e in done): done.append(c)
head['lamps']=[[*np.round(c,3).tolist(),1.5 if c[1]>5 else .62,.85 if c[1]>5 else .6] for c in done]; print(len(done),'lamps')
head['panes']=[]
if (K==10).any(): wn_=(K==10); q=P[wn_]; key=np.unique(np.round(q/1.3).astype(int),axis=0,return_inverse=True)[1].ravel(); cc=np.stack([np.bincount(key,q[:,j])/np.bincount(key) for j in range(3)],1); m_=(np.abs(cc[:,2])<26)&(cc[:,0]>-60); head['panes']=[[*np.round(c,3).tolist(),.55,.75] for c in cc[m_]]
print(len(head['panes']),'lit panes for the road')
head['heads']={}
if ELSE: head['tower']=getattr(PLACE_,'TOWER',[0,0,0,0]); head['dry']=getattr(PLACE_,'DRY',True)
if SUN_: head['sun']={k_:v_ for k_,v_ in SUN_.items()}
if hasattr(PLACE_,'AIR'): head['air']=PLACE_.AIR
for i,nm in enumerate(BB.N):
    if nm.startswith('Sprinkler_Head_') or nm=='Miller_Cracked_Head':
        mm_=BB.W==i; br=mm_&(BB.C[:,0]>BB.C[:,2]*2.5); q=BB.T[br if br.any() else mm_].reshape(-1,3); top=q[q[:,1]>q[:,1].max()-.05]; p=nm.split('_'); arc=[int(p[4][1:]),int(p[5])] if nm.startswith('Spr') else [150,170]; head['heads']['_'.join(p[:4]) if nm.startswith('Spr') else nm]={'nozzle':top.mean(0).round(4).tolist(),'arc':arc}
if getattr(PLACE_,'GLASS',None) is not None: g_=PLACE_.GLASS; add('glass.v',g_[0].reshape(-1,3).astype('<f4')); add('glass.n',g_[1].reshape(-1,3).astype('<f4'))
if hasattr(PLACE_,'water'):                             # a river: its skin, how far off the shore each corner lies, and how high it stands
    wt_,wd_=PLACE_.water(); add('water.v',wt_.reshape(-1,3).astype('<f4')); add('water.d',wd_.reshape(-1).astype('<f4')); head['water']=dict(level=PLACE_.LEVEL,**getattr(PLACE_,'RIVER',{}))
head['doors']=DOORS_; head['parts']=parts; head['cells']=CELLS; head['tris']={'ground':int(fg.sum()),'solid':int(fs.sum()),'wood':len(WD)}; h=json.dumps(head).encode(); h+=b' '*((4-len(h)%4)%4); body=b''.join(blob); z=gzip.compress(body,3)
open(OUT,'wb').write(b'MMR1'+struct.pack('<III',len(h),len(body),len(z))+h+z); print('%.0f MB'%((len(z)+len(h))/1e6))
