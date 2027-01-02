"""feel.py DUMP [--what]: his skin, moment by moment, against what he holds, the table and himself. Holding asks for touch as well."""
from where import *
import sys,json,base64,numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
import grips
def b(s,t): return np.frombuffer(base64.b64decode(s),t)
def T(a): a=np.array(a,float).reshape(3,4); return a[:,:3],a[:,3]
M=[];F=[]
for l in open(sys.argv[1]):
    d=json.loads(l)
    if 'mesh' in d:
        v=b(d['v'],np.float32).reshape(-1,3).astype(float); n=b(d['n'],np.float32).reshape(-1,3); k=len(d['b'])//len(v); M.append(dict(name=d['mesh'],s=d['surface'],v=v,n=n,b=np.array(d['b']).reshape(-1,k),w=b(d['w'],np.float32).reshape(-1,k).astype(float),bind=[(q,T(t)) for q,t in d['bind']],i=b(d['i'],np.int32).reshape(-1,3)))
    else: F.append(d)
off=np.cumsum([0]+[len(m['v']) for m in M]); names=[q for q,_ in M[0]['bind']]
B=np.concatenate([m['b'] for m in M]); W=np.concatenate([m['w'] for m in M]); W/=np.maximum(W.sum(1,keepdims=True),1e-9); Vr=np.concatenate([m['v'] for m in M]); Nr=np.concatenate([m['n'] for m in M]); I=np.concatenate([m['i']+o for m,o in zip(M,off)])
PRE=[np.stack([x[0] for _,x in M[0]['bind']]),np.stack([x[1] for _,x in M[0]['bind']])]
def skin(f,idx):
    R=np.stack([T(f['bones'][q])[0] for q in names]); t=np.stack([T(f['bones'][q])[1] for q in names]); R_=R@PRE[0]; t_=np.einsum('nij,nj->ni',R,PRE[1])+t
    v=Vr[idx]; X=np.zeros_like(v); N=np.zeros_like(v)
    for k in range(B.shape[1]): w=W[idx,k][:,None]; j=B[idx,k]; X+=w*(np.einsum('nij,nj->ni',R_[j],v)+t_[j]); N+=w*np.einsum('nij,nj->ni',R_[j],Nr[idx])
    return X,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
dom=np.array(names)[B[np.arange(len(B)),W.argmax(1)]]
def part(s): return np.array([x.endswith('_'+s) and (x[:3] in('fi_','kn_','me_') or x[:4] in('hand','wri_')) for x in dom])
HAND={s:np.where(part(s))[0] for s in 'lr'}
FING={s:{f:np.where([x.startswith('fi_'+f) and x.endswith('_'+s) for x in dom])[0] for f in('thumb','index','middle','ring','pinky')} for s in 'lr'}
def sd_of(name,x):
    if name=='plate': 
        r=np.hypot(x[:,0],x[:,2]); y=x[:,1]; top=np.interp(r,[0,.074,.079,.083,.108,.129,.131],[.0084,.0088,.0102,.0112,.0126,.0137,.0125]); bot=np.interp(r,[0,.053,.055,.06,.066,.11,.129,.131],[.0015,.0015,0,.0005,.0055,.0082,.0112,.0125]); d=np.maximum(y-top,bot-y); return np.where(r>.131,np.hypot(r-.131,y-.0125),d)
    return grips.THINGS[name](x)
if __name__=='__main__':
    rep=defaultdict(list)
    for f in F:
        for s in 'lr':
            X,N=skin(f,HAND[s]); h=f['hands'][s]; mv=f['move']
            for n,t in f['things'].items():
                if n in('sheet',) or n not in grips.THINGS and n!='plate': continue
                R,c=T(t); q=(X-c)@R; d=sd_of(n,q); k=d.argmin()
                if d[k]<-.0015: rep[mv,s,'in '+n].append((f['t'],-d[k]*1e3,dom[HAND[s][k]]))
                if h['held']==n:
                    pos=np.full(len(Vr),9.); pos[HAND[s]]=d; g={a:pos[i].min()*1e3 for a,i in FING[s].items()}; g['palm']=pos[HAND[s]][[x in('hand_'+s,'me_ring_'+s,'me_pinky_'+s) for x in dom[HAND[s]]]].min()*1e3
                    rep[mv,s,'holds '+n].append((f['t'],max(0,sorted(g.values())[1]),' '.join('%s %.1f'%(a,v) for a,v in g.items())))
            if f['table']:
                u=(X[:,2]>.31)&(X[:,2]<1.0)&(np.abs(X[:,0])<.74)&(X[:,1]<.740)&(X[:,1]>.700); 
                if u.any(): k=np.where(u)[0][X[u,1].argmin()]; rep[mv,s,'in table'].append((f['t'],(.740-X[k,1])*1e3,dom[HAND[s][k]])) if .740-X[k,1]>.0015 else None
            own=np.where([not(x.endswith('_'+s) and not x.startswith(('thigh','shin','kne','foot'))) and not x.startswith(('foot','head','nk','jaw')) for x in dom])[0] if (s,'own') not in rep else rep[s,'own'][0]; rep[s,'own']=[own]
            Y,M_=skin(f,own[::2]); tr=cKDTree(Y); dd,i=tr.query(X,8,distance_upper_bound=.05); i=np.minimum(i,len(Y)-1); g=((X[:,None]-Y[i])*M_[i]).sum(-1); g=np.where(np.isfinite(dd),g,9.); deep=np.where((dd[:,0]<.03)&(np.median(g[:,:5],1)<-.003),-np.median(g[:,:5],1),0)
            if deep.max()>0: k=deep.argmax(); rep[mv,s,'in himself'].append((f['t'],deep[k]*1e3,dom[HAND[s][k]]+' in '+dom[own[::2]][i[k,0]]))
            if f['table']:
                arm=rep[s,'arm'][0] if (s,'arm') in rep else np.where([x in('fore_'+s,'forea_'+s,'twist_'+s,'twista_'+s,'elbc_'+s) for x in dom])[0]; rep[s,'arm']=[arm]; A,_=skin(f,arm); u=(A[:,2]>.315)&(np.abs(A[:,0])<.74)&(A[:,1]<.728)&(A[:,1]>.700)
                if u.any(): rep[mv,s,'sleeve in table'].append((f['t'],(.74-A[u,1].min())*1e3,dom[arm[np.where(u)[0][A[u,1].argmin()]]]))
    for k in sorted([q for q in rep if len(q)==3]): 
        r=rep[k]; w=max(r,key=lambda x:x[1]); more=[]; left=[x for x in r if abs(x[0]-w[0])>.6]
        for _ in range(3):
            if left: q=max(left,key=lambda x:x[1]); more.append('%.1f@%.1f'%(q[1],q[0])); left=[x for x in left if abs(x[0]-q[0])>.6]
        print('move %d %s %-14s %3d of %3d moments, worst %.1f mm at %.1f  %s'%(k[0],k[1],k[2],len(r),sum(f['move']==k[0] for f in F),w[1],w[0],w[2]),'|',' '.join(more))
