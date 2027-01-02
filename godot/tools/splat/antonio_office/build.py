"""Antonio's office over Ember & Ash in New Orleans, out of Andy's fourteen paintings of it: x east, z south (the street), metres, floor 0. The warehouse he is rebuilding lies a storey down behind the north window,
the back stair through the east door, an iron stair outside the west one. The street is a place of its own (../real/marigny)."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import sys,ast; NOL=WORK+'/nol'; sys.path[:0]=[NOL,BUNG]
from things import *
from lived import write
import joinery as J, plaster as PL
RES={'walls':.80,'floor':.9,'desk':1.05,'ceil':.55,'ware':.40,'hall':.42,'out':.35,'tree':1.,'things':1.,'trim':.9}; RS=.80; EXPO=2.0; GRADE=[.93,1.0,.97]; AROUND=((0.,1.5,-1.5),(-1.69,0.,-2.905),(1.69,2.75,-.135))
R=Room(21); R.lights=[]; XW,XE,ZN,ZS,H=-1.69,1.69,-2.905,-.135,2.75
NW=((XW,ZN),(XE,ZN)); EW=((XE,ZN),(XE,ZS)); SW=((XE,ZS),(XW,ZS)); WW=((XW,ZS),(XW,ZN))
OAK=S('n_oak',.055,(1.02,.96,.86),res=620,gloss=1.9,dull=.34,edge=.5,edge_w=.004); OAKX=V(OAK,rot=1); GREEN=S('n_green',.034,(.92,1.,.94),res=600,gloss=1.6,dull=.32); PLA=S('n_plaster',.40,(1.0,1.0,1.0),res=520,gloss=.12,dull=.7); COAT=S('n_plaster',.27,(.92,.96,1.0),res=420,gloss=0.); BRK=S('n_brick',.19,(.92,1.02,1.05),res=520,gloss=.15,dull=.6); MORT=S('n_plaster',.16,(.80,1.0,1.28),res=260)
FLO=S('n_board',.095,(1.0,.97,.90),res=560,gloss=1.9,dull=.38,weave=1); CREAM=S('n_cream',.30,(1.0,1.,.98),res=420,gloss=.5,dull=.5,weave=1); DSK=S('n_desk',.046,(1.0,.95,.88),res=640,gloss=2.8,dull=.26,edge=.6,edge_w=.005,weave=1); DSKX=V(DSK,rot=1); STEEL=S('n_steel',.058,(.90,1.,.94),res=600,gloss=2.2,dull=.32,edge=1.1,edge_w=.004,weave=7); HIDE=S('n_hide',.022,(1.05,.95,.9),res=640,gloss=2.6,dull=.30,weave=7); ENAM=S('n_enamel',.40,(1.0,1.,.98),res=560,gloss=1.5,dull=.30,weave=5,edge=-.5,edge_w=.004)
BR=V(J.BRASS,base=.30,dull=.24); BRD=V(J.BRASS,base=.15,dull=.36); CHR=V(J.SILVER,base=.36,dull=.20); TIN=S('plain',.24,(1.0,.97,.92),res=400,gloss=15.,dull=.30); IRON_=S('plain',.045,(1.08,.95,.85),res=300,gloss=2.,dull=.4); LEAD=S('plain',.035,(1.,.98,.95),res=300,gloss=3.,dull=.36); GLA=V(J.CRYSTAL,gloss=5.,dull=.04,weave=12); RUBB=S('plain',.016,res=300,gloss=1.,dull=.4); PAP=S('plain',.56,(1.04,.98,.84),res=900,kind='paper')
def fr(a,b): a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); return a,e,n,np.arctan2(-e[1],e[0]),L
def bx(W_,u,y,sx,sy,sz,off,sp,r=.004,**k): a,e,n,yaw,_=fr(*W_); c=a+e*u+n*off; R.box((c[0],y,c[1]),(sx,sy,sz),sp,yaw,r=r,**k)
def pt(W_,u,y,z=0.): a,e,n,_,_=fr(*W_); c=a+e*u+n*z; return np.array([c[0],y,c[1]])
def E3(W_): _,e,n,_,_=fr(*W_); return np.array([e[0],0,e[1]]),np.array([n[0],0,n[1]])
def along(W_,u0,u1): a,e,*_=fr(*W_); return tuple(a+e*u0),tuple(a+e*u1)
def bar3(p,q,r,sp,n=8): R.tube([np.array(p,float),np.array(q,float)],r,sp,n=n)
def turned(B,yaw,at): turn(R,B,yaw,at)
def local(W_,u,y,z=0.):       # what was built facing +z at the origin, hung on a wall
    _,_,n,_,_=fr(*W_); p=pt(W_,u,y,z); return np.arctan2(n[0],n[1]),tuple(p)
# ---- the walls, with what has come off them
R.tag='walls'; UN=lambda x:x-XW; US=lambda x:XE-x; UE=lambda z:z-ZN; UW=lambda z:ZS-z
HN=(UN(-1.02),UN(.32),1.03,1.865); HD=(US(1.17),US(.50),.955,1.995); HA=(US(-.52),US(-1.29),.84,1.785); HE=(UE(-2.73),UE(-2.00),0,2.045); HW=(UW(-.345),UW(-1.155),0,2.045)
PL.broken(R,*NW,H,[HN],[(UN(-1.43),2.26,.30,.40,3),(UN(1.13),1.79,.37,.47,4),(UN(1.62),.52,.36,.34,5),(UN(.30),.44,.20,.15,6)],PLA,COAT,BRK,MORT,1)
PL.broken(R,*SW,H,[HD,HA],[(US(-1.47),2.43,.21,.18,7),(US(1.50),2.33,.29,.31,8),(US(.08),1.60,.14,.23,9),(US(-.05),.52,.29,.33,10),(US(-1.55),.42,.24,.26,11)],PLA,COAT,BRK,MORT,2)
PL.broken(R,*EW,H,[HE],[(UE(-1.57),2.38,.28,.20,12),(UE(-.43),2.07,.33,.42,13),(UE(-1.20),.56,.29,.37,14),(UE(-.36),1.50,.06,.05,15)],PLA,COAT,BRK,MORT,3)
PL.broken(R,*WW,H,[HW],[(UW(-2.50),2.43,.36,.22,16),(UW(-1.51),1.89,.14,.28,17),(UW(-1.52),.52,.19,.30,18),(UW(-.22),2.38,.16,.25,19)],PLA,COAT,BRK,MORT,4)
R.tag='trim'; BASE=J.arc((0,0),(0,.012),(-.008,.018),(-.018,.018),(-.026,.011),(-.034,.014),(-.155,.016),(-.158,.016)); SHOE=J.arc((0,0),(0,.010),(-.008,.020),(-.018,.022))
for W_,runs in ((NW,[(0,XE-XW)]),(SW,[(0,XE-XW)]),(EW,[(HE[1]+.115,ZS-ZN)]),(WW,[(0,HW[0]-.125),(HW[1]+.125,ZS-ZN)])):
    for l in runs:
        if l[1]-l[0]>.02: J.run(R,*along(W_,*l),.160,BASE,OAKX); J.run(R,*along(W_,*l),.018,SHOE,OAKX)
    J.run(R,*W_,H,J.CROWN*[.72,.72],OAKX,ends=(-1,-1))
REED=J.arc((0,.0),(.0005,.017),(.007,.024),(.018,.024),(.022,.019),(.026,.0235),(.036,.0235),(.040,.018),(.078,.018),(.082,.0235),(.092,.0235),(.096,.019),(.100,.024),(.110,.024),(.117,.017),(.118,0))
def casing(W_,h,sill=True,deep=.16,w=.118,stool=.060,floor=False):
    """old joiner's work round an opening: reeded sides, a heavy head with its cap, a stool and an apron; and the boards that line it"""
    u0,u1,y0,y1=h; E_,N_=E3(W_); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(REED,axis=0),axis=1))]); k=w/.118; yb=y0 if not floor else .17
    for uu in (u0-w,u1): P=np.stack([np.stack([pt(W_,uu+q*k,y1+.002,z),pt(W_,uu+q*k,yb,z)]) for q,z in REED],1); R.add(P,V(OAK,rot=0),s[-1],y1-yb,U=s/s[-1])
    if floor: [bx(W_,uu,.085,w+.012,.17,.032,.016,OAK) for uu in (u0-w/2,u1+w/2)]
    bx(W_,(u0+u1)/2,y1+.060,u1-u0+2*w+.014,.118,.030,.015,OAKX); J.run(R,*along(W_,u0-w-.012,u1+w+.012),y1+.012,J.arc((0,0),(0,.030),(-.006,.036),(-.014,.030),(-.016,.0)),OAKX,ends=(1,1)); J.run(R,*along(W_,u0-w-.018,u1+w+.018),y1+.150,J.arc((0,0),(0,.046),(-.010,.050),(-.016,.044),(-.024,.034),(-.032,.030),(-.033,0)),OAKX,ends=(1,1))
    R.flat(pt(W_,u0-w-.018,y1+.150,.046),E_*(u1-u0+2*w+.036),-N_*.046,OAKX)
    for uu,sg in ((u0,1),(u1,-1)): a_=pt(W_,uu,y1,.0 if sg>0 else -deep); R.flat(a_,(-N_ if sg>0 else N_)*deep,[0,-(y1-y0),0],V(OAK,base=.046))
    R.flat(pt(W_,u0,y1,-.0),E_*(u1-u0),-N_*deep,V(OAKX,base=.030)) if 0 else R.add(np.stack([np.stack([pt(W_,u0,y1,-deep),pt(W_,u1,y1,-deep)]),np.stack([pt(W_,u0,y1,0),pt(W_,u1,y1,0)])])[::-1,::-1],V(OAKX,base=.030))
    if sill: bx(W_,(u0+u1)/2,y0-.016,u1-u0+2*w+.05,.034,deep+stool+.0,(stool-deep)/2+.012,V(OAKX,gloss=2.6,base=.050),r=.010,n=3); bx(W_,(u0+u1)/2,y0-.085,u1-u0+2*w-.006,.100,.022,.011,OAKX); J.run(R,*along(W_,u0-w+.003,u1+w-.003),y0-.034,J.arc((0,0),(0,.034),(-.008,.030),(-.014,.022)),OAKX,ends=(1,1))
def sash(W_,u0,u1,y0,y1,z,fw=.042,t=.036,nx=1,ny=1,mw=.017,sp=None,lights=True,bars=True):
    """a window's leaf: stiles and rails with a bead, its bars, a pane behind them; z how far back"""
    sp=sp or OAK; spx=V(sp,rot=1); E_,N_=E3(W_)
    for u in (u0+fw/2,u1-fw/2): bx(W_,u,(y0+y1)/2,fw,y1-y0,t,z,sp)
    for y in (y0+fw/2,y1-fw/2): bx(W_,(u0+u1)/2,y,u1-u0-2*fw+.002,fw,t,z,spx)
    a,b,c,d=u0+fw,u1-fw,y0+fw,y1-fw; J.ring(R,pt(W_,a,d,z+t/2-.012),E_*(b-a),[0,-(d-c),0],N_,J.BEAD*[.9,1.1],sp)
    if bars:
        for i in range(1,nx): bx(W_,a+(b-a)*i/nx,(c+d)/2,mw,d-c,t*.72,z,sp,r=.005)
        for i in range(1,ny): bx(W_,(a+b)/2,c+(d-c)*i/ny,b-a,mw,t*.70,z,spx,r=.005)
    if lights: R.flat(pt(W_,a-.006,d+.006,z-.002),E_*(b-a+.012),[0,-(d-c+.012),0],GLA)
    return a,b,c,d
# the lookout over the warehouse
casing(NW,HN,deep=.26); um=(HN[0]+HN[1])/2; bx(NW,um,(HN[2]+HN[3])/2,.070,HN[3]-HN[2],.060,-.17,OAK)
for u0,u1 in ((HN[0],um-.030),(um+.030,HN[1])):
    a,b,c,d=sash(NW,u0+.004,u1-.004,HN[2]+.004,HN[3]-.004,-.175,fw=.046,nx=2,ny=2); bx(NW,(u0+u1)/2,c-.024,.06,.014,.012,-.152,BRD,r=.004)
# the leaded window: diamonds over plain panes, in a casement on brass hinges
casing(SW,HD,deep=.27); z=-.235; a,b,c,d=sash(SW,HD[0]+.030,HD[1]-.030,HD[2]+.010,HD[3]-.030,z,fw=.050,lights=True,bars=False); E_,N_=E3(SW)
for u in (HD[0]+.015,HD[1]-.015): bx(SW,u,(HD[2]+HD[3])/2,.030,HD[3]-HD[2],.060,z,OAK)
bx(SW,(HD[0]+HD[1])/2,HD[3]-.015,HD[1]-HD[0],.030,.060,z,OAKX)
yd=d-.300
def came(p,q,w=.0095): p,q=np.array(p,float),np.array(q,float); t=(q-p)/np.linalg.norm(q-p); k=np.linspace(0,pi,6); s=np.cross(t,N_); prof=[(w/2*np.cos(x),.0045*np.sin(x)) for x in k]; R.add(np.stack([np.stack([p+s*u_+N_*(v_+.001),q+s*u_+N_*(v_+.001)]) for u_,v_ in prof[::-1]]),LEAD)
C_=lambda u,y:pt(SW,u,y,z); came(C_(a,yd),C_(b,yd),.013)
for i in (1,2): came(C_(a+(b-a)*i/3,yd),C_(a+(b-a)*i/3,c))
for i in (1,2): came(C_(a,c+(yd-c)*i/3),C_(b,c+(yd-c)*i/3))
n_=3; dw=(b-a)/n_; dh=(d-yd)/1.5
for s_ in (1,-1):
    for k in range(-3,7):
        q=[]; u0,y0=a+k*dw,yd-dh*.0
        for t in np.linspace(0,1,400): q.append((u0+s_*t*dw*3,y0+t*dh*3))
        q=np.array([p for p in q if a<=p[0]<=b and yd<=p[1]<=d]); 
        if len(q)>8: came(C_(*q[0]),C_(*q[-1]))
for y in (c+.08,d-.10): bx(SW,HD[0]+.030,y,.030,.072,.010,z+.022,BRD,r=.003)
bx(SW,HD[1]-.052,(c+d)/2-.04,.020,.095,.008,z+.022,BRD,r=.003); R.tube([pt(SW,HD[1]-.052,(c+d)/2-.015,z+.03),pt(SW,HD[1]-.052,(c+d)/2-.015,z+.050),pt(SW,HD[1]-.053,(c+d)/2-.05,z+.054),pt(SW,HD[1]-.054,(c+d)/2-.115,z+.052)],[.006,.006,.0055,.0045],BRD,n=10)
# the other one, its lower half pushed up over the air conditioner
casing(SW,HA,deep=.22); z=-.13
for u in (HA[0]+.018,HA[1]-.018): bx(SW,u,(HA[2]+HA[3])/2,.036,HA[3]-HA[2],.09,z,OAK)
bx(SW,(HA[0]+HA[1])/2,HA[3]-.016,HA[1]-HA[0],.032,.09,z,OAKX); ga,gb=HA[0]+.036,HA[1]-.036; sash(SW,ga,gb,1.525,HA[3]-.030,z-.022,fw=.038,nx=2,ny=1); sash(SW,ga,gb,1.235,1.572,z+.020,fw=.040,nx=2,ny=1); bx(SW,(ga+gb)/2,1.580,.050,.016,.026,z+.018,BRD,r=.004)
def aircon():
    u0,u1,y0,y1,z0,z1=US(-.595),US(-1.215),.845,1.232,.165,-.56; um=(u0+u1)/2; w=u1-u0; A=lambda u,y,sx,sy,sz,off,sp,**k:bx(SW,u,y,sx,sy,sz,off,sp,**k)
    A(um,(y0+y1)/2,w,y1-y0,z0-z1-.03,(z0+z1)/2-.015,ENAM,r=.012,n=2); F=V(ENAM,base=.30)
    for uu,yy,sx,sy in ((um,y1-.013,w+.012,.034),(um,y0+.013,w+.012,.030),(u0+.004,(y0+y1)/2,.022,y1-y0),(u1-.004,(y0+y1)/2,.022,y1-y0)): A(uu,yy,sx,sy,.046,z0-.010,F,r=.009)
    pu=u0+.082; A(pu,(y0+y1)/2,.128,y1-y0-.05,.020,z0-.012,S('plain',.20,(1.,.97,.9),res=600,gloss=2.2,dull=.3),r=.006); E_,N_=E3(SW)
    for yy in (y1-.105,y1-.205):
        B=len(R.L); R.lathe([(0,.030),(.016,.030),(.019,.026),(.021,.008),(.031,.006),(.033,.0)],(0,0,0),V(CHR,base=.26,dull=.3),n=28,axis='z'); R.box((0,0,.028),(.009,.040,.012),V(CHR,base=.30),r=.003); turned(B,*local(SW,pu,yy,z0-.002))
        for i in range(9): t=-2.2+i*.55; p=pt(SW,pu,yy,z0-.0012)+E_*.041*np.sin(t)+np.array([0,.041*np.cos(t),0]); R.flat(p-E_*.0012+[0,.004,0],E_*.0024,[0,-.008,0],RUBB)
    A(pu,y0+.060,.070,.030,.004,z0+.0,V(ENAM,base=.18),r=.001)
    gu0,gu1=u0+.160,u1-.020; A((gu0+gu1)/2,(y0+y1)/2-.0,gu1-gu0,y1-y0-.06,.010,z0-.075,RUBB,r=.001)
    for i in range(16): y=y0+.044+i*(y1-y0-.095)/15; A((gu0+gu1)/2,y,gu1-gu0,.0115,.034,z0-.012,F,r=.0035)
    for i in range(5): A(gu0+(gu1-gu0)*i/4,(y0+y1)/2-.005,.008,y1-y0-.07,.022,z0-.014,F,r=.003)
    A((gu0+gu1)/2,y1-.078,gu1-gu0,.014,.040,z0-.010,F,r=.004)
    for s_,ua,ub in ((1,HA[0]+.036,u0),(-1,u1,HA[1]-.036)):
        m=7; q=np.linspace(ua,ub,2*m+1); P=np.stack([np.stack([pt(SW,u,1.232,-.095+(.014 if i%2 else -.014)) for i,u in enumerate(q)]),np.stack([pt(SW,u,y0-.0,-.095+(.014 if i%2 else -.014)) for i,u in enumerate(q)])]); R.add(P,S('plain',.05,(1.,.97,.92),res=300,gloss=1.,dull=.4),smooth=False)
    R.tube([pt(SW,u1-.05,y0+.02,z0-.04),pt(SW,u1-.06,y0-.05,z0+.03),pt(SW,u1+.01,.70,.05),pt(SW,u1+.05,.52,.035),pt(SW,US(-1.46),.44,.04),pt(SW,US(-1.50),.395,.03)],.0042,S('plain',.05,(1.,.97,.9),res=200),n=7)
aircon()
def outlet(W_,u,y=.36,sp=None,plug=None):
    bx(W_,u,y,.072,.116,.007,.004,sp or S('plain',.40,(1.02,.97,.84),res=500,gloss=1.4,dull=.3),r=.003)
    for s in (-1,1): bx(W_,u,y+s*.021,.034,.029,.004,.008,sp or S('plain',.36,(1.02,.97,.84),res=500,gloss=1.4,dull=.3),r=.003); [bx(W_,u+q*.0065,y+s*.021+.003,.0022,.009,.0015,.0102,RUBB,r=.0004) for q in (-1,1)]
    if plug: bx(W_,u,y+plug*.021,.026,.024,.030,.022,RUBB,r=.006)
outlet(SW,US(-1.50),.36,plug=1); outlet(NW,UN(-.975),.36,plug=-1)
# the front door, its wired glass
casing(WW,HW,sill=False,deep=.25,w=.122,floor=True); DZ=-.140
def leafdoor(W_,u0,u1,y0,y1,z,glass,sp,knob,t=.044):
    E_,N_=E3(W_); spx=V(sp,rot=1); g0,g1,gy0,gy1=glass if glass else (0,0,0,0); w=.115
    if glass:
        for a_,b_ in ((u0,g0),(g1,u1)): bx(W_,(a_+b_)/2,(y0+y1)/2,b_-a_,y1-y0,t,z,sp)
        for a_,b_ in ((gy1,y1),(gy0-.145,gy0),(y0,y0+.235)): bx(W_,(g0+g1)/2,(a_+b_)/2,g1-g0+.001,b_-a_,t,z,spx)
        um=(g0+g1)/2; bx(W_,um,(y0+.235+gy0-.145)/2,.100,gy0-.145-y0-.235+.001,t,z,sp)
        for sg in (1,-1):
            for a_,b_ in ((g0,um-.050),(um+.050,g1)):
                lo,hi=y0+.235,gy0-.145; A_,B_=(a_,b_); wl=W_ if sg>0 else (along(W_,0,fr(*W_)[4])[1],along(W_,0,fr(*W_)[4])[0]); L_=fr(*W_)[4]; q=(A_,B_) if sg>0 else (L_-B_,L_-A_); zz=z+t/2 if sg>0 else -(z-t/2); o=pt(wl,q[0],hi,zz); ee,nn=E3(wl); J.ring(R,o,ee*(q[1]-q[0]),[0,-(hi-lo),0],nn,np.array([(0,0),(.003,.004),(.010,.005),(.015,-.002),(.019,-.014),(.040,-.014),(.056,-.006),(.058,-.006)]),sp); i=.058; R.flat(o+ee*i-np.array([0,i,0])-nn*.006,ee*(q[1]-q[0]-2*i),[0,-(hi-lo-2*i),0],sp)
        J.ring(R,pt(W_,g0-.012,gy1+.012,z+t/2),E_*(g1-g0+.024),[0,-(gy1-gy0+.024),0],N_,J.BEAD*[2.,1.3],sp); R.flat(pt(W_,g0,gy1,z-.004),E_*(g1-g0),[0,-(gy1-gy0),0],GLA)
        W3=S('plain',.085,(1.15,.9,.7),res=90,gloss=2.,dull=.4); nx_=max(2,round((g1-g0)/.074)); ny_=max(2,round((gy1-gy0)/.074))      # heavy wire across the pane, as in his painting
        for i in range(1,nx_): u=g0+(g1-g0)*i/nx_; bar3(pt(W_,u,gy0,z+.006),pt(W_,u,gy1,z+.006),.0021,W3,n=6)
        for i in range(1,ny_): y=gy0+(gy1-gy0)*i/ny_; bar3(pt(W_,g0,y,z+.0095),pt(W_,g1,y,z+.0095),.0021,W3,n=6)
    else: bx(W_,(u0+u1)/2,(y0+y1)/2,u1-u0,y1-y0,t,z,sp)
HWm=(HW[0]+.006,HW[1]-.006); leafdoor(WW,*HWm,.018,HW[3]-.008,DZ,(HWm[0]+.120,HWm[1]-.120,.985,1.910),GREEN,1); WK=HWm[1]-.060
def rose(W_,u,y,z,plate=True):
    if plate: bx(W_,u,y-.01,.058,.205,.005,z+.0025,BRD,r=.002); [bx(W_,u,y-.01+s*.088,.009,.009,.003,z+.006,BR,r=.0015) for s in (-1,1)]
    B=len(R.L); R.lathe(J.eased([(0,.066),(.016,.065),(.026,.058),(.029,.048),(.024,.036),(.012,.028),(.010,.016),(.014,.010),(.024,.006),(.026,0)],3),(0,0,0),BR,n=26,axis='z'); turned(B,*local(W_,u,y+.018,z+.004))
def bolt_(W_,u,y,z): B=len(R.L); R.lathe(J.eased([(0,.022),(.018,.021),(.024,.014),(.026,.006),(.027,0)],3),(0,0,0),BR,n=24,axis='z'); R.box((0,0,.026),(.006,.026,.012),BR,r=.002); turned(B,*local(W_,u,y,z))
rose(WW,WK,1.02,DZ+.022); bolt_(WW,WK,1.245,DZ+.022); bx(WW,WK-.005,1.525,.115,.040,.004,DZ+.024,IRON_,r=.001); R.tube([pt(WW,WK-.060,1.525,DZ+.034),pt(WW,WK+.060,1.525,DZ+.034)],.0055,CHR,n=10); [bx(WW,WK-.005+q,1.525,.012,.030,.014,DZ+.032,IRON_,r=.003) for q in (-.030,.028)]
[R.tube([pt(WW,HW[0]+.004,y-.045,DZ+.026),pt(WW,HW[0]+.004,y+.045,DZ+.026)],.006,BRD,n=10) for y in (.30,1.02,1.75)]; bx(WW,(HW[0]+HW[1])/2,.009,HW[1]-HW[0],.018,.27,-.130,V(FLO,rot=1,base=.10),r=.005)
# conduit and switch
def conduit(W_,u,y0,y1,every=.55):
    R.tube([pt(W_,u,y1,.014),pt(W_,u,y0,.014)],.0095,V(TIN,base=.15),n=12)
    for y in np.arange(y0+.12,y1,every): bx(W_,u,y,.050,.014,.004,.002,V(TIN,base=.15),r=.001); R.tube([pt(W_,u-.011,y,.006),pt(W_,u-.008,y,.022),pt(W_,u+.008,y,.022),pt(W_,u+.011,y,.006)],.0016,V(TIN,base=.18),n=5)
conduit(WW,UW(-1.318),1.235,H-.10); bx(WW,UW(-1.318),1.185,.068,.108,.042,.021,V(TIN,base=.17),r=.004); bx(WW,UW(-1.318),1.185,.060,.100,.003,.044,V(TIN,base=.20),r=.001); bx(WW,UW(-1.318),1.188,.009,.018,.012,.049,S('plain',.45,(1.,.96,.85),res=400,gloss=1.5),r=.003,tilt=(.4,0)); conduit(NW,UN(-1.475),.43,H-.10); 
# the way to the back stair
casing(EW,HE,sill=False,deep=.28,w=.108,floor=True); bx(EW,(HE[0]+HE[1])/2,.006,HE[1]-HE[0],.020,.29,-.14,V(FLO,rot=1,base=.10),r=.005)
# ---- floor: every board is one
R.tag='floor'; rf=np.random.default_rng(8)
def boards(x0,x1,z0,z1,w=.0835,y=0.,sp=FLO,lo=.9,hi=2.6,end=1.):
    z=z0
    while z<z1-.01:
        x=x0-rf.uniform(0,1.6); b=min(w,z1-z)
        while x<x1:
            l=rf.uniform(lo,hi); p,q=max(x,x0),min(x+l,x1)
            if q-p>.02: R.box(((p+q)/2,y-.010+rf.normal(0,.0007),z+b/2),(q-p-.0012,.020,b-.0016),V(sp,rot=1,base=sp['base']*rf.uniform(.72,1.30),tint=sp['tint']*rf.uniform(.95,1.05,3)),r=.0022,sides='YzZ',tilt=(rf.normal(0,.0016),0)); [R.flat((xn-.0032,y+.0006,z+b*k-.0032),(.0064,0,0),(0,0,.0064),S('plain',.018,res=240,gloss=2.)) for xn in ((p+.018) if p==x else None,(q-.018) if q==x+l else None) if xn is not None for k in (.27,.73)]
            x+=l
        z+=w
boards(XW-.02,XE+.02,ZN-.02,ZS+.02); R.flat((XW-.05,-.022,ZN-.05),(XE-XW+.1,0,0),(0,0,ZS-ZN+.1),RUBB)
# the runner, lying as a thing does that is walked on
nx,nz=56,16; X=np.linspace(-1.47,1.045,nx); Z=np.linspace(-1.085,-.495,nz); gx,gz=np.meshgrid(X,Z); gy=.0095+.0022*np.sin(gx*5.1+gz*3.)*np.sin(gz*9.+1.)+.0030*np.maximum(0,np.sin(gx*2.3+.8))**6+.004*np.exp(-((gx-.42-.25*gz)/.022)**2); gz2=gz+.010*np.sin(gx*2.1+.4); R.add(np.stack([gx,gy,gz2],2),S('n_rug',.120,(.96,1.,1.06),res=620,gloss=.05,dull=.8,weave=6)); 
for i,sg in ((0,-1),(nx-1,1)): R.add(np.stack([np.stack([gx[:,i],gy[:,i],gz2[:,i]],1),np.stack([gx[:,i],gy[:,i]*0,gz2[:,i]],1)]) if sg>0 else np.stack([np.stack([gx[:,i],gy[:,i]*0,gz2[:,i]],1),np.stack([gx[:,i],gy[:,i],gz2[:,i]],1)]),S('plain',.05,(1.3,.6,.5),res=200))
for j,sg in ((0,-1),(nz-1,1)): a_=np.stack([gx[j],gy[j],gz2[j]],1); b_=a_*[1,0,1]; R.add(np.stack([a_,b_]) if sg>0 else np.stack([b_,a_]),S('plain',.05,(1.3,.6,.5),res=200))
for xx,sg in ((-1.47,-1),(1.045,1)):
    for i in range(92): zz=-1.083+.586*(i+.5)/92+rf.normal(0,.001); w_=rf.normal(0,.007); R.tube([(xx,.008,zz+.010*np.sin(xx*2.1+.4)),(xx+sg*.018,.006,zz+w_*.5),(xx+sg*rf.uniform(.034,.046),.0025,zz+w_)],.0014,S('plain',.30*rf.uniform(.7,1.1),(1.1,.92,.62),res=120),n=4)
# ---- ceiling: beaded boards, gone yellow
R.tag='ceil'; w=.0865; z=ZN
while z<ZS:
    b=min(w,ZS-z); pr=[(0,.004),(.0022,.0008),(.005,0),(b/2-.0045,0),(b/2-.002,.0028),(b/2,.0040),(b/2+.002,.0028),(b/2+.0045,0),(b-.005,0),(b-.0022,.0008),(b,.004)]; x=XW-rf.uniform(0,1.5)
    while x<XE:
        l=rf.uniform(2.,3.6); p,q=max(x,XW),min(x+l,XE); 
        if q-p>.03: R.add(np.stack([np.array([[p+.0004,H+v,z+u],[q-.0004,H+v,z+u]]) for u,v in pr[::-1]]),V(CREAM,rot=1,base=CREAM['base']*rf.uniform(.86,1.1),tint=CREAM['tint']*rf.uniform(.97,1.03,3)),q-p,b+.01,smooth=True)
        x+=l
    z+=w
R.flat((XW,H+.006,ZS),(XE-XW,0,0),(0,0,ZN-ZS),RUBB)
# the fan: four blades, a bowl of milk glass, its two chains
R.tag='things'; FX,FZ=0.,-1.45; R.lathe(J.eased([(.012,2.635),(.030,2.66),(.062,2.70),(.070,2.735),(.070,H)][::-1],3),(FX,0,FZ),BR,n=32); R.lathe([(.011,2.66),(.011,2.56)],(FX,0,FZ),BR,n=12)
R.lathe(J.eased([(.012,2.575),(.050,2.570),(.088,2.552),(.100,2.525),(.100,2.490),(.088,2.470),(.096,2.462),(.096,2.448),(.070,2.430),(.060,2.405),(.066,2.395),(.066,2.380)],3),(FX,0,FZ),BR,n=40)
for i in range(4):
    a_=i*pi/2+.36; B=len(R.L); R.tube([(.07,2.462,0),(.11,2.470,0),(.15,2.462,0),(.19,2.468,0)],[.010,.008,.008,.006],BR,n=10); R.box((.195,2.470,0),(.085,.005,.062),BR,r=.0024,tilt=(.17,0)); t=np.linspace(0,1,15); wd=np.interp(t,[0,.03,.10,.55,.90,.97,1.],[.062,.088,.100,.124,.136,.124,.088]); top=np.stack([np.stack([np.full(7,.170+.455*q_),2.478+.0035*np.sin(q_*3.)+np.linspace(-.5,.5,7)*w_*-.17,np.linspace(-.5,.5,7)*w_],1) for q_,w_ in zip(t,wd)],1); OK_=V(OAK,rot=1,base=.060,gloss=2.6); R.add(top,OK_); R.add((top-[0,.007,0])[::-1],OK_)
    for e_ in (0,-1): R.add(np.stack([top[e_],top[e_]-[0,.007,0]]) if e_==-1 else np.stack([top[e_]-[0,.007,0],top[e_]]),V(OAK,base=.035))
    [R.lathe([(0,2.4625),(.0045,2.4635),(.005,2.466)][::-1],(x_,0,z_),BR,n=8) for x_,z_ in ((.18,-.018),(.18,.018),(.215,0))]; turn(R,B,a_,(FX,0,FZ))
R.lathe(J.eased([(.066,2.384),(.098,2.372),(.108,2.350),(.104,2.318),(.080,2.285),(.045,2.266),(.012,2.262)],4),(FX,0,FZ),S('plain',.62,(1.03,.98,.88),res=500,gloss=3.,dull=.14),n=40); R.lathe([(.012,2.265),(.014,2.258),(.009,2.250),(.005,2.244),(0,2.242)],(FX,0,FZ),BR,n=16)
for (dx,dz),l in zip(((.072,.03),(-.05,.060)),(.235,.150)): R.tube([(FX+dx,2.395,FZ+dz),(FX+dx*1.12,2.37,FZ+dz*1.12),(FX+dx*1.12,2.39-l,FZ+dz*1.12)],.0013,BR,n=5); [R.lathe([(0,.0021),(.0021,0),(0,-.0021)],(FX+dx*1.12,2.385-k*.0068,FZ+dz*1.12),BR,n=6) for k in range(int(l/.0068)-4)]; R.lathe(J.eased([(.002,.022),(.005,.014),(.0085,.002),(.007,-.008),(0,-.012)],2),(FX+dx*1.12,2.385-l,FZ+dz*1.12),BR,n=14)
exec(open((os.path.dirname(os.path.abspath(sys.argv[0])) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'goods.py')) else NOL)+'/goods.py').read())
exec(open((os.path.dirname(os.path.abspath(sys.argv[0])) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'beyond.py')) else NOL)+'/beyond.py').read())
exec(open(BUNG+'/tail.py').read())
