"""hand_base: MakeHuman's hand (CC0) as a thing of its own: coarse faces, a matrix to the fine ones, weights, joints, and how sex, age and build change it"""
from where import *
import json, numpy as np
from scipy import sparse
MH=WORK+'/mh/'; TG=MH+'repo/makehuman/data/targets/'
V=[];VT=[];F=[];FT=[];g=None
for l in open(MH+'base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '): VT.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '): g=l[2:].strip()
    elif l.startswith('f ') and g=='body':
        p=[x.split('/') for x in l.split()[1:]]; F.append([int(x[0])-1 for x in p]); FT.append([int(x[1])-1 for x in p])
V=np.array(V)*.1; VT=np.array(VT); F=np.array(F); FT=np.array(FT)
def target(p):
    D=np.zeros_like(V)
    for l in open(TG+p):
        if l.strip() and l[0]!='#': a=l.split(); D[int(a[0])]=[float(x)*.1 for x in a[1:4]]
    return D
T={}
for sex in('male','female'):
    for age in('child','young','old'):
        T[f'base_{sex}_{age}']=target(f'macrodetails/caucasian-{sex}-{age}.target')
        for mu in('min','average','max'):
            for we in('min','average','max'): T[f'{sex}_{age}_{mu}_{we}']=target(f'macrodetails/universal-{sex}-{age}-{mu}muscle-{we}weight.target')
for n in('fingers-diameter-incr','fingers-diameter-decr','fingers-length-incr','fingers-length-decr','fingers-distance-decr'): T[n]=target(f'armslegs/r-hand-{n}.target')
sk=json.load(open(MH+'default.mhskel')); w=json.load(open(MH+'default_weights.mhw'))['weights']
jnt=lambda n,X: X[sk['joints'][n]].mean(0)
B=['upperarm02.R','lowerarm01.R','lowerarm02.R','wrist.R']+['metacarpal%d.R'%i for i in(1,2,3,4)]+['finger%d-%d.R'%(i,j) for i in range(1,6) for j in(1,2,3)]
W=np.zeros((len(V),len(B)))
for i,b in enumerate(B):
    for v,x in w[b]: W[v,i]=x
arm=W[:,1:].sum(1)>.5; k=arm[F].all(1); f=F[k]; ft=FT[k]; use=np.unique(f); re=np.full(len(V),-1); re[use]=np.arange(len(use)); f=re[f]; tu=np.unique(ft); rt=np.full(len(VT),-1); rt[tu]=np.arange(len(tu)); ft=rt[ft]
print('verts',len(use),'quads',len(f))
# joints follow the morphs: kept as their own helper points
jn=[sk['bones'][b]['head'] for b in B]+['finger%d-3.R____tail'%i for i in range(1,6)]
def joints(X): return np.array([jnt(n,X) for n in jn])
np.savez_compressed('hb_raw.npz',V=V[use].astype('f'),J=joints(V).astype('f'),F=f,FT=ft,VT=VT[tu].astype('f'),W=W[use].astype('f'),B=np.array(B),TN=np.array(list(T)),TV=np.array([t[use] for t in T.values()],'f'),TJ=np.array([joints(V+t)-joints(V) for t in T.values()],'f'))
