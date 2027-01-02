"""wheels.py: round tyres over the set's twelve-sided ones"""
import numpy as np, build as B
from scipy.cluster.vq import kmeans2
def tyres():
    out=[]
    for i,n in enumerate(B.N):
        if n in B.FINE or not B.keep[i] or not (n.startswith(('Home_','Dawn_Miller','Salinas_Car'))) : continue
        if not (B.W==i).any(): continue
        rim=(B.W==i)&(np.abs(B.C-np.array([.39,.42,.45])).max(1)<.03); q=B.T[rim]; qm=q.mean(1); allv=B.T[B.W==i].reshape(-1,3); e=np.ptp(allv,axis=0); ax=0 if e[0]<e[2] else 2; ln=2-ax; mid=(allv.min(0)+allv.max(0))/2
        for a in (-1,1):
            for l in (-1,1):
                s=(np.sign(qm[:,ax]-mid[ax])==a)&(np.sign(qm[:,ln]-mid[ln])==l)&(qm[:,1]<.75)&(np.abs(qm[:,ln]-mid[ln])<e[ln]*.40)
                if s.sum()<30: continue
                v=q[s].reshape(-1,3); far=np.abs(v[:,ln]-np.median(v[:,ln]))<.33; v=v[far]; lo,hi=v.min(0),v.max(0); c=(lo+hi)/2; r=(hi[1]-lo[1])/2/.745; w=.225; c[ax]=(hi[ax] if a>0 else lo[ax])-a*w/2
                if not .24<r<.46: print('odd wheel',n,r); continue
                prof=np.array([(-.515,.68),(-.53,.80),(-.515,.90),(-.46,.965),(-.36,1.0),(-.12,1.012),(.12,1.012),(.36,1.0),(.46,.965),(.515,.90),(.53,.80),(.515,.68)]); t=np.linspace(0,2*np.pi,45)
                P=np.zeros((45,12,3)); P[...,ax]=c[ax]+prof[:,0]*w; P[...,1]=c[1]+np.sin(t)[:,None]*prof[:,1]*r; P[...,ln]=c[ln]+np.cos(t)[:,None]*prof[:,1]*r
                for x,y in ((0,0),): 
                    A,Bq,Cq,D=P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]; tri=np.concatenate([np.stack([A,Bq,Cq],-2).reshape(-1,3,3),np.stack([A,Cq,D],-2).reshape(-1,3,3)]); d=np.gradient(prof,axis=0); nn=np.stack([-d[:,1],d[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True); nn*=np.sign((nn*np.array([[1,1]])*prof*[1,0]+nn*[0,1]).sum(1)+1e-9)[:,None]; N=np.zeros_like(P); N[...,ax]=nn[:,0]; N[...,1]=np.sin(t)[:,None]*nn[:,1]; N[...,ln]=np.cos(t)[:,None]*nn[:,1]; A,Bq,Cq,D=N[:-1,:-1],N[1:,:-1],N[1:,1:],N[:-1,1:]; nt=np.concatenate([np.stack([A,Bq,Cq],-2).reshape(-1,3,3),np.stack([A,Cq,D],-2).reshape(-1,3,3)]); out.append((tri,nt))
    return out
if __name__=='__main__': o=tyres(); print(len(o),[(x[0].reshape(-1,3).mean(0).round(2).tolist(),round(float(np.ptp(x[0].reshape(-1,3)[:,1])/2),3)) for x in o][:12])
