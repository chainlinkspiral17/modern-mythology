"""cloths.py: the bungalow's rugs, upholstery, blanket, wood, cardboard and book backs, woven and drawn at the size they lie there (draft 1, 2027-01-01).

Andy: "The interiors are all super rough and unrealized." Until now each was a scrap cut out of a painting, a hand wide there and a metre wide here: a smear as soon as the camera came near. What the
paintings show is a red Persian rug, rust brocade with a leaf in it, a striped blanket, dark old wood; so that is what is made here, knot by knot, in the paintings' own colours.
  python3 cloths.py [NAME …]     writes SET_WORK/bung/tex/NAME.png and its line in meta.json (root of the colour over its mean brightness, 128 = 1)"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import json,cv2,numpy as np
T=BUNG+'/tex/'; pi=np.pi; lin=lambda c:(np.array(c,'f')/255.)**2.2
def noise(R,h,w,g,k=1.):
    gx=max(2,int(w/g)); gy=max(2,int(h/(g*k))); return cv2.resize(R.random((gy,gx)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)-.5
def rough(R,h,w,gs,k=1.): return sum(noise(R,h,w,g,k)*m for g,m in gs)
def put(n,a,S=0,frac=True,mean=None):
    """a: colour, linear. mean: what its mean colour is to be (None: as it is, made 1 bright)"""
    a=np.maximum(a.astype('f'),1e-4); m=a.mean((0,1)); a=a/(m@np.array([.3,.6,.1],'f'))
    if mean is not None: a=a/a.mean((0,1))*np.array(mean,'f')
    M=json.load(open(T+'meta.json')) if os.path.exists(T+'meta.json') else {}; M[n]=dict(S=S,k=128.,frac=frac,mean=[float(x) for x in a.mean((0,1))]); json.dump(M,open(T+'meta.json','w'),indent=1)
    cv2.imwrite(T+n+'.png',np.clip(np.sqrt(a)*128,0,255).astype(np.uint8)[...,::-1]); print(n,a.shape,'%.1f at most'%a.max(),flush=True)
# ---------------------------------------------------------------- what a weaver draws
class Loom:
    def __init__(s,w,h,ground,up=3): s.w,s.h,s.u=w,h,up; s.a=np.empty((h*up,w*up,3),'f'); s.a[:]=ground
    def poly(s,P,c): cv2.fillPoly(s.a,[np.round(np.array(P,float)*s.u*16).astype(np.int32)],[float(x) for x in c],cv2.LINE_8,4)
    def disc(s,x,y,r,c): cv2.circle(s.a,(int(x*s.u*16),int(y*s.u*16)),int(r*s.u*16),[float(v) for v in c],-1,cv2.LINE_8,4)
    def line(s,P,c,t=1.): cv2.polylines(s.a,[np.round(np.array(P,float)*s.u*16).astype(np.int32)],False,[float(x) for x in c],max(1,int(round(t*s.u))),cv2.LINE_8,4)
    def flower(s,x,y,r,cs,n=8,t=0.):
        a=np.linspace(0,2*pi,73); s.poly(np.stack([x+r*(.78+.22*np.cos(n*(a-t)))*np.cos(a),y+r*(.78+.22*np.cos(n*(a-t)))*np.sin(a)],1),cs[0]); s.poly(np.stack([x+r*.66*(.72+.28*np.cos(n*(a-t)))*np.cos(a),y+r*.66*(.72+.28*np.cos(n*(a-t)))*np.sin(a)],1),cs[1]); s.disc(x,y,r*.28,cs[2]); s.disc(x,y,r*.12,cs[0])
    def leaf(s,x,y,l,w,t,c,vein=None):
        k=np.linspace(0,1,17); b=w*np.sin(pi*k**.8)*(1-.25*k); d,n=np.array([np.cos(t),np.sin(t)]),np.array([-np.sin(t),np.cos(t)]); o=np.array([x,y]); bend=.18*l*np.sin(pi*k)[:,None]*n; L=o+d*l*k[:,None]+bend; s.poly(np.concatenate([L+n*b[:,None],(L-n*b[:,None])[::-1]]),c)
        if vein is not None: s.line(L[1:-3],vein,.5)
    def done(s,both=(1,1)):
        a=cv2.resize(s.a,(s.w,s.h),interpolation=cv2.INTER_AREA)
        if both[0]: a=np.concatenate([a,a[:,::-1]],1)
        if both[1]: a=np.concatenate([a,a[::-1]],0)
        return a
RED,WINE,NAVY,CREAM,GOLD,ROSE,BLUE,OLIVE,INK=[lin(c) for c in ((142,38,30),(92,20,24),(30,34,52),(214,190,150),(186,132,62),(190,92,70),(74,96,112),(92,92,54),(24,18,20))]
def knots(a,px,R,age=.5,pile=.16):
    """every knot a little loop: px pictures' points to a knot; worn where people walk"""
    h,w=a.shape[:2]; a=a*(1+.10*(R.random((h,w,1)).astype('f')-.5)*2); ab=np.repeat(1+.10*noise(R,h,1,1)[...,None]*2,w,1); a=a*ab; b=cv2.resize(a,(w*px,h*px),interpolation=cv2.INTER_NEAREST); b=cv2.GaussianBlur(b,(0,0),px*.28); y,x=np.mgrid[0:h*px,0:w*px].astype('f'); k=(1-pile)+pile*1.6*np.abs(np.sin(pi*(y+.5)/px))*(.75+.25*np.abs(np.sin(pi*(x+.5)/px))); b*=k[...,None]
    W_=rough(R,h*px,w*px,((700,1.),(260,.7),(90,.35))); worn=np.clip(W_*2*age,0,1)[...,None]; g=(b@np.array([.3,.6,.1],'f'))[...,None]; warp=lin((170,146,112))*(.55+.45*k[...,None]); b=b*(1-worn*.35)+warp*worn*.35; b=g*(.18*age)+b*(1-.18*age); return b*(1+.22*rough(R,h*px,w*px,((420,1.),(130,.5))))[...,None]
def border(L,o,t,ground,cs,step,kind):
    """a band t wide, o from the edge, round the quarter's top and left"""
    w,h=L.w,L.h; L.poly([(o,o),(w,o),(w,o+t),(o+t,o+t),(o+t,h),(o,h)],ground)
    L.line([(w,o),(o,o),(o,h)],INK,.8); L.line([(w,o+t),(o+t,o+t),(o+t,h)],INK,.8); c=o+t/2
    def each(f):
        n=max(1,round((w-c)/step)); s=(w-c)/n
        for i in range(1,n+1): f(w-(i-.5)*s if i<n+1 else c,c,0,i)
        n=max(1,round((h-c)/step)); s=(h-c)/n
        for i in range(1,n+1): f(c,h-(i-.5)*s,1,i)
    if kind=='dots': each(lambda x,y,v,i:L.disc(x,y,t*.26,cs[i%len(cs)]))
    if kind=='saw': each(lambda x,y,v,i:L.poly([(x-step/2,y+t*.4),(x,y-t*.4),(x+step/2,y+t*.4)] if not v else [(x+t*.4,y-step/2),(x-t*.4,y),(x+t*.4,y+step/2)],cs[i%len(cs)]))
    if kind=='vine':
        u=np.linspace(0,w-c,400); L.line(np.stack([w-u,c+t*.22*np.sin(u*pi/step)],1),cs[3],1.3); u=np.linspace(0,h-c,300); L.line(np.stack([c+t*.22*np.sin(u*pi/step),h-u],1),cs[3],1.3)
        def f(x,y,v,i):
            s=1 if i%2 else -1; d=(0,t*.10*s) if not v else (t*.10*s,0); L.flower(x+d[0],y+d[1],t*.30,(cs[i%2],cs[2],cs[(i+1)%2]),8); 
            for q in (-1,1): a=(pi/2*s+q*.9) if not v else (q*.9 if s>0 else pi+q*.9); L.leaf(x+d[0]+np.cos(a)*t*.26,y+d[1]+np.sin(a)*t*.26,t*.34,t*.08,a,cs[3])
        each(f)
def rug(n,w,h,seed,field,main,knot=.0026,px=3):
    """w by h metres, the long way across"""
    R=np.random.default_rng(seed); W,H=int(w/knot/2),int(h/knot/2); L=Loom(W,H,field); B=min(W,H)*.34
    for j in range(-1,40):          # the ground: sprays in rows, each other row between
        for i in range(-1,60):
            x,y=i*17+(j%2)*8.5,j*14+6; c=[ROSE,GOLD,CREAM,BLUE][(i*3+j*5)%4]; L.leaf(x,y+5,9,1.9,-pi/2+.5*(-1)**i,OLIVE if field is not OLIVE else NAVY); L.leaf(x,y+5,7,1.6,-pi/2-.9*(-1)**i,OLIVE); L.flower(x,y-3,3.9,(c,WINE if c is not GOLD else RED,CREAM),6,.3*i)
    for k,c in ((1.,INK),(.975,GOLD),(.93,INK),(.905,main),(.60,INK),(.58,CREAM),(.55,INK),(.53,RED)):      # the medallion, half of it each way, its edge in lobes
        a=np.linspace(0,2*pi,241); rr=k*(1+.07*np.abs(np.cos(a*8)))*.94; L.poly(np.stack([W+W*.50*rr*np.cos(a),H+H*.56*rr*np.sin(a)],1),c)
    for i in range(9): a=-pi+ (i+.5)*pi/2/9*1.0; x,y=W+W*.385*np.cos(a),H+H*.43*np.sin(a); L.flower(x,y,6.2,([ROSE,CREAM,GOLD][i%3],WINE,CREAM),8); L.leaf(x,y,10,2.2,a+1.9,OLIVE); L.leaf(x,y,10,2.2,a-1.9,BLUE)
    for r_,n_,q in ((.22,5,5.2),(.10,2,6.0)):
        for i in range(n_): a=-pi+(i+.5)*pi/2/n_; L.flower(W+W*.5*r_*2*np.cos(a),H+H*.56*r_*2*np.sin(a),q,(CREAM,NAVY,GOLD),8); L.leaf(W+W*r_*np.cos(a),H+H*.56*r_*2*np.sin(a),11,2.,a+.9,OLIVE)
    L.flower(W,H,11,(GOLD,WINE,CREAM),12); L.flower(W,H,6.5,(CREAM,NAVY,GOLD),8)
    a=np.linspace(0,pi/2,60); c0=B*.50; P=np.stack([c0+(W*.34)*np.cos(a)*(1+.06*np.abs(np.cos(a*6))),c0+(H*.42)*np.sin(a)*(1+.06*np.abs(np.cos(a*6)))],1); L.poly(np.concatenate([[(0,0)],P,[(0,0)]]),INK); L.poly(np.concatenate([[(0,0)],c0+(P-c0)*.955,[(0,0)]]),main)
    for r_,i in ((.55,0),(.80,1),(.80,-1),(.36,1.4),(.36,-1.4)): a=pi/4+i*.42; L.flower(c0+W*.34*r_*np.cos(a),c0+H*.42*r_*np.sin(a),6.5,([ROSE,GOLD,CREAM][int(abs(i))%3],WINE,CREAM),8); [L.leaf(c0+W*.34*r_*np.cos(a),c0+H*.42*r_*np.sin(a),12,2.3,a+q,OLIVE) for q in (1.3,-1.3,2.6)]
    o=0
    for t,g,cs,st,kind in ((.045,WINE,[WINE],9,''),(.055,CREAM,[RED,NAVY],6,'saw'),(.24,NAVY if main is not NAVY else RED,[ROSE,CREAM,GOLD,OLIVE],17,'vine'),(.05,GOLD,[WINE,NAVY],6,'dots'),(.05,CREAM,[NAVY,RED],6,'saw'),(.02,INK,[INK],9,'')): border(L,o*B,t*B*1.9,g,cs,st,kind); o+=t*1.9
    put(n,knots(L.done(),px,R,age=.55))
def brocade():
    """rust velvet with a leaf and a pomegranate raised in it, 32 cm a repeat; it runs on both ways"""
    R=np.random.default_rng(3); w=h=320; L=Loom(w,h,(0,0,0),4); on=(1,1,1); half=(.55,.55,.55)
    for X,Y in ((0,0),(w/2,h/2)):
        for dx in (-w,0,w):
            for dy in (-h,0,h):
                x,y=X+dx,Y+dy
                for s in (-1,1):
                    for k,(ly,l,wd,t) in enumerate(((70,92,15,-.35),(44,80,13,-.75),(14,62,11,-1.05),(96,70,12,.35))): L.leaf(x+s*6,y+ly,l,wd,(t if s>0 else pi-t),on if k%2==0 else half,(0,0,0))
                    u=np.linspace(0,1,40); L.line(np.stack([x+s*(8+60*np.sin(u*pi)*u),y+110-170*u],1),on,1.6)
                L.poly(np.stack([x+30*np.sin(np.linspace(0,2*pi,60))*(1+.15*np.cos(np.linspace(0,4*pi,60))),y-8-40*np.cos(np.linspace(0,2*pi,60))],1),on); L.flower(x,y-6,19,((0,0,0),half,on),8); [L.leaf(x,y-46,24,5,-pi/2+q,on) for q in (-.6,0,.6)]
    m=L.done((0,0))[...,0]; m=np.tile(m,(3,3)); m=cv2.resize(m,(0,0),fx=2,fy=2,interpolation=cv2.INTER_CUBIC); H,W=m.shape; y,x=np.mgrid[0:H,0:W].astype('f'); edge=cv2.GaussianBlur(m,(0,0),1.6); gy=cv2.Sobel(edge,cv2.CV_32F,0,1)*.5
    thread=.86+.14*np.sin(x*pi/1.5+np.sin(y*.5)); rib=.90+.10*np.sin(y*pi/2); nap=rough(R,H,W,((240,.5),(70,.4),(18,.25),(3,.22))); base=lin((120,46,26)); up=lin((196,120,58)); a=base*(thread*(1+nap*.9))[...,None]*(1-m[...,None])+up*(rib*(1+nap*.5))[...,None]*m[...,None]; worn=np.clip(rough(R,H,W,((420,1.),(150,.8)))*1.5-.25,0,1)[...,None]; a=a*(1-.35*worn)+lin((160,104,66))*.35*worn*thread[...,None]; a*=(1-np.clip(gy*1.6,-.5,.5))[...,None]; put('brocade',a,S=1000,frac=False,mean=(1.52,.877,.519))
def blanket():
    """the wool blanket over the chair: bands of diamonds and steps, 1.1 m across, 1.5 m down, fringe not in it"""
    R=np.random.default_rng(8); w,h=420,560; L=Loom(w,h,RED,2); y=0; k=0
    while y<h:
        t=[46,10,30,10,62,8,22,8][k%8]; g=[RED,CREAM,NAVY,GOLD,WINE,CREAM,GOLD,NAVY][k%8]; L.poly([(0,y),(w,y),(w,y+t),(0,y+t)],g)
        if t>40:
            s=t*.9; n=int(w/s)+2
            for i in range(-1,n):
                x=i*s+(s/2 if k%16<8 else 0)
                for q,c in ((.5,CREAM),(.40,NAVY),(.28,GOLD),(.15,RED if g is not RED else WINE)):
                    st=6; P=[]; 
                    for a in range(st): P+=[(x+s*q*a/st,y+t/2-t*q*.95*(st-a)/st),(x+s*q*(a+1)/st,y+t/2-t*q*.95*(st-a)/st)]
                    P=P+[(px,2*(y+t/2)-py) for px,py in P[::-1]]; P=P+[(2*x-px,py) for px,py in P[::-1]]; L.poly(P,c)
        elif t>20:
            for i in range(int(w/12)+2): x=i*12; L.poly([(x-6,y+t*.85),(x,y+t*.15),(x+6,y+t*.85)],[CREAM,ROSE][i%2]); L.poly([(x-3,y+t*.85),(x,y+t*.5),(x+3,y+t*.85)],g)
        else:
            for i in range(int(w/7)+1): L.poly([(i*7,y+t*.3),(i*7+3.5,y+t*.3),(i*7+3.5,y+t*.7),(i*7,y+t*.7)],[NAVY,RED][i%2] if g is CREAM else CREAM)
        y+=t; k+=1
    a=L.done((0,0)); a=a*(1+.12*(R.random((h,w,1)).astype('f')-.5)*2); p=4; b=cv2.resize(a,(w*p,h*p),interpolation=cv2.INTER_NEAREST); b=cv2.GaussianBlur(b,(0,0),1.); y,x=np.mgrid[0:h*p,0:w*p].astype('f'); tw=.78+.22*np.sin(y*2*pi/p+1.4*np.sin(x*2*pi/(2*p))); fz=rough(R,h*p,w*p,((2.5,.35),(9,.25),(160,.35))); put('throw',b*(tw*(1+fz))[...,None]); put('kilim',b[:int(h*p*.62)]*(tw*(1+fz))[:int(h*p*.62),:,None])
def wood():
    """a dark board, grain down it: rings cut lengthwise, a few knots, pores, the scratches of years. 51 cm by 2.05 m"""
    R=np.random.default_rng(12); w,h=820,3280; S=1600; y,x=np.mgrid[0:h,0:w].astype('f'); x/=S; y/=S; wob=rough(R,h,w,((500,.020),(200,.008)),7.); u=x+wob; d=np.zeros((h,w),'f')
    for i in range(5): kx,ky=R.uniform(.05,.46),R.uniform(.1,1.95); s=R.uniform(.010,.020); X,Y=(x-kx),(y-ky)/3.2; r=np.hypot(X,Y); d+=np.exp(-(r/(s*3))**2)*.05; u=u+X/np.maximum(r,1e-3)*s*1.5*np.exp(-(r/(s*3.2))**2)
    ring=u*1.+.10*(u-.25)**2*np.cos(y*.9); ph=ring/.0078+rough(R,h,w,((120,.9),(40,.25)),9.); s=ph%1; late=np.clip((s-.35)/.6,0,1)**2.2*(1-np.clip((s-.95)/.05,0,1)); fib=rough(R,h,w,((3,.9),(7,.6)),60.); pore=(R.random((h//44,w//2)).astype('f')>.90).astype('f'); pore=cv2.resize(pore,(w,h),interpolation=cv2.INTER_LINEAR)*(.4+.6*(1-late)); tone=rough(R,h,w,((330,.7),(120,.35)),5.)
    a=lin((150,88,50))*np.exp(-late*.85+fib*.42-pore*.60+tone*.55-d*10)[...,None]*np.array([1,1,1],'f'); a=a*np.exp(-late*.0)[...,None]; red=np.exp(np.stack([tone*.08,-late*.10,-late*.22],2)); a=a*red; rub=np.clip(rough(R,h,w,((260,1.),(60,.8)),3.)*1.8-.45,0,1)[...,None]; a=a*(1-.30*rub)+lin((178,122,78))*.30*rub*(1+fib*.5)[...,None]
    sc=np.zeros((h,w),'f')
    for _ in range(150): p=np.array([R.uniform(0,w),R.uniform(0,h)]); t=R.normal(pi/2,.5); l=R.uniform(20,160); cv2.line(sc,tuple(p.astype(int).tolist()),tuple((p+l*np.array([np.cos(t),np.sin(t)])).astype(int).tolist()),float(R.choice([-1,.8])),1,cv2.LINE_AA)
    a*=(1+.35*cv2.GaussianBlur(sc,(0,0),.7))[...,None]; put('wood',a,S=S,frac=False,mean=(1.52,.914,.567))
def card():
    """corrugated board: the flutes just show, its skin is mottled, corners and handling have left it pale and creased"""
    R=np.random.default_rng(15); n=1500; S=1500; y,x=np.mgrid[0:n,0:n].astype('f'); fl=.030*np.sin(x*2*pi/(S*.0068)+.5*np.sin(y*.004)); fib=rough(R,n,n,((2,.10),(5,.08)),.35)+rough(R,n,n,((420,.20),(150,.14),(40,.06))); fleck=(R.random((n,n))>.9975).astype('f'); fleck=cv2.GaussianBlur(fleck,(0,0),.9); cr=np.zeros((n,n),'f')
    for _ in range(26): p=R.uniform(0,n,2); t=R.uniform(0,pi); l=R.uniform(40,420); P=[p+l*k*np.array([np.cos(t),np.sin(t)])+R.normal(0,4,2) for k in np.linspace(0,1,6)]; cv2.polylines(cr,[np.array(P).astype(np.int32)],False,float(R.uniform(.4,1.)),1,cv2.LINE_AA)
    cr=cv2.GaussianBlur(cr,(0,0),1.2)-.8*cv2.GaussianBlur(np.roll(cr,3,0),(0,0),1.8); st=np.clip(rough(R,n,n,((330,1.),(120,.5)))*2-.6,0,1); a=lin((188,140,90))*(1+fl+fib-.55*fleck+.5*cr)[...,None]*(1-.16*st[...,None]*np.array([.6,1,1.3],'f')); put('card',a,S=S,frac=False,mean=(1.43,1.06,.60))
def floor():
    """the boards, 10.5 cm wide, one under the other, each its own tree, nail heads at the ends, dirt in the seams. 4.2 by 3 m"""
    R=np.random.default_rng(21); W_=cv2.imread(T+'wood.png')[...,::-1].astype('f')/128; W_=W_**2; S=760; bw=int(.105*S); rows=28; w=int(4.2*S); out=np.zeros((rows*bw,w,3),'f'); sc=1600/S
    src=cv2.resize(W_,(int(W_.shape[1]/sc),int(W_.shape[0]/sc)),interpolation=cv2.INTER_AREA).transpose(1,0,2); H_,L_=src.shape[:2]
    for r in range(rows):
        x=-int(R.uniform(0,1.1)*S)
        while x<w:
            l=int(R.uniform(.7,1.3)*S); y0=int(R.integers(0,H_-bw)); x0=int(R.integers(0,L_-l)) if L_>l else 0; p=src[y0:y0+bw,x0:x0+l]; p=p[:, ::-1] if R.random()<.5 else p; p=p*R.uniform(.72,1.2)*np.exp(R.normal(0,.05,3)); l=p.shape[1]; e=np.ones((bw,l),'f'); d=np.minimum(np.arange(bw),bw-1-np.arange(bw))[:,None]; q=np.minimum(np.arange(l),l-1-np.arange(l))[None]; e*=1-.80*np.exp(-(d/1.1)**2)-.28*np.exp(-(d/5.)**2); e*=1-.80*np.exp(-(q/1.0)**2); p=p*np.maximum(e,.06)[...,None]
            for nx in (12,l-13):
                for ny in (bw*.24,bw*.76):
                    if 0<nx<l: cv2.circle(p:=np.ascontiguousarray(p),(int(nx),int(ny)),2,(.12,.10,.09),-1,cv2.LINE_AA)
            a,b=max(0,x),min(w,x+l)
            if b>a: out[r*bw:(r+1)*bw,a:b]=p[:,a-x:b-x]
            x+=l
    wear=rough(R,*out.shape[:2],((700,1.),(260,.6)))[...,None]; out=out*(1+.45*wear)+np.clip(wear,0,1)*.10; put('floor',out,S=S,frac=False,mean=(1.32,.908,.598))
def fbm(R,h,w,g,n=5,k=1.,p=.55): return sum(noise(R,h,w,max(g*.5**i,1.5),k)*p**i for i in range(n))
def plaster():
    """old lime plaster under a skin of yellowed paint that lets go: bare brown ground where it has fallen, its rim lifted and lit, hair cracks, the run of old damp. 6 by 2.75 m; what lies above is above"""
    R=np.random.default_rng(31); S=640; w,h=3840,1760; f=fbm(R,h,w,420,7,1.5,.60); f2=fbm(R,h,w,150,6,1.2,.62); y=np.linspace(0,1,h)[:,None]; wantn=.9*f+.55*f2+.10*np.exp(-((y-.97)/.10)**2)+.07*np.exp(-(y/.07)**2); t=np.quantile(wantn[::8,::8],.845); d=wantn-t; off=np.clip(d/.012,0,1)          # 1: the skin is gone
    gy,gx=np.gradient(cv2.GaussianBlur(off,(0,0),1.6)); rim=cv2.GaussianBlur(off,(0,0),5.)*(1-off); fib=fbm(R,h,w,26,4,1.,.7); grit=(R.random((h,w)).astype('f')-.5); grit=cv2.GaussianBlur(grit,(0,0),.9)*2.2
    skin=lin((206,186,146))*(1+.16*fbm(R,h,w,700,4)+.10*fib+.10*grit)[...,None]; stain=np.clip(fbm(R,h,w,300,5,3.2,.6)*2.2-.30,0,1)[...,None]; skin=skin*(1-stain*np.array([.30,.40,.55],'f')); ring=np.exp(-((stain[...,0]-.16)/.05)**2)[...,None]; skin*=1-.20*ring*np.array([.6,.9,1.2],'f')
    bare=lin((158,118,78))*(1+.36*fbm(R,h,w,90,5,1.,.66)+.34*grit+.22*fib)[...,None]; old=np.clip((fbm(R,h,w,200,5,1.,.6)-.10)/.02,0,1)*off; bare=bare*(1-old[...,None])+lin((120,82,54))*(1+.3*grit+.3*fib)[...,None]*old[...,None]; a=skin*(1-off[...,None])+bare*off[...,None]
    a*=np.clip(1+(-gy*1.1-gx*.5)*3.2,.55,1.7)[...,None]; a*=(1+.16*rim)[...,None]; a*=(1-.34*np.clip(cv2.GaussianBlur(1-off,(0,0),7.)*off*1.6,0,1))[...,None]
    c=np.zeros((h,w),'f')
    def crack(p,t,l,k):
        P=[p]; 
        for _ in range(int(l/9)):
            t+=R.normal(0,.28); p=p+9*np.array([np.cos(t),np.sin(t)]); P.append(p)
            if k>0 and R.random()<.035: crack(p,t+R.choice([-1,1])*R.uniform(.5,1.3),l*R.uniform(.2,.5),k-1)
        cv2.polylines(c,[np.array(P).astype(np.int32)],False,1.,1 if k<2 else 2,cv2.LINE_AA)
    for _ in range(26): crack(np.array([R.uniform(0,w),R.uniform(0,h)]),R.uniform(0,2*pi),R.uniform(150,1100),int(R.integers(0,3)))
    c=cv2.GaussianBlur(c,(0,0),.8); a*=(1-.62*np.clip(c,0,1)+.25*np.clip(np.roll(c,2,0)-c,0,1))[...,None]; put('plaster',a,S=S,frac=False,mean=(1.194,1.024,.875))
ALL=dict(rug1=lambda:rug('rug1',2.58,1.63,1,RED,NAVY),rug2=lambda:rug('rug2',1.60,1.09,2,NAVY,RED),rug3=lambda:rug('rug3',1.58,.91,5,WINE,BLUE),brocade=brocade,throw=blanket,wood=wood,card=card,floor=floor,plaster=plaster)
if __name__=='__main__':
    for n in (sys.argv[1:] or ALL): ALL[n]()
