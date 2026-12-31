"""D'Ambrosio's, the formal dining room and the way in: x east, -z north, metres"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import sys; sys.path.insert(0,BUNG)
from things import *
RES={'walls':.80,'hall':.62,'bar':.5,'ceil':.45,'out':1.}; RS=.92; EXPO=2.1; GRADE=[1.06,.97,.86]
R=Room(7); R.lights=[]
def grain(a,u,v,r):
    """one lacquered board beside the next"""
    n=max(1,int(u[-1]/.19)); k=np.repeat(r.normal(1,.09,n+1),2)[None]; x=np.linspace(0,2*n,len(u)).astype(int)%k.shape[1]; seam=np.minimum((u/(u[-1]/n))%1,1-(u/(u[-1]/n))%1)*(u[-1]/n); return a*k[:,x][...,None]*(1-.55*np.exp(-(seam/.0022)**2))[None,:,None]
LQ=S('wood',.036,(1.12,.88,.70),res=560,gloss=1.5,dull=.30,fn=grain,off=(0,0)); MO=S('wood',.040,(1.15,.88,.68),edge=1.0,edge_w=.006,res=600,gloss=2.2,dull=.26); MH=V(MO,rot=1); BR=S('plain',.16,(1.35,.86,.36),res=560,gloss=8.,dull=.24); MARB=S('plaster',.42,(1.0,.93,.84),res=640,gloss=1.8,dull=.16,soft=.55)
def velvet(a,u,v,r):
    h,w=a.shape[:2]; b=cv2.resize(r.random((7,7)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f'),(0,0),1.); n/=n.std()+1e-6; return a*(.72+.65*b+.05*n)[...,None]
def linen(a,u,v,r):
    h,w=a.shape[:2]; n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f'),(0,0),.7); n/=n.std()+1e-6; b=cv2.resize(r.random((max(3,int(v[-1]*3)),max(3,int(u[-1]*3)))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); return a*(1+.022*n+.10*(b-.5))[...,None]
RED=S('plain',.040,(2.5,.34,.30),res=600,fn=velvet,gloss=.25,dull=.55); CPT=S('carpet',.030,(1.35,.85,.9),res=520,off=(0,0)); LIN=S('plain',.60,(1.04,.97,.87),res=520,fn=linen); SIL=S('plain',.30,(1.1,.95,.78),res=700,gloss=7,dull=.22); CHINA=S('plain',.66,(1.03,.97,.88),res=700,gloss=1.2,dull=.14); GLA=S('plain',.5,kind='glass',res=60,gloss=9,dull=.1)
# ---- the shell
R.tag='floor'; R.flat((-15,0,1.05),(6,0,0),(0,0,4.95),CPT); R.flat((-13.4,0,-1.4),(3.0,0,0),(0,0,2.45),V(CPT,off=(1.1,2.3))); R.tag='bar'; R.flat((-14,0,-4.2),(4.6,0,0),(0,0,2.8),S('floor',.08,(1.2,.8,.6),res=500,gloss=1.2,dull=.3,off=(0,0)))
R.tag='walls'; HH=3.3
def panel(a,b,u0,u1,y0,y1,w=.036,d=.022,inner=True):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],e[0]]); yaw=np.arctan2(-e[1],e[0])
    def bx(u,y,sx,sy,sz,sp): c=a+e*u+n*sz/2; R.box((c[0],y,c[1]),(sx,sy,sz),sp,yaw,r=.008,sides='ZxXyY')
    for u in (u0+w/2,u1-w/2): bx(u,(y0+y1)/2,w,y1-y0,d,MO)
    for y in (y0+w/2,y1-w/2): bx((u0+u1)/2,y,u1-u0-2*w+.004,w,d,MH)
    if inner:
        k=.055
        for u in (u0+w+k,u1-w-k): bx(u,(y0+y1)/2,.012,y1-y0-2*w-2*k,.010,MO)
        for y in (y0+w+k,y1-w-k): bx((u0+u1)/2,y,u1-u0-2*w-2*k,.012,.010,MH)
def rail(a,b,y,h,d,sp=None):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); c=(a+b)/2+n*d/2; R.box((c[0],y+h/2,c[1]),(L,h,d),sp or MH,np.arctan2(-e[1],e[0]),r=min(h,d)*.4,sides='ZYxXy')
def along(a,b,g0,g1): a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); return tuple(a+e*g0),tuple(a+e*g1)
def wainscot(a,b,spans,H=HH,rows=((.17,.86),(1.06,2.52),(2.72,3.06)),holes=()):
    """boards from floor to ceiling with their mouldings; spans: where between a and b each run of panels goes"""
    R.wall(a,b,0,H,V(LQ,off=(R.r.uniform(0,.3),R.r.uniform(0,1.5))),holes); L=np.linalg.norm(np.array(b,float)-np.array(a,float))
    lows=[(0,L)]
    for h in holes:
        if h[2]<.01: lows=[s for l in lows for s in ((l[0],h[0]-.12),(h[1]+.12,l[1]))]
    for l in lows: rail(*along(a,b,*l),0,.15,.03); rail(*along(a,b,*l),.15,.02,.018); rail(*along(a,b,*l),.93,.055,.036); rail(*along(a,b,*l),.985,.018,.022)
    rail(a,b,2.60,.05,.03); rail(a,b,2.65,.02,.05); rail(a,b,H-.13,.13,.05); rail(a,b,H-.17,.05,.085); rail(a,b,H-.05,.05,.12)
    for u0,u1 in spans:
        for y0,y1 in rows:
            if y1<H and not any(h[0]<u1 and h[1]>u0 and h[2]<y1 and h[3]>y0 for h in holes): panel(a,b,u0+.05,u1-.05,y0,y1)
N=((-15,1.05),(-9,1.05)); wainscot(*N,[(.25,.62),(.62,2.10),(3.90,4.6),(4.6,5.3),(5.3,5.95),(2.12,3.88)],holes=[(2.30,3.70,0,2.30)])
E_=((-9,1.05),(-9,6)); wainscot(*E_,[(.05,1.2),(1.2,3.75),(3.75,4.9)],rows=((1.12,2.52),(2.72,3.06)))
SO=((-9,6),(-15,6)); wainscot(*SO,[(.05,.65),(.65,1.9),(1.9,3.35),(3.35,3.95),(3.95,5.3),(5.3,5.95)])
# the river side: a counter under four tall panes, a brass rail
WW=((-15,6),(-15,1.05)); R.wall(*WW,0,HH,LQ,[(.02,4.62,.90,3.02)]); rail(*WW,HH-.13,.13,.05); rail(*WW,HH-.17,.05,.085); rail(*WW,3.02,.12,.05)
for z in (5.96,4.82,3.68,2.54,1.42): R.box((-15.03,1.96,z),(.075,2.12,.075),MO,r=.014)
R.box((-15.03,2.06,3.69),(.06,.06,4.6),V(MO,rot=0),r=.014); R.box((-15.03,.92,3.69),(.09,.05,4.6),MO,r=.01); R.box((-15.03,3.0,3.69),(.09,.05,4.6),MO,r=.01)
R.box((-14.79,.80,3.72),(.44,.045,4.52),V(MO,rot=0,base=.060,gloss=2.6,dull=.2),r=.012,n=2); R.box((-14.80,.39,3.72),(.36,.78,4.5),V(LQ,rot=0),r=.006,sides='XZz')
for i in range(5): panel((-14.62,5.95-i*.9),(-14.62,5.05-i*.9),.04,.86,.14,.70)
R.box((-14.612,.06,3.72),(.03,.12,4.5),MO,r=.006)
for z in (5.7,4.55,3.4,2.25): R.lathe([(0,1.165),(.018,1.16),(.026,1.145),(.018,1.125),(.022,1.11),(.022,1.0),(.03,.98),(.022,.96),(.022,.85),(.034,.835),(.036,.823)],(-14.93,0,z),BR,n=16)
for y,r in ((1.06,.013),(.94,.008)): R.tube([(-14.93,y,5.98),(-14.93,y,1.30)],r,BR,n=10)
def drape(x,z0,z1,y0,y1,sp,folds=7,amp=.030,tie=None,seed=0,out=1):
    n,m=30,folds*8+1; r=np.random.default_rng(seed); ph=r.uniform(0,6,3); P=np.zeros((n,m,3))
    for i in range(n):
        v=i/(n-1); f=1.
        if tie: k=np.exp(-((v-tie[0])/.20)**2) if v<tie[0] else np.exp(-((v-tie[0])/.8)**2); f=1-(1-tie[1])*k
        for j in range(m): u=j/(m-1); uu=tie[2]+(u-tie[2])*f if tie else u; a=amp*(.6+.4*v)*(1.25-.4*f); P[i,j]=[x+out*(a*np.sin(u*folds*2*pi+ph[0]+.4*np.sin(3*v))+a*.3*np.sin(u*folds*4.2*pi+ph[1])),y1+(y0-y1)*v,z0+(z1-z0)*uu]
    R.add(P[:,::-1] if out>0 else P,sp,abs(z1-z0)*1.8,y1-y0)
CUR=V(RED,base=.034,kind='cloth',res=420); drape(-14.86,1.12,1.66,.86,3.10,CUR,7,.034,(.70,.42,0.),3); drape(-14.93,1.40,1.86,.86,3.06,V(LIN,base=.42,kind='cloth'),6,.02,(.66,.34,0.),4)
R.tube([(-14.90,1.55,1.13),(-14.80,1.50,1.25),(-14.80,1.53,1.38),(-14.88,1.60,1.42)],.012,V(BR,base=.2,gloss=1.),n=8); [R.tube([(-14.80,1.48,1.26),(-14.795,1.36,1.26)],.018,V(BR,gloss=1.),n=8)]; fringe(R,(-14.80,1.36,1.24),(-14.80,1.36,1.28),.10,14,tint=(1.3,.85,.4),base=.22)
# the ceiling: beams and boards
R.tag='ceil'; R.flat((-15,HH,6),(6,0,0),(0,0,-4.95),V(LQ,base=.040))
for x in (-13.5,-12,-10.5): R.box((x,HH-.05,3.52),(.13,.10,4.95),V(MO,rot=0),r=.012)
for z in (2.25,3.5,4.75): R.box((-12,HH-.045,z),(6,.09,.12),MH,r=.012)
# ---- lamps
R.tag='lamps'
def globe(at,r,w=2.4,oval=1.0,p=1.):
    x,y,z=at; pr=[(r*np.sin(t),y+oval*r*np.cos(t)) for t in np.linspace(.05,pi-.45,10)]; R.lathe(pr,(x,0,z),S('plain',1.35*p,(1.05,.70,.36),kind='glow',res=420,fn=lambda a,u,v,r_:a*(.62+.75*np.exp(-((v/v[-1]-.62)/.26)**2))[:,None,None]),n=18); R.lights.append(dict(at=at,w=w,c=(1,.55,.22),r=r))
def chandelier(x,z,y0=2.26):
    R.lathe([(.05,HH-.09),(.065,HH-.12),(.02,HH-.16)],(x,0,z),BR,n=16); R.tube([(x,HH-.12,z),(x,y0+.44,z)],.013,BR,n=10)
    def fl(a,u,v,r): return a*((.78+.30*np.abs(np.sin(u/u[-1]*pi*44)))[None]*(.70+.55*np.exp(-((v/v[-1]-.5)/.33)**2))[:,None])[...,None]
    R.lathe([(.198,y0+.42),(.198,y0+.03)],(x,0,z),S('plain',1.15,(1.05,.72,.38),kind='glow',res=460,fn=fl),n=36)
    for y,h in ((y0+.42,.034),(y0+.01,.034)): R.lathe([(.196,y+h),(.212,y+h),(.216,y+h/2),(.212,y),(.196,y)],(x,0,z),BR,n=36)
    for i in range(12): a=i*pi/6; R.box((x+.205*np.sin(a),y0+.225,z+.205*np.cos(a)),(.010,.40,.010),BR,a,r=.003)
    R.lathe([(.20,y0+.012),(.12,y0-.012),(.03,y0-.028),(.018,y0-.045),(0,y0-.06)],(x,0,z),S('plain',.75,(1.05,.66,.30),kind='glow',res=420,fn=lambda a,u,v,r:a*(.55+.6*(np.abs(np.sin(u/u[-1]*pi*8))>.12))[None,:,None]),n=32); R.lathe([(.022,y0-.035),(.016,y0-.055),(0,y0-.068)],(x,0,z),BR,n=12)
    R.lights.append(dict(at=(x,y0+.2,z),w=34,c=(1,.58,.26),r=.16)); R.lathe([(.02,y0+.60),(.05,y0+.57),(.05,y0+.50),(.02,y0+.46)],(x,0,z),BR,n=16)
    for i in range(6):
        a=i*pi/3+.26; L=.92 if i%2==0 else .66; d=np.array([np.sin(a),0,np.cos(a)]); p=np.array([x,y0+.53,z]); e=p+d*L; R.tube([p,e],.011,BR,n=10); R.lathe([(.018,e[1]+.12),(.040,e[1]+.115),(.043,e[1]+.09),(.030,e[1]+.08),(.034,e[1]-.03),(.026,e[1]-.045),(.010,e[1]-.06),(0,e[1]-.065)],(e[0],0,e[2]),BR,n=16); globe((e[0],e[1]+.175,e[2]),.066,w=3.4)
chandelier(-12.0,3.5)
def sconce(at,face):
    """face: the way it looks, (x,z)"""
    x,y,z=at; f=np.array([face[0],0,face[1]],float); s=np.cross([0,1,0],f); p=np.array(at,float); B=len(R.L); R.lathe([(0,.022),(.022,.02),(.045,.010),(.050,0)],(0,0,0),BR,n=18,axis='z'); turn(R,B,np.arctan2(f[0],f[2]),tuple(p-[0,.20,0]))
    R.tube([p+[0,-.20,0]+f*.01,p+[0,-.25,0]+f*.07,p+[0,-.20,0]+f*.12,p+[0,-.11,0]+f*.12],.009,BR,n=8); R.lathe([(.030,-.075),(.034,-.09),(.018,-.115),(.012,-.14)],tuple(p+f*.12),BR,n=14)
    for q in (-1,1): t=np.linspace(0,5.2,18); rr=.036*(1-t/8.); R.tube([p+[0,-.27,0]+f*.02+s*q*(.045+rr[i]*np.cos(t[i])*1.)+np.array([0,rr[i]*np.sin(t[i])-.02,0]) for i in range(18)],.0045,BR,n=6)
    R.tube([p+[0,-.24,0]+f*.012,p+[0,-.42,0]+f*.012],.007,BR,n=8); globe(tuple(p+f*.12),.078,w=4.2,oval=1.12)
for x,z,f in ((-14.62,1.05,(0,1)),(-11.55,6,(0,-1)),(-13.95,6,(0,-1)),(-9.35,6,(0,-1))): sconce((x,2.02,z),f)
def framed(at,face,w,h,lamp=True):
    B=len(R.L); G=S('plain',.12,(1.3,.80,.32),res=700,gloss=4.5,dull=.36,fn=carved)
    for x,y,a,b in ((0,h/2+.035,w+.14,.075),(0,-h/2-.035,w+.14,.075),(-w/2-.035,0,.075,h),(w/2+.035,0,.075,h)): R.box((x,y,.02),(a,b,.045),V(G,rot=int(a>b)),r=.016,n=2)
    for x,y,a,b in ((0,h/2+.004,w,.012),(0,-h/2-.004,w,.012),(-w/2-.004,0,.012,h),(w/2+.004,0,.012,h)): R.box((x,y,.026),(a,b,.045),BR,r=.004)
    R.flat((-w/2,h/2,.012),(w,0,0),(0,-h,0),S(BUNG+'/tex/boat.png',.60,fn=lambda a,u,v,r:(a*.45+.55*(a@np.array([.35,.55,.1],'f'))[...,None]*np.array([1.18,.98,.70])),res=760,gloss=.8,dull=.24))
    if lamp: R.tube([(0,h/2+.08,.02),(0,h/2+.13,.05),(0,h/2+.13,.11)],.006,BR,n=8); R.lathe([(0,.13),(.020,.128),(.020,-.128),(0,-.13)],(0,h/2+.125,.13),BR,n=12,axis='x'); R.lights.append(dict(at=(at[0]+face[0]*.16,at[1]+h/2+.10,at[2]+face[1]*.16),w=1.5,c=(1,.62,.30),r=.03))
    turn(R,B,np.arctan2(face[0],face[1]),at)
def carved(a,u,v,r): return a*(1+.42*np.sin(u/.016*pi)[None]*np.sin(v/.016*pi)[:,None]+.15*np.sin(u/.005*pi)[None])[...,None]
R.tag='pictures'; framed((-13.64,1.80,1.07),(0,1),1.02,.74); framed((-12.55,1.86,5.965),(0,-1),1.05,.76); framed((-9.03,1.80,3.15),(-1,0),.86,.56,lamp=True)
# ---- the sideboard on the east wall
R.tag='sideboard'
def board(x0,x1,z0,z1,h,doors):
    R.box(((x0+x1)/2,(h-.04)/2,(z0+z1)/2),(x1-x0,h-.04,z1-z0),V(LQ,rot=0),r=.006,sides='xZzY'); R.box(((x0+x1)/2-.015,h-.018,(z0+z1)/2),(x1-x0+.05,.036,z1-z0+.04),MARB,r=.010,n=2); a,b=(x0-.0,z0),(x0-.0,z1); rail(a,b,0,.10,.025); rail(a,b,h-.09,.045,.022); w=(z1-z0)/doors
    for i in range(doors): panel(a,b,i*w+.025,(i+1)*w-.025,.14,h-.12,w=.045); R.tube([(x0-.030,h*.62,z0+(i+.42)*w),(x0-.044,h*.62,z0+(i+.44)*w),(x0-.044,h*.62,z0+(i+.56)*w),(x0-.030,h*.62,z0+(i+.58)*w)],.006,BR,n=8)
board(-9.62,-9.02,1.12,2.02,1.12,2); board(-9.62,-9.02,2.03,5.25,1.0,5)
def decanter(x,y,z,k=0,s=1.): R.lathe([(0,y+.255*s),(.018*s,y+.245*s),(.021*s,y+.23*s),(.012*s,y+.205*s),(.013*s,y+.165*s),(.040*s,y+.12*s),(.047*s,y+.07*s),(.045*s,y+.01*s),(.03*s,y)],(x,0,z),V(GLA,gloss=11),n=16); R.lathe([(.0,y+.085*s),(.041*s,y+.083*s),(.041*s,y+.012*s),(0,y+.010*s)],(x,0,z),S('plain',.10,[(1.6,.6,.15),(1.3,.3,.12),(1.5,.9,.4)][k%3],res=300,gloss=1.5,dull=.15),n=14)
def goblet(x,y,z,h=.17,r=.036,wine=None): b=y+h*.42; R.lathe([(r,y+h),(r*1.06,y+h*.80),(r*.98,y+h*.60),(r*.55,b+.012),(.006,b),(.0045,y+h*.18),(.007,y+.012),(r*.9,y+.004),(r*.92,y+.001)],(x,0,z),GLA,n=14)
def goblet_wine(x,y,z,h=.17,r=.036): goblet(x,y,z,h,r); R.lathe([(0,y+h*.74),(r*.95,y+h*.735),(r*.86,y+h*.58),(r*.45,y+h*.46),(0,y+h*.45)],(x,0,z),S('plain',.05,(2.2,.18,.2),res=300,gloss=1.5,dull=.12),n=12)
for i,z in enumerate((1.28,1.42,1.56,1.70)): decanter(-9.26,1.12,z,i)
R.box((-9.40,1.137,1.88),(.22,.03,.16),V(BROC,base=.05),r=.004)
for i in range(12): goblet(-9.24-(i%2)*.10,1.0,2.22+(i//2)*.105,.13,.032)
for z in (3.62,):                              # the taps
    R.lathe([(.030,1.36),(.034,1.34),(.026,1.32),(.026,1.06),(.045,1.03),(.055,1.0)],(-9.28,0,z),BR,n=18); R.tube([(-9.28,1.36,z-.19),(-9.28,1.36,z+.19)],.022,BR,n=14)
    for d in (-.17,0,.17): R.lathe([(0,1.55),(.012,1.545),(.022,1.52),(.016,1.47),(.013,1.40),(.018,1.37)],(-9.28,0,z+d),BR,n=14); R.tube([(-9.30,1.36,z+d),(-9.36,1.35,z+d),(-9.375,1.28,z+d)],.009,BR,n=8)
def lily(p,way,s=.085):
    p=np.array(p,float); w=np.array(way,float); w/=np.linalg.norm(w); a=np.cross(w,[.3,1,.2]); a/=np.linalg.norm(a); b=np.cross(w,a); PE=S('plain',.66,(1.03,.97,.84),res=420,kind='leaf',fn=lambda q,u,v,r:q*(1-.35*np.exp(-(np.abs(u/u[-1]-.5)[None]/.05)**2)*np.linspace(1,.3,len(v))[:,None])[...,None])
    for i in range(6):
        t=i*pi/3+(.0 if i%2 else .1); d=a*np.cos(t)+b*np.sin(t); g=np.linspace(0,1,7); W_=s*.42*np.array([.25,.62,.95,1.,.78,.42,.05])*(1 if i%2 else .8); C=[p+w*s*(.55*x-.30*x**3*1.5)+d*s*(1.05*x**1.4) for x in g]; side=np.cross(d,w); R.add(np.array([[C[j]+side*W_[j]*q/2+w*abs(q)*W_[j]*.16 for q in (-1,0,1)] for j in range(7)]),PE)
    for i in range(5): t=i*1.257; q=p+w*s*.62+(a*np.cos(t)+b*np.sin(t))*s*.14; R.tube([p,q],.0011,S('plain',.4,(.9,1,.6),res=100),n=4); R.box(q,(.004,.010,.004),S('plain',.10,(1.6,.7,.2),res=100),r=.001)
def flowers(at,n,s,h,sz=.085,vase=True,vr=.04):
    x,y,z=at
    if vase: R.lathe([(vr*.8,y+.11*h/.2),(vr,y+.105*h/.2),(vr*1.05,y+.06*h/.2),(vr*.9,y+.012),(vr*1.1,y+.002)],(x,0,z),BR,n=18)
    o=np.array([x,y+.10*h/.2,z])
    for i in range(n):
        a=i*2.4+R.r.uniform(-.3,.3); e=.35+1.0*((i+.5)/n); d=np.array([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)]); p=o+d*s*R.r.uniform(.75,1.); R.tube([o,(o+p)/2+[0,.01,0],p],.002,S('plain',.07,(.7,1.05,.4),res=100),n=4); lily(p,d+[0,.25,0],sz*R.r.uniform(.8,1.1))
    for i in range(n*4): a=R.r.uniform(0,2*pi); e=R.r.uniform(-.1,1.4); d=np.array([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)]); p=o+d*s*R.r.uniform(.6,1.25); R.tube([o,p],.0013,S('plain',.05,(.7,1.05,.4),res=100),n=4); [leaf(R,o+(p-o)*k,d+R.r.normal(0,.6,3),sz*.62,sz*.24,kind='long') for k in (.6,.8,1.)]
flowers((-9.30,1.0,4.12),15,.34,.34,.115,vr=.085)
def tlamp(x,y,z,s=1.):
    R.lathe([(.007*s,y+.22*s),(.007*s,y+.10*s),(.018*s,y+.08*s),(.008*s,y+.06*s),(.012*s,y+.03*s),(.045*s,y+.015*s),(.052*s,y)],(x,0,z),BR,n=16); shade(R,(x,0,z),y+.33*s,y+.21*s,.038*s,.075*s,power=1.25,n=20,pleat=.12,tint=(1.,.60,.24)); R.lights.append(dict(at=(x,y+.26*s,z),w=1.7*s,c=(1,.54,.20),r=.03))
tlamp(-9.32,1.0,4.62,1.25); candle(R,(-9.45,1.0,4.42),.07,.016); picture(R,(-9.16,1.0,5.0),.24,.26,-pi/2,'gallery',lean=.12,stand=True)
# ---- tables
R.tag='tables'
def cloth_top(x,z,r,sq=False,seed=0):
    q=np.random.default_rng(seed); n=73; a=np.linspace(0,2*pi,n); ph=q.uniform(0,6,4); k=9 if not sq else 8
    rad=lambda t:(np.minimum(r/np.maximum(np.abs(np.cos(t)),1e-6),r/np.maximum(np.abs(np.sin(t)),1e-6)) if sq else r*np.ones_like(t)); rr=rad(a)
    if sq: rr=np.minimum(rr,r*1.36)
    top=np.stack([np.stack([x+rr*f*np.sin(a),np.full(n,.762),z+rr*f*np.cos(a)],1) for f in (0,.5,.96)]); R.add(top,LIN,2*pi*r*.6,r); V_=[(.96,.762,0),(1.,.757,.0),(1.012,.735,.1)]+[(1.02+.10*t,.735-(.735-.16)*t,.1+.9*t) for t in np.linspace(.08,1,12)]
    w=np.sin(a*k+ph[0])+.5*np.sin(a*(k*2+1)+ph[1])+.35*np.sin(a*4+ph[2]); P=np.stack([np.stack([x+(rr*f+.030*w*g)*np.sin(a),np.full(n,y)+(.02*np.sin(a*4+ph[3])*(g>.95)),z+(rr*f+.030*w*g)*np.cos(a)],1) for f,y,g in V_]); R.add(P,LIN,2*pi*r*1.08,.62)
def setting(x,z,an,full=True,y=.7635):
    """a place laid, seen from the chair that faces it at angle an (the way from the table's middle to the chair)"""
    B=len(R.L); R.lathe([(0,.012),(.085,.011),(.098,.016),(.132,.022),(.134,.019),(.10,.006),(.0,.003)],(0,y,0) if 0 else (0,0,0),V(CHINA,fn=gold),n=30); R.box((0,.026,0),(.105,.022,.085),LIN,r=.009,n=3,rough=.002,yaw=.2)
    for k,xx in enumerate((-.165,-.190)): R.box((xx,.0035,.0),(.007,.003,.15),SIL,r=.0014); R.box((xx,.0045,-.09),(.020,.003,.045),SIL,r=.0014)
    for k,xx in enumerate((.165,.190)): R.box((xx,.0035,.02),(.007,.003,.11),SIL,r=.0014); R.box((xx,.0040,-.075),(.016,.002,.10),SIL,r=.0009)
    if full: goblet(.125,0,-.175,.185,.037); goblet(.045,0,-.205,.165,.034); goblet(.185,0,-.115,.145,.030)
    turn(R,B,an,(x,y,z))
def gold(a,u,v,r):
    k=(v/v[-1]); m=(np.abs(k-.47)<.022)|(np.abs(k-.36)<.008); a[m]=(.36,.22,.07); return a
def jar(x,z,y=.7635): R.lathe([(.034,y+.088),(.036,y+.080),(.035,y+.01),(.03,y)],(x,0,z),S('plain',.80,(1.2,.60,.18),kind='glow',res=420,fn=lambda a,u,v,r:a*((.35+1.05*np.exp(-((v/v[-1]-.55)/.26)**2))[:,None]*(.85+.25*np.abs(np.sin(u/u[-1]*pi*11)))[None])[...,None]),n=20); R.lathe([(0,y+.106),(.003,y+.09),(.0055,y+.072),(.002,y+.062)],(x,0,z),S('plain',2.6,(1.35,.74,.24),kind='glow',res=400),n=8); R.lights.append(dict(at=(x,y+.13,z),w=.95,c=(1,.53,.17),r=.02))
def plaque(x,z,num,yaw,y=.7635):
    B=len(R.L); R.box((0,.008,0),(.075,.016,.045),BR,r=.004); R.box((0,.062,0),(.072,.092,.012),BR,r=.004)
    def dig(a,u,v,r): h,w=a.shape[:2]; m=np.zeros((h,w),np.uint8); t=cv2.getTextSize(num,cv2.FONT_HERSHEY_TRIPLEX,1,1)[0]; f=min(w*.62/t[0],h*.5/t[1]); cv2.putText(m,num,(int((w-t[0]*f)/2),int((h+t[1]*f)/2)),cv2.FONT_HERSHEY_TRIPLEX,f,255,max(1,int(f*1.4)),cv2.LINE_AA); k=(m/255.)[...,None]; return a*(1-k)+np.array([.52,.34,.12])*k
    for s in (1,-1): P=[(-s*.029,.101,s*.0068),(s*.058,0,0),(0,-.078,0)]; R.flat(*P,S('plain',.012,(1,.9,.8),res=1300,fn=dig,gloss=.6,dull=.2))
    turn(R,B,yaw,(x,y,z))
def dchair(x,z,yaw,seat=.48):
    B=len(R.L); W=S('wood',.040,(1.2,.85,.65),edge=1.1,edge_w=.005,res=620,gloss=2.,dull=.26); R.box((0,seat-.045,.0),(.45,.09,.43),RED,r=.032,n=5,bulge=.016); R.box((0,seat-.105,0),(.46,.05,.44),W,r=.008)
    for sx in (-.20,.20): R.tube([(sx,seat-.10,.19),(sx,.18,.19),(sx*1.02,0,.195)],[.022,.018,.014],W,n=8); R.tube([(sx,seat-.10,-.19),(sx,.18,-.20),(sx*1.02,0,-.235)],[.022,.018,.014],W,n=8)
    t=-.10; R.box((0,seat+.31,-.225),(.40,.60,.055),RED,r=.024,n=5,bulge=.010,tilt=(t,0))
    c,s=np.cos(t),np.sin(t); pt=lambda xx,yy,zz=0.:np.array([xx,seat+.31+yy*c-zz*s,-.225+yy*s+zz*c])
    for sx in (-1,1): R.tube([pt(sx*.218,-.36),pt(sx*.218,0),pt(sx*.218,.31)],.024,W,n=8)
    k=np.linspace(-.218,.218,9); R.tube([pt(q,.301+.022*np.cos(q/.218*pi/2)) for q in k],.026,W,n=8); R.tube([pt(-.2,-.315),pt(.2,-.315)],.016,W,n=6)
    st=V(BR,res=420,base=.22,gloss=5.)
    for zz,sg in ((.034,1),(-.034,-1)):
        for yy in np.arange(-.27,.285,.036):
            for sx in (-.186,.186): stud(pt(sx,yy,zz),(0,-s*sg,c*sg),st)
        for q in np.arange(-.150,.16,.0375): stud(pt(q,.283,zz),(0,-s*sg,c*sg),st)
    for q in np.arange(-.19,.2,.038): stud(np.array([q,seat-.062,.2185]),(0,0,1),st)
    turn(R,B,yaw,(x,0,z))
def stud(p,n,sp):
    n=np.array(n,float); a=np.cross([0,1,0.01],n); a/=np.linalg.norm(a); b=np.cross(n,a); t=np.linspace(0,2*pi,7); R.add(np.stack([np.stack([p+n*.0042]*7),p+n*.003+.0045*(np.cos(t)[:,None]*a-np.sin(t)[:,None]*b)*1.,p+.0062*(np.cos(t)[:,None]*a-np.sin(t)[:,None]*b)])[:, ::-1],sp,.02,.008)
def dtable(x,z,num,chairs,r=.45,sq=False,clear=(),seed=0,face=0.,lamp=False,own=None):
    cloth_top(x,z,r,sq,seed)
    if own: (fx,fz),(jx,jz),(px,pz)=own; R.r.uniform(0,6); flowers((fx,.7635,fz),6,.10,.13,.072,vr=.030); jar(jx,jz); plaque(px,pz,num,face)      # what stands there leaves room to write
    else: R.r.uniform(0,6); fx,fz=x+.10*np.sin(face+pi*.5),z+.10*np.cos(face+pi*.5); flowers((fx,.7635,fz),6,.115,.14,.080,vr=.032); jar(x-.085*np.sin(face+pi*.5)+.05*np.sin(face),z-.085*np.cos(face+pi*.5)+.05*np.cos(face)); plaque(x+.115*np.sin(face),z+.115*np.cos(face),num,face)
    for i,(cx,cz) in enumerate(chairs):
        d=np.array([cx-x,cz-z]); d/=np.linalg.norm(d); an=np.arctan2(d[0],d[1]); 
        if i not in clear: setting(x+d[0]*(r-.17),z+d[1]*(r-.17),an)
        dchair(cx,cz,an+pi)
dtable(-12.41,2.50,'12',[(-11.71,2.42)],seed=1,face=-1.2,clear=(0,)); dtable(-11.31,3.92,'8',[(-11.98,3.9),(-10.59,3.9)],seed=2,face=2.4); dtable(-13.16,4.22,'6',[(-13.86,4.22),(-12.49,4.22)],seed=3,face=.4)
dtable(-13.55,3.04,'14',[(-14.14,3.02)],r=.37,sq=True,seed=4,face=1.35,clear=(0,),own=((-13.30,3.29),(-13.29,2.95),(-13.26,3.10))); dtable(-14.08,1.80,'4',[(-13.40,1.80)],r=.40,seed=5,face=.8); dtable(-9.99,1.78,'5',[(-10.68,1.80)],r=.40,seed=6,face=-.7)
dtable(-14.14,5.30,'2',[(-13.44,5.28)],r=.42,seed=7,face=2.6); dtable(-9.95,5.34,'9',[(-10.64,5.34)],r=.42,seed=8,face=-2.2)
tlamp(-14.72,.822,2.28,1.); tlamp(-14.72,.822,4.85,1.); R.box((-14.74,.90,2.02),(.06,.17,.20),V(COVER_,base=.03) if 0 else V(BROC,base=.03),r=.006,yaw=.3)
for x,z in ((-9.35,1.0),): pass
# ---- ropes: open to the left, as they stand for guests
R.tag='ropes'
def post(x,z): R.lathe([(0,1.035),(.020,1.03),(.030,1.01),(.030,.99),(.020,.965),(.024,.955),(.027,.94),(.021,.925),(.021,.06),(.030,.05),(.09,.032),(.145,.018),(.155,.008),(.155,0)],(x,0,z),BR,n=22)
def rope(p,q,sag=.14): t=np.linspace(0,1,17); P=np.stack([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t-sag*np.sin(t*pi),p[2]+(q[2]-p[2])*t],1); R.tube(P[1:-1],.020,V(RED,base=.05),n=12); [R.tube(P[a:b],.013,BR,n=10) for a,b in ((0,3),(-3,None))]
for x,z in ((-13.12,1.42),(-12.86,1.50),(-11.58,1.45),(-10.98,1.45)): post(x,z)
rope((-11.56,.93,1.45),(-11.0,.93,1.45)); rope((-13.10,.93,1.42),(-12.88,.93,1.50),.30)
flowers((-13.30,.0,1.36),7,.24,.42,.09,vr=.085)
# ---- the way in: the doorway's casing, the hall, the stand, the bar behind
R.tag='hall'
def frame(a,b,u0,u1,y1,w=.12,d=.035,depth=.14,brass=True):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],e[0]]); yaw=np.arctan2(-e[1],e[0])
    def bx(u,y,sx,sy,sz,off,sp): c=a+e*u+n*off; R.box((c[0],y,c[1]),(sx,sy,sz),sp,yaw,r=.008)
    for u in (u0-w/2,u1+w/2): bx(u,y1/2,w,y1,d,d/2,MO); bx(u,y1/2,w*.35,y1-.1,d+.014,d/2+.007,MO)
    bx((u0+u1)/2,y1+.08,u1-u0+2*w+.04,.16,d+.012,d/2+.006,MH); bx((u0+u1)/2,y1+.18,u1-u0+2*w+.10,.04,d+.05,d/2+.02,MH)
    for u in (u0+.012,u1-.012): bx(u,y1/2,.026,y1,depth,-depth/2,MO)
    bx((u0+u1)/2,y1-.012,u1-u0,.026,depth,-depth/2,MH)
    if brass:
        for u in (u0+.028,u1-.028): bx(u,y1/2-.01,.012,y1-.03,.022,-.02,BR)
        bx((u0+u1)/2,.006,u1-u0-.05,.012,.06,-depth/2,BR)
frame(*N,2.30,3.70,2.30)
HN=((-13.4,-1.4),(-10.4,-1.4)); wainscot(*HN,[(.05,.85),(1.80,2.4),(2.4,2.95)],H=2.75,rows=((.17,.86),(1.06,2.35)),holes=[(.95,1.72,0,2.08)]); frame(*HN,.95,1.72,2.08,w=.09)
wainscot((-13.4,1.0),(-13.4,-1.4),[(.05,1.2),(1.2,2.35)],H=2.75,rows=((.17,.86),(1.06,2.35))); wainscot((-10.4,-1.4),(-10.4,1.0),[(.05,.7),(1.7,2.35)],H=2.75,rows=((.17,.86),(1.06,2.35)),holes=[(.75,1.65,.98,2.4)]); wainscot((-10.4,.95),(-13.4,.95),[(.05,.7),(2.35,2.95)],H=2.75,rows=((.17,.86),(1.06,2.35)),holes=[(.90,2.30,0,2.30)]); R.flat((-13.4,2.75,.95),(3.0,0,0),(0,0,-2.35),V(LQ,base=.04))
R.lathe([(.0,2.75),(.10,2.74),(.09,2.70),(.03,2.69)],(-12.2,0,-.35),BR,n=18); globe((-12.2,2.60,-.35),.10,w=12)
Y_=1.152      # the stand is as high as a hostess needs it, and her lists have room on it
R.box((-11.05,.565,.32),(.78,1.13,.46),V(LQ),r=.01); R.box((-11.05,Y_-.020,.32),(.86,.04,.54),MARB,r=.012,n=2); [panel((-11.43,.545),(-10.67,.545),i*.38+.02,(i+1)*.38-.02,.12,1.03) for i in (0,1)]; panel((-11.445,.10),(-11.445,.545),.02,.42,.12,1.03)
tlamp(-10.955,Y_,.17,1.1); R.box((-10.84,Y_+.019,.43),(.28,.035,.20),V(BROC,base=.05),r=.006,yaw=.15); flowers((-10.72,Y_,.19),4,.12,.14,.065,vr=.032)
R.flat((-10.05,3.0,1.0),(0,0,-2.847458),(0,-3.5,0),S(BUNG+'/tex/river2.png',1.,kind='glow',res=252.857143,fn=lambda a,u,v,r:a*1.5))      # the river goes on past the hall's window
for z_ in (-.653,-.20,.253): R.box((-10.40,1.69,z_),(.045,1.46,.035),MH,r=.004)
for y_ in (.985,1.69,2.395): R.box((-10.40,y_,-.20),(.045,.035,.94),MH,r=.004)
R.tag='bar'; Wb=V(LQ,base=.05)
R.wall((-14,-4.2),(-9.4,-4.2),0,2.75,Wb); R.wall((-14,-1.5),(-14,-4.2),0,2.75,Wb); R.wall((-9.4,-4.2),(-9.4,-1.5),0,2.75,Wb); R.flat((-14,2.75,-1.5),(4.6,0,0),(0,0,-2.7),V(Wb,base=.035)); R.wall((-9.4,-1.5),(-14,-1.5),0,2.75,Wb,[(2.28,3.05,0,2.08)])
R.box((-12,.52,-3.0),(3.4,1.04,.5),V(Wb),r=.01); R.box((-12,1.06,-2.98),(3.5,.045,.62),MARB,r=.012)
for i in range(4): panel((-13.7,-2.75),(-10.3,-2.75),i*.85+.03,(i+1)*.85-.03,.14,.92)
R.tube([(-13.7,.2,-2.62),(-10.3,.2,-2.62)],.02,BR,n=10)
for y in (1.25,1.58,1.92): R.box((-12,y,-4.05),(3.4,.03,.24),MH,r=.005)
for y in (1.265,1.595,1.935):
    x=-13.55
    while x<-10.5:
        h=R.r.uniform(.20,.30); r=R.r.uniform(.028,.040); c=[(1.6,.7,.2),(.5,1.,.5),(1.5,.35,.2),(1.3,1.,.6),(.6,.5,.35)][R.r.integers(5)]
        if R.r.random()<.72: R.lathe([(0,y+h),(r*.36,y+h),(r*.36,y+h*.72),(r,y+h*.58),(r,y+.004),(0,y)],(x,0,-4.03+R.r.uniform(-.03,.05)),S('plain',.09,c,res=300,gloss=3,dull=.2,fn=lambda a,u,v,r_:np.where(((v/v[-1]>.55)&(v/v[-1]<.85))[:,None,None],np.array([.4,.33,.2]),a)),n=10)
        else: goblet(x,y,-4.03,.15,.033)
        x+=r*2+R.r.uniform(.012,.05)
def stool(x,z):
    R.lathe([(0,.012),(.17,.012),(.20,0),(.17,-.0)] if 0 else [(.03,.78),(.026,.70),(.026,.10),(.05,.06),(.17,.025),(.20,.01),(.20,0)],(x,0,z),BR,n=20); a=np.linspace(0,2*pi,25); R.tube(np.stack([x+.17*np.cos(a),np.full(25,.30),z+.17*np.sin(a)],1),.011,BR,n=8); R.lathe([(0,.86),(.15,.855),(.19,.835),(.195,.81),(.17,.785),(0,.78)],(x,0,z),RED,n=20)
    B=len(R.L); R.box((0,1.05,.18),(.36,.34,.05),RED,r=.022,n=3,bulge=.01); [R.tube([(s*.14,.79,.15),(s*.15,.95,.19)],.012,BR,n=6) for s in (-1,1)]; turn(R,B,0,(x,0,z))
stool(-12.35,-2.25); stool(-11.75,-2.25); tlamp(-11.35,1.085,-3.0,1.2); tlamp(-13.1,1.085,-3.0,1.2); globe((-12.05,2.45,-2.6),.09,w=16); R.tube([(-12.05,2.75,-2.6),(-12.05,2.54,-2.6)],.01,BR,n=8)
for x in (-13,-12,-11): R.lights.append(dict(at=(x,2.35,-3.85),w=5,c=(1,.62,.30),r=.05))
# ---- outside: the river
R.tag='out'; rv=lambda a,u,v,r:a*1.5
R.flat((-24.,8.7,18.8),(0,0,-30.4),(0,-13.3,0),S(BUNG+'/tex/river.png',1.,kind='glow',res=76,fn=rv))
R.flat((-24.,-4.55,18.8),(0,0,-30.4),(8.7,0,0),S(BUNG+'/tex/river.png',1.,kind='glow',res=60,crop=(0,.80,1,1),fn=lambda a,u,v,r:a*1.2))      # the water close by, for whoever looks down
R.suns=[]; R.sky=[dict(at=(-15.02,1.95,3.69),size=(4.5,2.0),face=(1,0,0),e=.035,c=(.55,.68,1.))]
exec(open(BUNG+'/tail.py').read())
