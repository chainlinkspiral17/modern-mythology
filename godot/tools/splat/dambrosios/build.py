"""D'Ambrosio's, the formal dining room and the way in: x east, -z north, metres"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import sys; sys.path.insert(0,BUNG)
from things import *; from lived import write,both; import joinery as J,cellar
RES={'walls':.56,'hall':.56,'bar':.50,'ceil':.36,'floor':.85}; RS=1.; EXPO=2.1; GRADE=[1.06,.97,.86]; AROUND=((-12.1,1.55,3.3),(-15.,0.,1.05),(-9.,3.3,6.))
R=Room(7); R.lights=[]
LQ=J.MAH; MO=J.MAHL; MH=J.MAHLX; BR=J.BRASS; MARB=J.STONE
RED=J.HIDE; CPT=S('carpet',.030,(1.35,.85,.9),res=620,off=(0,0),weave=6); LIN=J.LINEN; SIL=J.SILVER; CHINA=J.CHINA; GLA=J.CRYSTAL; np_=np
# ---- the shell
R.tag='floor'; R.flat((-15,0,1.05),(6,0,0),(0,0,4.95),CPT); R.flat((-13.4,0,-1.4),(3.0,0,0),(0,0,2.45),V(CPT,off=(1.1,2.3))); R.tag='bar'; R.flat((-14,0,-4.2),(4.6,0,0),(0,0,2.8),S('floor',.08,(1.2,.8,.6),res=500,gloss=1.2,dull=.3,off=(0,0)))
R.tag='walls'; HH=3.3
def panel(a,b,u0,u1,y0,y1,w=None,d=None,inner=True,lift=0.): J.panel(R,a,b,u0,u1,y0,y1,lift=lift)
def rail(a,b,y,h,d,sp=None):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); c=(a+b)/2+n*d/2; R.box((c[0],y+h/2,c[1]),(L,h,d),sp or MH,np.arctan2(-e[1],e[0]),r=min(h,d)*.4,sides='ZYxXy')
def along(a,b,g0,g1): a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); return tuple(a+e*g0),tuple(a+e*g1)
def wainscot(a,b,spans,H=HH,rows=((.19,.89),(1.04,2.50),(2.70,3.10)),holes=()):
    """boards from floor to ceiling, a raised panel in each; spans: where between a and b each run of panels goes"""
    R.wall(a,b,0,H,LQ,holes); L=np.linalg.norm(np.array(b,float)-np.array(a,float)); lows=[(0,L)]
    for h in holes:
        if h[2]<.01: lows=[s for l in lows for s in ((l[0],h[0]-.12),(h[1]+.12,l[1]))]
    for l in lows: J.run(R,*along(a,b,*l),.168,J.BASE); J.run(R,*along(a,b,*l),.985,J.CHAIR)
    hi=[(0,L)]
    for h in holes:
        if h[3]>2.56: hi=[s for l in hi for s in ((l[0],h[0]),(h[1],l[1]))]
    for l in hi: J.run(R,*along(a,b,*l),2.625,J.PLATE,k=1.3)
    J.run(R,a,b,H,J.CROWN,ends=(-1,-1))
    for u0,u1 in spans:
        for y0,y1 in rows:
            if y1<H and not any(h[0]<u1 and h[1]>u0 and h[2]<y1 and h[3]>y0 for h in holes): panel(a,b,u0+.045,u1-.045,y0,y1)
N=((-15,1.05),(-9,1.05)); wainscot(*N,[(.25,.62),(.62,2.10),(3.90,4.6),(4.6,5.3),(5.3,5.95),(2.12,3.88)],holes=[(2.30,3.70,0,2.30)])
E_=((-9,1.05),(-9,6)); wainscot(*E_,[(.05,1.2),(1.2,3.75),(3.75,4.9)],rows=((1.14,2.50),(2.70,3.10)))
SO=((-9,6),(-15,6)); wainscot(*SO,[(.05,.65),(.65,1.9),(1.9,3.35),(3.35,3.95),(3.95,5.3),(5.3,5.95)])
# the river side: a counter under four tall panes, a brass rail
WW=((-15,6),(-15,1.05)); R.wall(*WW,0,HH,LQ,[(.02,4.62,.90,3.02)]); J.run(R,*WW,HH,J.CROWN,ends=(-1,-1)); J.run(R,*WW,3.07,J.PLATE,k=1.2)
for z in (5.96,4.82,3.68,2.54,1.42): R.box((-15.03,1.96,z),(.055,2.12,.062),MO,r=.010); R.box((-14.998,1.96,z),(.020,2.12,.030),MO,r=.007); R.tube([(-14.985,.93,z),(-14.985,2.99,z)],.0045,BR,n=8)
for y,h in ((2.06,.052),(.92,.05),(3.0,.05)): R.box((-15.03,y,3.69),(.055,h,4.6),MO,r=.010)
R.box((-14.998,2.06,3.69),(.020,.026,4.55),MO,r=.006)
for z0,z1 in ((5.93,4.85),(4.79,3.71),(3.65,2.57),(2.51,1.45)):
    for y0,y1 in ((.945,2.034),(2.086,2.975)): R.flat((-15.045,y1,z0),(0,0,z1-z0),(0,y0-y1,0),J.V(J.CRYSTAL,gloss=5.,dull=.04))      # glass: the lamps hang in it, out over the river
R.box((-14.79,.80,3.72),(.44,.045,4.52),V(MO,rot=0,base=.036,gloss=3.4,dull=.10),r=.016,n=2); J.run(R,(-14.60,5.97),(-14.60,1.47),.777,J.PLATE,MH,k=.9); R.box((-14.80,.39,3.72),(.36,.78,4.5),V(LQ,rot=0),r=.006,sides='XZz')
for i in range(5): panel((-14.62,5.95-i*.9),(-14.62,5.05-i*.9),.04,.86,.15,.70)
J.run(R,(-14.62,5.97),(-14.62,1.47),.12,J.BASE,k=.72)
for z in (5.7,4.55,3.4,2.25): R.lathe(J.arc((0,1.168),(.016,1.164),(.027,1.146),(.016,1.126),(.021,1.118),(.021,1.085),(.030,1.078),(.030,1.042),(.021,1.034),(.019,.99),(.019,.90),(.027,.885),(.022,.872),(.024,.85),(.042,.834),(.046,.823)),(-14.93,0,z),BR,n=20); R.lathe([(.024,1.088),(.024,1.032)],(-14.93,0,z),BR,n=16,axis='y')
for y,r in ((1.06,.014),(.94,.008)): R.tube([(-14.93,y,5.98),(-14.93,y,1.30)],r,BR,n=12)
def drape(x,z0,z1,y0,y1,sp,folds=7,amp=.030,tie=None,seed=0,out=1,n=40,per=10):
    """cloth on rings: deep pleats at the top that run on down and lose each other; tie: (how far down, how narrow there, toward which side)"""
    m=folds*per+1; r=np.random.default_rng(seed); w_=r.uniform(.7,1.3,folds); w_=np.concatenate([[0],np.cumsum(w_)])/w_.sum(); dp=r.uniform(.75,1.2,folds+1); P=np.zeros((n,m,3)); u=np.linspace(0,1,m); ph=np.interp(u,w_,np.arange(folds+1))
    for i in range(n):
        v=i/(n-1); f=1.
        if tie: k=np.exp(-((v-tie[0])/.17)**2) if v<tie[0] else np.exp(-((v-tie[0])/.9)**2); f=1-(1-tie[1])*k
        q=ph+.10*np.sin(2.4*v+ph*.9+seed)*v; c=np.cos(2*pi*q); c=np.sign(c)*np.abs(c)**.75; a=amp*np.interp(ph,np.arange(folds+1),dp)*(1.25-.35*f)*(.75+.35*v); uu=u+.010*np.sin(4*pi*q)*(1 if f>.8 else .4); uu=tie[2]+(uu-tie[2])*f if tie else uu; sag=0 if not tie else -.05*np.sin(pi*np.clip(v/tie[0],0,1))*(u-tie[2])*(1-tie[1]) if v<tie[0] else 0
        P[i]=np.stack([x+out*a*c,y1+(y0-y1)*v+np.zeros(m)+sag,z0+(z1-z0)*uu],1)
    R.add(P[:,::-1] if out>0 else P,sp,abs(z1-z0)*2.2,y1-y0); return P
CUR=V(J.PILE,kind='solid',res=460); PC=drape(-14.855,1.12,1.70,.845,3.02,CUR,9,.034,(.70,.36,0.),3); drape(-14.935,1.42,1.92,.845,3.02,V(LIN,base=.40,kind='cloth',res=380),11,.016,(.66,.30,0.),4)
R.tube([(-14.90,3.045,1.08),(-14.90,3.045,2.06)],.014,BR,n=10); J.knob(R,(-14.90,3.045,2.085),.022,foot=False)
BRAID=S('plain',.26,(1.3,.82,.36),res=900,gloss=1.5,dull=.4,fn=lambda a,u,v,r:a*(1+.45*np.sin(v[:,None]/.0060*2*pi+u[None]/u[-1]*2*pi))[...,None])
def braided(PC,z_):
    e_=PC[1:-1,-1 if z_>0 else 0]; R.tube(e_+[.004,0,.004*z_],.0085,BRAID,n=8); [fringe(R,tuple(e_[i]+[.006,0,.008*z_]),tuple(e_[i+1]+[.006,0,.008*z_]),.030,7,down=(.25,-1,.35*z_),tint=(1.3,.82,.36),base=.24,r=.0012) for i in range(0,len(e_)-1)]
braided(PC,1); PD=drape(-14.855,5.48,5.97,.845,3.02,CUR,8,.032,(.70,.36,1.),9); braided(PD,-1); R.tube([(-14.90,3.045,5.99),(-14.90,3.045,5.30)],.014,BR,n=10); J.knob(R,(-14.90,3.045,5.275),.022,foot=False)
def tieback(z,q):
    """a twisted cord round the gathered cloth, and its tassel; q: which way the room lies"""
    t=np.linspace(0,1,15); K=np.stack([-14.915+.125*np.sin(pi*t),1.55-.05*np.sin(pi*t)+.03*t,z+q*(-.02+.30*t)],1); [R.tube(K+.0055*np.stack([np.cos(t*40+a),np.sin(t*40+a),0*t],1),.0062,BRAID,n=7) for a in (0,pi)]
    o=np.array([-14.795,1.505,z+q*.13]); R.tube([o,o-[0,.05,0]],.005,BRAID,n=6); R.lathe([(0,.0),(.012,-.004),(.020,-.018),(.017,-.032),(.010,-.040),(.016,-.046),(.018,-.056)],tuple(o-[0,.05,0]),BRAID,n=14)
    for i in range(26): a=i*2*pi/26; p_=o-[0,.10,0]+.014*np.array([np.sin(a),0,np.cos(a)]); R.tube([p_,p_+[.004*np.sin(a),-.05,.004*np.cos(a)],p_+[.006*np.sin(a),-.115*R.r.uniform(.92,1.03),.006*np.cos(a)]],.0022,BRAID,n=4)
tieback(1.12,1); tieback(5.97,-1)
# the ceiling: beams and boards
R.tag='ceil'; R.flat((-15,HH,6),(6,0,0),(0,0,-4.95),V(LQ,base=.026))
cx,cz=np.linspace(-14.89,-9.11,8),np.linspace(1.16,5.89,7)
for x in cx[1:-1]: R.box((x,HH-.045,3.52),(.085,.09,4.95),V(MO,rot=0),r=.012,sides='xXy')
for z in cz[1:-1]: R.box((-12,HH-.040,z),(6,.08,.080),MH,r=.012,sides='zZy')
for x0,x1 in zip(cx[:-1],cx[1:]):
    for z0,z1 in zip(cz[:-1],cz[1:]): J.ring(R,(x0+.0425,HH,z1-.04),(x1-x0-.085,0,0),(0,0,-(z1-z0-.08)),(0,-1,0),J.BOLECTION*[.75,1.15],LQ)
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
def old(a,u,v,r): return (a*.45+.55*(a@np.array([.35,.55,.1],'f'))[...,None]*np.array([1.18,.98,.70]))*(1+.05*np.sin(u[None]*900)*np.sin(v[:,None]*900))[...,None]
def gesso(P,l,out,up,inn):
    """leaves and beads along a gilt frame: each corner of a side moved out a little"""
    return P
def framed(at,face,w,h,lamp=True,what=None,fit=(0,0,1,1),base=.60,name=None):
    B=len(R.L); G=J.V(J.BRASS,base=.24,tint=np.array((1.30,.86,.38),'f'),gloss=14.2,dull=.42); pr=J.arc((0,0),(.002,.022),(.012,.034),(.024,.040),(.040,.036),(.050,.022),(.062,.018),(.070,.022),(.078,.016),(.082,.006)); W,H_=w+.15,h+.15
    for c,e,i_,l in (((-W/2,H_/2,0),(1,0,0),(0,-1,0),W),((W/2,H_/2,0),(0,-1,0),(-1,0,0),H_),((W/2,-H_/2,0),(-1,0,0),(0,1,0),W),((-W/2,-H_/2,0),(0,1,0),(1,0,0),H_)):
        c,e,i_=[np.array(q,float) for q in (c,e,i_)]; n=max(8,int(l/.006)); t=np.linspace(0,1,n+1); P=np.zeros((len(pr),n+1,3)); s_=np.linspace(0,1,len(pr))
        for k,(q,z) in enumerate(pr): u=q+(l-2*q)*t; d=.0060*np.exp(-((q-.026)/.014)**2)*(np.abs(np.sin(u*pi/.034))**.6*2-1.2)+.0026*np.exp(-((q-.070)/.006)**2)*np.sin(u*2*pi/.012); P[k]=c+e*u[:,None]+i_*q+np.array([0,0,1.])*(z+d)[:,None]
        R.add(P,G,l,.11)
    R.flat((-w/2,h/2,.008),(w,0,0),(0,-h,0),S(what or BUNG+'/tex/boat.png',base,fn=old,res=900,gloss=1.4,dull=.16,crop=fit))
    if name: R.box((0,-H_/2+.030,.043),(.16,.022,.003),J.V(BR,gloss=14.,dull=.3,fn=lambda a,u,v,r:write(a,u,v,name,(u[-1]/2,v[-1]/2),.0095,f='Cinzel-Regular.ttf',ink=(.03,.02,.01),much=.9,worn=0) if a.shape[1]>60 else a,res=1600),r=.001)
    if lamp:
        y=H_/2; R.tube([(0,y-.01,.01),(0,y+.055,.03),(0,y+.075,.07),(0,y+.07,.125)],.006,BR,n=10); R.lathe(J.arc((0,.175),(.013,.170),(.020,.150),(.020,-.150),(.013,-.170),(0,-.175)),(0,y+.060,.135),BR,n=18,axis='x'); R.flat((-.145,y+.0395,.126),(.29,0,0),(0,0,.018),S('plain',4.,(1.1,.78,.42),kind='glow',res=200)); R.lights.append(dict(at=(at[0]+face[0]*.15,at[1]+y+.03,at[2]+face[1]*.15),w=1.5,c=(1,.62,.30),r=.03))
    turn(R,B,np.arctan2(face[0],face[1]),at)
R.tag='pictures'; framed((-13.64,1.80,1.072),(0,1),1.02,.74,name='THE DAMBROSIO, 1911'); framed((-12.55,1.86,5.963),(0,-1),1.05,.76,what=BUNG+'/tex/river.png',fit=(.06,.30,.46,.84),base=1.5,name='THE BRIDGE BY NIGHT'); framed((-9.035,1.84,3.15),(-1,0),.80,.56,what=A+PIC['shallows'],fit=(.10,.12,.90,.88),base=.50,name='THE LEVEE')
# ---- the sideboard on the east wall
R.tag='sideboard'
def board(x0,x1,z0,z1,h,doors):
    R.box(((x0+x1)/2,(h-.04)/2,(z0+z1)/2),(x1-x0,h-.04,z1-z0),V(LQ,rot=0),r=.004,sides='xZzY'); R.box(((x0+x1)/2-.015,h-.018,(z0+z1)/2),(x1-x0+.06,.036,z1-z0+.04),MARB,r=.012,n=2); a,b=(x0,z0),(x0,z1); J.run(R,a,b,.150,J.BASE,k=.86); J.run(R,a,b,h-.036,J.PLATE,k=1.1); w=(z1-z0)/doors
    for i in range(doors):
        panel(a,b,i*w+.030,(i+1)*w-.030,.175,h-.105); z_=z0+(i+.5)*w; y_=h-.165
        R.tube([(x0-.018,y_,z_-.05),(x0-.040,y_-.010,z_-.046),(x0-.044,y_-.016,z_),(x0-.040,y_-.010,z_+.046),(x0-.018,y_,z_+.05)],.0052,BR,n=8); [R.lathe([(0,.004),(.010,.003),(.012,0)],(x0-.014,y_,z_+q*.05),BR,n=12,axis='x') for q in (-1,1)]
board(-9.62,-9.02,1.12,2.02,1.12,2); board(-9.62,-9.02,2.03,5.25,1.0,5)
def decanter(x,y,z,k=0,s=1.): J.decanter(R,(x,y,z),S('plain',.10,[(1.6,.6,.15),(1.3,.3,.12),(1.5,.9,.4)][k%3],res=260,gloss=3.,dull=.08),s,k)
def goblet(x,y,z,h=.17,r=.036,wine=None): J.stem(R,(x,y,z),h,r)
for i,z in enumerate((1.26,1.41,1.56,1.71)):
    decanter(-9.26,1.12,z,i); R.tube([(-9.26+.016*np.sin(t),1.12+.148+.010*np.cos(t),z+.018*np.cos(t)) for t in np.linspace(0,2*pi,13)],.0011,SIL,n=5)
    R.box((-9.302,1.205,z),(.0015,.018,.034),J.V(SIL,dull=.3,res=1500,fn=(lambda n_:lambda a,u,v,r:write(a,u,v,n_,(u[-1]/2,v[-1]/2),.0085,f='Cinzel-Regular.ttf',ink=(.02,.018,.015),worn=0))(('RYE','PORT','SHERRY','BRANDY')[i])),r=.0005,sides='x')
R.box((-9.40,1.128,1.90),(.24,.016,.18),J.V(SIL,dull=.16),r=.006); [J.tumbler(R,(-9.45+.075*(k%2),1.137,1.855+.085*(k//2)),.085,.032) for k in range(4)]
for i in range(12): goblet(-9.24-(i%2)*.10,1.0,2.22+(i//2)*.105,.165,.034)
# the taps: two columns of brass and a beam across them, four spouts
Y0=1.0; z=3.62
for d in (-.115,.115): R.lathe(J.arc((.010,.400),(.024,.392),(.030,.376),(.024,.352),(.027,.345),(.027,.060),(.034,.050),(.034,.040),(.052,.022),(.062,.014),(.062,0)),(-9.28,Y0,z+d),BR,n=26)
R.lathe(J.arc((0,.300),(.012,.296),(.021,.280),(.024,.262),(.026,.255),(.026,-.255),(.024,-.262),(.021,-.280),(.012,-.296),(0,-.300)),(0,0,0),BR,n=22,axis='z'); R.L[-1]['P']+=np.array([-9.28,Y0+.315,z])
for k,d in enumerate((-.205,-.068,.068,.205)):
    p_=np.array([-9.305,Y0+.315,z+d]); R.tube([p_,p_+[-.040,0,0],p_+[-.062,-.006,0],p_+[-.072,-.030,0],p_+[-.074,-.062,0]],[.012,.012,.0115,.0095,.0085],BR,n=12); R.lathe([(.014,.016),(.016,.008),(.016,-.008),(.014,-.016)],tuple(p_+[-.036,0,0]),BR,n=14,axis='x'); q=p_+[-.048,.010,0]; R.lathe(J.arc((0,.205),(.004,.200),(.0055,.190),(.013,.178),(.017,.150),(.016,.100),(.010,.060),(.0075,.050),(.011,.042),(.0095,.020),(.007,0)),tuple(q),J.V(MO,base=.10) if 1 else BR,n=16); R.lathe([(.0,.222),(.006,.216),(.008,.205),(.0055,.196)],tuple(q),BR,n=12); R.lathe([(.0125,.048),(.0135,.040),(.0115,.030)],tuple(q),BR,n=14)
R.box((-9.395,Y0+.009,z),(.13,.018,.52),J.V(SIL,dull=.3),r=.004); [R.box((-9.395,Y0+.0195,z-.235+.0235*k),(.112,.004,.010),J.V(SIL,dull=.25),r=.0015,sides='YzZ') for k in range(21)]      # and a tray under them for the drips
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
# a pile of folded napkins, a silver pail with a bottle in its ice, what is written on the bills
[J.napkin(R,(-9.44+R.r.normal(0,.002),1.0+.0265*k,2.98+R.r.normal(0,.003)),pi/2,kind=1) for k in range(5)]
flowers((-9.30,1.0,4.12),15,.34,.34,.115,vr=.085)
def tlamp(x,y,z,s=1.):
    R.lathe([(.007*s,y+.22*s),(.007*s,y+.10*s),(.018*s,y+.08*s),(.008*s,y+.06*s),(.012*s,y+.03*s),(.045*s,y+.015*s),(.052*s,y)],(x,0,z),BR,n=16); shade(R,(x,0,z),y+.33*s,y+.21*s,.038*s,.075*s,power=1.25,n=20,pleat=.12,tint=(1.,.60,.24)); R.lights.append(dict(at=(x,y+.26*s,z),w=1.7*s,c=(1,.54,.20),r=.03))
tlamp(-9.32,1.0,4.62,1.25); candle(R,(-9.45,1.0,4.42),.07,.016); picture(R,(-9.16,1.0,5.0),.24,.26,-pi/2,'gallery',lean=.12,stand=True)
# ---- tables
R.tag='tables'
def setting(x,z,an,full=True,y=.7635):
    """a place laid, seen from the chair that faces it at angle an (the way from the table's middle to the chair)"""
    B=len(R.L); J.plate(R,(0,0,0)); J.napkin(R,(0,.0125,-.004),0,0)
    J.fork(R,(-.168,0,.018)); J.fork(R,(-.196,0,.026),k=.90); J.knife(R,(.166,0,.012)); J.spoon(R,(.196,0,.018)); J.plate(R,(-.215,0,-.165),.078,36); J.knife(R,(-.205,.018,-.165),.35,k=.72)
    if full: goblet(.118,0,-.165,.195,.038); goblet(.045,0,-.200,.175,.034); J.tumbler(R,(.186,0,-.125),.098,.035,J.WATER)
    turn(R,B,an,(x,y,z))
def jar(x,z,y=.7635):
    """a light in cut glass: the flame stands in it, and the cuts hold its gold"""
    def lat(a,u,v,r): U,V_=np.meshgrid(u/u[-1]*9,v/v[-1]*3.4); d=np.minimum(np.abs(((U+V_)%1)-.5),np.abs(((U-V_)%1)-.5))*2; t=(v/v[-1])[:,None]; g=np.exp(-((t-.52)/.27)**2); return a*((.20+.95*g)*(.50+.85*np.clip(d*2.2,0,1))*(1-.35*np.exp(-(d/.10)**2)))[...,None]
    R.lathe([(.0335,.084),(.0335,.006)][::1],(x,y,z),S('plain',1.05,(1.35,.56,.15),kind='glow',res=900,fn=lat),n=36); J.cut(R,[(.036,.090),(.0365,.045),(.0365,.008),(.030,.001),(0,.001)],(x,y,z),n=54,band=(.010,.078),waves=9,deep=.0016); R.lathe([(.036,.090),(.032,.090)],(x,y,z),GLA,n=30); R.lathe([(0,.040),(.030,.0405),(.031,.040),(.031,.006)],(x,y,z),S('plain',.9,(1.2,.72,.34),kind='glow',res=300),n=20)
    R.tube([(x,y+.040,z),(x+.001,y+.050,z)],.0009,S('plain',.01,res=100),n=4); R.lathe([(0,.080),(.0018,.072),(.0046,.060),(.0055,.053),(.0035,.046),(0,.044)],(x,y,z),S('plain',3.4,(1.25,.80,.34),kind='glow',res=500,fn=lambda a,u,v,r:a*(.55+.6*(v/v[-1]))[:,None,None]),n=10); R.lights.append(dict(at=(x,y+.11,z),w=1.0,c=(1,.53,.17),r=.02))
def plaque(x,z,num,yaw,y=.7635):
    B=len(R.L); R.box((0,.008,0),(.075,.016,.045),BR,r=.004); R.box((0,.062,0),(.072,.092,.012),BR,r=.004)
    def dig(a,u,v,r): h,w=a.shape[:2]; m=np.zeros((h,w),np.uint8); t=cv2.getTextSize(num,cv2.FONT_HERSHEY_TRIPLEX,1,1)[0]; f=min(w*.62/t[0],h*.5/t[1]); cv2.putText(m,num,(int((w-t[0]*f)/2),int((h+t[1]*f)/2)),cv2.FONT_HERSHEY_TRIPLEX,f,255,max(1,int(f*1.4)),cv2.LINE_AA); k=(m/255.)[...,None]; return a*(1-k)+np.array([.52,.34,.12])*k
    for s in (1,-1): P=[(-s*.029,.101,s*.0068),(s*.058,0,0),(0,-.078,0)]; R.flat(*P,S('plain',.012,(1,.9,.8),res=1300,fn=dig,gloss=.6,dull=.2))
    turn(R,B,yaw,(x,y,z))
def dchair(x,z,yaw,seat=.48):
    B=len(R.L); W=MO; R.box((0,seat-.045,.0),(.45,.09,.43),RED,r=.032,n=8,bulge=.018); R.box((0,seat-.105,0),(.465,.05,.445),W,r=.010)
    for zz in (.2235,-.2235): R.box((0,seat-.128,zz),(.42,.006,.006),W,r=.002)
    for sx in (-.20,.20):
        for z0,z1 in ((.19,.196),(-.19,-.235)): R.tube([(sx,seat-.10,z0),(sx,seat-.16,z0),(sx,seat-.175,z0),(sx,seat-.19,z0),(sx,.18,(z0+z1)/2),(sx*1.02,.05,z1),(sx*1.02,.035,z1),(sx*1.02,0,z1)],[.023,.023,.019,.022,.0175,.0135,.0175,.0150],W,n=12)
    t=-.10; R.box((0,seat+.31,-.225),(.40,.60,.055),RED,r=.024,n=8,bulge=.012,tilt=(t,0))
    c,s=np.cos(t),np.sin(t); pt=lambda xx,yy,zz=0.:np.array([xx,seat+.31+yy*c-zz*s,-.225+yy*s+zz*c])
    for sx in (-1,1): R.tube([pt(sx*.218,-.36),pt(sx*.218,0),pt(sx*.218,.26),pt(sx*.216,.295),pt(sx*.205,.316),pt(sx*.185,.326)],.024,W,n=12)
    k=np.linspace(-.190,.190,11); R.tube([pt(q,.326+.016*np.cos(q/.190*pi/2)) for q in k],.025,W,n=12); R.tube([pt(-.2,-.315),pt(.2,-.315)],.016,W,n=8)
    st=J.V(BR,res=300)
    for zz,sg in ((.0335,1),(-.0335,-1)):
        for yy in np.arange(-.27,.285,.030):
            for sx in (-.184,.184): stud(pt(sx,yy,zz),(0,-s*sg,c*sg),st)
        for q in np.arange(-.154,.16,.0308): stud(pt(q,.283,zz),(0,-s*sg,c*sg),st)
    for q in np.arange(-.196,.2,.028): stud(np.array([q,seat-.066,.2185]),(0,0,1),st)
    for q in np.arange(-.17,.18,.030):
        for sx in (-1,1): stud(np.array([sx*.2285,seat-.066,q]),(sx,0,0),st)
    turn(R,B,yaw,(x,0,z))
def stud(p,n,sp):
    n=np.array(n,float); a=np.cross([0,1,0.01],n); a/=np.linalg.norm(a); b=np.cross(n,a); t=np.linspace(0,2*pi,7); R.add(np.stack([np.stack([p+n*.0042]*7),p+n*.003+.0045*(np.cos(t)[:,None]*a-np.sin(t)[:,None]*b)*1.,p+.0062*(np.cos(t)[:,None]*a-np.sin(t)[:,None]*b)])[:, ::-1],sp,.02,.008)
def dtable(x,z,num,chairs,r=.45,sq=False,clear=(),seed=0,face=0.,lamp=False,own=None):
    J.cloth(R,x,z,r,1.50 if not sq else 1.40,.7628,sq,seed); R.lathe([(.05,.73),(.045,.70),(.045,.10),(.09,.06),(.24,.03),(.26,.012),(.26,0)],(x,0,z),V(MO,rot=0),n=20)
    if own: (fx,fz),(jx,jz),(px,pz)=own; R.r.uniform(0,6); flowers((fx,.7635,fz),6,.10,.13,.072,vr=.030); jar(jx,jz); plaque(px,pz,num,face)      # what stands there leaves room to write
    else: R.r.uniform(0,6); fx,fz=x+.10*np.sin(face+pi*.5),z+.10*np.cos(face+pi*.5); flowers((fx,.7635,fz),6,.115,.14,.080,vr=.032); jar(x-.085*np.sin(face+pi*.5)+.05*np.sin(face),z-.085*np.cos(face+pi*.5)+.05*np.cos(face)); plaque(x+.115*np.sin(face),z+.115*np.cos(face),num,face)
    for i,(cx,cz) in enumerate(chairs):
        d=np.array([cx-x,cz-z]); d/=np.linalg.norm(d); an=np.arctan2(d[0],d[1]); 
        if i not in clear: setting(x+d[0]*(r-.17),z+d[1]*(r-.17),an)
        dchair(cx,cz,an+pi)
dtable(-12.41,2.50,'12',[(-11.71,2.42)],seed=1,face=-1.2,clear=(0,)); dtable(-11.31,3.92,'8',[(-11.98,3.9),(-10.59,3.9)],seed=2,face=2.4); dtable(-13.16,4.22,'6',[(-13.86,4.22),(-12.60,4.24)],seed=3,face=.4)
dtable(-13.55,3.04,'14',[(-14.14,3.02)],r=.37,sq=True,seed=4,face=1.35,clear=(0,),own=((-13.30,3.29),(-13.29,2.95),(-13.26,3.10))); dtable(-14.08,1.80,'4',[(-13.40,1.80)],r=.40,seed=5,face=.8); dtable(-9.99,1.78,'5',[(-10.68,1.80)],r=.40,seed=6,face=-.7)
dtable(-14.14,5.30,'2',[(-13.44,5.28)],r=.42,seed=7,face=2.6); dtable(-9.95,5.34,'9',[(-10.64,5.34)],r=.42,seed=8,face=-2.2)
tlamp(-14.72,.822,2.28,1.); tlamp(-14.72,.822,4.85,1.); R.box((-14.74,.90,2.02),(.06,.17,.20),V(COVER_,base=.03) if 0 else V(BROC,base=.03),r=.006,yaw=.3)
for x,z in ((-9.35,1.0),): pass
# ---- ropes: open to the left, as they stand for guests
R.tag='ropes'
def post(x,z): R.lathe([(0,1.035),(.020,1.03),(.030,1.01),(.030,.99),(.020,.965),(.024,.955),(.027,.94),(.021,.925),(.021,.06),(.030,.05),(.09,.032),(.145,.018),(.155,.008),(.155,0)],(x,0,z),BR,n=22)
def rope(p,q,sag=.14): t=np.linspace(0,1,17); P=np.stack([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t-sag*np.sin(t*pi),p[2]+(q[2]-p[2])*t],1); R.tube(P[1:-1],.020,V(RED,base=.05),n=12); [R.tube(P[a:b],.013,BR,n=10) for a,b in ((0,3),(-3,None))]
for x,z in ((-13.29,1.37),(-13.03,1.46),(-11.58,1.45),(-10.98,1.45)): post(x,z)
rope((-11.56,.93,1.45),(-11.0,.93,1.45)); rope((-13.27,.93,1.37),(-13.05,.93,1.46),.30)
flowers((-13.30,.0,1.36),7,.24,.42,.09,vr=.085)
# ---- the way in: the doorway's casing, the hall, the stand, the bar behind
R.tag='hall'
CASE=J.arc((0,0),(.002,.016),(.012,.026),(.026,.030),(.040,.024),(.052,.018),(.078,.018),(.092,.022),(.104,.018),(.114,.010),(.120,.006))
def frame(a,b,u0,u1,y1,w=.12,d=.035,depth=.14,brass=True):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],0,e[0]]); E=np.array([e[0],0,e[1]]); yaw=np.arctan2(-e[1],e[0]); at=lambda u,y:np.array([a[0],0,a[1]])+E*u+np.array([0,y,0]); pr=CASE*[w/.12,1.1]
    def bx(u,y,sx,sy,sz,off,sp): c=a+e*u+n[[0,2]]*off; R.box((c[0],y,c[1]),(sx,sy,sz),sp,yaw,r=.006)
    sc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))])
    for sg,u in ((-1,u0-w),(1,u1+w)):
        P=np.stack([np.stack([at(u-sg*q,y1+w-q)+n*z,at(u-sg*q,.20)+n*z]) for q,z in pr]); R.add(P if sg>0 else P[:,::-1],MO,y1,sc[-1],W=sc/sc[-1]); bx(u-sg*w/2,.10,w+.012,.20,.046,.023,MO)
    P=np.stack([np.stack([at(u0-w+q,y1+w-q)+n*z,at(u1+w-q,y1+w-q)+n*z]) for q,z in pr]); R.add(P,MH,u1-u0,sc[-1],W=sc/sc[-1]); bx((u0+u1)/2,y1+w+.045,u1-u0+2*w+.01,.09,.030,.015,MH); J.run(R,a+e*(u0-w-.02),a+e*(u1+w+.02),y1+w+.165,J.CROWN*[.5,.85],MH,ends=(1,1))
    for u in (u0+.012,u1-.012): bx(u,y1/2,.026,y1,depth,-depth/2,MO)
    bx((u0+u1)/2,y1-.012,u1-u0,.026,depth,-depth/2,MH)
    if brass:
        for u in (u0+.028,u1-.028): bx(u,y1/2-.01,.012,y1-.03,.022,-.02,BR)
        bx((u0+u1)/2,.005,u1-u0-.05,.010,.09,-depth/2,BR)
frame(*N,2.30,3.70,2.30)
HN=((-13.4,-1.4),(-10.4,-1.4)); wainscot(*HN,[(.05,.85),(1.80,2.4),(2.4,2.95)],H=2.75,rows=((.19,.89),(1.04,2.50)),holes=[(.95,1.72,0,2.08)]); frame(*HN,.95,1.72,2.08,w=.09)
wainscot((-13.4,1.0),(-13.4,-1.4),[(.05,1.2),(1.2,2.35)],H=2.75,rows=((.19,.89),(1.04,2.50))); wainscot((-10.4,-1.4),(-10.4,1.0),[(.05,.7),(1.7,2.35)],H=2.75,rows=((.19,.89),(1.04,2.50)),holes=[(.75,1.65,.98,2.4)]); wainscot((-10.4,.95),(-13.4,.95),[(.05,.7),(2.35,2.95)],H=2.75,rows=((.19,.89),(1.04,2.50)),holes=[(.90,2.30,0,2.30)]); R.flat((-13.4,2.75,.95),(3.0,0,0),(0,0,-2.35),V(LQ,base=.04))
R.lathe(J.arc((.02,2.75),(.11,2.745),(.105,2.72),(.06,2.70),(.03,2.69)),(-12.2,0,-.35),BR,n=18); globe((-12.2,2.60,-.35),.10,w=12)
Y_=1.152      # the stand is as high as a hostess needs it, and her lists have room on it
R.box((-11.05,.565,.32),(.78,1.13,.46),V(LQ),r=.006); J.run(R,(-11.44,.55),(-10.66,.55),.14,J.BASE,k=.8); J.run(R,(-11.44,.09),(-11.44,.55),.14,J.BASE,k=.8); J.run(R,(-11.44,.55),(-10.66,.55),1.112,J.PLATE); J.run(R,(-11.44,.09),(-11.44,.55),1.112,J.PLATE); R.box((-11.05,Y_-.020,.32),(.86,.04,.54),MARB,r=.012,n=2); [panel((-11.43,.545),(-10.67,.545),i*.38+.02,(i+1)*.38-.02,.12,1.03) for i in (0,1)]; panel((-11.445,.10),(-11.445,.545),.02,.42,.12,1.03)
tlamp(-10.955,Y_,.17,1.1); R.box((-10.84,Y_+.019,.43),(.28,.035,.20),V(BROC,base=.05),r=.006,yaw=.15); flowers((-10.72,Y_,.19),4,.12,.14,.065,vr=.032)
R.flat((-10.415,2.395,-.67),(0,0,.94),(0,-1.41,0),J.V(J.CRYSTAL,gloss=5.,dull=.04))
for z_ in (-.653,-.20,.253): R.box((-10.40,1.69,z_),(.045,1.46,.035),MH,r=.004)
for y_ in (.985,1.69,2.395): R.box((-10.40,y_,-.20),(.045,.035,.94),MH,r=.004)
R.tag='bar'; Wb=V(LQ,base=.032)
R.wall((-14,-1.5),(-14,-4.2),0,2.75,Wb); R.wall((-9.4,-4.2),(-9.4,-1.5),0,2.75,Wb); R.flat((-14,2.75,-1.5),(4.6,0,0),(0,0,-2.7),V(Wb,base=.024)); R.wall((-9.4,-1.5),(-14,-1.5),0,2.75,Wb,[(2.28,3.05,0,2.08)]); R.wall((-14,-4.2),(-9.4,-4.2),0,2.75,Wb)
for a_,b_ in (((-14,-4.2),(-9.4,-4.2)),((-14,-1.5),(-14,-4.2)),((-9.4,-4.2),(-9.4,-1.5))): J.run(R,a_,b_,2.75,J.CROWN,ends=(-1,-1))
R.box((-12,.52,-3.0),(3.4,1.04,.5),V(Wb),r=.006); R.box((-12,1.06,-2.98),(3.5,.045,.62),MARB,r=.014,n=2); J.run(R,(-13.7,-2.75),(-10.3,-2.75),.15,J.BASE); J.run(R,(-13.7,-2.75),(-10.3,-2.75),1.037,J.PLATE)
for i in range(4): panel((-13.7,-2.75),(-10.3,-2.75),i*.85+.03,(i+1)*.85-.03,.18,.96)
R.tube([(-13.7,.2,-2.60),(-10.3,.2,-2.60)],.02,BR,n=14); [R.tube([(x_,.2,-2.60),(x_,.2,-2.745)],.010,BR,n=8) for x_ in (-13.5,-12.5,-11.5,-10.5)]
# the back bar: an arch of mahogany round a looking glass, three shelves, their bottles lit from behind
BACK=S('plain',.40,(1.35,.54,.16),kind='glow',res=160,fn=lambda a,u,v,r:a*(.22+1.10*np.abs(np.cos(v/v[-1]*pi*3))**1.5)[:,None,None]*(.8+.3*np.cos(u/u[-1]*pi*6)**2)[None,:,None]); R.flat((-13.7,2.25,-4.188),(3.4,0,0),(0,-1.12,0),BACK)
for x_ in (-13.72,-12.57,-11.43,-10.28): R.box((x_,1.68,-4.06),(.075,1.20,.27),MO,r=.010); J.run(R,(x_-.04,-3.925),(x_+.04,-3.925),2.28,J.PLATE,k=.8)
R.box((-12,2.33,-4.05),(3.56,.10,.30),MH,r=.010); J.run(R,(-13.80,-3.90),(-10.20,-3.90),2.47,J.CROWN*[.55,.7],MH,ends=(1,1)); R.box((-12,1.10,-4.02),(3.5,.05,.34),MARB,r=.010,n=2); R.box((-12,.54,-4.03),(3.44,1.07,.30),V(Wb),r=.006,sides='ZxX')
for k,y in enumerate((1.25,1.58,1.92)):
    if k: R.box((-12,y,-4.05),(3.4,.018,.24),J.V(J.CRYSTAL,base=.5),r=.003); R.tube([(-13.68,y+.004,-3.928),(-10.32,y+.004,-3.928)],.006,BR,n=8)
    for m in range(3): cellar.shelf(R,-13.66+m*1.145,-12.63+m*1.145,(1.125,1.59,1.93)[k],-4.02,seed=k*7+m,back=1.)
def stool(x,z):
    R.lathe([(0,.012),(.17,.012),(.20,0),(.17,-.0)] if 0 else [(.03,.78),(.026,.70),(.026,.10),(.05,.06),(.17,.025),(.20,.01),(.20,0)],(x,0,z),BR,n=20); a=np.linspace(0,2*pi,25); R.tube(np.stack([x+.17*np.cos(a),np.full(25,.30),z+.17*np.sin(a)],1),.011,BR,n=8); R.lathe([(0,.86),(.15,.855),(.19,.835),(.195,.81),(.17,.785),(0,.78)],(x,0,z),RED,n=20)
    B=len(R.L); R.box((0,1.05,.18),(.36,.34,.05),RED,r=.022,n=3,bulge=.01); [R.tube([(s*.14,.79,.15),(s*.15,.95,.19)],.012,BR,n=6) for s in (-1,1)]; turn(R,B,0,(x,0,z))
stool(-12.35,-2.25); stool(-11.75,-2.25); tlamp(-11.35,1.085,-3.0,1.2); tlamp(-13.1,1.085,-3.0,1.2); globe((-12.05,2.45,-2.6),.09,w=16); R.tube([(-12.05,2.75,-2.6),(-12.05,2.54,-2.6)],.01,BR,n=8)
for x in (-13,-12,-11): R.lights.append(dict(at=(x,2.35,-3.85),w=5,c=(1,.62,.30),r=.05))
# what lies outside is a place of its own: the river and the city over it (tools/splat/real/river_city)
R.suns=[]; R.sky=[dict(at=(-15.02,1.95,3.69),size=(4.5,2.0),face=(1,0,0),e=.035,c=(.55,.68,1.))]
exec(open(BUNG+'/tail.py').read())
