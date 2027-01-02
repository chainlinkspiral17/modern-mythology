"""real hands for a figure: the sculpted ones are cut away at the cuff (or the wrist) and the shared pair is put on"""
import sys; from where import *
import numpy as np, cv2, hm, rig, paint, solid_body as sb
from hm import ALL,LONG,jid,B
ARMB=['fore','forea','twist','twista']
def lab(c): return cv2.cvtColor(np.asarray(c,'f').reshape(1,-1,3)/255,cv2.COLOR_BGR2LAB)[0]
def cut_plane(V,F,keep,d):
    """V: every attribute side by side. Triangles of `keep` are cut where d is 0, the side below 0 stays"""
    n=len(V); new=[]; out=[F[~keep]]; T=F[keep]; s=d[T]; allin=(s<=0).all(1); out.append(T[allin]); mixed=T[~allin&(s<0).any(1)]; E={}
    def mid(a,b):
        k=(a,b) if a<b else (b,a)
        if k not in E: t=d[a]/(d[a]-d[b]); new.append(V[a]+(V[b]-V[a])*t); E[k]=n+len(new)-1
        return E[k]
    add=[]
    for t in mixed:
        for r in range(3):
            a,b,c=t[r],t[(r+1)%3],t[(r+2)%3]
            if d[a]<=0 and d[b]>0 and d[c]>0: add.append([a,mid(a,b),mid(a,c)]); break
            if d[a]>0 and d[b]<=0 and d[c]<=0: p,q=mid(a,b),mid(a,c); add+=[[b,c,q],[b,q,p]]; break
    if add: out.append(np.array(add))
    return (np.vstack([V]+[np.array(new)]) if new else V),np.vstack(out),np.array(sorted(E.values()),int)
class Body:
    def __init__(s,path):
        s.g=g=sb.Glb(path); s.sh=sb.Shell(g); s.m=sb.marks(s.sh,{}); kind=sb.kinds(s.sh,s.m)
        for n,q,o,c in s.sh.parts:
            if n=='Body' and c>getattr(s,'most',0): s.most=c; s.q=q; s.kind=kind[s.sh.inv[o:o+c]]; s.col=s.sh.C[s.sh.inv[o:o+c]]
        A=s.q['attributes']; s.P=g.get(A['POSITION']).astype(float); s.N=g.get(A['NORMAL']).astype(float); s.U=g.get(A['TEXCOORD_0']).astype(float); s.W=g.full(s.q).astype(float); s.F=g.get(s.q['indices']).reshape(-1,3).astype(int); s.tall=s.P[:,1].max()
def measure(b,side,say=print):
    """the arm's line and where its sleeve ends"""
    g=b.g; e=g.at[g.id['fore'+side]]; h=g.at[g.id['hand'+side]]; own=sb.arm_bones(g,side); aw=b.W[:,own].sum(1); L=np.linalg.norm(h-e); d=(h-e)/L; on=aw>.5; cloth=on&(b.kind!=sb.SKIN)
    for _ in range(3):
        t=(b.P-e)@d; k=cloth&(t>.45*L)&(t<1.25*L)
        if k.sum()<50: break
        x=b.P-e-t[:,None]*d; 
        # the middle of the sleeve near its end
        te=np.percentile(t[k],92); z=k&(t>te-.05)&(t<te); c=(b.P[z].min(0)+b.P[z].max(0))/2; d=(c-e)/np.linalg.norm(c-e)
    t=(b.P-e)@d; return dict(e=e,d=d,L=L,t=t,on=on,aw=aw,cloth=cloth,own=own,h=h)
def basis(d,side):
    """the hand's own directions with the arm as it hangs: along it, palm to the body"""
    x_=1. if side=='_l' else -1.; z=np.array([-x_,0,-.1]); z-=d*(z@d); z/=np.linalg.norm(z); x=np.cross(d,z)*(-1 if side=='_l' else 1); return np.stack([x,d,z],1)      # columns
if __name__=='__main__':
    b=Body(GODOT+'/assets/3d/characters/heroes/%s.glb'%sys.argv[1]); print('tall',b.tall)
    for side in('_l','_r'):
        m=measure(b,side); t=m['t']; A=basis(m['d'],side); rel=(b.P-m['e']); ph=np.degrees(np.arctan2(rel@A[:,2],rel@A[:,0])); r=np.hypot(rel@A[:,2],rel@A[:,0]); L=lab(b.col)
        print(side,'L',m['L'].round(3),'d',m['d'].round(3),'hand off line',(np.linalg.norm(np.cross(m['h']-m['e'],m['d']))*1000).round(1))
        for lo in np.arange(.14,.36,.01):
            k=m['on']&(t>=lo)&(t<lo+.01)&(r<.12); 
            if k.sum(): print('%.2f n%5d skin %.2f cloth %.2f  r %3.0f..%3.0f  L cloth %3.0f skin %3.0f'%(lo,k.sum(),(b.kind[k]==sb.SKIN).mean(),(b.kind[k]==sb.CLOTH).mean(),1000*np.percentile(r[k],10),1000*np.percentile(r[k],90),np.median(L[k&(b.kind==sb.CLOTH),0]) if (k&(b.kind==sb.CLOTH)).any() else -1,np.median(L[k&(b.kind==sb.SKIN),0]) if (k&(b.kind==sb.SKIN)).any() else -1))
