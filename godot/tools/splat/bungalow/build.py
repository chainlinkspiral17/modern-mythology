"""Elicia's bungalow: x east, -z north, metres. python3 build.py -> SET_WORK/bung/out/geo.npz + skins"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import sys,pickle,os
from things import *
RES={'walls':.88,'trim':.72,'nook':.6,'out':.5,'doors':.8}; RS=.88
R=Room(4); R.lights=[]; R.panes=[]
# ---------------------------------------------------------------- floor, walls, ceiling
def grime(a,u,v,r):
    H=v[-1]; W=u[-1]; n=cv2.resize(r.random((max(3,int(H*3)),max(3,int(W*3)))).astype('f'),(len(u),len(v)),interpolation=cv2.INTER_CUBIC); P_=cv2.resize(r.random((max(3,int(H*1.6)),max(4,int(W*1.3)))).astype('f'),(len(u),len(v)),interpolation=cv2.INTER_CUBIC); k_=np.clip((P_-.44)*3.2,0,1)[...,None]; M=np.array([1,.90,.76])*a.mean(); fine=a-cv2.GaussianBlur(a,(0,0),18); a=a*k_+(M+.55*fine+.12*(cv2.GaussianBlur(a,(0,0),60)-M))*(1-k_); low=np.exp(-(H-v)/.35)[:,None]; top=np.exp(-v/.30)[:,None]; g=1-.45*low*(.5+n)-.35*top*(.4+n)+.22*(n-.5); return a*np.clip(g,.25,1.4)[...,None]
PL=S('plaster',.33,(1.02,.94,.82),off=(0,0),fn=grime,res=560,soft=.72,zoom=1.15); FL=S('floor',.105,(1.08,.95,.85),off=(0,0),res=560,gloss=.9,dull=.42)
def wear(a,u,v,r):
    n=cv2.resize(r.random((9,12)).astype('f'),(len(u),len(v)),interpolation=cv2.INTER_CUBIC); return a*(.72+.6*n)[...,None]
FL['fn']=wear
R.tag='floor'
for x0,x1,z0,z1,o in ((-2.45,1.5,-2.95,-.1,0),(1.5,4.92,-2.95,-.1,3.3),(4.92,5.95,-2.95,-1.96,1.1),(-4.3,-2.45,-2.95,-1.45,2.2)): R.flat((x0,0,z0),(x1-x0,0,0),(0,0,z1-z0),V(FL,off=(o,(z0+2.95))))
for x0,x1,z0,z1,h in ((-2.45,1.5,-2.95,-.1,2.65),(1.5,4.92,-2.95,-.1,2.65),(4.9,5.95,-2.95,-1.96,2.38),(-4.3,-2.45,-2.95,-1.45,2.65)): R.flat((x0,h,z1),(x1-x0,0,0),(0,0,z0-z1),V(PL,base=.17,res=240,soft=.42,zoom=1.6))
R.tag='walls'; H=2.65; o=lambda k:V(PL,off=(k,0.))
W=[((-4.3,-2.95),(1.45,-2.95),[(3.30,3.86,0,2.25)]),((-4.3,-1.45),(-4.3,-2.95),[(.40,1.15,0,2.05)]),((-2.45,-1.45),(-4.3,-1.45),[]),((-2.45,-.1),(-2.45,-1.45),[]),((1.45,-.1),(-2.45,-.1),[(1.47,2.07,0,2.10),(2.40,3.45,.98,2.05)]),((1.45,-2.95),(1.45,-.1),[(.95,1.95,0,2.25)]),((1.55,-.1),(1.55,-2.95),[(.90,1.90,0,2.25)]),((1.55,-2.95),(4.9,-2.95),[]),((4.9,-.1),(1.55,-.1),[(1.30,2.23,1.0,2.02)]),((4.9,-2.95),(4.9,-.1),[(.025,.99,0,2.30),(1.19,1.67,1.25,2.03)])]
for i,(a,b,h) in enumerate(W): R.wall(a,b,0,H,o(i*1.37),h)
R.wall((4.9,-2.95),(5.95,-2.95),0,2.38,o(.6)); R.wall((5.95,-2.95),(5.95,-1.96),0,2.38,o(2.6)); R.wall((5.95,-1.96),(4.9,-1.96),0,2.38,o(4.1))
R.tag='trim'; TR=S('wood',.050,(1.05,.95,.82),edge=.8,edge_w=.008,res=560,gloss=.8,dull=.40); TH=V(TR,rot=1)
def base(a,b,h=.15,d=.022,y=0.,sp=None):
    """a board along the foot of a wall, seen from in front"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); yaw=np.arctan2(-e[1],e[0]); c=(a+b)/2+n*d/2*1.; R.box((c[0],y+h/2,c[1]),(L,h,d),sp or TH,yaw,r=.005,sides='ZYxXy')
def gaps(L,holes): 
    x=0; o_=[]
    for h in sorted(holes): 
        if h[2]<.01: o_.append((x,h[0]-.10)); x=h[1]+.10
    return [g for g in o_+[(x,L)] if g[1]-g[0]>.02]
for a,b,h in W:
    a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); e=(b-a)/L
    for g in gaps(L,h): base(a+e*g[0],a+e*g[1])
    base(a,b,.05,.03,H-.05)
for a,b in (((4.9,-2.95),(5.95,-2.95)),((5.95,-2.95),(5.95,-1.96)),((5.95,-1.96),(4.9,-1.96))): base(a,b)
def casing(a,b,u0,u1,y0,y1,w=.105,d=.028,sill=False,depth=.10,head=.13):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],e[0]]); yaw=np.arctan2(-e[1],e[0])
    def bx(u,y,sx,sy,sz,off,sp): c=a+e*u+n*off; R.box((c[0],y,c[1]),(sx,sy,sz),sp,yaw,r=.006)
    for u in (u0-w/2,u1+w/2): bx(u,(y0+y1)/2,w,y1-y0,d,d/2,TR)
    bx((u0+u1)/2,y1+head/2,u1-u0+2*w+.03,head,d+.008,d/2+.004,TH); bx((u0+u1)/2,y1+head+.012,u1-u0+2*w+.07,.026,d+.03,d/2+.012,TH)
    for u in (u0+.008,u1-.008): bx(u,(y0+y1)/2,.018,y1-y0,depth+.004,-depth/2,TR)
    bx((u0+u1)/2,y1-.008,u1-u0,.018,depth+.004,-depth/2,TH)
    if y0>.01: bx((u0+u1)/2,y0+.006,u1-u0,.024,depth+.004,-depth/2,TH)
    if sill: bx((u0+u1)/2,y0-.012,u1-u0+2*w+.05,.036,sill,sill/2-.01,V(TH,base=.10)); bx((u0+u1)/2,y0-.075,u1-u0+2*w-.02,.09,.022,.011,TH)
casing(*W[0][:2],3.30,3.86,0,2.25,w=.11); casing(*W[1][:2],.40,1.15,0,2.05); casing(*W[4][:2],1.47,2.07,0,2.10); casing(*W[4][:2],2.40,3.45,.98,2.05,sill=.20); casing(*W[5][:2],.95,1.95,0,2.25); casing(*W[6][:2],.90,1.90,0,2.25,depth=.005); casing(*W[8][:2],1.30,2.23,1.0,2.02,sill=.20); casing(*W[9][:2],.025,.99,0,2.30,w=.09); casing(*W[9][:2],1.19,1.67,1.25,2.03,w=.07,sill=.09)
def sash(a,b,u0,u1,y0,y1,rows=2,cols=1,t=.035,off=-.05):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],e[0]]); yaw=np.arctan2(-e[1],e[0]); sp=V(WOOD2,base=.07)
    def bx(u,y,sx,sy,sz=.03): c=a+e*u+n*off; R.box((c[0],y,c[1]),(sx,sy,sz),sp,yaw,r=.004)
    for u in (u0+t/2+.015,u1-t/2-.015): bx(u,(y0+y1)/2,t,y1-y0)
    for y in (y0+t/2+.015,y1-t/2-.015): bx((u0+u1)/2,y,u1-u0-2*t-.032,t,.026)
    for i in range(1,rows): bx((u0+u1)/2,y0+(y1-y0)*i/rows,u1-u0-2*t-.032,.034,.036)
    for i in range(1,cols): bx(u0+(u1-u0)*i/cols,(y0+y1)/2,.022,y1-y0-2*t-.032,.022)
sash(*W[4][:2],2.40,3.45,.98,2.05,rows=2,cols=2); sash(*W[8][:2],1.30,2.23,1.0,2.02); sash(*W[9][:2],1.19,1.67,1.25,2.03,rows=1)
for c,s_ in (((-.72,1.12,-3.13),(.70,2.3,.02)),((-4.42,1.02,-2.22),(.02,2.1,.8))): R.box(c,s_,V(BLACK,res=30),r=0,sides='xXzZ')
# doors: the front one is glass to the floor board, the north one has linen over its glass, the west one is dark and whole
R.tag='doors'; D=V(TR,base=.045)
def door(a,b,u0,u1,y1,glass=(),off=-.06,knob=1,sp=D):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],e[0]]); yaw=np.arctan2(-e[1],e[0])
    def bx(u,y,sx,sy,sz,o=0,s=sp,**k): c=a+e*u+n*(off+o); R.box((c[0],y,c[1]),(sx,sy,sz),s,yaw,r=.005,**k)
    w=u1-u0; m=(u0+u1)/2; t=.095; ys=[.02,*[y for g in glass for y in g],y1-.015]
    for u in (u0+t/2+.018,u1-t/2-.018): bx(u,y1/2,t,y1-.03,.04)
    bx(m,.13,w-2*t-.032,.24,.036,s=V(sp,rot=1)); bx(m,y1-.075,w-2*t-.032,.12,.036,s=V(sp,rot=1))
    for k,g in enumerate(glass): bx(m,g[0]-.045,w-2*t-.032,.09,.036,s=V(sp,rot=1))
    lo=.25; hi=glass[0][0]-.09 if glass else y1-.13
    if hi-lo>.1:
        n_=1 if hi-lo<.9 else 2; hh=(hi-lo)/n_
        for i in range(n_): bx(m,lo+hh*(i+.5),w-2*t,hh,.014); bx(m,lo+hh*(i+.5),w-2*t-.09,hh-.09,.03,s=V(sp,edge=1.2),)
        if n_>1: bx(m,lo+hh,w-2*t-.032,.08,.036,s=V(sp,rot=1))
    c=a+e*(u1-.065 if knob>0 else u0+.065)+n*(off+.02); R.lathe([(0,.052),(.018,.050),(.027,.036),(.022,.022),(.009,.016),(.009,.004),(.024,.003),(.026,0)],(0,0,0),BRASS,n=16,axis='z'); turn(R,len(R.L)-1,yaw,(c[0],1.0,c[1]))
door(*W[0][:2],3.30,3.86,2.25,glass=[(.86,2.10)]); door(*W[1][:2],.40,1.15,2.05,knob=-1); door(*W[4][:2],1.47,2.07,2.10,glass=[(.62,1.98)])
for x0,x1,z,w_ in ((-1.0,-.44,-2.99,.12),(-.62,-.02,-.06,.12)): R.box(((x0+x1)/2,.008,z),(x1-x0,.024,w_),TH,r=.004)
R.box((-4.34,.008,-2.22),(.12,.024,.75),TR,r=.004)
R.tag='cloth'
def curtain(x0,x1,y0,y1,z,folds=5,amp=.028,spec=None,tie=None,ax=0,seed=0):
    """hangs along x (or z for ax 2) from y1 to y0; tie: where between it is drawn in, and to how much of its width, toward which side"""
    n,m=26,int(folds*8)+1; P=np.zeros((n,m,3)); r=np.random.default_rng(seed); ph=r.uniform(0,6,4)
    for i in range(n):
        v=i/(n-1); y=y1+(y0-y1)*v; f=1.
        if tie: k=np.exp(-((v-tie[0])/.16)**2) if v<tie[0] else np.exp(-((v-tie[0])/.5)**2); f=1-(1-tie[1])*k
        for j in range(m):
            u=j/(m-1); uu=(tie[2]+(u-tie[2])*f) if tie else u; a=amp*(.45+.65*v); d=a*np.sin(u*folds*2*pi+ph[0]+.5*np.sin(v*2+ph[1]))+a*.35*np.sin(u*folds*4.3*pi+ph[2]+v); s=x0+(x1-x0)*uu; P[i,j]=[s,y+.006*np.sin(u*40)*(v>.99),z+d] if ax==0 else [z+d,y,s]
    R.add(P,spec or LACE,(x1-x0)*1.5 if x1>x0 else (x0-x1)*1.5,y1-y0)
def lacy(a,u,v,r):
    n=a.shape[:2]; du,dv=u[1]-u[0],v[1]-v[0]; net=.75+.25*np.sin(u*2*pi/.006)[None]*np.sin(v*2*pi/.006)[:,None]; f=np.zeros(n,'f'); c=np.arange(.09,u[-1],.13)
    for i,y in enumerate(np.arange(.08,v[-1],.15)):
        for x in c+(i%2)*.065:
            X=(u-x)[None]; Y=(v-y)[:,None]; q=np.hypot(X,Y); t=np.arctan2(Y,X); f=np.maximum(f,np.exp(-((q-.030*(1+.35*np.cos(6*t)))/.006)**2)); f=np.maximum(f,.8*np.exp(-(q/.008)**2))
    hem=np.exp(-((v[-1]-.03-v)/.012)**2)[:,None]+np.exp(-((v[-1]-.07-v)/.006)**2)[:,None]; return a*(net*(.62+.55*np.clip(f,0,1)+.4*hem))[...,None]
LACE=S('plain',.66,(1.04,.97,.84),fn=lacy,kind='cloth',res=620); LINEN=S('plain',.42,(1.08,.90,.66),fn=lambda a,u,v,r:a*(.9+.13*np.sin(u*2*pi/.0035)[None]+.13*np.sin(v*2*pi/.0035)[:,None]+.10*cv2.resize(r.random((60,40)).astype('f'),(len(u),len(v))))[...,None],kind='cloth',res=640)
def rod(p,q): R.tube([p,q],.011,BLACK,n=10); [R.lathe([(0,.03),(.016,.022),(.019,0),(.012,-.02)],e,BLACK,n=10) for e in (p,q)]
rod((-2.30,2.24,-.17),(-.80,2.24,-.17)); curtain(-2.28,-1.86,.35,2.235,-.165,5,seed=1,tie=(.62,.72,0.)); curtain(-1.16,-.80,.35,2.235,-.165,5,seed=2,tie=(.62,.74,1.))
rod((2.42,2.20,-.17),(3.85,2.20,-.17)); curtain(2.46,2.86,.45,2.195,-.165,5,seed=3,tie=(.6,.70,0.)); curtain(3.42,3.82,.45,2.195,-.165,5,seed=4,tie=(.6,.72,1.))
curtain(-.985,-.60,.83,2.10,-3.045,4,.010,LINEN,seed=5)                                 # the north door's linen, drawn half
B0=len(R.L)
for i in range(7): R.box((3.135,2.00-i*.030,-.118-.004*i%2),(.90,.030,.012),V(TH,base=.085),r=.004,tilt=(.35,0))       # the blind, up
R.box((3.135,2.02,-.112),(.92,.045,.03),TH,r=.004)
# ---------------------------------------------------------------- rugs
R.tag='rugs'
def rug(n,x0,x1,z0,z1,y=.006,base=.13,seed=0):
    n1,n2=22,14; r=np.random.default_rng(seed); ph=r.uniform(0,6,3); P=np.array([[[x0+(x1-x0)*j/n1,y+.0035*max(0,np.sin((x0+(x1-x0)*j/n1)*4+ph[0])*np.sin((z0+(z1-z0)*i/n2)*5+ph[1])),z0+(z1-z0)*i/n2] for j in range(n1+1)] for i in range(n2+1)]); R.add(P,S(n,base,res=620)); 
    for x,s in ((x0,-1),(x1,1)): fringe(R,(x,y+.002,z0),(x,y+.002,z1),.055,int((z1-z0)/.011),down=(s,-.03,0),base=.30,r=.0018)
rug('rug1',-1.25,1.33,-2.15,-.52,seed=1); rug('rug2',2.02,3.62,-2.93,-1.84,seed=2); rug('rug3',3.70,5.28,-2.90,-1.99,y=.012,seed=3)
# ---------------------------------------------------------------- packed boxes
R.tag='boxes'
carton(R,(-.21,-1.30),(.47,.40,.40),y=.5,label=True); carton(R,(.325,-1.30),(.50,.40,.40),yaw=.02,y=.5,label=True)
carton(R,(-.475,-1.33),(.47,.495,.45),yaw=-.03,label=True); carton(R,(.02,-1.32),(.47,.497,.43),yaw=.02); carton(R,(.515,-1.34),(.46,.495,.44),yaw=-.02,label=True)
y=.905
for i,h in enumerate((.030,.024,.030,.023)): book(R,(.29+[0,.006,-.004,.003][i],y,-1.285),.205-.006*i,.150-.004*i,h,[.05,-.06,.03,-.04][i]+pi/2*0,col=i); y+=h
openbox(R,(-.02,-2.62),(.50,.40,.42),yaw=.06,flaps=(.95,.35,.7,.8),fill='frames'); openbox(R,(.62,-2.60),(.52,.36,.44),yaw=-.05,flaps=(1.2,.3,.9,.6),fill='paper'); carton(R,(1.00,-2.70),(.42,.33,.36),yaw=.1,y=.0); 
carton(R,(.93,-2.72),(.40,.32,.36),yaw=-.06,y=.33,label=True); stack(R,(.93,.655,-2.72),3,.17,.24,yaw=.3)
openbox(R,(-1.42,-2.66),(.46,.38,.40),yaw=-.10,flaps=(.8,.3,.5,.9),fill='books'); carton(R,(-1.92,-2.66),(.44,.40,.42),yaw=.07,label=True); carton(R,(-1.90,-2.68),(.38,.30,.36),yaw=-.08,y=.41); stack(R,(-1.92,.715,-2.68),4,.17,.23,yaw=.2)
openbox(R,(1.12,-.42),(.46,.40,.40),yaw=-.12,flaps=(.35,.9,.5,.8),fill='paper'); trunk(R,(.52,-.40),yaw=.06); R.box((.5,.41,-.40),(.30,.05,.24),S('rug3',.12,(1.4,.75,.6),crop=(.2,.2,.45,.6),res=800),r=.022,n=5,bulge=.01,rough=.004)
carton(R,(-2.17,-.86),(.40,.46,.40),yaw=.05)
stack(R,(-.93,0,-.36),6,.17,.24,yaw=.2,wob=.22); stack(R,(-.70,0,-.40)if 0 else (-1.12,0,-.33),4,.18,.25,yaw=-.2,wob=.2); stack(R,(-1.05,0,-1.86)if 0 else (-2.12,.462,-.86),4,.17,.23,yaw=.5)
# ---------------------------------------------------------------- the west end: armchair, lamps, rolls, stove, bookcase
R.tag='west'
armchair(R,(-1.70,-1.02),.95); flamp(R,-1.90,-.36,1.74,1.38,.175,.215,w=9.,power=1.25,pleat=.0); flamp(R,-2.17,-1.62,1.56,1.30,.10,.185,w=5.5,power=1.1,pleat=.10,fr=True,tint=(1.,.52,.16))
roll(R,-2.33,-.27,.085,1.22,'rug3',base=.12,tint=(1.4,.75,.6),lean=(-.015,0)); roll(R,-2.30,-1.33 if 0 else -1.30,.13,1.32,'shag',base=.33,tint=(1.02,.95,.82),lean=(-.01,.0))
R.tag='nook'
shelf(R,-3.30,-2.50,-2.94,-2.64,0,1.42,(.09,.42,.76,1.09,1.42),'z')
for y in (.09,.42,.76): row(R,(-3.26,-2.79),(-2.75 if y>.4 else -2.55,-2.79),y,0.,(.17,.27))
stack(R,(-2.62,.42,-2.79),4,.15,.20); stack(R,(-2.63,1.09,-2.79),3,.16,.20); row(R,(-3.26,-2.79),(-2.95,-2.79),1.09,0.,(.17,.24)); candle(R,(-2.80,1.42,-2.72)); candle(R,(-3.10,1.42,-2.76),.10); pot(R,(-2.62,1.42,-2.80),.07,.12)
bush(R,(-2.62,1.54,-2.80),26,.20,.075,'heart',.8)
for k in range(9): x=-2.62+R.r.uniform(-.10,.16); z=-2.62+R.r.uniform(-.05,.03); L=R.r.uniform(.5,1.15); vine(R,[(-2.62,1.56,-2.80),(x,1.58,z-.06),(x+.03,1.50,z),*[(x+.03+.03*np.sin(t*5+k),1.5-L*t,z+.012*np.sin(t*7)) for t in np.linspace(.15,1,7)]],.06,.065,face=(0.2,0,1))
for x,z,r in ((-3.62,-2.55,.075),(-3.95,-2.05,.06)): R.lathe([(r,2.64),(r,2.0),(r*1.05,1.99),(r*1.05,1.95),(r,1.94),(r,1.1),(r*1.05,1.09),(r*1.05,1.05),(r,1.04),(r,.62 if r>.07 else 0)],(x,0,z),IRON,n=20)
R.lathe([(.075,.64),(.13,.63),(.22,.60),(.225,.57),(.205,.55),(.215,.34),(.205,.13),(.225,.11),(.225,.09),(0,.09)],(-3.62,0,-2.55),IRON,n=26); R.box((-3.62,.33,-2.335),(.17,.17,.03),IRON,r=.01); R.lathe([(0,.02),(.012,.015),(.012,0)],(-3.55,.33,-2.315),BRASS,n=10,axis='z')
for a in (.8,2.4,3.9,5.5): R.tube([(-3.62+.17*np.sin(a),.11,-2.55+.17*np.cos(a)),(-3.62+.21*np.sin(a),0,-2.55+.21*np.cos(a))],.016,IRON,n=8)
R.box((-3.62,.012,-2.55),(.75,.024,.75),S('plaster',.12,(1.1,.8,.7),edge=.5),r=.006)
stack(R,(-2.70,0,-2.42)if 0 else (-3.0,0,-1.66),7,.18,.25,yaw=.1); carton(R,(-3.42,-1.70),(.44,.36,.38),yaw=.05,label=True); stack(R,(-3.42,.365,-1.70),3,.2,.26,yaw=-.2)
# ---------------------------------------------------------------- the east bookcase
R.tag='shelf'
shelf(R,1.155,1.448,-2.935,-2.035,0,1.86,(.10,.42,.79,1.13,1.56,1.86),'x')
def bx(x,y,z,sx,sy,sz,t,b=.12,yaw=0.):
    R.box((x,y+sy*.44,z),(sx,sy*.88,sz),S('plain',b,t,fn=cloth,edge=.9,edge_w=.004,res=680),yaw,r=.003); R.box((x,y+sy*.90,z),(sx+.006,sy*.2,sz+.006),S('plain',b*.9,t,fn=cloth,edge=1.,edge_w=.004,res=680),yaw,r=.003); R.flat((x-sx/2-.0025,y+sy*.52,z-.022),(0,0,.044),(0,-.032,0),V(PAPER,fn=scrawl,base=.4,res=900))
for y,hh in ((.10,.27),(.42,.29)):
    z=-2.88
    for i in range(5):
        w=R.r.uniform(.135,.155); bx(1.30,y,z+w/2,.22,hh*R.r.uniform(.86,1.),w,[(.9,.30,.16),(.36,.5,.62),(.30,.42,.30),(.72,.36,.2),(.4,.36,.33),(.28,.40,.5)][(i*2+int(y*10))%6],b=.16); z+=w+.012
stack(R,(1.29,.79,-2.76),4,.17,.23); stack(R,(1.29,.79,-2.48),2,.17,.24); bx(1.30,.79,-2.22,.2,.22,.2,(.45,.42,.4),.14); stack(R,(1.29,.985,-2.77)if 0 else (1.29,1.13,-2.72),3,.18,.25); row(R,(1.30,-2.52),(1.30,-2.20),1.13,-pi/2,(.19,.29))
# the plate the mirror stands on is the shelf's own board; on it: tarot box, a skull of a clock, brass globe on top
stack(R,(1.29,1.56,-2.72),3,.17,.23); row(R,(1.31,-2.55),(1.31,-2.32),1.56,-pi/2,(.18,.235),d=.13)
G=(1.29,0,-2.36); R.lathe([(.012,2.0),(.012,1.95),(.03,1.92),(.018,1.90),(.05,1.875),(.055,1.86)],G,BRASS,n=16); R.lathe([(.0,2.165),(.045,2.15),(.075,2.115),(.085,2.07),(.075,2.025),(.045,1.99),(0,1.975)],G,S('plain',.10,(1.2,.95,.6),fn=cloth,res=700),n=22)
for t in (0,.5,1.2): a=np.linspace(0,2*pi,41); R.tube(np.stack([1.29+.108*np.cos(a)*np.cos(t),2.07+.108*np.sin(a),-2.36+.108*np.cos(a)*np.sin(t)],1),.0045,BRASS,n=7)
stack(R,(1.29,1.86,-2.62),2,.16,.22); picture(R,(1.32,1.862,-2.13),.17,.21,-pi/2-.15,'minstrals',lean=.14,stand=True); candle(R,(1.24,1.86,-2.80),.09); pot(R,(1.28,1.86,-2.86)if 0 else (1.30,1.86,-2.88),.055,.09)
for k in range(8): L=R.r.uniform(.5,1.25); x=1.13+R.r.uniform(-.05,.03); z=-2.90+R.r.uniform(-.02,.10); vine(R,[(1.30,1.96,-2.88),(1.2,2.0,-2.87),(x,1.93,z),*[(x-.02+.035*np.sin(t*5+k*2),1.93-L*t,z+.02*np.sin(t*6+k)) for t in np.linspace(.12,1,7)]],.062,.07,face=(-1,0,.5))
# ---------------------------------------------------------------- the studio
R.tag='studio'
def table(x0,x1,z0,z1,h,sp,leg=.045):
    R.box(((x0+x1)/2,h-.016,(z0+z1)/2),(x1-x0,.032,z1-z0),V(sp,rot=1),r=.007,n=2)
    for x in (x0+.05,x1-.05):
        for z in (z0+.05,z1-.05): R.box((x,(h-.03)/2,z),(leg,h-.03,leg),sp,r=.005)
    for z in (z0+.05,z1-.05): R.box(((x0+x1)/2,h-.075,z),(x1-x0-.14,.085,.02),V(sp,rot=1),r=.004)
    for x in (x0+.05,x1-.05): R.box((x,h-.075,(z0+z1)/2),(.02,.085,z1-z0-.14),V(sp,rot=1),r=.004)
table(3.02,4.42,-1.62,-.98,.745,V(WOOD2,base=.085)); R.box((3.72,.16,-1.30),(1.26,.022,.50),V(WOOD2,rot=1),r=.004)
stack(R,(3.30,.172,-1.30),6,.2,.27); stack(R,(3.66,.172,-1.32),8,.2,.28,yaw=.1); stack(R,(4.05,.172,-1.28),5,.21,.28,yaw=-.1)
R.box((4.18,.80,-1.22),(.38,.11,.34),V(WOOD2,base=.07),r=.008); R.lathe([(0,.868),(.125,.866),(.13,.862),(.13,.857)],(4.17,0,-1.22),S('plain',.02,(1,.9,.85),fn=lambda a,u,v,r:a*(1+.6*np.sin(v*2*pi/.004))[:,None,None]),n=30); R.lathe([(.022,.876),(.024,.868)],(4.17,0,-1.22),BRASS,n=12); R.tube([(4.33,.875,-1.33),(4.33,.885,-1.30),(4.26,.880,-1.20)],.004,BRASS,n=7)
stack(R,(4.22,.745,-1.50),3,.17,.22,yaw=.2)
chair(R,(2.72,-1.38),pi/2); mic(R,2.75,-2.60,1.80,1.62,(.50,.18))
shade(R,(2.60,0,-2.02),2.36,2.12,.095,.17,power=1.0,pleat=.08,fr=True,tint=(1.,.56,.19)); R.tube([(2.60,2.65,-2.02),(2.60,2.36,-2.02)],.004,BLACK,n=6); R.lights.append(dict(at=(2.60,2.24,-2.02),w=11.,c=(1,.50,.17),r=.05)); R.lathe([(0,2.65),(.05,2.645),(.045,2.62),(.01,2.61)],(2.60,0,-2.02),BRASS,n=16)
# ring light on its stand, tall stool with the case
RX,RZ=2.28,-.44; R.lathe([(.011,1.42),(.011,.9)],(RX,0,RZ),BLACK,n=10); R.lathe([(.015,.92),(.015,.10),(.04,.06),(.13,.02),(.14,0)],(RX,0,RZ),BLACK,n=20)
B=len(R.L); a=np.linspace(0,2*pi,12,endpoint=False); 
R.lathe([(.14,.035),(.205,.035),(.225,.02),(.225,-.03),(.205,-.04),(.14,-.035),(.125,-.02),(.125,.02),(.14,.035)],(0,0,0),S('plain',.11,(1.25,.9,.6),fn=cloth,res=560),n=12,axis='z'); R.lathe([(0,.0),(.13,.004)],(0,0,-.03),BLACK,n=20,axis='z'); turn(R,B,2.55,(RX,1.62,RZ))
table(1.68,2.06,-.62,-.24,.98,V(WOOD,base=.06),.035); stack(R,(1.87,.98,-.43),2,.22,.28,yaw=.3); trunk(R,(1.87,-.43),(.30,.15,.20),yaw=.35,y=1.055 if 0 else 1.05)
openbox(R,(4.55,-.50),(.44,.42,.42),yaw=.1,flaps=(.6,1.0,.5,.9),fill='records'); openbox(R,(4.62,-1.20)if 0 else (4.60,-1.16),(.36,.34,.40),yaw=.05,flaps=(.5,.5,None,.9),fill='paper'); carton(R,(3.95,-.40),(.46,.38,.36),yaw=-.06,label=True); stack(R,(3.95,.385,-.40),3,.2,.26,yaw=.2)
R.box((4.80,.50,-.62)if 0 else (4.30,.30,-.20),(.60,.60,.10),V(CARD,base=.16),r=.006,n=3,rough=.003); picture(R,(4.72,.002,-.20)if 0 else (3.62,.002,-.235),.46,.56,pi+.1,'gallery',lean=.17,stand=True)
# plants on the sills: the basil she waters stands in the middle of the studio's window
R.tag='sills'
pot(R,(3.40,1.018,-.215),.062,.115); 
for i in range(15): a=R.r.uniform(0,2*pi); k=R.r.uniform(.03,.10); p=np.array([3.40+k*np.cos(a),1.24+R.r.uniform(-.05,.07),-.215+k*np.sin(a)*.7]); R.tube([(3.40+.02*np.cos(a),1.12,-.215+.02*np.sin(a)),((3.40+p[0])/2,1.19,(-.215+p[2])/2),p],.0022,S('plain',.09,(.8,1.05,.4),res=120),n=5); [leaf(R,p-np.array([0,.028*j,0]),(np.cos(a+q+j*1.57),.12,np.sin(a+q+j*1.57)),.052*(1-.0*j),.038,droop=.7,fold=.45) for j in range(2) for q in (0,pi)]
picture(R,(3.10,1.018,-.20),.12,.16,pi,'shallows',lean=.12,stand=True); candle(R,(2.95,1.018,-.22),.05)
for x,r,k in ((-1.75,.055,'long'),(-1.52,.045,'heart'),(-1.22,.06,'long')): pot(R,(x,.998,-.205),r,r*1.8); bush(R,(x,.998+r*1.8,-.205),20,.15 if k=='long' else .10,.07,k,.32 if k=='long' else .8)
for x in (-1.38,-1.06): R.lathe([(.018,1.09),(.018,1.075),(.026,1.05),(.026,1.0)],(x,0,-.20),S('plain',.12,(.8,.95,.7),res=500),n=12)
# hanging plant in the south-east corner
HX,HZ=4.52,-.48; pot(R,(HX,2.10,HZ),.11,.15,b=.12); [R.tube([(HX+.11*np.sin(a),2.24,HZ+.11*np.cos(a)),(HX,2.64,HZ)],.003,S('plain',.2,(1.1,.9,.6),res=120),n=5) for a in (0,2.1,4.2)]
for k in range(17): a=k*2.4; L=R.r.uniform(.3,1.0); vine(R,[(HX,2.24,HZ),(HX+.12*np.sin(a),2.28,HZ+.12*np.cos(a)),(HX+.17*np.sin(a),2.18,HZ+.17*np.cos(a)),*[(HX+(.18+.03*np.sin(t*6+k))*np.sin(a),2.18-L*t,HZ+(.18+.03*np.cos(t*5+k))*np.cos(a)) for t in np.linspace(.15,1,6)]],.062,.075,face=(np.sin(a),0,np.cos(a)))
# ---------------------------------------------------------------- the alcove: her editing desk
R.tag='desk'; DW=V(WOOD2,base=.09)
R.box((5.49,.727,-2.455),(.86,.036,.97),V(DW,rot=0),r=.008,n=2)
for z in (5.12,5.86): R.box((z,.355,-2.01),(.05,.71,.05),V(DW,base=.07),r=.005)
R.box((5.90,.45,-2.30),(.02,.45,.60),V(DW,base=.05,rot=1),r=.003)
for z in (-2.76,):
    R.box((5.52,.355,z),(.74,.70,.33),V(DW,base=.07),r=.006)
    for y,h in ((.60,.15),(.42,.17),(.19,.25)): R.box((5.142,y,z),(.022,h,.29),V(DW,rot=1,base=.09),r=.006); R.lathe([(0,.022),(.013,.018),(.010,.006),(.007,0)],(0,0,0),BRASS,n=10,axis='x'); turn(R,len(R.L)-1,pi,(5.13,y,z))
R.box((5.80,1.62,-2.455),(.27,.028,.97),V(DW,rot=0),r=.005,n=2); row(R,(5.81,-2.90),(5.81,-2.42),1.634,-pi/2,(.17,.26)); stack(R,(5.80,1.634,-2.27),3,.17,.22); candle(R,(5.72,1.634,-2.155),.07)
picture(R,(5.945,2.03,-2.18),.22,.28,-pi/2,'bench'); shade(R,(5.76,0,-2.83),1.21,1.05,.06,.10,power=1.2,n=20,tint=(1.,.60,.22)); R.lathe([(.008,1.12),(.008,.78),(.05,.765),(.055,.745)],(5.76,0,-2.83),BRASS,n=14); R.lights.append(dict(at=(5.76,1.11,-2.83),w=2.6,c=(1,.52,.18),r=.03))
bush(R,(5.80,1.76,-2.08)if 0 else (5.17,.87,-2.80)if 0 else (4.99,2.34,-2.86)if 0 else (5.80,1.765,-2.05),30,.17,.12,'blade',.13); pot(R,(5.80,1.634,-2.05),.06,.12); candle(R,(5.33,.745,-2.88),.06); stack(R,(5.45,.745,-2.07),3,.15,.20,yaw=.2)
# her second screen: the picture on it is the game's (BungalowThings monitor), this is what holds it
R.box((5.665,1.345,-2.44),(.030,.405,.70),S('plain',.016,(1,.95,.92),edge=.6,res=560),r=.008,n=2); R.tube([(5.685,1.26,-2.44),(5.73,1.10,-2.44),(5.73,.765,-2.44)],.020,BLACK,n=10); R.box((5.71,.753,-2.44),(.17,.014,.26),BLACK,r=.006)
for z in (-2.06,-2.66): R.box((5.72,.855,z)if 0 else (5.78,.855,z+(.03 if z>-2.5 else 0)),(.13,.22,.14),S('plain',.020,(1,.95,.9),fn=cloth,edge=.7,res=560),r=.008); [R.lathe([(0,.010),(r*.3,.012),(r*.8,.004),(r,.012),(r*1.08,.008),(r*1.08,0)],(0,0,0),S('plain',.012,(1,.95,.9),res=560),n=18,axis='x') or turn(R,len(R.L)-1,pi,(5.713,y_,z+(.03 if z>-2.5 else 0))) for r,y_ in ((.045,.82),(.022,.915))]
R.box((5.43,.752,-2.70),(.12,.014,.20)if 0 else (.16,.012,.22),V(PAPER,fn=scrawl),r=.001,sides='Y',yaw=.2); R.lathe([(.036,.845),(.040,.840),(.038,.80),(.034,.748),(0,.748)],(5.18,0,-2.08),S('plaster',.30,(1.2,.95,.75),res=600),n=18); R.lathe([(0,.825),(.036,.828)],(5.18,0,-2.08),S('plain',.02,(1.2,.8,.5),res=300),n=14)
# the office chair is the set's own: she sits on it at (4.72, -2.40)
def office(x,z,yaw,seat=.48):
    B=len(R.L); L=S('plain',.020,(1.1,.95,.85),fn=cloth,edge=.7,res=520); R.box((0,seat-.045,.02),(.48,.085,.47),L,r=.038,n=5,bulge=.012); R.box((0,seat+.36,-.235),(.44,.56,.075),L,r=.034,n=5,bulge=.014,tilt=(-.10,0)); R.tube([(0,seat-.06,-.12),(0,seat-.04,-.27),(0,seat+.16,-.275)],.022,BLACK,n=8)
    for s in (-1,1): R.tube([(s*.20,seat-.07,0),(s*.285,seat-.06,0),(s*.29,seat+.17,.02)],.014,BLACK,n=8); R.box((s*.29,seat+.185,.05),(.055,.028,.26),L,r=.012)
    R.lathe([(.028,seat-.08),(.028,.26),(.045,.25),(.045,.10)],(0,0,0),BLACK,n=14)
    for i in range(5): a=i*2*pi/5+.3; R.tube([(0,.13,0),(.16*np.sin(a),.10,.16*np.cos(a)),(.29*np.sin(a),.075,.29*np.cos(a))],[.024,.019,.014],BLACK,n=8); R.lathe([(.0,.012),(.028,.012),(.030,0),(.028,-.012),(0,-.012)],(.29*np.sin(a),.030,.29*np.cos(a)),BLACK,n=14,axis='x')
    turn(R,B,yaw,(x,0,z))
R.tag='office'; office(4.74,-2.42,pi/2)
# ---------------------------------------------------------------- papers and pictures on the walls
R.tag='walls_papers'; X=(1,0,0)
def many(face,at,us,L):
    """face: 'n' (z=at, faces south), 's', 'e' (x=at, faces west), 'w' (faces east)"""
    for u,y,w,h,what,ang in L:
        d={'n':((u,y,at),(1,0,0)),'s':((u,y,at),(-1,0,0)),'e':((at,y,u),(0,0,1)),'w':((at,y,u),(0,0,-1))}[face]; pin(R,d[0],d[1],w,h,what,ang,curl=R.r.uniform(.004,.018))
many('n',-2.95,0,[(-.10,1.72,.30,.52,'minstrals',.02),(.10,1.36,.13,.17,'*barn',-.05),(-.17,1.32,.13,.15,'*rain',.04),(.20,1.70,.12,.27,'note',.05),(.42,1.55,.27,.42,'shallows',-.03),(.40,1.98,.15,.23,'sprig',.05),(.62,1.92,.22,.36,'*tree',-.06),(.70,1.46,.17,.27,'sprig',.04),(.92,1.70,.16,.21,'*gallery',.05),(1.02,2.05,.22,.26,'*mules',.03),(-1.30,1.75,.24,.30,'*tree',.04),(-1.56,1.55,.15,.20,'sprig',-.05),(-1.32,1.38,.16,.13,'*bench',.03),(-1.80,1.86,.20,.26,'ravens',-.03),(-1.98,1.50,.13,.19,'note',.04),(-2.25,1.78,.15,.21,'*rain',.02),(-2.24,1.42,.14,.19,'*barn',-.04)])
many('w',-2.45,0,[(-.42,1.60,.15,.11,'*barn',.05),(-.42,1.42,.13,.20,'note',-.03),(-.60,1.88,.18,.17,'*rain',.03),(-.76,1.66,.17,.13,'*bench',-.02),(-.62,1.40,.16,.12,'*mules',.02),(-.62,1.62,.09,.13,'note',.0),(-.80,1.42,.13,.18,'note',.03),(-.98,1.86,.16,.15,'*gallery',-.03),(-1.18,1.72,.30,.46,'tree',.01),(-1.00,1.60,.13,.17,'*tree',.02),(-1.02,1.38,.16,.12,'shallows',-.02),(-1.28,1.36,.12,.16,'note',.04)])
many('s',-.10,0,[(1.20,1.62,.30,.36,'*ravens',.03),(.80,1.72,.17,.31,'sprig',-.05),(.46,1.70,.17,.25,'*gallery',.03),(.62,1.30,.28,.24,'*shallows',.02),(.26,1.98,.20,.24,'note',-.04),(.92,2.12,.24,.18,'*rain',.03),(-2.36,1.7,.09,.12,'note',0),(4.62,1.86,.14,.22,'*tree',.02),(4.42,1.52,.22,.27,'*gallery',-.03),(4.64,1.50,.12,.15,'note',.03),(4.18,1.62,.12,.17,'sprig',.04),(4.05,1.92,.16,.20,'*mules',-.02),(4.20,1.30,.16,.12,'*barn',.05),(1.66,1.75,.12,.17,'sprig',.0),(1.95,1.95,.20,.24,'*bench',.04)])
many('e',4.90,0,[(-1.10,1.56,.34,.52,'minstrals',.0),(-1.15,2.05,.12,.24,'sprig',.04),(-.86,2.05,.24,.20,'*gallery',-.03),(-.76,1.80,.11,.17,'*rain',.03),(-.80,1.52,.14,.20,'note',.02),(-.76,1.24,.13,.26,'*tree',.02),(-.60,1.60,.15,.10,'note',-.05),(-1.28,1.18,.10,.12,'*barn',.02),(-.55,1.30,.12,.16,'note',.0),(-.90,1.16,.13,.18,'note',.03)])
many('w',1.55,0,[(-2.50,1.62,.28,.40,'ravens',.02),(-2.26,1.92,.18,.26,'sprig',-.03),(-2.52,2.02,.18,.14,'*barn',.02),(-2.24,1.50,.12,.20,'*tree',.03),(-.45,1.70,.16,.22,'*mules',-.02),(-.66,1.50,.14,.20,'*rain',.03),(-.36,1.38,.13,.16,'note',.02)])
many('n',-2.95,0,[(1.85,1.70,.24,.40,'*minstrals',.02),(2.10,1.96,.14,.24,'note',-.03),(2.10,1.58,.17,.23,'*tree',.03),(2.36,1.78,.20,.28,'sprig',-.02),(2.62,1.52,.19,.25,'*shallows',.02),(2.86,1.86,.26,.34,'ravens',.03),(3.12,1.56,.14,.22,'note',-.04),(3.36,1.80,.20,.26,'*gallery',.02),(3.62,1.62,.15,.22,'sprig',.04),(3.86,1.84,.24,.18,'*ship',-.02),(4.12,1.60,.18,.26,'*mules',.03),(4.42,1.78,.16,.30,'note',.02),(3.40,1.40,.16,.12,'*bench',.03),(1.80,1.30,.13,.16,'note',.05),(4.16,1.98,.14,.12,'*rain',.0)])
picture(R,(1.438,1.55,-.36),.30,.42,-pi/2,'ship'); R.box((1.444,1.30,-.83),(.012,.12,.075),V(BRASS,base=.07),r=.004); R.box((1.436,1.305,-.83),(.012,.022,.010),BLACK,r=.002)
# a line with small photographs across the living room
R.tag='line'; a=np.array([-1.55,2.36,-.13]); b=np.array([-1.35,2.30,-2.93]); n=40; t=np.linspace(0,1,n); C=a+(b-a)*t[:,None]; C[:,1]-=.26*np.sin(t*pi); R.tube(C,.0016,S('plain',.35,(1.1,.95,.7),res=120),n=5)
for i,k in enumerate(np.linspace(.12,.90,8)):
    p=np.array([np.interp(k,t,C[:,j]) for j in range(3)]); w,h=.060,.075; q=R.r.normal(0,.25); e=np.array([np.sin(q)*.4,0,-1.]); e/=np.linalg.norm(e); sp=pic(['barn','rain','tree','gallery','mules','minstrals','shallows','bench'][i],w,h,bw=i%3!=2)
    def bord(A_,u,v,r,f=sp['fn']):
        A_=f(A_,u,v,r) if f else A_; m=(np.minimum(u,u[-1]-u)[None]<.005)|(np.minimum(v,v[-1]-v)[:,None]<.006); A_[m]=(.45,.40,.30); return A_
    sp=V(sp,fn=bord,kind='paper',res=1100); R.flat(p-e*w/2+[0,.006,0],e*w,(R.r.normal(0,.006),-h,0),sp); R.box(p+[0,.002,0],(.008,.024,.007),V(WOOD2,base=.2),r=.002)
# ---------------------------------------------------------------- outside the windows: a gallery post, near branches with moss, his river far off
R.tag='out'
def pano():
    im=(cv2.imread(A+PIC['minstrals'])[...,::-1]/255.).astype('f')**2.2; W=3600; H=864; u=np.arange(W); tri=lambda x,n:np.abs((x+n)%(2*n)-n); y=np.arange(H)
    X1=np.repeat(1333+tri(u*.93,200)[None],H,0); X2=np.repeat(965+tri(u*1.0+90,565)[None],H,0); Y=np.repeat(y[:,None],W,1); a=cv2.remap(im,X1.astype('f'),Y.astype('f'),1); b=cv2.remap(im,X2.astype('f'),Y.astype('f'),1); k=np.clip((345-Y)/60.,0,1)[...,None]; q=a*(1-k)+b*k
    c=int(W*SUN_U); x=np.arange(1222,1392); m=np.clip(np.minimum(x-1222,1391-x)/45.,0,1)[None,:,None]*np.clip((y-250)/90.,0,1)[:,None,None]; q[:,c-82:c+88]=q[:,c-82:c+88]*(1-m)+im[:,1222:1392]*m; q[470:]=cv2.GaussianBlur(q[470:],(0,0),sigmaX=26,sigmaY=.6); return q
AZ0,AZ1=-1.75,1.95; SUN_U=(np.arctan2(-.40,.915)-AZ0)/(AZ1-AZ0)       # azimuth from south, east plus
PANO=pano(); cv2.imwrite(T+'pano.png',np.clip(PANO[...,::-1]**(1/2.2)*255,0,255)); az=np.linspace(AZ1,AZ0,61); rr=13.; cx,cz=1.4,-1.5
R.add(np.array([[[cx+rr*np.sin(t),y_,cz+rr*np.cos(t)] for t in az] for y_ in (9.0,-3.2)]),S(T+'pano.png',1.,kind='glow',res=150,crop=(0,0,1,.985),flip=1,fn=lambda a,u,v,r:a*1.5))
def tree(x,z,h=5.,r=.2,n=9,seed=0,moss=1.):
    q=np.random.default_rng(seed); t=np.linspace(0,1,10); P=np.stack([x+.35*np.sin(t*2+seed),-1.6+t*(h+1.6),z+.2*np.sin(t*3+seed)],1); BK=S('plain',.05,(1.05,.9,.75),fn=cloth,res=140); R.tube(P,r*(1.5-1.1*t)+.25*r*np.exp(-t*9)*3,BK,n=10)
    for i in range(n):
        k=q.uniform(.42,.98); p=np.array([np.interp(k,t,P[:,j]) for j in range(3)]); a=q.uniform(0,2*pi); L=q.uniform(1.,2.4)*(1.1-.5*k); s=np.linspace(0,1,7); C=p+np.stack([np.cos(a)*L*s,.35*L*s-.55*L*s**2,np.sin(a)*L*s],1); R.tube(C,.05*(1.1-s),BK,n=6)
        for m in range(int(16*moss)):
            c=C[q.integers(1,7)]+q.normal(0,.05,3); big=q.uniform(.4,1.)
            for w in range(5): l=big*q.uniform(.4,1.1); e=c+q.normal(0,.05,3)*[1,.3,1]; g=np.linspace(0,1,6); y=q.uniform(0,pi); d=np.array([np.cos(y),0,np.sin(y)]); W_=q.uniform(.008,.022)*np.array([.6,1,.9,.7,.5,.1]); R.add(np.array([[e+d*(W_[i_]*s_+.018*np.sin(g[i_]*7+w*2))+np.array([0,-l*g[i_],0]) for s_ in (-1,1)] for i_ in range(6)]),S('plain',.05,(1.0,.95,.62),kind='leaf',res=70))
        for m in range(26): c=C[q.integers(2,7)]+q.normal(0,.16,3); leaf(R,c,q.normal(0,1,3),q.uniform(.10,.2),.06,kind='long')
tree(-1.05,3.4,r=.15,seed=1); tree(.55,4.6,h=6,seed=2,r=.16,moss=1.3); tree(-3.6,4.2,seed=7,r=.16); tree(3.95,3.0,r=.14,seed=3); tree(1.7,6.2,h=5.5,seed=4,moss=1.2,r=.15); tree(8.3,-1.0,seed=5,r=.13); tree(9.6,-2.3,h=5.4,seed=6,r=.16)
for x,z in ((-1.9,1.2),(-1.2,1.4),(-.4,1.1),(2.7,1.1),(3.3,1.3),(3.9,1.0),(7.1,-1.3)):
    for i in range(46): p=np.array([x,.15,z])+R.r.normal(0,1,3)*[.28,.38,.22]; leaf(R,p,R.r.normal(0,1,3)+[0,.5,0],R.r.uniform(.09,.18),.05,kind='long')
R.flat((-8,-.35,.05),(22,0,0),(0,0,9),S('plain',.018,(1,.95,.5),fn=cloth,res=40))
exec(open(HERE+'/tail.py').read())
