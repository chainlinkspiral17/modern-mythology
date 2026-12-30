import numpy as np; from mset import Pack; from scipy.spatial import cKDTree
import sys; F=sys.argv[1]; K=Pack(F)
T=K.inside([-2.3,.6,-4.5],[-1.6,.99,-2.8]); X,Q=K.spots(T); C=K.colours(X); s=(C[:,0]-C[:,2])/C[:,0].clip(1); l=C.mean(1); top=(Q[:,1]>.86)&(Q[:,0]<-1.95)
print('sat',np.percentile(s[top],[1,5,25,50,75]).round(3),'lum',np.percentile(l[top],[1,5,25,50]).round(1)); t=cKDTree(Q); d,i=t.query(Q[top],k=400,distance_upper_bound=.06); i=i.clip(0,len(Q)-1); med=np.median(l[i],1); ms=np.median(s[i],1); g_=(C[:,1]*2-C[:,0]-C[:,2])/C[:,1].clip(1); mg=np.median(g_[i],1); print('green',np.percentile(g_[top]-mg,[50,90,95,98,99,99.7]).round(3)); bad=(g_[top]-mg>.02)&(l[top]<med*.955); print(bad.sum(),top.sum()); B=np.flatnonzero(top)[bad]
near=t.query_ball_point(Q[B],.011); b=np.zeros(len(Q),bool); b[np.unique(np.concatenate([np.array(n,int) for n in near]))]=True; g=np.flatnonzero(~b); tg=cKDTree(Q[g]); dd,ii=tg.query(Q[b],k=60); w=1/(dd+.004)**2; new=(C[g][ii]*w[...,None]).sum(1)/w.sum(1)[:,None]; fine=np.random.default_rng(1).normal(0,2.,len(new))[:,None]
K.put(X[b],(new+fine).clip(0,255)); K.save(F); print('mended',b.sum(),Q[b].min(0).round(2),Q[b].max(0).round(2))
