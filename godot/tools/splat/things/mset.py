"""mset.py: opens a painted room's pack (NAME.set.bin), hands out the paint of the pieces inside a box with where each spot of it is, and puts it back; nothing else of the pack is touched."""
import sys,json,struct,gzip,numpy as np,cv2
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
class Pack:
    def __init__(s,path):
        b=open(path,'rb').read(); n=struct.unpack('<I',b[4:8])[0]; s.h=json.loads(b[8:8+n]); s.raw=bytearray(gzip.decompress(b[8+n:])); h=s.h; k=h['points']; v=np.frombuffer(s.raw,'<u2',k*5).reshape(-1,5).astype(float)/65535
        s.P=np.array(h['low'])+v[:,:3]*np.array(h['span']); s.W,s.H=h['wide'],h['tall']; s.uv=v[:,3:]*[s.W,s.H]; s.t=np.frombuffer(s.raw,'<u4',h['tris']*3,k*10).reshape(-1,3); s.o=k*10+h['tris']*12
        s.sizes=[]; w,hh=s.W,s.H; o=s.o
        for m in range(h['mips']): bw,bh=(w+3)//4,(hh+3)//4; s.sizes.append((o,bw,bh)); o+=bw*bh*8; w,hh=max(1,w//2),max(1,hh//2)
    def blocks(s,m): o,bw,bh=s.sizes[m]; return np.frombuffer(s.raw,np.uint8,bw*bh*8,o).reshape(bh,bw,8)
    def decode(s,m,x0,y0,x1,y1):                      # in blocks; gives (y1-y0)*4 by (x1-x0)*4 colours, 0..255, as stored (root)
        b=s.blocks(m)[y0:y1,x0:x1].reshape(-1,8); c=b[:,:4].copy().view('<u2').astype(int); q=b[:,4:].copy().view('<u4')[:,0]
        e=np.stack([(c>>11&31)*255/31,(c>>5&63)*255/63,(c&31)*255/31],-1); four=(c[:,0]>c[:,1])[:,None]; p=np.stack([e[:,0],e[:,1],np.where(four,(2*e[:,0]+e[:,1])/3,(e[:,0]+e[:,1])/2),np.where(four,(e[:,0]+2*e[:,1])/3,0)],1)
        i=(q[:,None]>>(np.arange(16)*2).astype(np.uint32))&3; t=p[np.arange(len(p))[:,None],i].reshape(y1-y0,x1-x0,4,4,3); return t.transpose(0,2,1,3,4).reshape((y1-y0)*4,(x1-x0)*4,3)
    def inside(s,lo,hi): q=((s.P>np.array(lo))&(s.P<np.array(hi))).all(1); return np.flatnonzero(q[s.t].all(1))
    def spots(s,T,step=1.):                            # every spot of paint on those triangles: texel x,y and place
        X=[];Q=[]
        for t in T:
            u=s.uv[s.t[t]]; p=s.P[s.t[t]]; lo=np.floor(u.min(0)).astype(int); hi=np.ceil(u.max(0)).astype(int)+1; g=np.stack(np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1])),-1).reshape(-1,2); a=u[1]-u[0]; b=u[2]-u[0]; d=a[0]*b[1]-a[1]*b[0]
            if abs(d)<1e-6: continue
            r=g+.5-u[0]; s1=(r[:,0]*b[1]-r[:,1]*b[0])/d; s2=(a[0]*r[:,1]-a[1]*r[:,0])/d; k=(s1>-.02)&(s2>-.02)&(s1+s2<1.02); X.append(g[k]); Q.append(p[0]+s1[k,None]*(p[1]-p[0])+s2[k,None]*(p[2]-p[0]))
        X=np.concatenate(X); Q=np.concatenate(Q); X[:,0]=X[:,0].clip(0,s.W-1); X[:,1]=X[:,1].clip(0,s.H-1); return X,Q
    def colours(s,X):
        o=X.min(0)//4; e=X.max(0)//4+1; im=s.decode(0,o[0],o[1],e[0],e[1]); return im[X[:,1]-o[1]*4,X[:,0]-o[0]*4]
    def put(s,X,C):                                    # new colours (as stored) for those spots, in every size of the picture
        from paint_set import bc1
        bl=np.unique((X//4)[:,1].astype(np.int64)<<20|(X//4)[:,0]); s._write(0,X,C)
    def _write(s,m,X,C):
        from paint_set import bc1
        acc=None
        while m<len(s.sizes):
            o,bw,bh=s.sizes[m]; key=(X[:,1]//4).astype(np.int64)*bw+X[:,0]//4; u,inv=np.unique(key,return_inverse=True); by,bx=u//bw,u%bw; B=s.blocks(m)[by,bx]; tmp=np.zeros((len(u)*4,4,3)); 
            c=B[:,:4].copy().view('<u2').astype(int); q=B[:,4:].copy().view('<u4')[:,0]; e=np.stack([(c>>11&31)*255/31,(c>>5&63)*255/63,(c&31)*255/31],-1); four=(c[:,0]>c[:,1])[:,None]; p=np.stack([e[:,0],e[:,1],np.where(four,(2*e[:,0]+e[:,1])/3,(e[:,0]+e[:,1])/2),np.where(four,(e[:,0]+2*e[:,1])/3,0)],1); i=(q[:,None]>>(np.arange(16)*2).astype(np.uint32))&3; tmp=p[np.arange(len(p))[:,None],i].reshape(-1,4,4,3)
            tmp[inv,X[:,1]%4,X[:,0]%4]=C; enc=np.frombuffer(bc1(tmp.reshape(-1,4,3).astype(np.float32)),np.uint8).reshape(-1,8); w=np.ndarray((bh,bw,8),np.uint8,s.raw,o); w[by,bx]=enc
            Y=X//2; k=Y[:,1].astype(np.int64)<<20|Y[:,0]; uu,ii=np.unique(k,return_inverse=True); n=np.bincount(ii); C=np.stack([np.bincount(ii,C[:,j])/n for j in range(3)],1); X=np.stack([uu&0xfffff,uu>>20],1); m+=1
            if m<len(s.sizes): X[:,0]=X[:,0].clip(0,s.sizes[m][1]*4-1); X[:,1]=X[:,1].clip(0,s.sizes[m][2]*4-1)
    def save(s,path): j=json.dumps(s.h).encode(); open(path,'wb').write(b'MMP1'+struct.pack('<I',len(j))+j+gzip.compress(bytes(s.raw),6))
