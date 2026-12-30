"""pack.py NAME OUT.things.bin [SHEET.png]: a room's things as the game reads them (scripts/vn/RealThings.gd): every corner with the light that lies on it, and the sheet they wear.
NAME.room.json "mix": how much of each kind of light there is and its colour."""
import sys,json,gzip,struct,io,numpy as np; from scipy.spatial import cKDTree; from PIL import Image
name,out=sys.argv[1:3]; J=json.load(open(name+'.room.json')); S=np.load(name+'.solid.npz'); P,N,UV,T,F,Sw=(S[q] for q in ('P','N','UV','T','F','S')); M=J["mix"]; N=np.nan_to_num(N)
d,i=cKDTree(P).query(P,k=8,workers=4); same=(np.einsum('ijk,ik->ij',N[i],N)>.75); same[:,0]=True; w=np.exp(-(d/np.maximum(np.median(d,1),.006)[:,None])**2)*same; w/=w.sum(1)[:,None]; L=np.zeros((len(P),3))
for k,(much,col,*pw) in M.items():
    if k in ('toe','shine'): continue
    if k=='base': L+=much*np.array(col); continue
    v=np.load('%s.%s.npy'%(name,k)); v=(v[i]*w).sum(1); v=(v[i]*w).sum(1); L+=(v**(pw[0] if pw else 1.)*much)[:,None]*np.array(col)
np.save(name+'.lit.npy',L); C=L*T
if 'shine' in M:                       # what is glazed or polished keeps the gleam of the lamps, as it shows from where the camera mostly stands
    amt,eye,lts,cells=M['shine']; from importlib import import_module; CELL=import_module(J.get('sheet','sheet')).CELL; on=np.zeros(len(P),bool)
    for c in cells: x0,y0,x1,y1=CELL[c]; on|=(UV[:,0]>=x0)&(UV[:,0]<=x1)&(UV[:,1]>=y0)&(UV[:,1]<=y1)
    v=np.array(eye)-P; v/=np.linalg.norm(v,axis=1)[:,None]
    for at_,w_,pw_ in lts: l=np.array(at_)-P; l/=np.linalg.norm(l,axis=1)[:,None]; h=l+v; h/=np.linalg.norm(h,axis=1)[:,None]; C+=(np.clip((N*h).sum(1),0,1)**pw_*np.clip((N*l).sum(1)*4,0,1)*amt*w_*on)[:,None]*[1.,.92,.82]
C=C*1.; C=C+M.get('toe',[0,[1,1,1]])[0]*np.array(M.get('toe',[0,[1,1,1]])[1])*np.exp(-C.mean(1)/.05)[:,None]; top=min(float(np.percentile(C.max(1),99.9)),2.5); c=np.sqrt(np.clip(C/top,0,1)); lo=P.min(0); sp=P.max(0)-lo; n=len(P)
o=np.argsort(np.minimum(P[F].mean(1)[:,2]//.5,99),kind='stable'); F=F[o]; raw=np.round((P-lo)/sp*65535).astype('<u2').tobytes()+np.round(np.clip(UV,0,1)*65535).astype('<u2').tobytes()+np.round(np.c_[c,np.clip(Sw,0,1)]*255).astype(np.uint8).tobytes()+F.astype('<i4').tobytes()
b=io.BytesIO(); Image.open(sys.argv[3] if len(sys.argv)>3 else 'sheet.png').save(b,'WEBP',quality=93,method=6); b=b.getvalue(); g=gzip.compress(raw,6); h=json.dumps(dict(points=n,tris=len(F),raw=len(raw),packed=len(g),low=lo.tolist(),span=sp.tolist(),top=top)).encode(); open(out,'wb').write(b'MTH1'+struct.pack('<I',len(h))+h+g+b); print(out,n,'corners',len(F),'triangles, light up to %.2f'%top,'%.1f MB'%((len(g)+len(b))/1e6))
