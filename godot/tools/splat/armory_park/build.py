"""The bandstand, the benches, the can, the two lamps and the oaks' trunks of the Armory Park, out of Andy's paintings of them (v5_armory_park 1, 2, 3, 9). x east, z south, metres of the stage. They stand in the real place round them
(../real/old_town, LOT=armory_park), in the room of that place's own, post for post where those stood: the crow sits on this rail and John on this bench."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung','../jude')]; from where import *
PARK=WORK+'/apk'; sys.path[:0]=[PARK,BUNG,WORK+'/jude']
from frame import *
RES={'deck':.62,'posts':.62,'rail':.50,'roof':.34,'under':.42,'skirt':.34,'bench':.80,'bench2':.42,'can':.7,'lamp':.6,'trunk':.40,'leaf':.8}; RS=.70; EXPO=2.0; GRADE=[1.,1.,1.]; GLOW=1.0; AROUND=((8.,2.3,-10.),(-.5,1.2,9.6),(4.,1.6,1.))
R=Room(41); R.lights=[]; rn=np.random.default_rng(8)
WHITE=S('p_white',.56,(1.05,1.01,.86),res=620,gloss=.5,dull=.5,weave=1); WHITEX=V(WHITE,rot=1); GREEN=S('p_green',.070,(1.02,1.02,.88),res=520,gloss=.5,dull=.5,weave=1); GREENX=V(GREEN,rot=1); ROOF=S('p_roof',.115,(1.06,1.,.76),res=430,gloss=1.1,dull=.42); RUST=S('p_roof',.10,(1.55,.86,.50),res=430,gloss=.6,dull=.55)
SLAT=S('p_slat',.040,(1.06,1.,.86),res=640,gloss=.9,dull=.42,edge=.9,edge_w=.004,weave=1); SLATX=V(SLAT,rot=1); DECK=S('n_oak',.115,(.40,1.02,2.1),res=520,gloss=.5,dull=.5,weave=1); DECKX=V(DECK,rot=1); BAREW=S('n_oak',.10,(.72,1.,1.5),res=420,gloss=.3,dull=.6,weave=1); IRON=S('plain',.028,(1.02,1.,.95),res=420,gloss=2.2,dull=.34); TIN=S('p_slat',.030,(1.06,.98,.90),res=560,gloss=1.2,dull=.38); DARK=S('plain',.012,(1.,.95,.9),res=60); BARK=S('p_bark',.030,(1.02,1.,.84),res=420,gloss=.2,dull=.7); STONE=S('j_trim',.30,(1.,1.,.94),res=420,gloss=.3,dull=.6,weave=4)
v_=lambda sp,k=.14: V(sp,base=sp['base']*float(np.clip(rn.normal(1,k),.62,1.35)),off=None)
# ---- the bandstand
BX,BZ,BR,BH,GR=8.,-10.,3.4,.70,.13; AN=[pi/8+k*pi/4 for k in range(8)]; o8=lambda r:[np.array([BX+r*np.cos(a),BZ-r*np.sin(a)]) for a in AN]; C0=np.array([BX,BZ])
def side(r,k): a,b=o8(r)[k],o8(r)[(k+1)%8]; return (tuple(a),tuple(b))          # seen from outside: its normal looks out
assert (fr(*side(3.,0))[2]@((o8(3.)[0]+o8(3.)[1])/2-C0))>0
SIDES=[side(BR,k) for k in range(8)]; SL=np.linalg.norm(o8(BR)[0]-o8(BR)[1]); STEPS=5; GONE={5:'steps',1:'fallen',3:'half'}
R.tag='deck'; n=34; w=2*BR/n; c8,s8=np.cos(pi/8),np.sin(pi/8)
for i in range(n):                                         # the floor: boards cut to the eight sides, each a little up or down, two of them gone
    z=-BR+w*(i+.5); hx=min(BR*c8,BR*(c8+s8)-abs(z))-.01
    if abs(z)>BR*c8: continue
    for a,b in (((-hx,-hx*.05),(-hx*.05,hx)) if i%2 else ((-hx,hx*.35),(hx*.35,hx))):
        if (i,a<0) in ((10,True),(23,False)): b=a+(b-a)*.45
        R.box((BX+(a+b)/2,BH-.02+rn.uniform(-.004,.003),BZ+z),(b-a-.006,.04,w-.008),v_(DECK,.16),yaw=rn.normal(0,.0012),r=.004,n=3,rough=.0012,sides='xXYzZ')
_a=np.linspace(0,2*pi,9)+pi/8; R.add(np.array([[(BX+r*np.cos(a),BH-.16,BZ-r*np.sin(a)) for a in _a] for r in (.01,3.25)]),DARK)
R.tag='skirt'
for k,W_ in enumerate(SIDES):
    L=SL; bx(R,W_,L/2,BH-.055,L+.10,.05,.13,.025,V(WHITE,base=.50),r=.010,n=3); bx(R,W_,L/2,BH-.17,L+.03,.18,.05,-.005,v_(WHITE),r=.006,n=3)
    if k==STEPS: continue
    for u in (.06,L/2,L-.06): bx(R,W_,u,(BH-.26+GR)/2,.11,BH-.26-GR,.05,-.01,v_(WHITE),r=.006)
    bx(R,W_,L/2,GR+.05,L,.10,.045,-.008,V(WHITE,base=.36),r=.006); E_,N_=E3(W_); y0,y1=GR+.10,BH-.26; hh=y1-y0
    for s in (-1,1):                                     # the lattice: strips that lean both ways, some of them gone
        for u in np.arange(-hh,L,.115):
            if rn.random()<(.30 if k in (2,7) else .07): continue
            a,b=(u,u+hh) if s>0 else (u+hh,u); ya,yb=y0,y1; q=[(a,ya),(b,yb)]
            t=[np.clip((lim-a)/(b-a),0,1) for lim in (.03,L-.03)]; t0,t1=min(t),max(t)
            if t1-t0<.12: continue
            p0,p1=pt(W_,a+(b-a)*t0,ya+hh*t0,-.028-.011*(s>0)),pt(W_,a+(b-a)*t1,ya+hh*t1,-.028-.011*(s>0)); d=p1-p0; l=np.linalg.norm(d); d/=l; x=np.cross(d,N_)*.017; P=np.array([[p0+x,p1+x],[p0-x,p1-x]]); put(R,P,v_(WHITEX,.2) if 0 else v_(WHITE,.2),N_,w=l,h=.034)
    put(R,[[pt(W_,0,BH-.2,-.11),pt(W_,L,BH-.2,-.11)],[pt(W_,0,GR-.05,-.11),pt(W_,L,GR-.05,-.11)]],DARK,N_)
R.tag='deck'; W_=SIDES[STEPS]; rise=(BH-GR)/4                 # four treads down to the walk, a cheek on either side
for i in range(1,4): y=BH-rise*i; dz=.30*i; bx(R,W_,SL/2,y-.022,1.96,.044,.335,dz-.13,v_(DECKX,.1),r=.008,n=4,rough=.0015); bx(R,W_,SL/2,y-rise/2-.022,1.90,rise-.044,.03,dz+.0,V(WHITE,base=.34),r=.004,n=2)
bx(R,W_,SL/2,BH-rise/2-.03,1.90,rise-.05,.03,.01,V(WHITE,base=.34),r=.004)
for s in (-1,1):
    pr=[(.06,BH-.10),(.34,BH-.14-rise*.6),(.66,BH-.14-rise*1.6),(.98,GR+.10),(1.02,GR-.02)]; E_,N_=E3(W_)
    for dx,sg in ((-.03,-1),(.03,1)): u=SL/2+s*1.0+dx; put(R,[[pt(W_,u,y,d) for d,y in pr],[pt(W_,u,GR-.04,d) for d,y in pr]],WHITE,E_*sg)
    put(R,[[pt(W_,SL/2+s*1.0-.03,y,d) for d,y in pr],[pt(W_,SL/2+s*1.0+.03,y,d) for d,y in pr]],V(WHITE,base=.5),N_*.6+np.array([0,1.,0]))
# the eight posts: square, turned between, square again
R.tag='posts'; Q=o8(BR-.30); ZT=BH+2.72; TURN=J.eased([(.092,2.20),(.098,2.16),(.070,2.11),(.086,2.05),(.084,1.30),(.082,1.16),(.100,1.12),(.078,1.08),(.108,1.03),(.108,.99),(.080,.95),(.096,.88),(.094,.50),(.088,.36),(.112,.31),(.112,.27),(.090,.24)],3)
for k,(x,z) in enumerate(Q):
    yw=AN[k]; R.box((x,BH+.12,z),(.235,.24,.235),V(WHITEX,base=.50),yw,r=.010,n=3,rough=.001); R.lathe(TURN,(x,BH,z),V(WHITEX,base=.55),n=22,turn=yw); R.box((x,BH+2.47,z),(.185,.54,.185),V(WHITEX,base=.56),yw,r=.008,n=4,rough=.001); R.box((x,BH+2.205,z),(.215,.035,.215),WHITE,yw,r=.008)
def scroll(W_,u,s,y,sp,t=.045):
    """the quarter-round bracket, with its round hole"""
    A_=[(0,0),(.50,0),(.47,-.035),(.40,-.05),(.33,-.085),(.25,-.12),(.17,-.19),(.115,-.29),(.085,-.40),(.07,-.50),(.03,-.56),(0,-.56)]; a=np.array(A_)
    hole=np.array([.105,-.115]); th=np.arctan2(a[:,1]-hole[1],a[:,0]-hole[0]); m=72; tt=np.linspace(-pi,pi,m+1); rim=[]
    for q in tt:                                          # out from the hole to the rim
        d=np.array([np.cos(q),np.sin(q)]); best=9.
        for i in range(len(a)):
            p,r_=a[i],a[(i+1)%len(a)]; M=np.array([d,p-r_]).T
            if abs(np.linalg.det(M))<1e-9: continue
            g,f=np.linalg.solve(M,p-hole)
            if g>0 and -1e-6<=f<=1+1e-6: best=min(best,g)
        rim.append(hole+d*best)
    rim=np.array(rim); inn=hole+.046*np.stack([np.cos(tt),np.sin(tt)],1); E_,N_=E3(W_); at=lambda p,z:pt(W_,u+s*p[0],y+p[1],z)
    for z,to in ((t/2,N_),(-t/2,-N_)): put(R,[[at(p,z) for p in rim],[at(p,z) for p in inn]],sp,to,w=.9,h=.25)
    cen=at(hole,0.); out=np.array([[at(p,z)-cen for p in rim] for z in (t/2,-t/2)]); put(R,[[at(p,z) for p in rim] for z in (t/2,-t/2)],sp,out); ii=np.array([[cen-at(p,z) for p in inn] for z in (t/2,-t/2)]); put(R,[[at(p,z) for p in inn] for z in (t/2,-t/2)],V(sp,base=sp['base']*.7),ii)
BAL=J.eased([(.016,.71),(.013,.66),(.020,.61),(.013,.555),(.0165,.48),(.022,.34),(.014,.17),(.021,.115),(.014,.07),(.018,0)],2)
for k in range(8):
    W_=side(BR-.30,k); L=fr(*W_)[4]; R.tag='posts'
    bx(R,W_,L/2,BH+2.645,L-.16,.16,.115,0,v_(WHITE,.07),r=.008,n=4,rough=.001); bx(R,W_,L/2,BH+2.27,L-.16,.055,.060,0,v_(WHITE,.07),r=.006,n=4); m=13
    for i in range(m):
        if rn.random()>.07: bx(R,W_,.16+(L-.32)*(i+.5)/m,BH+2.43,.030,.27,.030,0,v_(WHITEX),r=.005)
    for s in (-1,1):
        if (k,s)!=(2,1): scroll(W_,L/2-s*(L/2-.095),s,BH+2.242,v_(WHITE,.08))
    R.tag='rail'
    if k in GONE and GONE[k]!='half': continue
    e=L*.55 if k in GONE else L-.10; cap_=J.arc((.0,-.030),(.040,-.026),(.050,-.008),(.040,.010),(.012,.022),(0,.024)); mid_=(.1+e)/2
    bx(R,W_,mid_,BH+.905,e-.10,.040,.095,0,v_(WHITE,.06),r=.014,n=5,rough=.0012); bx(R,W_,mid_,BH+.872,e-.12,.030,.055,0,WHITE,r=.005,n=3); bx(R,W_,mid_,BH+.145,e-.10,.060,.055,0,v_(WHITE,.06),r=.007,n=4); m=int((e-.1)/.118)
    for i in range(m):
        if rn.random()<.07: continue
        p=pt(W_,.1+(e-.1)*(i+.5)/m,BH+.155); R.lathe(BAL,tuple(p),v_(WHITEX,.1),n=10)
# ---- its roof: boards painted green below, sheet copper above, and the hole where the wind took a sheet
E_V=.55; RG=((BR+E_V,ZT-.10),(BR*.62,ZT+.62),(BR*.26,ZT+1.45),(.30,ZT+1.88)); P8=lambda r,y,k,t:np.append(o8(r)[k]*(1-t)+o8(r)[(k+1)%8]*t,y)[[0,2,1]]
HOLE=lambda k,i,t:k==6 and i==0 and .44<t<.62
for k in range(8):
    out=np.array([np.cos(AN[k]+pi/8),0,-np.sin(AN[k]+pi/8)])
    for i in range(3):
        (r0,y0),(r1,y1)=RG[i],RG[i+1]; up=np.array([out[0]*(y1-y0)/(r0-r1),1.,out[2]*(y1-y0)/(r0-r1)]); up/=np.linalg.norm(up); wd=2*r0*s8
        R.tag='roof'; m=(7,4,2)[i]
        for j in range(m):
            t0,t1=j/m,(j+1)/m
            if HOLE(k,i,(t0+t1)/2): continue
            sp=v_(ROOF,.16) if rn.random()>.10 else v_(RUST,.14); g=5; sag=rn.uniform(-.006,.006); P=np.array([[P8(r0+(r1-r0)*v,y0+(y1-y0)*v,k,t0+(t1-t0)*q)+up*(.012+sag*np.sin(pi*q)*np.sin(pi*v)+rn.normal(0,.0007)) for q in np.linspace(0,1,4)] for v in np.linspace(1,0,g)]); put(R,P,sp,up)
            if i==0: a,b=P[-1,0],P[-1,-1]; put(R,[[a,b],[a-np.array([0,.045,0])+out*.004,b-np.array([0,.045,0])+out*.004]],V(sp,base=sp['base']*.8),out)
        for j in range(1,m): a,b=P8(r0,y0,k,j/m)+up*.026,P8(r1,y1,k,j/m)+up*.026; beam(R,a,b,.020,.034,v_(ROOF,.1),r=.006,up=up)
        R.tag='under'; m=(13,8,4)[i]; dn=-up
        for j in range(m):                               # the boards below, each its own
            t0,t1=j/m,(j+1)/m
            if HOLE(k,i,(t0+t1)/2): continue
            h_=-.040+rn.normal(0,.0012); gp=.0022/wd; P=np.array([[P8(r0+(r1-r0)*v,y0+(y1-y0)*v,k,t0+gp+(t1-t0-2*gp)*q)+up*h_ for v in (0,.34,.67,1)] for q in (0,1)]); l=np.linalg.norm(P[0,0]-P[0,-1]); put(R,P,v_(GREEN,.15),dn,w=l,h=wd/m)
    R.tag='roof'
    for i in range(3): (r0,y0),(r1,y1)=RG[i],RG[i+1]; a,b=P8(r0,y0,k,0),P8(r1,y1,k,0); a[1]+=.030; b[1]+=.030; R.tube([a,a*.5+b*.5,b],.042,v_(ROOF,.06),n=10)
    R.tag='under'; W_=side(BR+E_V-.03,k); L=fr(*W_)[4]; bx(R,W_,L/2,ZT-.185,L+.02,.150,.038,0,v_(WHITE,.06),r=.006,n=5,rough=.001); bx(R,W_,L/2,ZT-.105,L+.05,.028,.060,.008,v_(WHITE,.06),r=.006,n=4)
    hip=[(np.append(o8(r)[k],y-.10)[[0,2,1]]) for r,y in RG]; rf=V(WHITE,base=.46)
    for i in range(3): beam(R,hip[i],hip[i+1],.075,.105,v_(rf,.08),r=.008)
    for r,y,hh in ((BR*.62,ZT+.62,.09),(BR*.26,ZT+1.45,.07)): a,b=P8(r,y-.095,k,0),P8(r,y-.095,k,1); beam(R,a,b,.06,hh,v_(rf,.08),r=.006)
for t in (.445,.53,.615):                                 # the rafters and laths that show there
    a,b=P8(RG[0][0]-.05,RG[0][1]-.085,6,t),P8(RG[1][0],RG[1][1]-.085,6,t); beam(R,a,b,.06,.085,v_(WHITE,.1),r=.006)
for q in np.linspace(.12,.9,5): a,b=(P8(RG[0][0]+(RG[1][0]-RG[0][0])*q,RG[0][1]+(RG[1][1]-RG[0][1])*q-.012,6,t) for t in (.43,.63)); beam(R,a,b,.055,.018,v_(BAREW,.15),r=.004)
R.tag='roof'; R.lathe(J.eased([(0,1.16),(.010,1.14),(.016,.72),(.030,.66),(.066,.58),(.066,.52),(.032,.45),(.040,.40),(.085,.34),(.040,.28),(.10,.20),(.22,.10),(.32,.02),(.34,-.06)],3),(BX,ZT+1.86,BZ),V(ROOF,base=.075,tint=np.array([.9,1.,.95],'f')),n=28); R.tag='under'; R.lathe([(0,.0),(.20,0),(.20,.05)][::1],(BX,ZT+1.62,BZ),GREEN,n=16)
# ---- the benches: three iron frames, five slats to sit on and four to lean on
def bench(x,z,yaw,tag,miss=None,y=GR+.02,seed=1):
    R.tag=tag; B=len(R.L); r=np.random.default_rng(seed); I_=IRON
    for u in (-.86,0.,.86):
        e=lambda p,w0,w1:R.tube([(u,b,a) for a,b in J.smooth(p,18)] if hasattr(J,'smooth') else [(u,b,a) for a,b in spl(p)],np.interp(np.linspace(0,1,len(spl(p))),[0,1],[w0,w1]),I_,n=10)
        e([(.285,.0),(.235,.10),(.225,.22),(.270,.34),(.262,.405),(.12,.418),(-.08,.410),(-.20,.415),(-.262,.52),(-.325,.72),(-.392,.895)],.021,.015); e([(-.345,.0),(-.265,.12),(-.215,.25),(-.20,.405)],.021,.016)
        e([(.235,.19),(.13,.115),(.0,.135),(-.10,.115),(-.245,.165)],.0095,.0095); e([(.245,.36),(.13,.30),(.035,.33),(-.05,.30),(-.20,.34)],.008,.008)
        for a in (.285,-.345): R.box((u,.010,a),(.085,.020,.105),I_,r=.008)
        R.lathe([(0,.014),(.020,.010),(.026,0)],(u,.895,-.398),I_,n=10)
        if u: e([(.268,.395),(.318,.50),(.300,.615),(.225,.655),(.06,.648),(-.14,.640),(-.285,.665)],.014,.013); R.tube([(u,.655+.030*np.sin(q)-.03,.262+.030*np.cos(q)) for q in np.linspace(-.6,4.6,14)],.008,I_,n=8)
    for i in range(5):
        v=.25-.105*i; yy=.437+.004*(i-2)**2; sp=V(SLAT,base=.040*r.uniform(.78,1.2))
        if i==miss: R.box((.56,yy,v),(.66,.028,.086),sp,yaw=.03,r=.007,n=4,rough=.0016); R.box((.226,yy-.004,v+.006),(.05,.016,.05),BAREW,yaw=.3,r=.004); continue
        R.box((0,yy,v),(1.86,.030,.088),sp,yaw=r.normal(0,.002),r=.007,n=8,rough=.0012,tilt=(r.normal(0,.01),0))
        for u in (-.86,0,.86): R.lathe([(0,.0035),(.007,.002),(.009,0)],(u,yy+.015,v),I_,n=8)
    for i in range(4):
        t=(i+.6)/4; v,yy=-.235-.15*t+.032,.50+.36*t-.0; R.box((0,yy,v),(1.86,.080,.026),V(SLAT,base=.085*r.uniform(.78,1.2)),yaw=r.normal(0,.002),r=.006,n=8,rough=.0012,tilt=(-.35,0))
        for u in (-.86,0,.86): R.lathe([(0,.0035),(.007,.002),(.009,0)],(u,yy+.006,v+.014),I_,n=8,axis='z')
    turn(R,B,yaw,(x,y,z))
def spl(p,n=18):
    p=np.array(p,float); t=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); from scipy.interpolate import PchipInterpolator,CubicSpline; c=CubicSpline(t,p); return c(np.linspace(0,t[-1],n))
bench(-.5,9.,pi,'bench',3); bench(15.,9.,pi,'bench2',None,seed=2); bench(-8.,-8.,pi/2,'bench2',1,seed=3)
# ---- the can: iron staves on hoops, paper in it
R.tag='can'; cx,cz,cy=-3.4,9.3,GR+.02; n=22
for i in range(n): a=2*pi*i/n; c_,s_=np.cos(a),np.sin(a); beam(R,(cx+.235*c_,cy+.03,cz+.235*s_),(cx+.275*c_,cy+.83,cz+.275*s_),.058,.010,v_(TIN,.15),r=.003,up=(c_,0,s_))
for y,r_ in ((.06,.243),(.44,.262),(.80,.280)): a=np.linspace(0,2*pi,41); R.tube([(cx+r_*np.cos(q),cy+y,cz+r_*np.sin(q)) for q in a],.010,V(TIN,base=.045),n=8)
R.lathe(J.eased([(.255,.77),(.262,.835),(.290,.850),(.300,.835),(.285,.79)],2),(cx,cy,cz),V(TIN,base=.05),n=40); R.lathe([(0,.60),(.245,.66),(.255,.80)],(cx,cy,cz),V(DARK,base=.016,gloss=2.,dull=.3),n=24)
R.lathe([(.246,.80),(.226,.10),(0,.10)],(cx,cy,cz),DARK,n=24); [crumple(R,(cx+.11*np.cos(2.1*i+.4),cy+.70+.045*(i%3),cz+.11*np.sin(2.1*i+.4)),.062+.012*(i%3)) for i in range(7)]
# ---- the lamps of his painting: a fluted post, a four-sided lantern; the far one broken and dark
def lamp(x,z,lit):
    R.tag='lamp'; y=GR+.02; h=3.78; u_=h-3.05; R.box((x,y+.05,z),(.56,.14,.56),STONE,r=.02,n=3); R.lathe(J.eased([(.055,2.72+u_),(.088,2.69+u_),(.060,2.64+u_),(.050,2.58+u_),(.053,2.0+u_*.7),(.058,1.25),(.066,.80),(.098,.77),(.072,.73),(.104,.66),(.120,.58),(.108,.46),(.150,.38),(.158,.30),(.150,.26),(.20,.20),(.205,.12)],3),(x,y,z),IRON,n=24)
    for i in range(10): a=2*pi*i/10; R.tube([(x+.066*np.cos(a),y+.84,z+.066*np.sin(a)),(x+.0525*np.cos(a),y+2.52+u_,z+.0525*np.sin(a))],.0085,IRON,n=6)
    beam(R,(x-.30,y+2.60+u_,z),(x+.30,y+2.60+u_,z),.020,.020,IRON,r=.006); [R.lathe(J.eased([(0,.03),(.022,.015),(.026,0),(.018,-.018),(0,-.028)],2),(x+s*.315,y+2.60+u_,z),IRON,n=12) for s in (-1,1)]
    R.lathe(J.eased([(.10,h-.16),(.085,h-.20),(.045,h-.26),(.060,h-.34)],2),(x,y,z),IRON,n=20); yb,yt,rb,rt=y+h-.15,y+h+.30,.105,.185; cs=[np.array([a,b]) for a,b in ((1,1),(1,-1),(-1,-1),(-1,1))]; at=lambda c,r,yy:np.array([x+c[0]*r,yy,z+c[1]*r])
    for i in range(4):
        a,b=cs[i],cs[(i+1)%4]; beam(R,at(a,rb,yb),at(a,rt,yt),.016,.016,IRON,r=.004); beam(R,at(a,rb,yb),at(b,rb,yb),.020,.022,IRON,r=.005); beam(R,at(a,rt,yt),at(b,rt,yt),.026,.030,IRON,r=.006); n_=np.array([(a+b)[0]/2,-.15,(a+b)[1]/2])
        if lit: P=[[at(a,rt-.006,yt),at(b,rt-.006,yt)],[at(a,rb-.004,yb),at(b,rb-.004,yb)]]; put(R,P,S('plain',3.4,(1.,.66,.24),kind='glow',res=200,fn=lambda A_,u,v,r:A_*(.50+.75*np.exp(-(((u/u[-1]-.5)[None]/.34)**2+((v/v[-1]-.62)[:,None]/.40)**2)))[...,None]),n_)
        elif i in (0,2): m=at(a,(rb+rt)/2,(yb+yt)/2+.03); put(R,[[at(a,rb+.01,yb+.02),at(b,rb+.01,yb+.02)],[m,m*.55+at(b,rb,yb)*.45]],S('plain',.20,(.9,1.,1.05),res=200,gloss=5.,dull=.1),n_)
        put(R,[[(x,yt+.20,z),(x,yt+.20,z)],[at(a,rt*.55,yt+.12),at(b,rt*.55,yt+.12)],[at(a,rt+.030,yt+.012),at(b,rt+.030,yt+.012)]],V(IRON,base=.032),np.array([n_[0],1.,n_[2]])); put(R,[[at(a,rt+.03,yt+.010),at(b,rt+.03,yt+.010)],[(x,yt+.02,z),(x,yt+.02,z)]],IRON,(0,-1,0)) if 0 else None
    R.lathe(J.eased([(0,.34),(.010,.32),(.012,.26),(.030,.235),(.030,.215),(.014,.19),(.040,.165),(.055,.14),(.055,.12)],2),(x,yt+.02,z),IRON,n=14)
    if lit: R.lights.append(dict(at=(x,(yb+yt)/2,z),w=95.,c=(1.,.62,.28),r=.10))
lamp(0.,3.2,True); lamp(4.3,-1.4,False)
# ---- the near oak's trunk, where the real place's stands: ridged bark, roots that run out into the ground
def trunk(x,z,tag,top=2.42,seed=0):
    R.tag=tag; T_=np.load(WORK+'/ap/wood.npz')['T'].astype(float); c=T_.mean(1); t=T_[(np.hypot(c[:,0]-x,c[:,2]-z)<2.2)&(c[:,1]<3.)]; g=np.random.default_rng(seed); w=g.dirichlet((1,1,1),(len(t),700)); P=np.einsum('nsk,nkd->nsd',w,t).reshape(-1,3); nb=36; an=((np.arctan2(P[:,2]-z,P[:,0]-x)%(2*pi))/(2*pi)*nb).astype(int)%nb; rr=np.hypot(P[:,0]-x,P[:,2]-z)
    ys=np.concatenate([[GR-.06,GR+.02,GR+.09,GR+.18,GR+.30,GR+.45],np.arange(GR+.62,top-.1,.17),[top,top+.06]]); tab=[]
    for y in ys:
        m=np.abs(P[:,1]-min(max(y,.24),2.25))<.06; tab.append([rr[m&(an==b)].max() if (m&(an==b)).any() else np.nan for b in range(nb)])
    tab=np.array(tab); tab=np.where(np.isnan(tab),np.nanmedian(tab,1)[:,None],tab); tab=sum(np.roll(tab,k,1)*v for k,v in ((-2,.1),(-1,.25),(0,.3),(1,.25),(2,.1)))*1.03+.012; tab[-1]*=.55; n=216; a=np.linspace(0,2*pi,n+1); ph=g.uniform(0,6.28,6); Q=[]
    for y,l in zip(ys,tab):
        h=max(0,y-GR); r=np.interp(a*nb/(2*pi)-.5,np.arange(-1,nb+1),np.concatenate([l[-1:],l,l[:1]])); w=a+.10*np.sin(h*2.1+ph[0])+.05*np.sin(h*5+ph[1]); ridge=.030*np.abs(np.sin(w*9+ph[2]))+.022*np.sin(w*19+ph[3]+h*1.3)+.014*np.sin(w*37+ph[4]-h*2.3)+.007*np.sin(w*61+h*7+ph[5]); rr_=r*(1+ridge); Q.append(np.stack([x+rr_*np.cos(a),np.full(n+1,y),z+rr_*np.sin(a)],1))
    Q=np.array(Q)[::-1]; out=Q-np.array([x,0,z]); out[...,1]=0; put(R,Q,BARK,out,w=6.,h=ys[-1]-ys[0])
trunk(-9.58,13.24,'trunk')
# ---- what grows on the bandstand: the vine up its north-west post and along the eave, and strap-leaved plants round its foot
R.tag='leaf'; vx,vz=Q_[2] if 'Q_' in globals() else o8(BR-.30)[2]; GL=lambda g,y:V(LEAF,base=.060*g,tint=np.array([.74*y,1.05,.30],'f'))
t=np.linspace(0,1,60); pv=np.stack([vx+.135*np.cos(12.1*t),GR+.02+t*(ZT-.2-GR),vz+.135*np.sin(12.1*t)],1); R.tube(pv,.011,BAREW,n=6); R.tube(pv[:, [0,1,2]]*[1,1,1]+np.stack([-.25*np.cos(12.1*t)*.9,0*t,-.25*np.sin(12.1*t)*.9],1),.008,BAREW,n=6)
for i in range(620):
    q=rn.random()**.85; a=rn.uniform(0,2*pi); y=GR+q*(ZT-GR-.05); r=rn.uniform(.13,.24+.10*np.sin(q*9)**2); leaf(R,(vx+r*np.cos(a),y,vz+r*np.sin(a)),(np.cos(a)*.6,-.75+rn.normal(0,.3),np.sin(a)*.6),rn.uniform(.065,.125),rn.uniform(.055,.10),up=(np.cos(a),.5,np.sin(a)))
for i in range(230):
    t_=rn.random(); p=o8(BR+.30+.16*np.sin(i))[2]*(1-t_*.75)+o8(BR+.30+.16*np.sin(i))[3]*t_*.75; leaf(R,(p[0],ZT-.14+rn.uniform(-.14,.10),p[1]),(rn.normal(-.3,.5),-.7,rn.normal(-.3,.5)),rn.uniform(.07,.125),rn.uniform(.06,.10),up=(-.6,.6,-.6))
def strap(x,z,l,n,g):
    for i in range(n):
        a=i*2.39996+rn.uniform(-.2,.2); k=(i+.5)/n; ln=l*rn.uniform(.75,1.15); w_=ln*rn.uniform(.075,.11); rise=1.25-.75*k; t=np.linspace(0,1,8); d=np.array([np.cos(a),0,np.sin(a)]); C=np.array([x,GR,z])+d*(.03+ln*(.30+.55*k)*t)[:,None]+np.array([0,1.,0])*(ln*(rise*t-(.45+.55*k)*t**2.3))[:,None]; s_=np.array([-d[2],0,d[0]]); wd=w_*np.array([.55,.85,1,1,.9,.7,.4,.03]); P=np.stack([C-s_*wd[:,None],C-np.array([0,.25*w_,0])*(wd/w_)[:,None],C+s_*wd[:,None]],1); R.sheet(P,V(LEAF,base=.055*g*rn.uniform(.7,1.4),tint=np.array([.70*rn.uniform(.8,1.4),1.05,.28],'f')),two=.0008)
for i in range(118):
    a=rn.uniform(0,2*pi)
    if abs(np.angle(np.exp(1j*(a-1.5*pi))))<.36: continue
    r=BR+.12+1.05*rn.random()**1.3; strap(BX+r*np.cos(a),BZ-r*np.sin(a),rn.uniform(.24,.46),int(rn.integers(9,17)),1.)
# ---- the evening's light: the sun almost down in the south-east corner of the sky, red and orange all round
_w=np.array([.74,.36,.58]); _w/=np.linalg.norm(_w); R.suns=[dict(e=11.,c=(1.,.58,.27),way=tuple(-_w))]; R.sky=[]; R.world=[.95,.66,.52,1.05]
exec(open(BUNG+'/tail.py').read())
