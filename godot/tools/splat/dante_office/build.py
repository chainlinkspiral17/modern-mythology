"""Dante's office by the helm, out of his nine paintings of it: x east, -z north (the river), metres, floor 0"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import sys,ast; sys.path[:0]=[OFF,BUNG]
from things import *
from g3 import C as CAMS,basis
RES={'floor':1.,'walls':.9,'leaf':.95,'hall2':.40,'ceil':.6,'hall':.34,'deck':.33,'out':1.,'desk':1.15,'chair':1.1}; RS=.84; EXPO=1.25; TOE=.42; GRADE=[1.05,.97,.87]
R=Room(11); R.lights=[]; HH=2.5
_t=ast.parse(open(DIN+'/build.py').read())          # the restaurant's own carpentry, chairs and tables
for _n in _t.body:
    if isinstance(_n,ast.FunctionDef) or (isinstance(_n,ast.Assign) and getattr(_n.targets[0],'id','') in ('LQ','MO','MH','BR','MARB','RED','CPT','LIN','SIL','CHINA','GLA')): exec(compile(ast.Module([_n],[]),'din','exec'))
xW,xE,zN,zS,H=-3.1,3.3,-2.95,2.95,2.6
def boards(a,u,v,r):
    n=max(1,int(round(u[-1]/.8))); k=np.repeat(r.normal(1,.05,n+1),2)[None]; x=np.linspace(0,2*n,len(u)).astype(int)%k.shape[1]; return a*k[:,x][...,None]
WA=S('o_wall',.0205,(.90,1.0,1.18),soft=1.12,res=520,gloss=3.6,dull=.40,fn=boards); WP=V(WA,base=.022); HIDE=S('o_hide',.021,(.80,1.0,1.0),res=640,gloss=5.,dull=.80); BLK=S('plain',.010,(1,.95,.9),res=600,gloss=3.,dull=.16); WHITE=S('plain',.34,(1.02,.98,.86),res=300,gloss=1.2,dull=.3)
BD=V(BR,base=.042,gloss=16.,dull=.34); BR=V(BR,base=.050,gloss=16.,dull=.36); MO=V(MO,base=.026,gloss=3.4,dull=.36); MH=V(MH,base=.026,gloss=3.4,dull=.36); EBON=S('plain',.012,(1.15,.95,.75),res=560,gloss=1.,dull=.30)
def owall(a,b,doors=(),holes=(),seams=(),low=(),dado=True):
    R.wall(a,b,0,H,WA,holes); L=np.linalg.norm(np.array(b,float)-np.array(a,float)); runs=[(0,L)]
    for d in doors: runs=[q for r in runs for q in ((r[0],min(r[1],d[0])),(max(r[0],d[1]),r[1])) if q[1]-q[0]>.03]
    for l in runs: rail(*along(a,b,*l),0,.15,.032); rail(*along(a,b,*l),.15,.02,.020)
    if dado:
        for l in [q for r in runs for q in ([r] if not low else [(r[0],max(r[0],min(r[1],low[0]))),(min(r[1],max(r[0],low[1])),r[1])]) if q[1]-q[0]>.03]: rail(*along(a,b,*l),.925,.05,.040); rail(*along(a,b,*l),.975,.018,.026); rail(*along(a,b,*l),.900,.022,.020)
    rail(a,b,H-.12,.12,.055); rail(a,b,H-.17,.05,.10); rail(a,b,H-.05,.05,.15); rail(a,b,H-.215,.022,.035)
    for u in seams: panel(a,b,u-.011,u+.011,1.0,H-.215,w=.010,d=.006,inner=False)
def dadop(a,b,us,y0=.21,y1=.86):
    for u0,u1 in zip(us[:-1],us[1:]): panel(a,b,u0+.05,u1-.05,y0,y1,w=.030,d=.018)
def bx(a,b,u,y,sx,sy,sz,off,sp,r=.006):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],e[0]]); c=a+e*u+n*off; R.box((c[0],y,c[1]),(sx,sy,sz),sp,np.arctan2(-e[1],e[0]),r=r)
# ---- floor
R.tag='floor'; R.flat((xW,0,zN),(xE-xW,0,0),(0,0,zS-zN),S('floor',.036,(1.25,.82,.55),res=460,gloss=3.6,dull=.40,off=(0,0))); R.box((.10,.005,-.02),(5.72,.012,5.04),S('o_carpet',.0225,(1.0,.86,.86),soft=1.6,res=330,gloss=.12,dull=.7),r=.003,sides='YxXzZ',specs={k:S('plain',.03,(1.6,.5,.4),res=60) for k in 'xXzZ'})
# ---- the four walls
R.tag='walls'; NW=((xW,zN),(xE,zN)); EW=((xE,zN),(xE,zS)); SW_=((xE,zS),(xW,zS)); WW=((xW,zS),(xW,zN))
owall(*WW,seams=(.75,1.98,3.2,4.43,5.4)); dadop(*WW,[.04,.75,1.36,1.98,2.6,3.2,3.82,4.43,5.0,5.86])
w0,w1,wy0,wy1=1.42,5.0,.64,2.27; owall(*NW,holes=[(w0,w1,wy0,wy1)],low=(w0-.13,w1+.13),seams=(.62,)); dadop(*NW,[.04,.62,w0-.15]); dadop(*NW,[w1+.15,5.78,6.36]); dadop(*NW,[w0-.02,2.62,3.80,w1+.02],.21,.50)
for u in (w0-.065,w1+.065): bx(*NW,u,(.17+2.42)/2,.13,2.25,.05,.025,MO); bx(*NW,u,(.17+2.42)/2,.05,2.25,.065,.032,MO)
bx(*NW,(w0+w1)/2,2.35,w1-w0+.36,.16,.06,.03,MH); bx(*NW,(w0+w1)/2,2.44,w1-w0+.44,.035,.10,.05,MH); bx(*NW,(w0+w1)/2,.605,w1-w0+.34,.045,.16,.05,V(MH,gloss=2.6),r=.012); bx(*NW,(w0+w1)/2,.565,w1-w0+.26,.04,.05,.025,MH)
for i in range(5): bx(*NW,w0+(w1-w0)*i/4,(wy0+wy1)/2,.062 if 0<i<4 else .05,wy1-wy0,.09,-.03,MO,r=.012)
for y,h in ((wy0+.018,.05),(1.92,.05),(wy1-.018,.05)): bx(*NW,(w0+w1)/2,y,w1-w0,h,.085,-.03,MH,r=.012)
R.flat((xW+w0,wy1,zN-.035),(w1-w0,0,0),(0,-(wy1-wy0),0),GLA)
d0,d1=4.87,5.77; owall(*EW,doors=[(d0-.11,d1+.11)],holes=[(d0,d1,0,2.05)],seams=(1.3,2.55,3.8)); dadop(*EW,[.04,.62,1.3,1.92,2.55,3.18,3.8,d0-.13])
def door(a,b,d0,d1,top,knob,leaf=True):
    for u in (d0-.05,d1+.05): bx(a,b,u,(top+.05)/2,.10,top+.05,.045,.022,MO); bx(a,b,u,(top+.05)/2,.035,top,.06,.03,MO)
    bx(a,b,(d0+d1)/2,top+.055,d1-d0+.22,.11,.05,.025,MH); bx(a,b,(d0+d1)/2,top+.12,d1-d0+.28,.03,.08,.04,MH)
    if not leaf: return
    bx(a,b,(d0+d1)/2,top/2+.004,d1-d0-.012,top-.012,.03,.006,V(WA,off=(.3,.2)),r=.004); panel(tuple(np.array(a)+0),b,d0+.02,d1-.02,.02,top-.02,w=.10,d=.030,inner=False); panel(a,b,d0+.10,d1-.10,.10,top-.10,w=.022,d=.036,inner=False); panel(a,b,d0+.12,d1-.12,.88,.98,w=.03,d=.030,inner=False)
    aa,bb=np.array(a,float),np.array(b,float); e=(bb-aa)/np.linalg.norm(bb-aa); n=np.array([-e[1],e[0]]); p=aa+e*(knob)+n*.03; B=len(R.L); R.lathe([(0,.062),(.020,.060),(.027,.048),(.024,.034),(.011,.026),(.010,.012),(.026,.008),(.030,.0)],(0,0,0),BR,n=18,axis='z'); turn(R,B,np.arctan2(n[0],n[1]),(p[0],.98,p[1]))
door(*EW,d0,d1,2.05,d0+.07,leaf=False)
TH=.13; z0_,z1_=zN+d0,zN+d1; JB=V(MO,base=.024)
R.flat((xE,2.05,z0_),(TH,0,0),(0,-2.05,0),JB); R.flat((xE+TH,2.05,z1_),(-TH,0,0),(0,-2.05,0),JB); R.flat((xE,2.05,z1_),(TH,0,0),(0,0,z0_-z1_),V(JB,rot=1)); R.flat((xE-.01,.004,z0_),(TH+.02,0,0),(0,0,z1_-z0_),V(BR,base=.05,gloss=6.))
for z in (z0_+.012,z1_-.012): R.box((xE+.075,1.02,z),(.03,2.04,.024),MO,r=.003)            # what the leaf shuts against
R.box((xE+.075,2.038,(z0_+z1_)/2),(.03,.024,z1_-z0_),MH,r=.003)
R.tag='leaf'; LX,LT=xE+.022,.044; LL=len(R.L); LW=V(WA,off=(.3,.2),base=.022); wl=z1_-z0_-.014
R.box((LX,1.024,(z0_+z1_)/2),(LT,2.036,wl),LW,r=.003)
for sx in (-1,1):
    f=LX+sx*LT/2; A,B_2=((f,z0_+.007),(f,z1_-.007)) if sx<0 else ((f,z1_-.007),(f,z0_+.007))
    panel(A,B_2,.012,wl-.012,.02,2.03,w=.10,d=.010,inner=False); panel(A,B_2,.11,wl-.11,.14,.84,w=.022,d=.016,inner=False); panel(A,B_2,.11,wl-.11,1.02,1.93,w=.022,d=.016,inner=False); panel(A,B_2,.11,wl-.11,.87,.99,w=.022,d=.012,inner=False)
    q=len(R.L); R.lathe([(0,.062),(.020,.060),(.027,.048),(.024,.034),(.011,.026),(.010,.012),(.026,.008),(.030,.0)],(0,0,0),BR,n=18,axis='z'); turn(R,q,-sx*pi/2 if 0 else np.arctan2(sx,0),(f+sx*.010,.98,z0_+.075))
R.leaf=(LL,len(R.L),(LX,0.,z1_-.007))
R.tag='hall2'; P0,P1,PN,PS,PH=xE+TH,8.6,1.18,3.02,2.42; LQ2=V(WA,base=.024,res=360)
def pwall(a,b,doors=(),holes=()):
    R.wall(a,b,0,PH,LQ2,holes); L=np.linalg.norm(np.array(b,float)-np.array(a,float)); runs=[(0,L)]
    for d in doors: runs=[q for r_ in runs for q in ((r_[0],min(r_[1],d[0])),(max(r_[0],d[1]),r_[1])) if q[1]-q[0]>.03]
    for l in runs: rail(*along(a,b,*l),0,.15,.032); rail(*along(a,b,*l),.925,.05,.040); rail(*along(a,b,*l),.975,.018,.026)
    rail(a,b,PH-.10,.10,.05); rail(a,b,PH-.14,.04,.08)
R.flat((P0,0,PN),(P1-P0,0,0),(0,0,PS-PN),S('floor',.034,(1.25,.82,.55),res=300,gloss=3.2,dull=.22)); R.box(((P0+P1)/2,.005,(PN+PS)/2),(P1-P0-.10,.012,1.05),V(CPT,base=.050),r=.003,sides='YxXzZ'); R.flat((P0,PH,PS),(P1-P0,0,0),(0,0,PN-PS),V(WA,rot=1,base=.024,gloss=4.,res=300))
for x in np.arange(P0+.9,P1,1.25): R.box((x,PH-.035,(PN+PS)/2),(.12,.07,PS-PN),V(MO,rot=0),r=.010)
pwall((P1,PS),(P0,PS)); dadop((P1,PS),(P0,PS),list(np.linspace(.04,P1-P0-.04,9)))
pwall((P0,PN),(P1,PN)); dadop((P0,PN),(P1,PN),list(np.linspace(.04,P1-P0-.04,9)))
pwall((P1,PN),(P1,PS),doors=[(.36,1.48)]); R.wall((P0,PS),(P0,PN),0,PH,LQ2,[(PS-z1_,PS-z0_,0,2.05)]); door((P1,PN),(P1,PS),.47,1.37,2.05,.54)
for u in (PS-z1_-.05,PS-z0_+.05): bx((P0,PS),(P0,PN),u,1.05,.10,2.10,.045,.022,MO)
bx((P0,PS),(P0,PN),PS-(z0_+z1_)/2,2.105,1.12,.11,.05,.025,MH)
l0,l1,ly0,ly1=1.80,4.62,.74,2.18; o0,o1=4.86,5.80; owall(*SW_,doors=[(o0-.11,o1+.11)],holes=[(l0,l1,ly0,ly1)],low=(l0-.12,l1+.12),seams=(.9,)); dadop(*SW_,[.04,.86,l0-.14]); dadop(*SW_,[l0,3.21,l1],.21,.62); dadop(*SW_,[o1+.13,6.36]); door(*SW_,o0,o1,2.05,o1-.07)
for u in (l0-.06,l1+.06): bx(*SW_,u,(.17+2.28)/2,.12,2.12,.05,.025,MO)
bx(*SW_,(l0+l1)/2,2.26,l1-l0+.26,.16,.055,.027,MH); bx(*SW_,(l0+l1)/2,2.35,l1-l0+.34,.03,.09,.045,MH); bx(*SW_,(l0+l1)/2,ly0-.03,l1-l0+.26,.05,.10,.04,MH,r=.01)
for i in range(12): bx(*SW_,l0+(l1-l0)*i/11,(ly0+ly1)/2,.036,ly1-ly0,.055,-.012,MO,r=.007)
for y in (ly0+.012,.985,1.235,1.485,1.735,1.985,ly1-.012): bx(*SW_,(l0+l1)/2,y,l1-l0,.034,.050,-.012,MH,r=.007)
R.flat((xE-l0,ly1,zS+.02),(-(l1-l0),0,0),(0,-(ly1-ly0),0),GLA)
# the brass rail before it
R.tag='brass'
for x in (1.72,-.02,-1.62): R.lathe([(0,1.012),(.024,1.006),(.031,.985),(.024,.960),(.019,.950),(.019,.665),(.027,.655),(.030,.635),(.027,.615),(.019,.605),(.019,.05),(.028,.035),(.045,.018),(.050,0)],(x,0,2.55),BR,n=20)
R.tube([(1.86,.985,2.55),(-1.76,.985,2.55)],.021,BR,n=16); R.tube([(1.80,.635,2.55),(-1.70,.635,2.55)],.013,BR,n=12)
for x in (1.87,-1.77): R.lathe([(0,.03),(.024,.026),(.027,0),(.024,-.026),(0,-.03)],(x,.985,2.55),BR,n=14,axis='x')
# ---- the ceiling
R.tag='ceil'; R.flat((xW,H,zS),(xE-xW,0,0),(0,0,zN-zS),V(WA,rot=1,base=.022,gloss=5.,dull=.44)); bX=(-1.5,.1,1.7); bZ=(-1.0,.95)
for x in bX: R.box((x,H-.045,0),(.15,.09,zS-zN),V(MO,rot=0),r=.012); R.box((x,H-.02,0),(.21,.04,zS-zN),V(MO,rot=0),r=.01)
for z in bZ: R.box((.1,H-.041,z),(xE-xW,.082,.15),MH,r=.012); R.box((.1,H-.018,z),(xE-xW,.036,.21),MH,r=.01)
gx,gz=(xW+.12,*bX,xE-.12),(zN+.12,*bZ,zS-.12)
for i in range(4):
    for j in range(3):
        x0,x1,z0,z1=gx[i]+.16,gx[i+1]-.16,gz[j]+.16,gz[j+1]-.16; [R.box(((x0+x1)/2,H-.008,z),(x1-x0,.016,.022),MH,r=.004) for z in (z0,z1)]; [R.box((x,H-.008,(z0+z1)/2),(.022,.016,z1-z0),V(MO,rot=0),r=.004) for x in (x0,x1)]
# ---- on the walls
R.tag='things'
def disc(o,ax,ay,r,sp,n=28,cut=1.): t=(np.arange(n)+.5)/n*2-1; X,Y=np.meshgrid(t,t); R.flat(o-ax*r+ay*r,ax*2*r,-ay*2*r,sp,n,n,cut=(X**2+Y**2)>cut)
def clock(at):
    x,y,z=at; o=np.array(at,float); B=len(R.L); s=np.array([.246,.27]); t=(np.arange(36)+.5)/36*2-1; X,Y=np.meshgrid(t,t); R.flat((-s[0],s[1],.040),(2*s[0],0,0),(0,-2*s[1],0),S('o_clock',.44,(1,.97,.9),res=1000,gloss=1.4,dull=.12),36,36,cut=(X**2+Y**2)>.97)
    a=np.linspace(0,2*pi,49); R.tube(np.stack([.240*np.cos(a),.264*np.sin(a),np.full(49,.042)],1),.016,BR,n=10); R.tube(np.stack([.258*np.cos(a),.283*np.sin(a),np.full(49,.026)],1),.022,V(BR,base=.042),n=10)
    for k in (1,-1): R.lathe([(0,k*.375),(.014,k*.369),(.020,k*.352),(.012,k*.334),(.021,k*.318),(.026,k*.296)][::k],(0,0,.026),BR,n=14)
    turn(R,B,0,at)
clock((-2.46,1.82,zN))
def frame_(at,face,w,h,spec):
    B=len(R.L); F=S('wood',.045,(1.2,.85,.62),edge=1.2,edge_w=.005,res=620,gloss=2.,dull=.26)
    for x,y,a,b in ((0,h/2+.018,w+.072,.036),(0,-h/2-.018,w+.072,.036),(-w/2-.018,0,.036,h),(w/2+.018,0,.036,h)): R.box((x,y,.018),(a,b,.036),V(F,rot=int(a>b)),r=.010)
    R.flat((-w/2,h/2,.014),(w,0,0),(0,-h,0),spec); turn(R,B,np.arctan2(face[0],face[1]),at)
frame_((2.71,1.80,zN),(0,1),.44,.70,S('o_portrait',.095,(1,.96,.86),res=1100,gloss=1.2,dull=.12))
B_=len(R.L); R.box((0,0,.022),(.165,.265,.044),BD,r=.006,specs={'Z':S('o_box',.20,(1.05,.95,.8),res=900,gloss=1.6,dull=.3)}); turn(R,B_,pi/2,(xW,1.58,-1.05)); R.lathe([(0,.010),(.010,.008),(.013,0)],(xW+.046,1.525,-1.05),S('plain',1.6,(1.2,.75,.25),kind='glow',res=300),n=12,axis='x')
R.box((xW+.105,1.62,.82),(.20,.026,1.10),V(MO,rot=0),r=.005)
for z in (.42,1.22): R.box((xW+.05,1.575,z),(.10,.07,.026),MO,r=.008); R.box((xW+.10,1.592,z),(.12,.035,.024),MO,r=.008)
_n0=len(R.L); row(R,(xW+.10,1.16),(xW+.10,.46),1.633,pi/2,hs=(.225,.255),d=.15); [q.__setitem__('spec',V(q['spec'],base=q['spec']['base']*.45,tint=q['spec']['tint']*np.array([1.05,.80,.62],'f'))) for q in R.L[_n0:]]
def osconce(at,face):
    f=np.array([face[0],0,face[1]],float); s=np.cross([0,1,0],f); p=np.array(at,float); B=len(R.L); R.lathe([(0,.026),(.020,.024),(.034,.014),(.040,0)],(0,0,0),BR,n=20,axis='z',); [setattr(R,'_',0)]; turn(R,B,np.arctan2(f[0],f[2]),tuple(p)); R.lathe([(.014,.10),(.010,.07),(.016,.05),(.010,.02)],tuple(p+f*.014),BR,n=12); R.lathe([(.010,-.03),(.016,-.06),(.008,-.09),(0,-.105)],tuple(p+f*.014),BR,n=12)
    t=np.linspace(0,1,12); R.tube([p+f*(.02+.13*k)+np.array([0,-.055*np.sin(k*pi)*1.,0])+np.array([0,.03*k,0]) for k in t],.007,BR,n=10); e=p+f*.15; R.lathe([(.013,.10),(.013,.045),(.024,.04),(.026,.03),(.010,.022)],tuple(e),BR,n=14); shade(R,(e[0],0,e[2]),e[1]+.235,e[1]+.09,.040,.074,power=1.35,n=24,pleat=.10,tint=(1.,.64,.28)); R.lights.append(dict(at=(e[0],e[1]+.15,e[2]),w=44,c=(1,.58,.26),r=.035))
osconce((xE,1.80,-1.92),(-1,0)); osconce((-2.76,1.80,zS),(0,-1))
_l0=len(R.lights); osconce((5.05,1.76,PN),(0,1)); osconce((7.2,1.76,PS),(0,-1))
frame_((6.35,1.62,PN),(0,1),.78,.52,S(BUNG+'/tex/boat.png',.20,(1,.95,.85),res=420,gloss=1.2,dull=.12)); frame_((5.9,1.62,PS),(0,-1),.44,.60,S(BUNG+'/tex/pano.png',.16,(1,.93,.80),res=360,gloss=1.2,dull=.12,crop=(.36,.0,.52,1.)))
# ---- the desk: he sits on its south side
R.tag='desk'; T=.805; DW=S('o_wall',.027,(1.0,.94,1.0),soft=1.1,res=620,gloss=3.8,dull=.36,edge=.5,edge_w=.006); DZ=V(DW,rot=1)
def handle(x,y,z,w=.085): k=np.linspace(-1,1,13); R.tube([(x+w/2*q,y-.022*(1-q**4),z+.020*(1-q**6)) for q in k],.0036,BR,n=8); [R.lathe([(0,.012),(.007,.010),(.010,0)],(x+s*w/2,y,z),BR,n=12,axis='z') for s in (-1,1)]
R.box((0,T-.024,-.87),(2.16,.048,1.16),V(DZ,edge=.9,gloss=5.),r=.014,n=2); R.box((0,T-.058,-.87),(2.08,.022,1.08),DZ,r=.008)
def tooled(a,u,v,r):
    d=np.minimum(np.minimum(u,u[-1]-u)[None],np.minimum(v,v[-1]-v)[:,None]); s=np.where((np.minimum(u,u[-1]-u)[None])<(np.minimum(v,v[-1]-v)[:,None]),v[:,None],u[None]); k=((np.abs(d-.022)<.0016)|(np.abs(d-.036)<.0010)|((np.abs(d-.029)<.0045)&(np.sin(s/.011*pi)>.2)))[...,None]; return a*(1-.75*k)+k*np.array([.30,.185,.06])*.75
R.flat((-.95,T+.0012,-1.32),(1.90,0,0),(0,0,.90),S('o_desk',.026,(1.05,.90,.74),soft=1.2,res=560,gloss=4.2,dull=.46,fn=tooled))
for s in (-1,1):
    x0,x1=(-1.0,-.44) if s<0 else (.44,1.0); R.box(((x0+x1)/2,(T-.07)/2,-.87),(x1-x0,T-.07,1.0),DW,r=.008,sides='xXzZ'); R.box(((x0+x1)/2,.05,-.87),(x1-x0+.05,.10,1.05),DZ,r=.010); R.box(((x0+x1)/2,.11,-.87),(x1-x0+.03,.02,1.03),DZ,r=.006)
    for i,(y0,y1) in enumerate(((.14,.36),(.375,.555),(.57,.725))): R.box(((x0+x1)/2,(y0+y1)/2,-.363),(x1-x0-.06,y1-y0,.022),DZ,r=.005); panel((x0,-.352),(x1,-.352),.045,x1-x0-.045,y0+.012,y1-.012,w=.012,d=.005,inner=False); handle((x0+x1)/2,(y0+y1)/2+.012,-.348)
    a,b=((-1.0,-1.37),(-1.0,-.37)) if s<0 else ((1.0,-.37),(1.0,-1.37)); panel(a,b,.05,.95,.16,.71,w=.07,d=.014); [R.lathe([(.020,.735),(.026,.72),(.022,.70),(.026,.66),(.020,.62),(.018,.40),(.024,.22),(.030,.14),(.030,.12)],(q[0]+s*.004,0,q[1]),MO,n=12) for q in (a,b)]
R.box((0,.655,-.375),(.88,.14,.03),DZ,r=.005); [ (R.box((x,.655,-.362),(.40,.115,.02),DZ,r=.005),handle(x,.665,-.351,.07)) for x in (-.215,.215)]; R.box((0,.38,-1.35),(.90,.70,.03),DW,r=.004)
panel((1.0,-1.37),(-1.0,-1.37),.05,.50,.16,.71,w=.07,d=.014); panel((1.0,-1.37),(-1.0,-1.37),.52,1.48,.16,.71,w=.07,d=.014); panel((1.0,-1.37),(-1.0,-1.37),1.50,1.95,.16,.71,w=.07,d=.014)
# its lamp
lx,lz=-.80,-.72; R.lathe([(.012,T+.36),(.012,T+.33),(.018,T+.325),(.018,T+.12),(.024,T+.105),(.019,T+.09),(.022,T+.055),(.030,T+.048),(.075,T+.040),(.083,T+.030),(.085,T+.002)],(lx,0,lz),V(BR,base=.020),n=28)
dome=[(r_:=.158*np.sin(t),T+.315+.105*np.cos(t)) for t in np.linspace(.06,pi/2,12)]; R.lathe(dome,(lx,0,lz),EBON,n=36); R.lathe([(q[0]*.975,q[1]-.004) for q in dome[::-1]],(lx,0,lz),S('plain',1.5,(1.05,.70,.34),kind='glow',res=300,fn=lambda a,u,v,r:a*(.35+1.1*(v/v[-1])**1.5)[:,None,None]),n=36); R.tube([(lx+.158*np.cos(a),T+.315,lz+.158*np.sin(a)) for a in np.linspace(0,2*pi,37)],.004,BR,n=6); R.lathe([(0,T+.462),(.008,T+.456),(.011,T+.445),(.006,T+.434),(.014,T+.428),(.016,T+.420)],(lx,0,lz),BR,n=14)
R.lathe([(0,T+.385),(.020,T+.375),(.027,T+.35),(.020,T+.325),(.012,T+.315)],(lx,0,lz),S('plain',3.4,(1.2,.82,.42),kind='glow',res=200),n=14); R.lights.append(dict(at=(lx,T+.30,lz),w=62,c=(1,.62,.32),r=.03))
# the papers, the telephone, the ashtray
for i in range(5): R.box((-.36+R.r.normal(0,.006),T+.004+i*.0085,-.80+R.r.normal(0,.006)),(.43-.006*i,.0085,.33-.004*i),S('plain',.36,(1.03,.96,.82),res=400,fn=pages),yaw=-.16+R.r.normal(0,.03),r=.003)
B_=len(R.L); n_=9; g=np.linspace(-.5,.5,n_); X,Z_=np.meshgrid(g*.42,g*.322); R.add(np.stack([X,.0025+.006*(np.abs(X)/.21)**4+.003*np.sin(X*14+Z_*9),Z_],2),S('o_paper',.36,(1.03,.97,.86),res=1000)); turn(R,B_,-.18,(-.36,T+.044,-.80))
def phone(at,yaw):
    B=len(R.L); 
    for y,w,d in ((.012,.20,.165),(.030,.185,.150),(.050,.160,.125),(.072,.135,.098)): R.box((0,y,0-.0),(w,.030,d),BLK,r=.012,n=2)
    for s in (-1,1): R.box((s*.048,.100,-.012),(.020,.040,.050),BLK,r=.007); R.box((s*.048,.118,-.012),(.022,.016,.080),BLK,r=.006)
    t=np.linspace(-1,1,15); R.tube([(.105*q,.133+.012*(1-q*q),-.012) for q in t],[.0125+.003*abs(q)**6 for q in t],BLK,n=12); [R.lathe([(0,.020),(.026,.018),(.030,.008),(.030,-.010),(.022,-.022),(.012,-.030)],(s*.112,.122,-.012),BLK,n=18) for s in (-1,1)]
    c=np.array([0,.062,.068]); th=.95; ay=np.array([0,np.cos(th),-np.sin(th)]); ax=np.array([1.,0,0]); nn=np.cross(ax,ay); nn*=np.sign(nn[2]); a=np.linspace(0,2*pi,29); ring=lambda r,h:c+nn*h+r*(np.cos(a)[:,None]*ax-np.sin(a)[:,None]*ay)
    def dial(q,u,v,r): return q
    R.add(np.stack([ring(r,h) for r,h in ((.0001,.013),(.014,.013),(.017,.0125),(.044,.011),(.048,.008),(.050,0))]),V(BLK,base=.016),.3,.06)
    for i in range(10): t=-.6+i*.52; p=c+nn*.0118+.0325*(np.cos(t)*ax+np.sin(t)*ay); b=np.linspace(0,2*pi,11); R.add(np.stack([np.stack([p+nn*.0008]*11),p+nn*.0008+.0068*(np.cos(b)[:,None]*ax-np.sin(b)[:,None]*ay)]),S('plain',.34,(1,.95,.82),res=600),.04,.007)
    R.add(np.stack([np.stack([c+nn*.0142]*29),ring(.013,.0142)]),S('plain',.40,(1,.95,.82),res=600),.08,.013)
    t=np.linspace(0,1,150); P=np.stack([-.112-.030*np.sin(t*pi)-.0*t,.095*(1-t)**2+.010,-.012+.05*t+.0*t],1); P+=np.stack([.0055*np.cos(t*110),.0055*np.sin(t*110)+.004,0*t],1); R.tube(P,.0019,BLK,n=5); turn(R,B,yaw,at)
phone((.22,T,-1.02),.12)
R.lathe([(.058,T+.036),(.064,T+.037),(.066,T+.033),(.064,T+.004),(.060,T)],(.70,0,-.86),BR,n=30); R.lathe([(.058,T+.036),(.055,T+.012),(.045,T+.007),(0,T+.006)][::-1],(.70,0,-.86),V(BR,base=.042),n=30)
# ---- his chair
R.tag='chair'
def big_chair(at,yaw):
    B=len(R.L); W=V(MO,base=.030)
    for i in range(5): a=i*2*pi/5+.3; d=np.array([np.sin(a),0,np.cos(a)]); R.tube([np.array([0,.125,0])+d*.03,np.array([0,.115,0])+d*.16,np.array([0,.085,0])+d*.30],[.026,.022,.017],W,n=10); R.lathe([(0,.012),(.024,.011),(.027,0),(.024,-.011),(0,-.012)],tuple(d*.305+np.array([0,.028,0])),BLK,n=14,axis='x'); R.tube([d*.30+[0,.085,0],d*.30+[0,.045,0]],.008,BR,n=8)
    R.lathe([(.05,.40),(.030,.38),(.027,.20),(.040,.18),(.045,.15),(.045,.10),(.03,.085)],(0,0,0),W,n=18); R.box((0,.375,.0),(.44,.03,.42),W,r=.006)
    R.box((0,.435,-.01),(.58,.115,.56),HIDE,r=.030,n=7,bulge=.0); R.box((0,.492,-.02),(.52,.03,.48),HIDE,r=.014,n=8,bulge=.018,sides='YxXzZ')
    th=.085; c,s=np.cos(th),np.sin(th); pt=lambda x,y,z:np.array([x,.42+y*c-z*s,.265+y*s+z*c]); n,m=17,13
    def face(sg,rr=.048):
        P=np.zeros((n,m,3))
        for i in range(n):
            for j in range(m): x=(j/(m-1)*2-1); y=1-i/(n-1); w=.275*(1+.03*y); yy=1.05*y-(.045*x*x if y>.99 else 0)-.045*x*x*max(0,(y-.8)/.2); P[i,j]=pt(sg*x*w,yy,sg*(rr+.014*np.cos(x*pi/2)*np.sin(np.clip(y,0,1)*pi)**.5))
        return P
    F,K=face(-1),face(1); R.add(F,V(HIDE,off=(.2,.1))); R.add(K,V(HIDE,off=(.7,.3)))            # -z is the way he looks: F is where he leans
    e=lambda P,Q:R.add(np.stack([P,(P+Q)/2+0,Q],1)[::1],V(HIDE,base=.024)); 
    R.add(np.stack([K[:,0],(K[:,0]+F[:,-1])/2,F[:,-1]],1)[:, ::-1],V(HIDE,base=.024)); R.add(np.stack([F[:,0],(F[:,0]+K[:,-1])/2,K[:,-1]],1)[:, ::-1],V(HIDE,base=.024)); R.add(np.stack([K[0],(K[0]+F[0,::-1])/2+[0,.012,0],F[0,::-1]],0)[::-1],V(HIDE,base=.028))
    st=V(BR,res=420,base=.09)
    for P,sg in ((F,-1),(K,1)):
        nn=pt(0,0,sg)-pt(0,0,0)
        for j in (0,m-1):
            L=P[:,j]; q=np.interp(np.arange(0,1.0,.034),np.linspace(0,1.05,n),np.arange(n)); xin=.022*(1 if j==0 else -1)*(-1 if sg>0 else 1)*-1
            for k in q: i=int(k); f=k-i; p=L[i]*(1-f)+L[min(i+1,n-1)]*f; mid=P[min(int(round(k)),n-1),m//2]; d=mid-p; d/=np.linalg.norm(d); stud(p+d*.022+nn*.004,nn,st)
        for t in np.linspace(.07,.93,14): k=t*(m-1); i=int(k); f=k-i; p=P[0,i]*(1-f)+P[0,min(i+1,m-1)]*f; q=P[1,i]*(1-f)+P[1,min(i+1,m-1)]*f; d=(q-p)/np.linalg.norm(q-p); stud(p+d*.022+nn*.004,nn,st)
    for t in np.arange(-.26,.27,.034): stud(np.array([t,.395,-.292]),(0,0,-1),st); 
    for t in np.arange(-.25,.24,.034): stud(np.array([-.292,.395,t]),(-1,0,0),st); stud(np.array([.292,.395,t]),(1,0,0),st)
    turn(R,B,yaw,at)
big_chair((.10,0,.13),0.)
# ---- the file cabinet
R.tag='things'; cx,cz,ch=2.74,-1.47,1.090; R.box((cx,(ch-.02)/2,cz),(.60,ch-.02,.64),DW,r=.008,sides='xXzZY'); R.box((cx,ch-.012,cz),(.64,.024,.68),V(DZ,gloss=2.4),r=.008); R.box((cx,.04,cz),(.63,.08,.67),DZ,r=.008)
for i in range(3):
    y0,y1=.11+i*.325,.42+i*.325; R.box((cx,(y0+y1)/2,cz+.322),(.54,y1-y0,.022),DZ,r=.006); panel((cx-.27,cz+.333),(cx+.27,cz+.333),.012,.528,y0+.012,y1-.012,w=.012,d=.004,inner=False); handle(cx,(y0+y1)/2-.03,cz+.336,.12); R.box((cx,(y0+y1)/2+.065,cz+.337),(.085,.050,.008),BR,r=.002); R.flat((cx-.034,(y0+y1)/2+.084,cz+.3416),(.068,0,0),(0,-.036,0),S('plain',.40,(1.03,.95,.76),res=700))
# ---- below the leaded window: the restaurant, two storeys deep
R.tag='hall'; HB,HL=len(R.L),len(R.lights); FY=-3.7; HW=V(LQ,base=.042); X0,X1,Z0,Z1=-6.2,6.2,3.06,11.4
R.wall((X1,Z1),(X0,Z1),FY,HH,HW); R.wall((X0,Z1),(X0,Z0),FY,HH,HW); R.wall((X1,Z0),(X1,Z1),FY,HH,HW); R.flat((X0,HH,Z1),(X1-X0,0,0),(0,0,Z0-Z1),V(HW,base=.05,gloss=2.)); R.flat((X0,FY,Z0),(X1-X0,0,0),(0,0,Z1-Z0),V(CPT,base=.045)); R.wall((X0,Z0),(X1,Z0),FY,-.2,HW)
for x in (-3.6,-1.2,1.2,3.6): R.box((x,HH-.06,(Z0+Z1)/2),(.16,.12,Z1-Z0),V(MO,rot=0),r=.012)
for z in (5.0,7.2,9.4): R.box((0,HH-.05,z),(X1-X0,.10,.14),MH,r=.012)
GY=-.95; GZ=9.5; R.flat((X0,GY,GZ),(X1-X0,0,0),(0,0,Z1-GZ),V(CPT,base=.045)); R.box((0,GY-.14,GZ-.04),(X1-X0,.30,.10),MH,r=.012); R.flat((X0,GY-.28,Z1),(X1-X0,0,0),(0,0,GZ-Z1),V(HW,base=.04)); R.box((0,GY+.86,GZ),(X1-X0,.06,.09),V(MH,gloss=2.6),r=.018); R.box((0,GY+.10,GZ),(X1-X0,.05,.07),MH,r=.008)
BAL=S('plain',.42,(1.04,.95,.78),res=150,gloss=.8,dull=.3)
for x in np.arange(X0+.12,X1,.155): R.lathe([(.018,GY+.83),(.026,GY+.80),(.014,GY+.77),(.017,GY+.62),(.030,GY+.42),(.026,GY+.32),(.012,GY+.27),(.024,GY+.22),(.018,GY+.12)],(x,0,GZ),BAL,n=8)
for x in (-6.1,-3.05,0,3.05,6.1): R.box((x,(HH+FY)/2,GZ+.0),(.20,HH-FY,.20),V(MO,base=.034),r=.02)
def small_chandelier(x,z,y):
    R.tube([(x,HH-.1,z),(x,y+.35,z)],.009,BR,n=6); R.lathe([(.02,y+.40),(.045,y+.34),(.025,y+.24),(.06,y+.10),(.03,y-.02),(.045,y-.08),(0,y-.14)],(x,0,z),BR,n=14)
    for i in range(8):
        a=i*pi/4; d=np.array([np.sin(a),0,np.cos(a)]); R.tube([np.array([x,y+.02,z])+d*.05,np.array([x,y-.07,z])+d*.22,np.array([x,y-.02,z])+d*.40,np.array([x,y+.06,z])+d*.42],.008,BR,n=6); e=np.array([x,y+.06,z])+d*.42; R.lathe([(.03,0),(.012,-.02)],tuple(e),BR,n=8); shade(R,(e[0],0,e[2]),e[1]+.17,e[1]+.05,.030,.058,n=12,tint=(1.,.62,.27))
    R.lights.append(dict(at=(x,y+.16,z),w=70,c=(1,.57,.24),r=.35))
small_chandelier(1.9,6.3,.55); small_chandelier(-1.7,7.2,.75); small_chandelier(.2,8.6,-.6); small_chandelier(-4.3,6.0,.2); small_chandelier(4.6,8.0,.4)
for x in (-4.6,-1.5,1.5,4.6): sconce((x,.75,Z1),(0,-1)); R.box((x+1.5,.7,Z1-.02),(.9,.62,.03),V(MO,base=.034),r=.01); R.flat((x+1.5+.39,.95,Z1-.037),(-.78,0,0),(0,-.5,0),S(BUNG+'/tex/boat.png',.4,res=160))
def lowered(f,dy): B,L=len(R.L),len(R.lights); f(); [q.__setitem__('P',q['P']+np.array([0,dy,0])) for q in R.L[B:]]; [l.__setitem__('at',(l['at'][0],l['at'][1]+dy,l['at'][2])) for l in R.lights[L:]]
def spread(): 
    for i,(x,z,ch_) in enumerate(((.9,5.0,[(1.6,5.0),(.2,5.0)]),(-1.1,5.3,[(-1.8,5.3),(-1.1,6.0)]),(2.9,5.6,[(3.6,5.6),(2.2,5.5)]),(.1,6.9,[(.8,6.9),(-.6,6.9)]),(-2.9,6.7,[(-2.9,7.4),(-2.2,6.6)]),(2.2,7.6,[(2.9,7.6),(1.5,7.7)]),(-4.7,5.2,[(-4.0,5.2)]),(4.7,6.7,[(4.0,6.7)]),(-1.4,8.4,[(-.7,8.4),(-2.1,8.4)]),(3.9,8.8,[(3.2,8.8)]),(.9,9.0,[(1.6,9.0)]))): cloth_top(x,z,.45,seed=i); tlamp(x+.05,.7635,z,1.15); [ (dchair(a,b,np.arctan2(a-x,b-z)+pi),setting(x+(a-x)*.38,z+(b-z)*.38,np.arctan2(a-x,b-z),full=False)) for a,b in ch_]
lowered(spread,FY)
def upper():
    for i,x in enumerate((-4.4,-1.6,1.3,4.2)): cloth_top(x,10.45,.42,seed=20+i); tlamp(x,.7635,10.45,1.1)
lowered(upper,GY)
for l in R.lights[HL:]: l['w']*=1.9
# ---- outside the river window: gallery, rail, fore deck
R.tag='deck'; WET=S('wood',.030,(1.1,.95,.85),res=300,gloss=2.6,dull=.18)
for i in range(9): R.box((0,-.07,-3.08-i*.142),(26,.04,.136),V(WET,rot=1),r=.005,sides='YzZ')
for y,r in ((.98,.030),(.66,.018),(.34,.018)): R.tube([(-13,y,-4.22),(13,y,-4.22)],r,WHITE,n=12)
for x in np.arange(-12.3,12.6,1.42): R.lathe([(.030,.98),(.026,.95),(.026,.02),(.045,.01),(.045,-.05)],(x,0,-4.22),WHITE,n=12); R.lathe([(.034,1.015),(.040,.98),(.034,.945)],(x,0,-4.22),WHITE,n=12)
R.box((0,2.72,-3.7),(26,.05,1.5),V(WET,rot=1,base=.05),r=.01); [R.box((x,2.66,-3.7),(.08,.08,1.45),V(MO,rot=0),r=.01) for x in np.arange(-12.5,12.6,1.25)]; R.box((0,2.62,-4.42),(26,.14,.05),MH,r=.01); R.wall((5.5,-3.02),(-5.5,-3.02),-1.1,2.7,V(WHITE,base=.10),[(5.5-1.9,5.5+1.68,.64,2.27)])
for i in range(24): R.box((0,-1.05,-4.4-i*.175),(20,.04,.168),V(WET,rot=1),r=.005,sides='YzZ')
for y,r in ((-.10,.028),(-.42,.016),(-.72,.016)): R.tube([(-4.6,y,-4.5),(-4.6,y,-8.5),(4.6,y,-8.5),(4.6,y,-4.5)] if 0 else [(-9.8,y,-8.5),(9.8,y,-8.5)],r,WHITE,n=10)
for x in np.arange(-9.2,9.3,1.533): R.lathe([(.026,-.10),(.022,-.13),(.022,-1.02),(.04,-1.03)],(x,0,-8.5),WHITE,n=10)
R.box((3.0,-.50,-7.6),(.80,1.06,.62),V(WHITE,base=.26),r=.02,n=2); R.box((3.0,.05,-7.6),(.90,.05,.72),V(WHITE,base=.30),r=.015); R.lathe([(.05,.24),(.12,.22),(.12,.18),(.09,.17),(.09,.07)],(3.0,0,-7.6),BR,n=16)
R.lights.append(dict(at=(-1.6,2.45,-3.7),w=9,c=(1,.62,.30),r=.06)); R.lights.append(dict(at=(2.4,2.45,-3.7),w=9,c=(1,.62,.30),r=.06)); R.lights.append(dict(at=(0,1.6,-7.),w=10,c=(.6,.72,1.),r=.6))
# ---- the night over the river, as he painted it from the window
R.tag='out'; o,B3,ff=basis(CAMS['river']); o=o-np.array([0,5.1,0]); D=46.; hx,hy=1024/ff*D,576/ff*D; tl=o-B3[:,2]*D-B3[:,0]*hx+B3[:,1]*hy; tl[1]+=0
RV=lambda f='river.png',**k:S(OFF+'/tex/'+f,1.,kind='glow',res=2048/(2*hx)*1.,fn=lambda a,u,v,r:a*1.25,**k); R.flat(tl,B3[:,0]*2*hx,-B3[:,1]*2*hy,RV('river_w.png'))
for sd in (-1,1):          # round both sides the shore goes on, each piece bent further toward the boat: on the right the oaks go on, on the left the quay comes nearer (omats.py right_bank, left_bank)
    p=tl+(B3[:,0]*2*hx if sd>0 else 0); a=0.
    for k in range(3):
        a+=np.radians(26); d_=np.array([sd*np.cos(a),0,np.sin(a)])*2*hx*.13; o_=p if sd>0 else p+d_; R.flat(o_,d_*sd,-B3[:,1]*2*hy,RV('river_r.png',crop=(k/3,0,(k+1)/3,1)) if sd>0 else RV('river_l.png',crop=(1-(k+1)/3,0,1-k/3,1))); p=p+d_
for at in ((1.7,1.85,1.3),(-1.7,1.85,.7),(.5,1.9,-2.0)): R.lights.append(dict(at=at,w=34,c=(1,.61,.31),r=.45))
for l in R.lights[_l0:_l0+2]: l['w']*=.8
R.suns=[]; R.sky=[dict(at=(.11,1.45,zN-.06),size=(3.5,1.6),face=(0,0,1),e=.05,c=(.55,.68,1.))]
exec(open(BUNG+'/tail.py').read())
