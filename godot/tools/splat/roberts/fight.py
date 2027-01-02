"""fight.py: faces of two different things that lie in one plane (within 1.2 mm), look the same way and overlap: they flicker"""
import json,numpy as np,cv2,collections,sys
S=(sys.argv[1] if len(sys.argv)>1 else '/home/claude/g/assets/concept/scenes/angles/v5_roberts_kitchen/shape'); J=json.load(open(S+'.json')); P=np.fromfile(S+'.bin','<f4').reshape(-1,3,3); W=np.repeat(np.arange(len(J)),[j['tris'] for j in J]); nm=[j['name'].split('/')[-1] for j in J]
k=~np.array([x.startswith(('Out_','Garden','Porch','Gravel','Chunk')) for x in nm])[W]; P,W=P[k],W[k]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); k=a>2e-5; P,W,n,a=P[k],W[k],n[k]/a[k][:,None],a[k]; R=.004; out=collections.Counter(); where={}
for ax in range(3):
    for sg in (1,-1):
        q=np.where(n[:,ax]*sg>.9995)[0]; d=P[q][:,:,ax].mean(1); o=np.argsort(d); q,d=q[o],d[o]; br=np.where(np.diff(d)>.0012)[0]+1
        for g in np.split(np.arange(len(q)),br):
            t=q[g]; ws=np.unique(W[t])
            if len(ws)<2: continue
            uv=np.delete(P[t],ax,2); B={w:(uv[W[t]==w].min((0,1)),uv[W[t]==w].max((0,1))) for w in ws}
            for x_ in range(len(ws)):
                for y_ in range(x_+1,len(ws)):
                    v,w=ws[x_],ws[y_]; lo=np.maximum(B[v][0],B[w][0]); hi=np.minimum(B[v][1],B[w][1])
                    if (hi-lo).min()<.006: continue
                    r=max(R,(hi-lo).max()/1500); sz=np.ceil((hi-lo)/r).astype(int)+1; M=[]
                    for z_ in (v,w):
                        m=np.zeros(sz[::-1],np.uint8); T_=uv[W[t]==z_]; T_=T_[(T_.max(1)>lo).all(1)&(T_.min(1)<hi).all(1)]
                        for tr in T_: cv2.fillConvexPoly(m,np.round((tr-lo)/r).astype(np.int32),1)
                        M.append(cv2.erode(m,np.ones((3,3),np.uint8),borderValue=1).astype(bool))
                    h=M[0]&M[1]; c=h.sum()*r*r
                    if c>.0004: key=(nm[v],nm[w],'xyz'[ax]+'+-'[sg<0]); out[key]+=c; yy,xx=np.where(h); where[key]=(round(float(d[g].mean()),3),(lo+r*np.array([xx.mean(),yy.mean()])).round(2).tolist())
for k_,v in out.most_common(400): print('%.4f m2'%v,*k_,where[k_])
