"""table_tops.py: between den.py and comp.py: a round cloth is a fan of triangles, and the light the renderer baked on the sharp inner ends is black in stripes: there the light from a hand further out goes on to the middle"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np; sys.argv=['x']
exec(__import__('re').split(r"exec\(open\((HERE|BUNG)\+'/tail\.py'\)",open('build.py').read())[0])
for q in R.L: q['spec']=V(q['spec'],res=q['spec']['res']*RES.get(q['tag'],1.))
R.pack(8192,RS); L=np.load('out/light_d.npy'); n=0
for q in R.L:
    P=np.asarray(q['P']) if 'P' in q else None
    if P is None or q['tag']!='tables' or P.shape[0]!=3 or P.shape[1]<60 or np.ptp(P[...,1])>1e-6: continue
    x,y,w,t=q['x']//4,q['y']//4,q['tw']//4,q['th']//4; a=L[y:y+t,x:x+w].astype('f'); k=max(int(t*.24),3); ring=a[k:k+max(t//12,2)].mean(0); mid=ring.mean(0); f=np.clip(np.arange(k)/k,0,1)[:,None,None]; a[:k]=mid*(1-f)+ring[None]*f; L[y-2:y+t,x:x+w][2:]=a; L[y-2:y,x:x+w]=mid; n+=1
np.save('out/light_d.npy',L); print('tops',n)
