"""kit.py: a room out of real shapes. Every surface is a grid of points with its own rectangle in one picture; what it is made of is cut from the author's paintings (mats.py)."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import json,os,numpy as np,cv2
T=BUNG+'/tex/'; M=json.load(open(T+'meta.json')); IM={}; SOFT={}
def mat(n):
    if n not in IM:
        if n[0]=='/': IM[n]=((cv2.imread(n)[...,::-1]/255.).astype('f')**2.2,0)
        elif n=='plain': IM[n]=(np.ones((8,8,3),'f'),100)
        else: IM[n]=(np.minimum((cv2.imread(T+n+'.png')[...,::-1]/M[n]['k']).astype('f'),2.)**2,M[n]['S'])
    return IM[n]
def S(m,base=.3,tint=(1,1,1),off=None,rot=0,zoom=1.,fit=None,edge=0.,edge_w=.012,fn=None,kind='solid',res=500,crop=None,flip=0,soft=1.,gloss=0.,dull=.5,weave=None): return dict(weave=weave,soft=soft,gloss=gloss,dull=dull,m=m,base=base,tint=np.array(tint,'f'),off=off,rot=rot,zoom=zoom,fit=fit if fit is not None else (m[0]=='/' or (m!='plain' and M[m]['frac'])),edge=edge,edge_w=edge_w,fn=fn,kind=kind,res=res,crop=crop,flip=flip)
def V(s,**k): q=dict(s); q.update(k); return q
class Room:
    def __init__(s,seed=1): s.L=[]; s.r=np.random.default_rng(seed); s.tag=''
    def add(s,P,spec,w=None,h=None,U=None,W=None,cut=None,smooth=True):
        P=np.asarray(P,float); d=lambda A:np.linalg.norm(np.diff(A,axis=1),axis=2).sum(1)
        w=w or max(d(P).max(),.004); h=h or max(d(P.transpose(1,0,2)).max(),.004); n,m=P.shape[:2]
        off=spec['off'] if spec['off'] is not None else tuple(s.r.uniform(0,9,2))
        s.L.append(dict(P=P,w=w,h=h,spec=dict(spec,off=off),U=np.linspace(0,1,m) if U is None else np.asarray(U),W=np.linspace(0,1,n) if W is None else np.asarray(W),cut=cut,smooth=smooth,tag=s.tag,seed=int(s.r.integers(1<<30)))); return s.L[-1]
    def soup(s,P,uv,F,spec,w,h,N=None,smooth=True):
        """any shape at all: places (n,3), where each lies in its picture (metres from the upper left, w by h of it), corners counter clockwise seen from in front"""
        P=np.asarray(P,float); off=spec['off'] if spec['off'] is not None else tuple(s.r.uniform(0,9,2)); uv=np.clip(np.asarray(uv,float)/[w,h],0,1); F=np.asarray(F,int)
        if N is None:
            n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,i],n) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        s.L.append(dict(P=P[None],N=N,uv=uv,F=F,w=w,h=h,spec=dict(spec,off=off),U=None,W=None,cut=None,smooth=smooth,tag=s.tag,seed=int(s.r.integers(1<<30)))); return s.L[-1]
    def flat(s,o,right,down,spec,n=1,m=1,**k):
        o,r,d=map(lambda a:np.array(a,float),(o,right,down)); u=np.linspace(0,1,n+1)[None,:,None]; v=np.linspace(0,1,m+1)[:,None,None]; return s.add(o+r*u+d*v,spec,np.linalg.norm(r),np.linalg.norm(d),smooth=False,**k)
    def wall(s,a,b,y0,y1,spec,holes=()):
        """seen from in front, a (x,z) on the left and b on the right; holes: (from a, to, low, high)"""
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); us=sorted({0,L,*[h[0] for h in holes],*[h[1] for h in holes]}); ys=sorted({y0,y1,*[h[2] for h in holes],*[h[3] for h in holes]},reverse=True)
        P=np.array([[[*(a+(b-a)*u/L),y] for u in us] for y in ys])[...,[0,2,1]]; cut=np.array([[any(h[0]-1e-6<=(us[j]+us[j+1])/2<=h[1] and h[2]-1e-6<=(ys[i]+ys[i+1])/2<=h[3] for h in holes) for j in range(len(us)-1)] for i in range(len(ys)-1)])
        return s.add(P,spec,L,y1-y0,U=np.array(us)/L,W=(y1-np.array(ys))/(y1-y0),cut=cut,smooth=False)
    def box(s,c,size,spec,yaw=0.,r=.004,sides='xXyYzZ',n=1,bulge=0.,rough=0.,tilt=(0,0),specs={}):
        """a box whose edges are round, its middle at c; yaw turns x toward -z"""
        c=np.array(c,float); H=np.array(size,float)/2; r=min(r,H.min()*.98); cy,sy=np.cos(yaw),np.sin(yaw); R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
        if tilt!=(0,0): cx,sx,cz,sz=np.cos(tilt[0]),np.sin(tilt[0]),np.cos(tilt[1]),np.sin(tilt[1]); R=R@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
        F={'Z':((1,0,0),(0,-1,0)),'z':((-1,0,0),(0,-1,0)),'X':((0,0,-1),(0,-1,0)),'x':((0,0,1),(0,-1,0)),'Y':((1,0,0),(0,0,1)),'y':((1,0,0),(0,0,-1))}
        ph=s.r.uniform(0,6.28,(3,3))
        def line(h): k=[h-r*(1-np.sin(t)) if 0 else h-r+r*np.tan(t) for t in ((0,np.pi/4) if r<.003 else (0,np.pi/8,np.pi/4))]; mid=np.linspace(-(h-r),h-r,n+1); return np.concatenate([-np.array(k[:0:-1]),mid,np.array(k[1:])]) if r>0 else np.linspace(-h,h,n+1)
        for f in sides:
            right,down=map(np.array,F[f]); nn=np.cross(down,right).astype(float); hu,hv,hn=abs(right)@H,abs(down)@H,abs(nn)@H; u,v=line(hu),line(hv); p=nn*hn+right*u[None,:,None]+down*v[:,None,None]
            q=np.clip(p,-(H-r),H-r); d=p-q; l=np.linalg.norm(d,axis=2,keepdims=True); p2=np.where(l>1e-9,q+d/np.maximum(l,1e-9)*r,p)
            if bulge: b=lambda x,h:np.cos(np.clip(x/h,-1,1)*np.pi/2); p2+=nn*bulge*(b(u,hu)[None,:,None]*b(v,hv)[:,None,None])
            if rough:
                for i in range(3): k=(i+1.3)*4.2; p2[...,i]+=rough*np.sin(p@np.roll([k,k*1.7,k*.6],i)+ph[i,0])
            sp=specs.get(f,spec); s.add(p2@R.T+c,sp,2*hu,2*hv,U=(u+hu)/(2*hu),W=(v+hv)/(2*hv))
    def lathe(s,prof,at,spec,n=20,turn=0,arc=(0,1),axis='y',**k):
        """prof: (r,y) from the top down, seen from outside"""
        prof=np.array(prof,float); a=np.linspace(arc[0],arc[1],int(n*(arc[1]-arc[0]))+1)*2*np.pi+turn; P=np.stack([prof[:,0:1]*np.sin(a),np.repeat(prof[:,1:2],len(a),1),prof[:,0:1]*np.cos(a)],2)
        if axis=='x': P=P[...,[1,0,2]]*[1,-1,1]
        if axis=='z': P=P[...,[0,2,1]]*[1,-1,1]
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]); return s.add(P+np.array(at,float),spec,max(prof[:,0])*2*np.pi*(arc[1]-arc[0]),L[-1],W=L/L[-1],**k)
    def tube(s,path,r,spec,n=8,cap=False,**k):
        path=np.array(path,float); t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12; up=np.array([0,1,0.]) if abs(t[0][1])<.9 else np.array([1.,0,0]); A=np.zeros_like(path); a=np.cross(up,t[0]); a/=np.linalg.norm(a)
        for i in range(len(path)): a=a-t[i]*(a@t[i]); a/=np.linalg.norm(a); A[i]=a
        B=np.cross(A,t); R=np.broadcast_to(np.asarray(r,float),len(path)); an=np.linspace(0,2*np.pi,n+1); P=path[:,None]+R[:,None,None]*(np.cos(an)[None,:,None]*A[:,None]+np.sin(an)[None,:,None]*B[:,None]); return s.add(P,spec,2*np.pi*R.max(),**k)
    def sheet(s,P,spec,two=0.,**k):
        """a thin thing with two sides"""
        P=np.array(P,float); s.add(P,spec,**k); n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-12; s.add((P-n*two)[:,::-1],spec,**k)
    # ---- pictures and packing
    def skin(s,q,w,h):
        sp=q['spec']; im,sc=mat(sp['m']); H,W=im.shape[:2]; u=(np.arange(w)+.5)/w; v=(np.arange(h)+.5)/h
        if sp['crop']: x0,y0,x1,y1=sp['crop']
        else: x0,y0,x1,y1=0,0,1,1
        if sp['fit']:
            U,W_=np.meshgrid(u,v); U=1-U if sp['flip'] else U; U,W_=(W_,1-U) if sp['rot'] else (U,W_); X=(x0+U*(x1-x0))*W-.5; Y=(y0+W_*(y1-y0))*H-.5
        else:
            U,W_=np.meshgrid(u*q['w'],v*q['h']); U,W_=(W_,U) if sp['rot'] else (U,W_); a_,b_=[(q['h'] if sp['rot'] else q['w'])/sp['zoom']*sc,(q['w'] if sp['rot'] else q['h'])/sp['zoom']*sc]; o_=[sp['off'][0]*sc,sp['off'][1]*sc]; o_=[x%(n-2-l) if l<n-4 else x for x,l,n in zip(o_,(a_,b_),(W,H))]; X=U/sp['zoom']*sc+o_[0]; Y=W_/sp['zoom']*sc+o_[1]; X=np.abs((X+W)%(2*W)-W); Y=np.abs((Y+H)%(2*H)-H); X=np.clip(X,.5,W-1.5); Y=np.clip(Y,.5,H-1.5)
        fx=max(W*(x1-x0)/w,H*(y1-y0)/h) if sp['fit'] else sc/sp['zoom']/(w/q['w'])
        if fx>1.5:                                           # the same picture is made smaller the same way again and again: once will do
            g=2**(round(np.log2(fx)*6)/6); k_=(sp['m'],round(g,3)); (SOFT.clear() if len(SOFT)>9 and k_ not in SOFT else None); im=SOFT[k_] if k_ in SOFT else SOFT.setdefault(k_,cv2.GaussianBlur(im,(0,0),g*.45))
        a=cv2.remap(im,X.astype('f'),Y.astype('f'),cv2.INTER_CUBIC if fx<1.5 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a=np.maximum(a,.002)
        if sp['soft']!=1: a=a**sp['soft']
        a=a*sp['base']*sp['tint']
        if sp['edge']:
            x=np.minimum(u,1-u)*q['w']; y=np.minimum(v,1-v)*q['h']; r=np.random.default_rng(q['seed']); d=np.minimum(x[None],y[:,None]); nz=cv2.resize(r.random((max(2,int(q['h']*60)),max(2,int(q['w']*60)))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); a*=(1+sp['edge']*np.exp(-(d/(sp['edge_w']*(.4+1.3*nz)))**2))[...,None]
        if sp['fn']: a=sp['fn'](a,u*q['w'],v*q['h'],np.random.default_rng(q['seed']))
        return np.clip(a,.001,.95 if sp['kind'] not in ('glow','stain') else 9)
    def pack(s,W=8192,res=1.,g=8):
        G=g
        for q in s.L:
            a,b=q['w'],q['h']
            if q['spec']['m'] in ('mahog','n_oak','n_desk','n_green') and q['spec']['fn'] is None and min(a,b)<.25 and max(a,b)>2*min(a,b): q['spec']=dict(q['spec'],rot=int(a>b))      # a narrow piece is cut along the grain
            k=q['spec']['res']*res; q['tw'],q['th']=[int(np.clip(np.ceil(q[a]*k/4)*4,8,W-2*g)) for a in 'wh']; q['turn']=False
        o=sorted(range(len(s.L)),key=lambda i:-s.L[i]['th']); x=y=row=0
        for i in o:
            q=s.L[i]; g=q['g']=4 if W>8192 and min(q['tw'],q['th'])<72 else G      # a wide set is mostly small things: they keep a smaller margin
            if x+q['tw']+2*g>W: y+=row; x=row=0
            q['x'],q['y']=x+g,y+g; x+=q['tw']+2*g; row=max(row,q['th']+2*g)
        s.high=y+row; return s.high
    def feel(s):
        """of each corner: the way it faces (as two numbers), how much it shines, how dull"""
        out=[]
        for q in s.L:
            P=q['P']; du,dv=np.gradient(P,axis=1) if P.shape[1]>1 else P*0,np.gradient(P,axis=0) if P.shape[0]>1 else P*0; n=np.cross(dv,du); l=np.linalg.norm(n,axis=2,keepdims=True); bad=l[...,0]<1e-12; n=n/np.maximum(l,1e-12)
            if q.get('N') is not None: n=q['N'][None].copy(); bad=np.zeros(n.shape[:2],bool)
            if bad.any() and not bad.all():
                m=n[~bad].mean(0); m/=np.linalg.norm(m)+1e-9
                for i in np.argwhere(bad): r=n[min(i[0]+1,P.shape[0]-1),i[1]]; r2=n[max(i[0]-1,0),i[1]]; n[tuple(i)]=r if np.linalg.norm(r)>.5 else r2 if np.linalg.norm(r2)>.5 else m
            o=n[...,:2]/np.maximum(np.abs(n).sum(2,keepdims=True),1e-9); f=n[...,2:]<0; sg=np.where(o<0,-1.,1.); o=np.where(f,(1-np.abs(o[...,::-1]))*sg,o); sp=q['spec']; g=np.full((*P.shape[:2],2),[min(1,(sp['gloss']/16)**.5),sp['dull']]); out.append(np.round(np.clip(np.concatenate([o*.5+.5,g],2),0,1)*255).astype(np.uint8).reshape(-1,4))
        return np.concatenate(out)
    def mesh(s,W,H):
        Ps,Us,Fs,Ks,Ns=[],[],[],[],[]; n=0
        for i,q in enumerate(s.L):
            if q.get('F') is not None: uv=q['uv']; Ps.append(q['P'][0]); Us.append(np.stack([(q['x']+uv[:,0]*q['tw'])/W,(q['y']+uv[:,1]*q['th'])/H],1)); Fs.append(q['F']+n); Ks.append(np.full(len(q['F']),i)); n+=len(q['P'][0]); continue
            P=q['P']; a,b=P.shape[:2]; U,W_=np.meshgrid(q['U'],q['W']); uv=np.stack([(q['x']+U*q['tw'])/W,(q['y']+W_*q['th'])/H],2); I=np.arange(a*b).reshape(a,b)+n
            f=np.stack([np.stack([I[1:,:-1],I[1:,1:],I[:-1,1:]],2),np.stack([I[1:,:-1],I[:-1,1:],I[:-1,:-1]],2)],2)
            if q['cut'] is not None: f=f[~q['cut']]
            f=f.reshape(-1,3); p=P.reshape(-1,3)[f-n]; ok=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-12; f=f[ok]; Ps.append(P.reshape(-1,3)); Us.append(uv.reshape(-1,2)); Fs.append(f); Ks.append(np.full(len(f),i)); n+=a*b
        return np.concatenate(Ps),np.concatenate(Us),np.concatenate(Fs),np.concatenate(Ks)
