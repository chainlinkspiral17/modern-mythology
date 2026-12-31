"""materials out of the author's paintings of the bungalow: each a picture with the painted light taken out, so many pixels a metre (S)"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import sys,os,json,numpy as np,cv2
from rect import *
OUT=BUNG+'/tex/'; R=np.random.default_rng(3); META={}
LIGHT=np.array([.30,.60,1.0])             # what the evening does to blue, green and red in his paintings
def even(im,r,mix=1.,m=None,wb=1.):
    """the slow light of the painting taken out, its colour left in; the mean is 1"""
    m=np.ones(im.shape[:2],'f') if m is None else m.astype('f'); im=im.astype('f').copy(); L=im@np.array([.1,.45,.45],'f')+2.
    C=cv2.GaussianBlur(im*m[...,None],(0,0),1.6)/(cv2.GaussianBlur(L*m,(0,0),1.6)[...,None]+1e-3); im=C*L[...,None]*.75+im*.25          # colour a little softer than drawing
    b=cv2.GaussianBlur(L*m,(0,0),r)/(cv2.GaussianBlur(m,(0,0),r)+1e-4); f=1/np.maximum(b,4.)**mix; q=im*f[...,None]/(LIGHT**wb); k=(q.mean(-1)*m).sum()/m.sum(); return np.clip(q/k,0,3.2)
def tame(q,g=.7,hue=None,mix=.5,hi=1.9):
    """less contrast; and toward one hue (blue, green, red; mean 1)"""
    L=np.maximum(q.mean(-1,keepdims=True),.02); q=q/L*np.minimum(L**g,hi); m=q.mean((0,1)); q=q/m.mean()
    if hue is not None: h=np.array(hue,'f'); h/=h.mean(); m=q.mean((0,1)); q=q*(1-mix+mix*h/m)*1.; q=(1-mix*.5)*q+mix*.5*q.mean(-1,keepdims=True)*h
    return q
def quilt(srcs,w,h,p=128,o=36,tries=260,seed=1,wrap=False):
    rng=np.random.default_rng(seed); out=np.zeros((h+p,w+p,3),'f'); have=np.zeros((h+p,w+p),bool); st=p-o; K=[]; used=[]
    for im,m in srcs:
        e=cv2.erode(cv2.copyMakeBorder(m.astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT,value=0),np.ones((p,p),np.uint8),anchor=(0,0))[1:-1,1:-1]; e[im.shape[0]-p+1:]=0; e[:,im.shape[1]-p+1:]=0; ys,xs=np.nonzero(e); K.append((im.astype('f'),ys,xs)); used.append(np.zeros(len(ys)))
    tot=np.array([len(k[1]) for k in K],float); assert tot.sum()>0,'no whole patch'; pr=tot**.5/ (tot**.5).sum()
    for y in range(0,h,st):
        for x in range(0,w,st):
            T=out[y:y+p,x:x+p]; H_=have[y:y+p,x:x+p]; best=(1e18,None,0,0)
            for _ in range(tries if H_.any() else 1):
                k=rng.choice(len(K),p=pr); i=rng.integers(len(K[k][1])); q=K[k][0][K[k][1][i]:K[k][1][i]+p,K[k][2][i]:K[k][2][i]+p]; pen=used[k][i]
                d=(((q[::3,::3]-T[::3,::3])**2).sum(-1)[H_[::3,::3]].mean()+.02)*(1+pen)*rng.uniform(.75,1.35) if H_.any() else 0
                if d<best[0]: best=(d,q,k,i)
            q=best[1]; kk,ii=best[2:]; used[kk]+=1.6*np.exp(-((K[kk][1]-K[kk][1][ii])**2+(K[kk][2]-K[kk][2][ii])**2)/(2*(p*.45)**2)); A=np.ones((p,p),'f'); e=((q-T)**2).sum(-1)
            def cutv(e):
                c=e[:,:o].copy()
                for r in range(1,p): l=np.pad(c[r-1],1,constant_values=1e18); c[r]+=np.minimum(np.minimum(l[:-2],l[1:-1]),l[2:])
                j=int(c[-1].argmin()); s=np.zeros(p,int); s[-1]=j
                for r in range(p-2,-1,-1): a=max(j-1,0); j=a+int(c[r,a:j+2].argmin()); s[r]=j
                return s
            if x>0: s=cutv(e); A*=np.clip((np.arange(p)[None]-s[:,None])/2.5+.5,0,1)
            if y>0: s=cutv(e.T); A*=np.clip((np.arange(p)[:,None]-s[None])/2.5+.5,0,1)
            A=np.where(H_,A,1.)[...,None]; out[y:y+p,x:x+p]=q*A+T*(1-A); have[y:y+p,x:x+p]=True
    return out[:h,:w]
def save(n,im,S,k=128.,frac=False):
    cv2.imwrite(OUT+n+'.png',np.clip(im*k,0,255).astype(np.uint8)); META[n]=dict(S=S,k=k,frac=frac,mean=[float(v) for v in im.reshape(-1,3).mean(0)][::-1]); print(n,im.shape,np.round(META[n]['mean'],2),flush=True)
def whole(im): return np.ones(im.shape[:2],bool)
def go(which):
    if 'plaster' in which:
        S=512; q=[]
        for k,ax,at,u0,u1,v0,v1 in ((2,2,-.1,.50,.10,.15,.93),(4,0,1.45,-.86,-.45,.2,1.27),(7,0,1.55,-2.84,-2.35,1.87,2.5),(5,0,4.9,-1.9,-1.36,2.15,2.55),(5,0,4.9,-1.9,-1.68,.35,.75),(0,2,-2.95,-.31,-.01,2.06,2.5),(0,2,-2.95,-.31,-.02,.9,1.18)):
            a,m=plane(k,ax,at,u0,u1,v0,v1,S); m=cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0
            if k==5 and at==1.45: X=np.linspace(u0,u1,a.shape[1])[None]; Y=np.linspace(v1,v0,a.shape[0])[:,None]; m&=(X<-.79+(1.78-Y)*0.0+np.where(Y<1.25,.0+(1.25-Y)*.26,0))&~((X<-.86)&(Y>1.2)&(Y<1.5))
            e_=even(a,45,.9,m,wb=.8); mm=(e_*m[...,None]).sum((0,1))/m.sum(); q.append((tame(e_/mm*(.45*mm+.55*np.array([.86,1.0,1.14])),.8,None,hi=1.5),m))
        w=[]
        for x,m in q: w.append((x,m)); w.append((x[:,::-1].copy(),m[:,::-1].copy()))
        q=w
        save('plaster',quilt(q,3072,1408,150,44,220),S)
    if 'floor' in which:
        S=480; pcs=[]
        for k,u0,u1,v0,v1 in ((3,-.90,-.12,-.48,-.15),(7,1.5,2.28,-1.77,-1.58),(7,1.5,2.0,-1.77,-1.44),(5,2.5,3.3,-1.81,-1.67)):
            a,m=plane(k,1,0.,u0,u1,v0,v1,S); q=even(a,20,1.,wb=.75)[4:-4,4:-4]; q=q/q.mean((0,1))*np.array([.62,.93,1.35]); pcs.append(tame(q,.62,(.62,.93,1.35),.7,1.6))
        w,h=int(4.2*S),int(3.0*S); pw=int(.0835*S); fl=np.zeros((h,w,3),'f')
        for j in range(h//pw+1):
            x=-int(R.integers(0,900)); y=j*pw
            while x<w:
                L=int(R.uniform(.7,2.3)*S); t=R.normal(1,.13)*np.array([1,1,1])*(1+R.normal(0,.03,3)); strip=[]
                while sum(s.shape[1] for s in strip)<L:
                    s=pcs[R.integers(len(pcs))]; 
                    if s.shape[0]<pw+2: s=cv2.resize(s,(s.shape[1],pw+4))
                    a=R.integers(0,s.shape[0]-pw); s=s[a:a+pw]; s=s[::R.choice([1,-1]),::R.choice([1,-1])]
                    if strip: c=24; b=strip[-1]; r=np.linspace(0,1,c)[None,:,None]; strip[-1]=b[:,:-c]; strip.append(b[:,-c:]*(1-r)+s[:,:c]*r); strip.append(s[:,c:])
                    else: strip.append(s)
                s=np.concatenate(strip,1)[:,:L]*t; s[:2]*=.38; s[2:3]*=.7; s[-2:]*=.6; s[:,:2]*=.42; s[:,-2:]*=.5
                for ex in (7,L-9):      # nails
                    for ey in (int(pw*.28),int(pw*.72)): cv2.circle(sb:=np.ascontiguousarray(s),(ex,ey),2,(.35,.33,.32),-1,cv2.LINE_AA); s=sb
                a,b=max(x,0),min(x+L,w); hh=min(pw,h-y)
                if b>a and hh>0: fl[y:y+hh,a:b]=s[:hh,a-x:b-x]
                x+=L
        save('floor',fl,S)
    if 'rug' in which:
        S=480; a,m=plane(3,1,0.,-1.06,.30,-1.03,-.50,S); f=even(a,60,.9); fm=np.zeros(a.shape[:2],bool); fm[:int(.36*S),int(.12*S):int(1.0*S)]=True
        b,_=plane(4,1,0.,.75,1.37,-1.27,-.86,S); b=even(b,70,.8,wb=.6); b=b/b.mean((0,1))*np.array([.8,.92,1.28]); gm=np.zeros(b.shape[:2],bool); gm[int(.13*S):,:int(.36*S)]=True; f=f/f.mean((0,1))*b[gm].mean(0)
        st=b[int(.02*S):,int(.30*S):int(.585*S)]          # the border, inside to outside, .285 m
        def rug(n,w,h,seed,tint=(1,1,1)):
            W_,H_2=int(w*S),int(h*S); T=quilt([(f,fm),(b,gm)],W_,H_2,110,34,260,seed); k=st.shape[1]; L=st.shape[0]
            def run(l): r=np.concatenate([st if i%2==0 else st[::-1] for i in range(l//L+1)],0)[:l]; return r
            v=run(H_2); u=run(W_).transpose(1,0,2); yy,xx=np.mgrid[:H_2,:W_]; dx=np.minimum(xx,W_-1-xx); dy=np.minimum(yy,H_2-1-yy)
            X=np.zeros_like(T); X[:,-k:]=v; X[:,:k]=v[:,::-1]; Y=np.zeros_like(T); Y[-k:]=u; Y[:k]=u[::-1]
            T=np.where(((dx<k)&(dx<=dy))[...,None],X,np.where(((dy<k)&(dy<dx))[...,None],Y,T)); save(n,T*np.array(tint)[::-1],0,k=110,frac=True)
        rug('rug1',2.5,1.56,5); rug('rug2',1.54,1.05,8,(1.08,.92,.86)); rug('rug3',1.6,1.05,13,(.92,.98,1.06))
    if 'card' in which:
        a=quad(1,[[665,470],[905,455],[905,640],[665,640]],int(240*1.28),int(180*1.28)); b=quad(1,[[650,480],[820,470],[930,690],[700,650]],260,240); c=quad(0,[[1245,600],[1415,625],[1420,720],[1245,695]],218,130); d=quad(4,[[735,600],[810,680],[815,800],[730,720]],110,150)
        save('card',quilt([(even(a,60,.9),whole(a)),(even(b,60,.9),whole(b))],1024,1024,130,40,260,7),1100)
        t=np.ones((256,256,3),'f')*np.array([.42,.80,1.25]); g=cv2.GaussianBlur(R.normal(0,1,(256,256)).astype('f'),(0,0),.6,sigmaY=9); g/=g.std(); t*=(1+.10*g+.05*R.normal(0,1,(256,256)))[...,None]; save('tape',t,900)
    if 'wood' in which:
        a=quad(5,[[394,172],[449,186],[497,700],[434,700]],76,680); b=quad(5,[[362,150],[386,150],[452,570],[428,570]],34,560); q=[]
        for i in (a,b): q.append((tame(even(cv2.GaussianBlur(i,(0,0),.01,sigmaY=2.),9,1.),.55,(.55,.9,1.5),.8,1.5),whole(i)))
        big=[np.concatenate([x[0],x[0][:,::-1]]*(3 if x[0].shape[1]<40 else 2),1) for x in q]; q=quilt([(i,whole(i)) for i in big],512,2048,120,34,260,9); lg=cv2.GaussianBlur(q,(0,0),sigmaX=.8,sigmaY=26); g=cv2.GaussianBlur(R.normal(0,1,(2048,512)).astype('f'),(0,0),sigmaX=.55,sigmaY=22); g/=g.std(); g2=cv2.GaussianBlur(R.normal(0,1,(2048,512)).astype('f'),(0,0),sigmaX=2.6,sigmaY=60); g2/=g2.std()
        q=(lg*.72+q*.28)*(1+.085*g+.10*g2)[...,None]; save('wood',tame(q,.9,(.55,.9,1.5),1.4),1000)
        a=plane(4,2,-2.95,-.98,-.62,.25,1.0,500)[0]; cv2.imwrite('/tmp/door.jpg',show(a))
    if 'cloth' in which:
        a=quad(2,[[992,622],[1165,622],[1165,690],[1000,690]],222,88); b=quad(2,[[1000,572],[1140,574],[1140,600],[1000,600]],180,34); c=quad(0,[[492,648],[620,640],[622,684],[496,696]],170,66)
        srcs=[(tame(even(cv2.resize(i,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC),24,1.),.62,(.55,.86,1.45),.5,1.6),None) for i in (c,quad(0,[[470,596],[628,584],[628,622],[470,628]],210,46))]; save("brocade",quilt([(i,whole(i)) for i,_ in srcs],900,900,60,20,300,11),620)
        a=quad(1,[[492,455],[655,435],[640,745],[488,665]],420,640); save('kilim',tame(even(a,90,.8),.72,hi=1.9),0,frac=True)
        a=quad(0,[[420,430],[537,425],[562,546],[440,548]],440,460); save('throw',tame(even(a,90,.8),.72,hi=1.9),0,frac=True)
        a=quad(0,[[322,425],[372,420],[378,680],[330,690]],150,700); save('rolled',tame(even(a,60,.7),.7),0,frac=True)
        a=quad(0,[[575,365],[625,365],[625,540],[580,540]],140,480); save('shag',even(a,40,.8),0,frac=True)
        a=quad(7,[[150,80],[208,80],[240,520],[165,640]],180,700); save('lace',even(a,60,.6),0,frac=True)
    if 'things' in which:
        s=lambda x,y:[x/1.28,y/1.28+120]
        for n,p,w,h in (('boxred',[(75,690),(287,690),(292,912),(84,925)],280,300),('boxgrey',[(298,672),(505,672),(510,925),(318,925)],280,330),('spine1',[(290,137),(345,137),(345,318),(290,318)],70,240),('spine2',[(357,140),(410,140),(400,318),(357,318)],66,240),('spine3',[(210,172),(243,172),(243,318),(212,318)],50,220),('spine4',[(378,498),(428,498),(405,612),(378,612)],50,180),('chest',[(135,535),(335,520),(335,612),(150,612)],260,120)):
            a=quad(5,[s(*q) for q in p],w,h); save(n,even(a,80,.35),0,frac=True)
        a=quad(6,[[845,745],[1130,800],[1000,890],[835,780]],10,10)
        a=quad(5,[[800,655],[935,650],[935,705],[795,712]],172,70); save('seat',even(cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),60,.6),0,frac=True)
    M=json.load(open(OUT+'meta.json')) if os.path.exists(OUT+'meta.json') else {}; M.update(META); json.dump(M,open(OUT+'meta.json','w'),indent=1)
if __name__=='__main__': go(sys.argv[1:] or ['plaster','floor','rug','card','wood','cloth','things'])
