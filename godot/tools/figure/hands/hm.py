"""hm: the shared hand in its own space (x thumb side, y along, z out of the palm; metres), right hand"""
from where import *
import numpy as np
from scipy import sparse
R=dict(np.load(WORK+'/hb_raw.npz')); TN=list(R['TN']); B=[str(b) for b in R['B']]; F0=R['F']; FT0=R['FT']
LONG=['index','middle','ring','pinky']; ALL=LONG+['thumb']; MHF={'thumb':1,'index':2,'middle':3,'ring':4,'pinky':5}
def shape(mix):
    V=R['V'].astype(float).copy(); J=R['J'].astype(float).copy()
    for n,x in mix.items(): i=TN.index(n); V+=x*R['TV'][i]; J+=x*R['TJ'][i]
    return V,J
def person(sex=1.,age=.5,muscle=.5,weight=.5,thick=0.,long=0.):
    """sex 1 man 0 woman; age 0 child .5 young 1 old; muscle, weight 0..1; thick -1..1 fingers"""
    a={'child':max(0,1-age*2),'young':1-abs(age*2-1),'old':max(0,age*2-1)}; tri=lambda x:{'min':max(0,1-2*x),'average':1-abs(2*x-1),'max':max(0,2*x-1)}; m={}
    for s,ps in(('male',sex),('female',1-sex)):
        for g,pa in a.items():
            if ps*pa<1e-6: continue
            m[f'base_{s}_{g}']=ps*pa
            for mu,pm in tri(muscle).items():
                for we,pw in tri(weight).items():
                    if pm*pw>1e-6: m[f'{s}_{g}_{mu}_{we}']=ps*pa*pm*pw
    m['fingers-diameter-incr' if thick>0 else 'fingers-diameter-decr']=abs(thick); m['fingers-length-incr' if long>0 else 'fingers-length-decr']=abs(long); return m
def cc(F,n,FT=None,nt=0):
    """Catmull-Clark: (new faces, matrix). Edges of an open border stay where they are"""
    E={};ef=[];q=len(F)
    for i,f in enumerate(F):
        for a in range(4):
            k=tuple(sorted((f[a],f[(a+1)%4])))
            if k not in E: E[k]=len(E); ef.append([])
            ef[E[k]].append(i)
    ne=len(E); r,c,d=[],[],[]
    def put(i,js,w):
        for j in js: r.append(i);c.append(j);d.append(w)
    for i,f in enumerate(F): put(n+ne+i,f,.25)
    bd=[[] for _ in range(n)]
    for (a,b),e in E.items():
        if len(ef[e])==2: put(n+e,(a,b),.25); [put(n+e,F[x],.0625) for x in ef[e]]
        else: put(n+e,(a,b),.5); bd[a].append(b); bd[b].append(a)
    vf=[[] for _ in range(n)]; ve=[[] for _ in range(n)]
    for i,f in enumerate(F):
        for a in f: vf[a].append(i)
    for (a,b) in E: ve[a].append(b); ve[b].append(a)
    for v in range(n):
        if bd[v]: put(v,[v],.75); put(v,bd[v][:2],.125); continue
        k=len(vf[v])
        if k==0: put(v,[v],1.); continue
        put(v,[v],(k-3)/k+1/k)          # (F + 2E + (k-3)P)/k with E the middles of the edges
        for b in ve[v]: put(v,[b],1/k/k)
        for x in vf[v]: put(v,F[x],.25/k/k)
    S=sparse.csr_matrix((d,(r,c)),shape=(n+ne+q,n)); out=[]
    for i,f in enumerate(F):
        for a in range(4): out.append([f[a],n+E[tuple(sorted((f[a],f[(a+1)%4])))],n+ne+i,n+E[tuple(sorted((f[a-1],f[a])))]])
    return np.array(out),S
def cc_uv(FT,nt):
    """the same for the paint's places, straight"""
    E={}; 
    for f in FT:
        for a in range(4): E.setdefault(tuple(sorted((f[a],f[(a+1)%4]))),len(E))
    ne=len(E);r,c,d=[],[],[]
    for v in range(nt): r.append(v);c.append(v);d.append(1.)
    for (a,b),e in E.items(): r+=[nt+e]*2;c+=[a,b];d+=[.5]*2
    for i,f in enumerate(FT): r+=[nt+ne+i]*4;c+=list(f);d+=[.25]*4
    out=[]
    for i,f in enumerate(FT):
        for a in range(4): out.append([f[a],nt+E[tuple(sorted((f[a],f[(a+1)%4])))],nt+ne+i,nt+E[tuple(sorted((f[a-1],f[a])))]])
    return np.array(out),sparse.csr_matrix((d,(r,c)),shape=(nt+ne+len(FT),nt))
F1,S1=cc(F0,len(R['V'])); FT1,ST1=cc_uv(FT0,len(R['VT'])); F2,S2=cc(F1,S1.shape[0]); FT2,ST2=cc_uv(FT1,ST1.shape[0])
jid=lambda f,i: len(B)+MHF[f]-1 if i==3 else B.index('finger%d-%d.R'%(MHF[f],i+1))
def frame(J):
    o=J[B.index('wrist.R')]; y=J[jid('middle',1)]-o; y/=np.linalg.norm(y); a=J[jid('index',0)]-J[jid('pinky',0)]; x=a-y*(a@y); x/=np.linalg.norm(x); z=np.cross(x,y); return o,np.stack([x,y,z])      # rows
def hand(mix,length=None):
    """V (coarse), J {finger: 4 points}, metas, in the hand's space"""
    V,J=shape(mix); o,A=frame(J); L=(V-o)@A.T; G=(J-o)@A.T
    if length: k=length/np.linalg.norm(G[jid('middle',3)]); L*=k; G*=k
    return L,G
if __name__=='__main__':
    L,G=hand(person()); print({f:[G[jid(f,i)].round(3).tolist() for i in range(4)] for f in ALL}); print(np.linalg.norm(G[jid('middle',3)])); print('elbow',G[B.index('lowerarm01.R')].round(3)); print(F1.shape,F2.shape,np.abs(S1.sum(1)-1).max())
