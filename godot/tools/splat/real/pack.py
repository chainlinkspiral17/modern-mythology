"""pack.py: the street for the game: one file, v6_meadowlark_circle.real.bin"""
import json,gzip,struct,numpy as np,math,sys
from build import off,PATH,G,N as BN
from scipy.spatial import cKDTree
OUT=sys.argv[1] if len(sys.argv)>1 else 'street.real.bin'; R=np.random.default_rng(3)
S=dict(np.load('solid.npz')); L=dict(np.load('leaf.npz')); WD=np.load('wood.npz')['T']; sk=np.load('light_sky.npz'); lp=np.load('light_lamp.npz')
P,Nn,K,F=S['P'],S['N'],S['K'],S['F']
K[(K==1)&(Nn[:,1]<-.4)]=2
cover=np.load('covered.npy')
q10=cKDTree(P[(K==10)|(K==11)]); q15=np.where((K==15)&(P[:,1]<4))[0]; rim=q15[q10.query(P[q15])[0]<.12]; K[rim]=11; print(len(rim),'corners of window rims')   # slivers of lit pane round the curtains are cloth, not lamps
def smooth(v,P,N,K):
    good=np.where(~cover)[0]; bad=np.where(cover)[0]; tg=cKDTree(P[good]); db,ib=tg.query(P[bad],k=14,workers=4); q=good[ib]; w=np.exp(-db/.25)*(np.einsum('ijk,ik->ij',N[q],N[bad])>.7)*(K[q]==K[bad][:,None])+1e-9*np.exp(-db); v=v.copy(); v[bad]=(v[q]*w[...,None]).sum(1)/w.sum(1)[:,None]                                    # the reckoning's grain, evened among neighbours that face alike
    t=cKDTree(P); d,i=t.query(P,k=9,workers=4); same=(np.einsum('ijk,ik->ij',N[i],N)>.8)&(K[i]==K[:,None]); near=np.minimum(d,1e9); h=np.maximum(np.median(d[:,1:5],1),.02)[:,None]; w=np.exp(-(d/(1.6*h))**2)*same; m=v@np.array([.3,.5,.2]); w*=np.where(m[i]>m[:,None]*6+.4,.15,1); return (v[i]*w[...,None]).sum(1)/w.sum(1)[:,None]
# panes: each lit pane gets its own corners for the painted room behind it, and which of the painted rooms
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
lf=F[(K[F]==10).all(1)]; qk=np.unique(np.round(P[lf.ravel()]/.01).astype(np.int64)@np.array([73856093,19349663,83492791]),return_inverse=True)[1].reshape(-1,3); nc,lab=connected_components(coo_matrix((np.ones(2*len(qk)),(np.r_[qk[:,0],qk[:,1]],np.r_[qk[:,1],qk[:,2]])),shape=(qk.max()+1,)*2),directed=False); own=lab[qk[:,0]]
for c in range(nc):
    vi=np.unique(lf[own==c]); uv=S['UV'][vi]; lo,hi=uv.min(0),uv.max(0); wide=hi-lo; left=Nn[vi].mean(0); flip=(left[2]<0) if abs(left[2])>.5 else (left[0]>0); t=(uv-lo)/np.maximum(wide,1e-3); t[:,0]=1-t[:,0] if flip else t[:,0]; S['UV'][vi]=np.column_stack([t[:,0],1-t[:,1]]); S['C'][vi]=((0 if P[vi][:,0].mean()<-38 else (c*7+c//3)%4)/4+.05,min(wide[0]/4.,1.),0)
import os; mt=max(os.path.getmtime(x) for x in ('solid.npz','covered.npy')); key_=[float(sk['solid'].sum()),float(lp['solid'].sum()),mt]
if os.path.exists('smooth.npz') and np.allclose(np.load('smooth.npz')['key'],key_): sky,lam=(np.load('smooth.npz')[q] for q in ('sky','lam'))
else: sky=smooth(sk['solid'],P,Nn,K); lam=smooth(lp['solid'],P,Nn,K); np.savez('smooth.npz',sky=sky,lam=lam,key=key_)
rimd=cKDTree(P[(K==10)|(K==11)]).query(P,workers=4)[0]; rq=np.isin(K,(2,14,8))&(rimd<.14); top_=lam[rq].max(1); lam[rq]*=np.minimum(1,.05/np.maximum(top_,1e-6))[:,None]                    # the frame right against a lit pane: warm, not burning
# which lamp gives a corner most of its light
lm=(K==15)|(K==10); c=P[lm]; key=np.unique(np.round(c/.9).astype(int),axis=0,return_inverse=True)[1].ravel(); LP=np.stack([np.bincount(key,c[:,j])/np.bincount(key) for j in range(3)],1); pw=np.bincount(key,np.where(K[lm]==15,np.where(c[:,1]>5,6.,1.2),.8))/np.bincount(key); print(len(LP),'lights')
def toward(P,N):
    acc=np.zeros((len(P),3)); 
    for a in range(0,len(P),20000): q=LP[None]-P[a:a+20000,None]; d2=(q**2).sum(-1)+.05; u=q/np.sqrt(d2)[...,None]; w=pw/d2*np.maximum((u*N[a:a+20000,None]).sum(-1),.02)**1; w=w**1.5; acc[a:a+20000]=(u*w[...,None]).sum(1)
    return acc/np.maximum(np.linalg.norm(acc,axis=1,keepdims=True),1e-9)
def octa(n): n=n/np.maximum(np.abs(n).sum(1,keepdims=True),1e-9); o=n[:,:2].copy(); m=n[:,2]<0; o[m]=(1-np.abs(n[m][:,1::-1]))*np.where(n[m][:,:2]>=0,1,-1); return o
b8=lambda x: np.clip(np.round(x*255),0,255).astype(np.uint8); enc=lambda x,top: b8(np.sqrt(np.clip(x/top,0,1)))
parts={}; blob=[]
def add(k,a): a=np.ascontiguousarray(a); parts[k]=[sum(len(x) for x in blob),a.nbytes,str(a.dtype),list(a.shape)]; blob.append(a.tobytes())
fy=P[F][:,:,1]; fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); under=(Nn[F][:,:,1].max(1)<-.5)&(fy.max(1)<.12); fg=np.isin(K[F],(3,4,7,12,17)).all(1)&(fy.max(1)<.35)&~under; fs=~fg&~under
import wheels; ty=wheels.tyres(); tv=np.concatenate([a.reshape(-1,3) for a,_ in ty]); tn=np.concatenate([b.reshape(-1,3) for _,b in ty]); ns=len(P); tk=np.where(K==8)[0]; d_,i_=cKDTree(P[tk]).query(tv,k=6,workers=4); i_=tk[i_]
P=np.concatenate([P,tv]); Nn=np.concatenate([Nn,tn]); sky=np.concatenate([sky,sky[i_].mean(1)]); lam=np.concatenate([lam,lam[i_].mean(1)]); K=np.concatenate([K,np.full(len(tv),8,K.dtype)]); S['C']=np.concatenate([S['C'],np.full((len(tv),3),.010,np.float32)]); S['UV']=np.concatenate([S['UV'],np.zeros((len(tv),2),np.float32)]); FT=np.arange(len(tv)).reshape(-1,3)+ns; print(len(ty),'tyres')
W=WD.reshape(-1,3); wn=np.repeat(np.cross(WD[:,1]-WD[:,0],WD[:,2]-WD[:,0]),3,0); wn/=np.maximum(np.linalg.norm(wn,axis=1,keepdims=True),1e-9)
bk=np.zeros((len(W),3)); bk+=np.array([.075,.055,.042]); tw=cKDTree(sk['at']); dw,iw=tw.query(W,k=5,workers=4); wl=np.maximum(sk['wood'],sk['leaf'][iw].mean(1)*1.1); wp=np.maximum(lp['wood'],lp['leaf'][iw].mean(1)*1.1)
def ways(name,P,N):
    f='way_%s.npz'%name; k=[len(P),float(P.sum()),float(N.sum()),len(LP)]
    if os.path.exists(f) and np.allclose(np.load(f)['k'],k): return np.load(f)['o']
    o=octa(toward(P,N)); np.savez(f,k=k,o=o); return o
def surf(name,P,N,UV,K,C,sky,lam,F,flat):
    u,i=np.unique(F,return_inverse=True); add(name+'.v',P[u].astype('<f4')); add(name+'.n',N[u].astype('<f4')); add(name+'.u',UV[u].astype('<f4')); add(name+'.o',ways(name,P[u],N[u]).astype('<f4')); add(name+'.a',np.column_stack([np.sqrt(np.clip(C[u],0,1)),K[u]/255.]).astype('<f4')); add(name+'.s',np.column_stack([np.sqrt(np.clip(sky[u]/2,0,4)),np.zeros(len(u))]).astype('<f4')); add(name+'.l',np.column_stack([np.sqrt(np.clip(lam[u]/8,0,4)),np.zeros(len(u))]).astype('<f4')); add(name+'.f',i.reshape(-1).astype('<i4')); print(name,len(u),len(F))
surf('ground',P,Nn,S['UV'],K,S['C'],sky,lam,F[fg],None); surf('solid',P,Nn,S['UV'],K,S['C'],sky,lam,np.concatenate([F[fs],FT]),None)
ang=np.arctan2(wn[:,2],wn[:,0]); surf('wood',W,wn,np.column_stack([W[:,0]+W[:,2],W[:,1]]),np.full(len(W),6),bk,wl,wp,np.arange(len(W)).reshape(-1,3),None)
# splats of leaves, in blocks of the street so that what is behind the camera costs nothing
t=cKDTree(sk['at']); d,i=t.query(L['P'],k=6,workers=4); w=1/(d+.05); w/=w.sum(1,keepdims=True); ls=(sk['leaf'][i]*w[...,None]).sum(1); ll=(lp['leaf'][i]*w[...,None]).sum(1); up=np.clip(np.abs(L['N'][:,1]),0,1); C=L['C']*ls*(.55+.75*up)[:,None]*R.uniform(.7,1.35,len(ls))[:,None]; lt=(L['C']*ll)@np.array([.6,.35,.05])*1.6
def splats(name,P,N,S_,A,C,l,seed,cell,klass):
    lo,hi=P.min(0),P.max(0); q=np.round((P-lo)/(hi-lo)*65535).astype(np.uint16); g=np.floor(P[:,0]/cell).astype(int)*1000+np.floor(P[:,2]/cell).astype(int)+klass*1000000; o=np.lexsort((R.random(len(g)),g)); g=g[o]; cut=np.r_[0,np.where(np.diff(g))[0]+1,len(g)]
    hi8=lambda x: (x>>8).astype(np.uint8); lo8=lambda x: (x&255).astype(np.uint8); on=b8(octa(N)*.5+.5); size=np.clip(np.round(np.log2(S_/.004)*32),0,255).astype(np.uint8); n=len(P); row=2048; hgt=-(-n//row)
    def pic(*c): a=np.zeros((hgt*row,4),np.uint8); a[:n]=np.column_stack(c)[o]; return a
    add(name+'.0',pic(hi8(q[:,0]),lo8(q[:,0]),hi8(q[:,1]),lo8(q[:,1]))); add(name+'.1',pic(hi8(q[:,2]),lo8(q[:,2]),on[:,0],on[:,1])); add(name+'.2',pic(*enc(C,.6).T,size)); add(name+'.3',pic(b8(A/(2*np.pi)%1),enc(l,.8),seed,klass.astype(np.uint8)))
    head[name]={'n':n,'rows':int(hgt),'low':lo.tolist(),'span':(hi-lo).tolist(),'blocks':[[int(a),int(b-a),P[o[a:b]].min(0).tolist(),P[o[a:b]].max(0).tolist(),int(klass[o[a]])] for a,b in zip(cut,cut[1:])]}; print(name,n,len(cut)-1,'blocks')
head={}
fine=np.where(L['K']==4,3,np.where(L['K']==3,2,np.where(L['S']<.075,0,1))); splats('leaf',L['P'],L['N'],L['S'],L['A'],C,lt,R.integers(0,256,len(C)).astype(np.uint8),12.,fine)
# grass: on every lawn, close where the camera goes, wider and fewer farther off
fl=F[(K[F]==12).all(1)&(Nn[F][:,:,1].min(1)>.7)]; tri=P[fl]; a=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2; m=tri.mean(1); dd=off(m[:,[0,2]]); vis=(m[:,0]>-52)&(m[:,0]<75); 
dens=np.where(dd<4.5,520,np.where(dd<9,240,np.where(dd<18,80,np.where(dd<40,22,6))))*vis; num=R.poisson(a*dens); X0,Z0,ST=-60.,-60.,.05; import cv2; M_=np.zeros((2600,3000),np.uint8); up_=(Nn[F][:,:,1].min(1)>.6)&(P[F][:,:,1].max(1)>-.03)&(P[F][:,:,1].max(1)<3.2)&np.isin(K[F[:,0]],(3,4,7,2,8,13))&~np.isin(S['I'][F[:,0]],[BN.index(q) for q in BN if q.endswith('_Mailbox')]); [cv2.fillPoly(M_,[q],1) for q in np.round((P[F[up_]][:,:,[0,2]]-[X0,Z0])/ST).astype(np.int32)]; M_=cv2.erode(cv2.dilate(M_,np.ones((3,3))),np.ones((3,3))); j=np.repeat(np.arange(len(fl)),num); u=np.sort(R.random((len(j),2)),1); bc=np.column_stack([u[:,0],u[:,1]-u[:,0],1-u[:,1]]); gp=(tri[j]*bc[...,None]).sum(1); gs=(sky[fl[j]]*bc[...,None]).sum(1); gl=(lam[fl[j]]*bc[...,None]).sum(1); ok=M_[np.clip(((gp[:,2]-Z0)/ST).astype(int),0,2599),np.clip(((gp[:,0]-X0)/ST).astype(int),0,2999)]==0; gp,gs,gl,j=gp[ok],gs[ok],gl[ok],j[ok]; gd=dd[j]; gk=np.where(gd<9,0,np.where(gd<40,1,2)); size=np.where(gd<4.5,.100,np.where(gd<9,.108,np.where(gd<18,.10,np.where(gd<40,.16,.28))))*R.uniform(.6,1.4,len(j))*(.8+.4*np.sin(gp[:,0]*2.1+np.sin(gp[:,2]*1.7)*2)*np.sin(gp[:,2]*2.6))
import leaf; pal=leaf.palette(18,(60,620,800,1000),len(j)); lum=pal@np.array([.3,.6,.1]); hue=pal/np.maximum(lum[:,None],1e-3); hue/=np.median(hue,0); patch=.5+.5*np.sin(gp[:,0]*.9+np.sin(gp[:,2]*1.3)*1.7)*np.sin(gp[:,2]*1.1+gp[:,0]*.4); ca=np.array([.056,.074,.022])*np.clip(lum,.35,2.6)[:,None]**.4*np.clip(hue,.6,1.6)**.5*(.8+.4*patch)[:,None]
fence=0; splats('grass',gp,np.column_stack([np.zeros(len(j)),np.ones(len(j)),np.zeros(len(j))]),size,R.random(len(j))*6.28,ca*gs*1.25,(ca*gl)@np.array([.6,.35,.05])*1.6,R.integers(0,256,len(j)).astype(np.uint8),9.,gk)
import build as BB
lk=(K==15); q=P[lk]; key=np.unique(np.round(q/.45).astype(int),axis=0,return_inverse=True)[1].ravel(); cc=np.stack([np.bincount(key,q[:,j])/np.bincount(key) for j in range(3)],1); done=[]
for c in cc[np.argsort(-np.bincount(key))]:
    if all(np.linalg.norm(c-e)>.5 for e in done): done.append(c)
head['lamps']=[[*np.round(c,3).tolist(),1.5 if c[1]>5 else .62,.85 if c[1]>5 else .6] for c in done]; print(len(done),'lamps')
head['heads']={}
for i,nm in enumerate(BB.N):
    if nm.startswith('Sprinkler_Head_') or nm=='Miller_Cracked_Head':
        mm_=BB.W==i; br=mm_&(BB.C[:,0]>BB.C[:,2]*2.5); q=BB.T[br if br.any() else mm_].reshape(-1,3); top=q[q[:,1]>q[:,1].max()-.05]; p=nm.split('_'); arc=[int(p[4][1:]),int(p[5])] if nm.startswith('Spr') else [150,170]; head['heads']['_'.join(p[:4]) if nm.startswith('Spr') else nm]={'nozzle':top.mean(0).round(4).tolist(),'arc':arc}
head['parts']=parts; head['tris']={'ground':int(fg.sum()),'solid':int(fs.sum()),'wood':len(WD)}; h=json.dumps(head).encode(); h+=b' '*((4-len(h)%4)%4); body=b''.join(blob); z=gzip.compress(body,3)
open(OUT,'wb').write(b'MMR1'+struct.pack('<III',len(h),len(body),len(z))+h+z); print('%.0f MB'%((len(z)+len(h))/1e6))
