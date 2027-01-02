# the yellow scrap on the radio's left corner: those texels take the red from beside them, straight in the packed atlas (BC1), at every size of it
import sys,gzip,json,struct,numpy as np
import os; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); sys.path.insert(0,R+'/tools/splat'); import set_read as sr
p=R+'/assets/3d/splats/v5_roberts_kitchen.set.bin'; b=open(p,'rb').read(); n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); raw=bytearray(gzip.decompress(b[8+n:]))
P,U,s=sr.corners(h,bytes(raw)); N=h['points']; T=np.frombuffer(bytes(raw[N*s:N*s+h['tris']*12]),'<u4').reshape(-1,3); assert T.max()<N
i=P[T]; m=((i[...,0]>-1.83)&(i[...,0]<-1.5)&(i[...,1]>1.64)&(i[...,1]<1.9)&(i[...,2]<-6.9)&(i[...,2]>-7.15)).all(1)&(i[...,0].max(1)<-1.76); print('tris',m.sum())
off=N*s+h['tris']*12; w,t=h['wide'],h['tall']
def rgb(c): return np.stack([(c>>11&31)*255/31,(c>>5&63)*255/63,(c&31)*255/31],-1)
fixed=0
for lv in range(8):
    W,H=max(1,w>>lv),max(1,t>>lv); bw,bh=(W+3)//4,(H+3)//4; B=np.frombuffer(raw,'<u2',bw*bh*4,off).reshape(bh,bw,4).copy(); ch=0
    for tri in T[m]:
        q=U[tri]*[W,H]/4; x0,y0=np.floor(q.min(0)).astype(int); x1,y1=np.floor(q.max(0)).astype(int)+1; x0,y0=max(x0,0),max(y0,0); R=B[y0:y1,x0:x1]; 
        if R.size==0: continue
        a,c=rgb(R[...,0].astype(int)),rgb(R[...,1].astype(int)); mx=np.maximum(a,c); e=.25*((a[...,1]/np.maximum(a[...,0],1))+(c[...,1]/np.maximum(c[...,0],1)))*2; yel=e>.74
        red=(e<.68)&(a[...,0]>110)
        if yel.any() and red.any():
            Y=np.argwhere(yel); G=np.argwhere(red)
            for y in Y: g=G[np.abs(G-y).sum(1).argmin()]; B[y0+y[0],x0+y[1]]=B[y0+g[0],x0+g[1]]; ch+=1
    raw[off:off+B.nbytes]=B.tobytes(); off+=B.nbytes; print(lv,ch)
j=json.dumps(h).encode(); out=sys.argv[1]; open(out,'wb').write(b'MMP1'+struct.pack('<I',len(j))+j+gzip.compress(bytes(raw),6))
