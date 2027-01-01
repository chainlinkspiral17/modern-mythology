"""what Dante's office is made of, out of his nine painted angles of it"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import sys,os,json; sys.path[:0]=[OFF,BUNG]
import numpy as np,cv2,mats
from g3 import *
from mats import even,quilt,tame
def poly(shape,pts): m=np.zeros(shape[:2],np.uint8); cv2.fillPoly(m,[np.array(p,np.int32) for p in pts],1); return m>0
def shr(m,n=7): return cv2.erode(m.astype(np.uint8),np.ones((n,n)))>0
def left_bank(src,out):
    """the quay comes toward the boat on the left: the picture's own left part again, as much bigger as it is nearer, and no mirror. The line of its edge goes straight on, so what is k times as big
    has to begin where that line has come k times nearer to the horizon. Writes river_w.png (the picture, its first bit laid over) and river_l.png (what lies left of it)"""
    a=cv2.imread(src).astype(np.float32); h,w=a.shape[:2]; y0=.497*h; W=int(w*.39); k=2.15; D=.6527*h-y0; s=.243; N=170; x0=D/s*(1-1/k)-W/k
    X,Y=np.meshgrid(np.arange(W+N,dtype=np.float32),np.arange(h,dtype=np.float32)); b=cv2.remap(a,x0+X/k,y0+(Y-y0)/k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); b=np.clip(b*1.5-cv2.GaussianBlur(b,(0,0),2.)*.5,0,255)
    m=np.concatenate([a[:,1:W+1][:,::-1],a[:,:N]],1); sky=np.clip((.30*h-Y)/(.12*h),0,1)[...,None]; b=b*(1-sky)+m*sky
    t=np.clip((X-W)/N,0,1)[...,None]; t=t*t*(3-2*t); b=b*(1-t)+m*t; c=a.copy(); c[:,:N]=b[:,W:]
    cv2.imwrite(out+'/river_l.png',np.clip(b[:,:W],0,255).astype(np.uint8)); cv2.imwrite(out+'/river_w.png',np.clip(c,0,255).astype(np.uint8)); return np.hstack([b[:,:W],c])
def right_bank(src,wide,out):
    """the right end of the river: the oaks with their moss and the one tug of Andy's river painting (src), the window's bars taken out, and the bank going on to the right, no mirror.
    Writes river_w.png (the picture) and river_r.png (what lies right of it)"""
    from mats import quilt
    A=cv2.imread(src).astype(np.float32); c=cv2.imread(wide).astype(np.float32); h,w=c.shape[:2]; W=int(w*.39); rng=np.random.default_rng(5); X0=1470; N=w-X0+W; ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    Y,X=np.meshgrid(np.arange(h,dtype=np.float32),np.arange(X0,X0+N,dtype=np.float32),indexing='ij')
    k=ss(0,12,np.arange(140,dtype='f'))*ss(0,12,139-np.arange(140,dtype='f')); k=(k[None]*ss(440,490,np.arange(h,dtype='f'))[:,None])[...,None]; c[:,1338:1478]=c[:,1338:1478]*(1-k)+c[:,1192:1332]*k      # where a bar stood before the far shore
    sky=np.tile(cv2.GaussianBlur(c[:,1180:1360],(0,0),9).mean(1,keepdims=True),(1,N,1)); sky[330:]=sky[330]                          # the air, without its trees
    # the moss goes on: patches of it
    m=np.zeros((h,w),bool); cn=np.interp(np.arange(w),[1625,1640,1690,1710,1780,1800,1820,1850,1875,1935],[345,332,310,292,290,255,240,238,222,215]); m[:326,1700:1922]=(np.arange(326)[:,None]>cn[None,1700:1922]+14); m[424:560,1600:1640]=1; m[424:520,1640:1922]=1; m[424:600,1700:1770]=0; m[500:,1640:1870]=0
    q=quilt([(A,m)],N,520,74,22,260,7)[:520]; T=sky.copy(); wl=652+5*np.sin(np.arange(N)*.013)+3*np.sin(np.arange(N)*.041+1)
    top=196-26*np.sin(np.arange(N)*.0115+.6)-16*np.sin(np.arange(N)*.037)+np.repeat(rng.normal(0,9,N//9+1),9)[:N]; top=cv2.GaussianBlur(top.reshape(1,-1).astype('f'),(0,0),2.2)[0]
    moss=np.zeros_like(T); moss[140:660]=q; tone=(1-.62*ss(470,640,Y))*(.80+.20*ss(200,420,Y)); tone*=.86+.22*np.sin(X*.021+1.3)*np.sin(X*.0067); a=ss(-7,7,Y-top[None]); T=T*(1-a[...,None])+moss*(tone*(1-.30*ss(1930,2060,X)))[...,None]*a[...,None]
    # the water: theirs, dark under the trees, what stands over it hanging down in it
    mw=np.zeros((h,w),bool); mw[640:850,900:1160]=1; wa=quilt([(c,mw)],N,h-560,90,30,220,9)[:h-560]; water=np.zeros_like(T); gn=c[690:850,1380:1460].mean((0,1))/wa[130:290].mean((0,1)); mx=ss(0,420,np.arange(N,dtype='f'))[None,:,None]; water[560:]=wa*(gn*(1-mx)+.78*gn*mx)
    rows=np.clip((2*650-np.arange(h)*1.).astype(int),0,h-1); rf=cv2.GaussianBlur(cv2.GaussianBlur(T[rows],(0,0),sigmaX=2,sigmaY=14),(0,0),1); jit=(3*np.sin(Y*.9+2*np.sin(X*.05))).astype(np.float32); rf=cv2.remap(rf,X-X0+jit,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    water=water*.75+rf*.30*(1-ss(650,900,Y))[...,None]; b=ss(-1.5,1.5,Y-wl[None])[...,None]; T=T*(1-b)+water*b
    # posts at the water's edge, and a lamp here and there with its light in the water
    def lay(x0,x1,y0,y1,to,dy,k,soft,add=False):
        p=A[y0:y1,x0:x1]; p=cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); ph,pw=p.shape[:2]; yy,xx=np.mgrid[:ph,:pw]; e=np.minimum(np.minimum(xx,pw-1-xx),np.minimum(yy,ph-1-yy)); a_=ss(0,soft,e.astype('f'))[...,None]; x=to-X0; s=T[dy:dy+ph,x:x+pw]; p,a_=p[:s.shape[0],:s.shape[1]],a_[:s.shape[0],:s.shape[1]]; s[:]=np.maximum(s,p*a_) if add else s*(1-a_)+p*a_
    for to,k in ((1985,1.15),(2305,1.25),(2640,1.1)): lay(1866,1922,556,690,to,int(652-(650-556)*k),k,9)
    for to,k in ((2092,1.1),(2196,.9),(2455,1.2),(2760,1.)): lay(1868,1894,560,690,to,int(652-(650-560)*k),k,7)
    for to,k in ((2140,1.1),(2530,1.3)): lay(1644,1677,540,584,to,int(622-44*k),k,10,True); lay(1642,1682,616,692,to-4,662,k,12,True)
    # and over its left part the painting itself
    P=A[:,X0:X0+460].copy(); g=np.zeros((h,460),np.float32); g[212:326,18:452]=1; g[428:694,10:450]=1; g=np.clip(cv2.GaussianBlur(cv2.erode(g,np.ones((9,9))),(0,0),4),0,1)
    lo=np.interp(np.arange(X0,X0+460),[1470,1515,1542,1575,1600],[495,470,450,430,412]); yy=np.arange(h)[:,None]; can=np.where(yy<345,ss(-3,4,yy-cn[None,X0:X0+460]-9),ss(-4,4,yy-lo[None])); can[:,:155]=np.where(yy<345,0,can[:,:155]); g=g*can          # the air is ours: theirs has the drops on the glass in it
    s=np.zeros((h,460,3),np.float32); M=np.float32([[1,0,38],[0,1,-98]]); s=cv2.warpAffine(P,M,(460,h)); gap=np.zeros((h,460),np.float32); gap[330:432,44:450]=1; gap=np.clip(cv2.GaussianBlur(gap,(0,0),5),0,1)*ss(-5,5,np.arange(460)[None]+X0-np.interp(np.arange(h),[330,432],[1650,1598])[:,None])     # where the bar was: the leaves from just below it
    gap*=1-ss(0,8,18-np.abs(np.arange(460)[None]+X0-1831))*ss(0,8,36-np.abs(np.arange(h)[:,None]-406))          # not the tip of the tug's mast again
    L=T[:,:460]; outl=np.interp(np.arange(h),[200,345,418,480,540,573],[1700,1622,1594,1560,1510,1470]); inn=ss(-14,14,np.arange(460)[None]+X0-outl[:,None]); air=sky[:,:460]; far=c[:,X0:X0+460]; base=np.where((Y[:,:460]<575)[...,None],air*(1-inn[...,None])+L*inn[...,None],L)
    f=ss(690,760,Y[:,:460]); base=base*(1-gap[...,None])+s*gap[...,None]; r=base*(1-g[...,None])+P*g[...,None]; T[:,:460]=r
    t=ss(0,40,np.arange(N,dtype='f'))[None,:,None]; old=np.zeros_like(T); old[:,:w-X0]=c[:,X0:]; T[:,:w-X0]=old[:,:w-X0]*(1-t[:,:w-X0])+T[:,:w-X0]*t[:,:w-X0]
    T=np.clip(T+rng.normal(0,1.2,(h,N,1)),0,255); c[:,X0:]=T[:,:w-X0]; cv2.imwrite(out+'/river_w.png',c.round().astype(np.uint8)); cv2.imwrite(out+'/river_r.png',T[:,w-X0:].round().astype(np.uint8)); return np.hstack([c,T[:,w-X0:]])
def go(which):
    if 'carpet' in which:
        S=300; r=RM['high']; k=S/160*1.092*1.
        a,m=plane('high',1,r['yF'],r['xW'],r['xE'],r['zN'],r['zS'],S); q=lambda P:[[int(x*k),int(y*k)] for x,y in P]
        f=m&poly(a.shape,[q([(150,300),(240,345),(320,410),(415,425),(395,470),(470,545),(540,512),(500,440),(625,440),(640,290),(820,300),(822,440),(560,622),(300,640),(145,620)])]); e=tame(even(a,55,.95,f,wb=.55),.95,None,hi=2.2); f=shr(f)
        r2=RM['side']; b,m2=plane('side',1,r2['yF'],r2['xW'],r2['xE'],r2['zN'],r2['zS'],S); g=m2&poly(b.shape,[q([(1340-1093+3,300),(1770-1093,300),(1770-1093,485),(1325-1093,490)])]); e2=tame(even(b,55,.95,g,wb=.55),.95,None,hi=2.2); g=shr(g); print('field',f.mean(),g.mean())
        fm=np.concatenate([e[f],e2[g]]).mean(0); F=quilt([(e,f),(e2*(e[f].mean(0)/e2[g].mean(0)),g)],int(5.9*S),int(5.2*S),150,46,300,4)
        x0,x1=int(37*k),int(140*k); y0,y1=int(268*k),int(585*k); bm=np.zeros(a.shape[:2],bool); bm[y0:y1,x0:x1]=True; st=even(a,60,.95,bm,wb=.55)[y0:y1,x0:x1]; st=st/st.mean((0,1))*e[f].mean(0)*.95
        for i in range(st.shape[0]): pass
        L,K=st.shape[:2]; print('border',st.shape)
        def run(n,off=0):
            o=40; out=st.copy(); i=1
            while out.shape[0]<n+off:
                s=st if i%2==0 else st[::-1]; t=np.linspace(0,1,o)[:,None,None]; out=np.concatenate([out[:-o],out[-o:]*(1-t)+s[:o]*t,s[o:]]); i+=1
            return out[off:off+n]
        H_,W_=F.shape[:2]; yy,xx=np.mgrid[:H_,:W_]; dx=np.minimum(xx,W_-1-xx); dy=np.minimum(yy,H_-1-yy); X=np.zeros_like(F); Y=np.zeros_like(F); v=run(H_); u=run(W_,200).transpose(1,0,2); X[:,:K]=v; X[:,-K:]=v[::-1,::-1]; Y[:K]=u; Y[-K:]=u[::-1,::-1]
        T_=np.where(((dx<K)&(dx<=dy))[...,None],X,np.where(((dy<K)&(dy<dx))[...,None],Y,F)); mats.save('o_carpet',T_,0,k=95,frac=True)
    if 'wall' in which:
        S=320; r=RM['high']; a,_=plane('high',0,r['xW'],2.6,r['zN'],r['yC'],r['yF'],S); r2=RM['side']; b,_=plane('side',0,r2['xE'],r2['zN'],r2['zS'],r2['yC'],r2['yF'],S); H_=a.shape[0]
        def rr(im,y0,y1,x0,x1): return im[int(y0*im.shape[0]):int(y1*im.shape[0]),int(x0*im.shape[1]):int(x1*im.shape[1])]
        P=[rr(a,.05,.55,.42,.54),rr(a,.06,.23,.29,.47),rr(a,.05,.50,.69,.77),rr(a,.05,.48,.835,.97),rr(b,.08,.44,.345,.575),rr(b,.08,.60,.59,.80)]; q=[]
        for p in P: e=even(p,16,1.,wb=.75); e=tame(e/e.mean((0,1))*np.array([.36,.80,1.84]),.62,(.36,.80,1.84),.85,hi=1.4); q.append(e); print(p.shape)
        q=[.88*e.mean(-1,keepdims=True)*(np.array([.36,.80,1.84])/1.0)+.12*e for e in q]
        w=quilt([(e,np.ones(e.shape[:2],bool)) for e in q]+[(e[:,::-1],np.ones(e.shape[:2],bool)) for e in q],1000,1000,140,60,300,5); mats.save('o_wall',w,S)
    if 'leather' in which:
        p=quad('across',[[1108,500],[1196,498],[1206,690],[1110,705]],240,540); e=even(p,14,1.,wb=.5); e=tame(e/e.mean((0,1))*np.array([.50,.52,1.98]),.7,(.5,.52,1.98),.75,hi=1.45); mats.save('o_hide',quilt([(e,np.ones(e.shape[:2],bool)),(e[:,::-1],np.ones(e.shape[:2],bool))],700,700,130,50,300,6),620)
        p=quad('across',[[1010,775],[1250,725],[1290,820],[1120,880]],420,300); p2=quad('desk',[[880,880],[1080,870],[1120,1040],[840,1030]],420,360); q=[]
        for x in (p,p2): e=even(x,34,.95,wb=.5); q.append(tame(e/e.mean((0,1))*np.array([.62,.98,1.40]),.7,None,hi=1.6))
        mats.save('o_desk',quilt([(e,np.ones(e.shape[:2],bool)) for e in q]+[(e[:,::-1],np.ones(e.shape[:2],bool)) for e in q],900,600,120,44,300,7),560)
    if 'fit' in which:
        for n,k,pts,w,h,mix in (('portrait','desk',[[1636,302],[1738,300],[1737,470],[1637,474]],520,860,.35),('paper','desk',[[667,862],[862,866],[792,968],[556,955]],760,620,.8),('box','high',[[525,337],[555,336],[556,386],[526,388]],160,250,.5),('clock','desk',[[262,275],[372,275],[372,396],[262,396]],420,460,.35),('gilt','desk',[[640,1066],[1200,1068],[1200,1082],[640,1080]],700,20,.6)):
            p=quad(k,pts,w,h); e=even(p,w*.4,mix,wb=.55); mats.save('o_'+n,e/np.percentile(e,96)*1.3,0,k=150,frac=True)
    if 'river' in which:
        import glob
        p=cv2.imread(glob.glob('lay/river_1494009*')[0]).astype('f'); h,w=p.shape[:2]; hy=int(.515*h)      # the far shore
        q=p.copy(); x0=1610; n=w-x0; ys=slice(int(.60*h),h); q[ys,x0:]=p[ys,x0-n:x0][:,::-1]; m=np.zeros((h,w),'f'); m[int(.60*h):,x0:]=1; m[int(.665*h):,1330-60:1420]=0; m=cv2.GaussianBlur(m,(0,0),9)[...,None]; p=p*(1-m)+q*m
        cv2.imwrite('/tmp/rv0.jpg',np.clip((p/255)**.6*255,0,255))
        t0=p[int(.30*h):int(.56*h),1600:1770][:,::-1].copy(); s=cv2.GaussianBlur(cv2.medianBlur(p.astype(np.uint8),31).astype('f'),(0,0),14); s=s*.25+.75*cv2.GaussianBlur(s,(0,0),sigmaX=150,sigmaY=26); wr=p[int(.56*h):,1600:1770][:,::-1].copy(); a0=1862; n0=w-a0; mm=np.clip((np.arange(n0)/24.),0,1)[None,:,None]; tt=np.concatenate([t0,t0[:,::-1]],1)[:,:n0]; p[int(.30*h):int(.56*h),a0:]=p[int(.30*h):int(.56*h),a0:]*(1-mm)+tt*mm; ww=np.concatenate([p[int(.56*h):,1500:1600][:,::-1]]*3,1)[:,:n0]; p[int(.56*h):,a0:]=p[int(.56*h):,a0:]*(1-mm)+ww*mm; yy=np.arange(h)[:,None]; xx=np.arange(w)[None]; top=np.interp(np.arange(w),[0,60,110,150,190,260,330,420,480,520,560,640,700,960,1000,1300,1400,1480,1580,1660,1780,1860,2048],[.30,.305,.325,.325,.325,.35,.335,.355,.36,.35,.35,.40,.41,.38,.38,.41,.405,.395,.325,.275,.225,.225,.225])*h; k=np.clip((top[None]-yy)/16+.5,0,1)[...,None]; p=p*(1-k)+s*k
        g=np.random.default_rng(2).normal(0,1.2,(h,w,1)); p=np.clip(p+g,0,255); cv2.imwrite('tex/river.png',p); left_bank('tex/river.png','tex'); right_bank('in/river.png','tex/river_w.png','tex'); cv2.imwrite('/tmp/rv.jpg',np.clip((p/255)**.6*255,0,255))
    M=json.load(open(mats.OUT+'meta.json')); M.update(mats.META); json.dump(M,open(mats.OUT+'meta.json','w'),indent=1)
if __name__=='__main__': go(sys.argv[1:] or ['carpet','wall','leather','fit','river'])
