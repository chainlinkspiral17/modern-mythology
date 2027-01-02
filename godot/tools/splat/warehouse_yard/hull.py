# hull.py: the walls with their piers, the big lit window and the blind ones, the shutter under its lamp, pipes, the roof with all that stands on it
FW,DP,HT=23.5,43.,12.4; F_W=((0,0),(FW,0)); WW_=((0,-DP),(0,0)); EW_=((FW,0),(FW,-DP)); UP=np.array([0,1.,0]); WZ=DP                # on the west wall u = z + 43
def brickwall(W_,u0,u1,y0,y1,holes=(),out=0.,sp=BR,every=4.2):
    """a wall with openings in it, in pieces no wider than `every`; holes: (from, to, low, high)"""
    cuts=[u0]; 
    while cuts[-1]<u1-1e-6: cuts.append(min(u1,cuts[-1]+every) if u1-cuts[-1]-every>.8 else u1)
    for a,b in zip(cuts[:-1],cuts[1:]):
        H=[(max(h[0],a),min(h[1],b),h[2],h[3]) for h in holes if h[1]>a+1e-6 and h[0]<b-1e-6]; us=sorted({a,b,*[x for h in H for x in h[:2]],*np.linspace(a,b,3)}); ys=sorted({y0,y1,*[y for h in H for y in h[2:] if y0<y<y1],*np.linspace(y0,y1,4)},reverse=True); P=np.array([[pt(W_,u,y,out) for u in us] for y in ys]); mu,my=[(p+q)/2 for p,q in zip(us[:-1],us[1:])],[(p+q)/2 for p,q in zip(ys[:-1],ys[1:])]
        c=np.array([[any(h[0]<u<h[1] and h[2]<y<h[3] for h in H) for u in mu] for y in my]); R.tag='brick'; R.add(P,sp,b-a,y1-y0,U=(np.array(us)-a)/(b-a),W=(y1-np.array(ys))/(y1-y0),cut=c,smooth=False)
def reveal(W_,u0,u1,y0,y1,d,sp=BR,out=0.,sill=True):
    """the thickness of the wall round an opening"""
    R.tag='brick'; E_,N_=E3(W_)
    for u,s in ((u0,1),(u1,-1)): put(R,[[pt(W_,u,y,z) for z in (out,-d)] for y in (y1,y0)],sp,E_*s,w=d+out,h=y1-y0)
    put(R,[[pt(W_,u,y1,z) for u in (u0,u1)] for z in (out,-d)],sp,(0,-1,0),w=u1-u0,h=d+out)
    if sill: R.tag='stone'; bx(R,W_,(u0+u1)/2,y0-.07,u1-u0+.30,.14,d+.16,(out-d)/2+.06,STONE,r=.016,n=6)
def lintel(W_,u0,u1,y,sp=None): R.tag='steel'; bx(R,W_,(u0+u1)/2,y+.11,u1-u0+.5,.22,.06,.03,sp or RUSTX,r=.008,n=5); [R.lathe([(0,.022),(.018,.018),(.024,0)],(0,0,0),RUST,n=7) for _ in ()]
def sashes(W_,u0,u1,y0,y1,nx,ny,z=-.14,lit=.6,clear=.35,seed=0,vent=None,tone=(1.,.31,.036),much=1.,broken=.03,see=None):
    """a steel window of many panes: most blind with forty years of dirt and lit from behind, some wiped or new, one or two gone"""
    r=np.random.default_rng(seed); E_,N_=E3(W_); w,h=(u1-u0)/nx,(y1-y0)/ny; R.tag='steel'
    for i in range(nx+1): bx(R,W_,u0+i*w,(y0+y1)/2,.055 if i in (0,nx) or i%3==0 else .026,y1-y0,.06,z,STEELX,r=.004,n=3)
    for j in range(ny+1): bx(R,W_,(u0+u1)/2,y0+j*h,u1-u0,.055 if j in (0,ny) else .026,.05,z,STEEL_,r=.004,n=3)
    for v in vent or ():
        a,b,c,d=u0+v[0]*w,u0+v[1]*w,y0+v[2]*h,y0+v[3]*h
        for u in (a,b): bx(R,W_,u,(c+d)/2,.045,d-c,.05,z+.05,STEELX,r=.005)
        for y in (c,d): bx(R,W_,(a+b)/2,y,b-a,.045,.05,z+.05,STEEL_,r=.005)
    R.tag='glass'
    def dirty(k,warm):
        def fn(a,u,v,r_): c=cub(a,r_,4,4); f=cub(a,r_,14,16); e=np.minimum(np.minimum(u,u[-1]-u)[None],np.minimum(v,v[-1]-v)[:,None]); d=np.clip(.35+.9*c,0.1,1.3)*(.72+.5*f)*(.45+.55*np.clip(e/.07,0,1)); run=cub(a,r_,9,1.5); return a*k*(d*(1-.35*np.clip((run-.55)/.3,0,1)))[...,None]*np.array([1.,.97+.10*warm,.94+.25*warm],'f')
        return fn
    for i in range(nx):
        for j in range(ny):
            o=pt(W_,u0+i*w+.014,y0+(j+1)*h-.014,z); q=r.random(); near=np.exp(-((i+.5-nx*.52)/(nx*.42))**2-((j+.5-ny*.50)/(ny*.52))**2)
            if q<broken: continue
            if q<broken+clear or see and see[0]<=i<see[1] and see[2]<=j<see[3]: R.flat(o,E_*(w-.028),[0,-(h-.028),0],PANE); continue
            dirt=.5+.5*np.sin(i*.9+seed)*np.sin(j*.7+seed*2.1); k=(.22+.80*near)*(.72+.45*dirt)*r.uniform(.82,1.15); new=r.random()>lit; k=k*.12 if new else k
            R.flat(o,E_*(w-.028),[0,-(h-.028),0],S('plain',.62*much,np.array(tone)*np.array([1.,.94+.16*dirt,.90+.35*dirt]),kind='glow',res=420,fn=dirty(k,r.uniform(-.15,.15))))
STEEL_=S('w_rust',.045,(1.1,1.,.86),res=420,gloss=2.,dull=.32,weave=0); STEELX=V(STEEL_,rot=1)
# ---- the front: six piers, a corbelled head, the shutter; two tall windows nobody has washed
PIERS=(.47,4.75,10.15,14.55,18.95,FW-.47); DU0,DU1,DH=5.9,9.0,5.30; TW=[(11.15,13.55,4.4,9.2),(15.55,17.95,4.4,9.2),(19.95,22.05,4.4,9.2),(1.55,3.70,4.4,9.2)]
hf=[(DU0,DU1,-.01,DH)]+[t for t in TW[:3]]; brickwall(F_W,0,FW,0,HT-.9,hf,every=3.9)
for i,u in enumerate(PIERS):                                # piers step out of it, and in again at the top
    w=.94 if i in (0,5) else .86
    for d,y0,y1,ww in ((.26,0,9.7,w),(.36,0,1.25,w+.14)):
        for s in (-1,1): put(R,[[pt(F_W,u+s*ww/2,y,z) for z in (0,d)] for y in (y1,y0)],BR,(s,0,0),w=d,h=y1-y0)
        R.tag='brick'; put(R,[[pt(F_W,x,y,d) for x in (u-ww/2,u,u+ww/2)] for y in np.linspace(y1,y0,5)],v_(BRL if i in (1,2) else BR,.12),(0,0,1),w=ww,h=y1-y0)
        put(R,[[pt(F_W,x,y1+(.0 if z else .10),z) for x in (u-ww/2,u+ww/2)] for z in (0,d)],STONE,(0,1,0),w=ww,h=d+.05)
R.tag='brick'
for k,(y,h,o) in enumerate(((9.85,.24,.10),(10.09,.24,.17),(10.33,.55,.24))): bx(R,F_W,FW/2,y+h/2,FW+2*o,h,o+.02,o/2,V(BR,rot=0),r=.006,n=12)
for u in np.arange(.5,FW,.62): bx(R,F_W,u,9.72,.24,.26,.12,.06,v_(BR),r=.005)
brickwall(F_W,0,FW,10.88,HT,(),.10,BRL,every=4.9); R.tag='steel'; bx(R,F_W,FW/2,HT+.05,FW+.5,.10,.55,-.06,RUSTX,r=.02,n=16); bx(R,F_W,FW/2,HT-.06,FW+.48,.14,.02,.215,RUSTX,r=.006,n=16)
# the blind bay next to the corner: a tall opening long since bricked up, with its stone sill and its arch still to see
u0,u1,y0,y1=TW[3]; R.tag='brick'; put(R,[[pt(F_W,u,y,.012) for u in (u0,u1)] for y in (y1,y0)],V(BR,fn=bricks(pale=.12,black=.3),base=.15),(0,0,1),w=u1-u0,h=y1-y0); R.tag='stone'; bx(R,F_W,(u0+u1)/2,y0-.08,u1-u0+.3,.16,.16,.06,STONE,r=.016,n=5)
for u0,u1,y0,y1 in TW: lintel(F_W,u0,u1,y1)
for i,(u0,u1,y0,y1) in enumerate(TW[:3]): reveal(F_W,u0,u1,y0,y1,.34); sashes(F_W,u0,u1,y0,y1,4,8,-.20,lit=(.86,.80,.72)[i],clear=.03,seed=20+i,vent=[(1,3,4,6)],much=(.80,.50,.30)[i])
# the shutter: slats that roll, its guides, the box, a small door nobody uses in it, and the lamp
reveal(F_W,DU0,DU1,0,DH,.50,sill=False); R.tag='shutter'; n=int(DH/.095); ys=[];os_=[]
for i in range(n): t=np.linspace(0,1,5)[:-1]; ys+=list(DH-.05-(i+t)*(DH-.05)/n); os_+=list(-.36+.022*np.sin(t*pi)**.7)
def slats(a,u,v,r): i=(v/(DH/n)).astype(int); t=r.normal(1,.13,i.max()+2)[i]; c=cub(a,r,5,3); k=np.clip((cub(a,r,18,2.)-.5)/.3,0,1); return a*(t[:,None]*(.6+.8*c)*(1-.45*k))[...,None]*(1-.55*np.exp(-np.clip(v[-1]-v,0,9)/.35))[:,None,None]
SH=S('w_steel',.13,(1.12,1.,.80),res=560,gloss=3.5,dull=.26,weave=0,fn=slats); put(R,[[pt(F_W,u,y,o) for u in np.linspace(DU0+.06,DU1-.06,4)] for y,o in zip(ys,os_)],SH,(0,0,1),w=DU1-DU0-.12,h=DH)
R.tag='steel'; [bx(R,F_W,u,DH/2,.14,DH,.20,-.34,STEELX,r=.01,n=4) for u in (DU0+.07,DU1-.07)]; bx(R,F_W,(DU0+DU1)/2,DH-.22,DU1-DU0-.02,.44,.30,-.32,STEEL_,r=.03,n=5); bx(R,F_W,(DU0+DU1)/2,.07,DU1-DU0-.16,.14,.07,-.335,RUSTX,r=.01,n=4); R.lathe([(0,.03),(.05,.028),(.055,0)],(0,0,0),IRON,n=8) if 0 else None
bx(R,F_W,(DU0+DU1)/2+.1,1.15,.46,.06,.05,-.30,IRON,r=.012); bx(R,F_W,DU1-.5,.86,.16,.22,.05,-.315,IRON,r=.01); R.tag='stone'; bx(R,F_W,(DU0+DU1)/2,-.01,DU1-DU0+.5,.10,.95,-.05,CONC,r=.02,n=5)
R.tag='stone'
for u in (DU0-.34,DU1+.34): R.lathe([(0,1.02),(.07,1.0),(.11,.94),(.115,.02),(.16,.0)],pt(F_W,u,0,.55),S('w_steel',.16,(1.3,.95,.35),res=420,gloss=2.,dull=.34,weave=0),n=16)     # two iron posts that have saved the corners from the trucks
R.tag='lamp'; L0=pt(F_W,7.45,6.42,0); arm=[L0+[0,.0,.02],L0+[0,.12,.10],L0+[0,.34,.35],L0+[0,.36,.75],L0+[0,.18,1.02]]; R.tube(arm,.028,STEEL_,n=8); R.lathe([(0,.03),(.10,.025),(.11,0)],L0+[0,0,.0],STEEL_,n=12,axis='z'); c=L0+[0,.02,1.05]; R.lathe([(.05,.18),(.07,.14),(.16,.08),(.30,-.01),(.31,-.03),(.29,-.035)],c,V(STEEL_,base=.05,tint=np.array((.8,1.1,.9),'f')),n=26); R.lathe([(.285,-.03),(.15,.06),(.05,.12)],c,S('plain',.6,(1.,.9,.72),res=200),n=26); R.lathe([(0,-.085),(.045,-.07),(.062,-.02),(.045,.03),(0,.05)],c,GLOWS(26.,(1.,.62,.26)),n=14); light(c-UP*.09,95.,(1.,.53,.17),.07)
# downpipes with their heads, a conduit that runs the length of it, boxes, old timber straps, a faded name over the door
def down(W_,u,y1,z=.10,r=.062,shoe=True):
    R.tag='pipe'; bx(R,W_,u,y1+.16,.36,.34,.24,z+.02,PIPE,r=.03); R.tube([pt(W_,u,y1,z),pt(W_,u,.35,z)]+([pt(W_,u,.20,z+.03),pt(W_,u,.12,z+.18)] if shoe else []),r,PIPE,n=12); [bx(R,W_,u,y,.20,.05,.10,z-.02,IRON,r=.006) for y in np.arange(1.2,y1,1.85)]
for u,z in ((1.18,.10),(5.42,.36-.18),(13.95,.10),(19.55,.10)): down(F_W,u,9.3,z)
for y,a,b in ((9.45,.3,13.9),(6.0,9.1,19.5),(3.4,10.8,23.2)):
    R.tag='pipe'; z=.33; q=[pt(F_W,a,y,.05),pt(F_W,a,y,z),pt(F_W,b,y,z),pt(F_W,b,y,.05)]; R.tube(q,.026,PIPE,n=8); [bx(R,F_W,u,y,.05,.09,z,z/2,IRON,r=.006) for u in np.arange(a+.6,b,2.2)]
for u,y in ((9.65,2.0),(10.9,3.4),(4.1,1.7)): R.tag='goods'; bx(R,F_W,u,y,.34,.50,.18,.10 if u!=10.9 else .15,V(STEEL_,base=.07),r=.02); R.tag='pipe'; B3(pt(F_W,u,y+.25,.12),pt(F_W,u,y+1.6,.12),.018,PIPE,7)
for u in (4.75,10.15): R.tag='goods'; bx(R,F_W,u+.62,3.4,.20,6.8,.10,.06,v_(WOODX),r=.01,n=4)                     # timber uprights, as he painted them
R.tag='steel'
for u in (2.6,12.35,16.75,21.0):
    for y in (2.2,10.0): R.lathe([(0,.05),(.05,.045),(.14,.025),(.15,0)],(0,0,0),RUST,n=8); k=R.L[-1]; k['P']=pt(F_W,u,y,.0)+np.stack([k['P'][...,0],-k['P'][...,2],k['P'][...,1]],2)
# ---- the west wall: the big window over the yard, piers, a door in the shed's lee
Wz=lambda z:z+WZ; BZ0,BZ1,BY0,BY1=-8.4,-3.3,3.30,8.20
brickwall(WW_,0,DP,0,HT-.9,[(Wz(BZ0),Wz(BZ1),BY0,BY1)],every=4.3); brickwall(WW_,0,DP,HT-.9,HT,(),.10,BRL,every=4.9); R.tag='brick'; bx(R,WW_,DP/2,HT-1.1,DP+.2,.5,.14,.07,BR,r=.006,n=18); bx(R,WW_,DP/2,HT-1.45,DP+.2,.2,.07,.035,BR,r=.006,n=18); R.tag='steel'; bx(R,WW_,DP/2,HT+.05,DP+.5,.10,.55,-.06,RUSTX,r=.02,n=20)
for z in (-.47,-11.2,-16.6,-22.,-27.4,-32.8,-38.2,-DP+.47):
    R.tag='brick'; u=Wz(z); d=.24; ww=.9; y1=9.9
    for s in (-1,1): put(R,[[pt(WW_,u+s*ww/2,y,o) for o in (0,d)] for y in (y1,0)],BR,(0,0,s),w=d,h=y1)
    put(R,[[pt(WW_,x,y,d) for x in (u-ww/2,u+ww/2)] for y in np.linspace(y1,0,5)],v_(BR,.1),(-1,0,0),w=ww,h=y1); put(R,[[pt(WW_,x,y1+(0 if o else .1),o) for x in (u-ww/2,u+ww/2)] for o in (0,d)],STONE,(0,1,0),w=ww,h=d)
a,b=Wz(BZ0),Wz(BZ1); reveal(WW_,a,b,BY0,BY1,.36); lintel(WW_,a,b,BY1); sashes(WW_,a,b,BY0,BY1,9,7,-.17,lit=.97,clear=.34,seed=5,vent=[(3,6,3,5)],much=2.3,broken=.016,see=(4,7,0,4))         # wiped where somebody stands at it
# what stands behind it: a deep lit hall, shelves, wheels, a hoist's chain, lamps under tin shades
R.tag='room'; IN=S('w_wall',.30,(1.25,.95,.62),res=300,gloss=.3,dull=.6,weave=0); xa,xb=.40,6.4; za,zb=BZ0-3.2,BZ1+2.4; put(R,[[(xb,y,z) for z in np.linspace(za,zb,6)] for y in (11.,1.2)],IN,(-1,0,0),w=zb-za,h=9.8); [put(R,[[(x,y,z) for x in (xa,xb)] for y in (11.,1.2)],IN,(0,0,s),w=6.,h=9.8) for z,s in ((za,1),(zb,-1))]; put(R,[[(x,11.,z) for x in (xa,xb)] for z in (za,zb)],V(IN,base=.12),(0,-1,0)); put(R,[[(x,1.2,z) for x in (xa,xb)] for z in (za,zb)],V(IN,base=.10),(0,1,0))
for y in (3.0,4.2,5.4,6.6):
    R.box((xb-.35,y,(za+zb)/2),(.6,.05,zb-za-.4),V(WOOD,base=.10),r=.01,n=4)
    z=za+.4
    while z<zb-.5: w=rn.uniform(.16,.6); h=rn.uniform(.2,.85); R.box((xb-.38,y+h/2+.03,z+w/2),(.4,h,w*.9),V(v_(IN,.4),base=rn.uniform(.05,.26)),r=.01); z+=w+rn.uniform(.02,.3)
for y,z,r_ in ((6.9,-7.3,.95),(5.6,-8.0,.55),(8.6,-4.2,.7)):                                                                        # cogs on the wall and one that hangs in the window
    x=xb-.7 if r_>.6 else 3.; n=22; t=np.linspace(0,2*pi,n*4+1); k=np.where((np.arange(n*4+1)%4)<2,1.,.88); [put(R,np.stack([np.full((2,len(t)),x+s*.05),np.stack([y+q*k*np.cos(t) if q>.5*r_ else y+q*np.cos(t) for q in (r_,r_*.72)]),np.stack([z+q*k*np.sin(t) if q>.5*r_ else z+q*np.sin(t) for q in (r_,r_*.72)])],2),V(RUST,base=.05),(s,0,0)) for s in (-1,1)]; [B3((x,y-r_*.75*np.cos(q),z-r_*.75*np.sin(q)),(x,y+r_*.75*np.cos(q),z+r_*.75*np.sin(q)),.05,V(RUST,base=.05),6) for q in (0,pi/3,2*pi/3)]
for x,y,z in ((2.6,8.7,-7.2),(2.9,8.6,-4.6),(4.6,7.6,-5.9),(4.4,7.9,-9.4)):
    R.tag='lamp'; c=np.array((x,y,z)); B3(c+UP*.2,(x,11.,z),.008,IRON,5); R.lathe([(.03,.20),(.05,.15),(.22,.02),(.23,0)],c,V(STEEL_,base=.05),n=20); R.lathe([(.22,.0),(.05,.13)],c,S('plain',.6,(1.,.9,.7),res=200),n=20); R.lathe([(0,-.07),(.045,-.05),(.06,0),(.03,.05)],c,GLOWS(16.,(1.,.62,.26)),n=12); light(c-UP*.08,62.,(1.,.55,.18),.07)
# a gallery of iron grating runs along inside the window, high up: somebody can stand on it and hold a thing to the light
R.tag='room'; GX0,GX1,GY=.95,2.55,3.12; G_=V(RUST,base=.06)
for x in np.linspace(GX0,GX1,9): R.box((x,GY,(za+zb)/2),(.035,.05,zb-za),G_,r=.004,n=3)
for z in np.arange(za+.3,zb,.42): R.box(((GX0+GX1)/2,GY-.05,z),(GX1-GX0,.05,.03),G_,r=.004)
for z in np.arange(za+.5,zb,2.1): B3((GX1-.05,GY-.05,z),(GX1-.05,1.2,z),.045,G_,7); B3((GX1-.04,GY,z),(GX1-.04,GY+1.05,z),.022,G_,6)
for y in (.55,1.05): B3((GX1-.04,GY+y,za+.1),(GX1-.04,GY+y,zb-.1),.020,G_,6)
# the window's glow thrown out over the yard is the lamps' own, through the clear panes
for z,y in ((-13.9,9.2),(-19.3,9.2)): down(WW_,Wz(z),y,.10)
R.tag='pipe'; R.tube([(-.28,2.7,-.9),(-.28,2.7,-9.6),(-.28,2.7,-10.5),(-.28,9.9,-10.5)],.035,PIPE,n=9); [bx(R,WW_,Wz(z),2.7,.06,.11,.30,.14,IRON,r=.006) for z in (-1.4,-3.6,-5.8,-8.)]; R.tube([(-.2,9.6,-1.2),(-.2,9.6,-30.)],.03,PIPE,n=8)
R.tag='goods'; bx(R,WW_,Wz(-1.9),2.0,.8,1.1,.26,.14,V(STEEL_,base=.065),r=.03); R.tag='pipe'; B3((-.14,2.5,-1.9),(-.14,9.6,-1.9),.03,PIPE,8)
# ---- the east wall, and the back
brickwall(EW_,0,DP,0,HT,(),every=5.5); brickwall(((FW,-DP),(0,-DP)),0,FW,0,HT,(),every=6.)
for z in np.arange(-5.4,-DP,-6.3): R.tag='brick'; bx(R,EW_,-z,5.,.9,10.,.24,.12,BR,r=.006,n=4)
# ---- the roof behind its parapet: tar, a long lantern of tin and dirty glass, a brick stack, vents, a hatch, dishes and aerials
R.tag='roof'; 
for z0,z1 in zip(np.linspace(-DP,0,6)[:-1],np.linspace(-DP,0,6)[1:]): put(R,[[(x,HT-.55,z) for x in (0,FW/2,FW)] for z in (z0,z1)],S('p_roof',.05,(1.2,1.,.8),res=300,gloss=2.,dull=.4,weave=0),(0,1,0),w=FW,h=z1-z0)
MX0,MX1,MZ0,MZ1=7.6,16.2,-36.,-4.2; my=HT-.55; mid=(MX0+MX1)/2; rid=my+3.1; ev=my+1.55
for W_,l in ((((MX0,MZ0),(MX0,MZ1)),MZ1-MZ0),(((MX1,MZ1),(MX1,MZ0)),MZ1-MZ0)):
    tin(W_,0,l,my,my+.55,RT,tag='roof',ragged=0); n=12; w=l/n
    for i in range(n): R.tag='glass'; sashes(W_,i*w+.06,(i+1)*w-.06,my+.58,ev-.02,4,2,0.,lit=.34,clear=.04,seed=60+i,much=.28)
for W_ in (((MX0,MZ1),(MX1,MZ1)),((MX1,MZ0),(MX0,MZ0))):
    R.tag='roof'; w=MX1-MX0; us,o=corr(w,0); top=lambda u:ev+(rid-ev)*(1-abs(u-w/2)/(w/2)); put(R,np.array([[pt(W_,u,y_(u),d) for u,d in zip(us,o)] for y_ in (top,lambda u:my)]),RT,E3(W_)[1],w=w,h=rid-my)
for s in (-1,1):                                            # two slopes of sheet, each lap its own colour
    z=MZ0-.3
    while z<MZ1+.3: 
        w=.9; us,o=corr(w,0); e=mid+s*(MX1-MX0+.7)/2; ye=ev-.10; nn=np.array([s*(rid-ye),abs(e-mid),0.]); nn/=np.linalg.norm(nn)
        for k in range(2): a_,b_=k/2,(k+1)/2+.02; P=np.array([[np.array([mid+(e-mid)*q,rid+(ye-rid)*q,z+u])+nn*(d+.012*(1-k)) for u,d in zip(us,o)] for q in (a_,min(b_,1.))]); R.tag='roof'; put(R,P,v_(ZINC if rn.random()<.6 else RT,.2),nn,w=w*1.12,h=2.6)
        z+=w
R.tag='roof'; B3((mid,rid+.03,MZ0-.3),(mid,rid+.03,MZ1+.35),.07,ZINC,8)
def vent(x,z,h=1.5,r=.28): R.tag='roof'; y=HT-.55; R.lathe([(0,h+.34),(r*1.1,h+.20),(r*1.55,h+.02),(r*1.55,h-.02),(r*.98,h-.02),(r,h*.5),(r,.05),(r*1.3,0)],(x,y,z),v_(RT),n=20)
for x,z,h,r in ((3.2,-5.,1.9,.26),(4.6,-9.,1.3,.34),(19.6,-3.4,1.6,.30),(21.2,-8.,2.2,.22),(18.2,-12.,1.4,.4),(2.4,-15.,2.6,.24),(5.2,-22.,1.5,.3)): vent(x,z,h,r)
R.tag='brick'; R.box((1.9,HT+1.3,-27.),(1.5,3.9,1.5),BR,r=.02,n=3); R.tag='stone'; R.box((1.9,HT+3.25,-27.),(1.8,.22,1.8),STONE,r=.03); R.tag='roof'; R.lathe([(.38,1.1),(.42,1.05),(.42,0)],(1.9,HT+3.3,-27.),RUST,n=18)
def dish(x,z,r,yaw,el,h=1.3):
    """an old dish on a tripod, its ribs on the back, the horn held out on three rods"""
    R.tag='roof'; y=HT-.55; c=np.array((x,y+h+r*.6,z)); d=np.array([np.sin(yaw)*np.cos(el),np.sin(el),np.cos(yaw)*np.cos(el)]); s=np.cross(UP,d); s/=np.linalg.norm(s); u=np.cross(d,s); t=np.linspace(0,2*pi,37); k=np.linspace(.03,1,7); f=lambda q,o:np.array([[c+d*(r*.42*(m*m)+o)+(s*np.cos(a)+u*np.sin(a))*r*m for a in t] for m in q]); DS=S('w_steel',.16,(1.1,1.,.84),res=420,gloss=2.5,dull=.3,weave=0); put(R,f(k,0),DS,d); put(R,f(k,-.02),V(DS,base=.10),-d); R.tube(list(f([1.],0)[0]),.022,STEEL_,n=7)
    for a in np.arange(8)*pi/4: R.tube([c-d*.02+d*r*.42*m*m+(s*np.cos(a)+u*np.sin(a))*r*m-d*.03 for m in (.1,.5,1.)],.018,STEEL_,n=5)
    for a in (.5,2.6,4.7): B3(c+d*r*.42+(s*np.cos(a)+u*np.sin(a))*r*.98,c+d*r*1.05,.012,STEEL_,5)
    R.lathe([(0,.09),(.05,.07),(.06,-.07),(0,-.09)],c+d*r*1.05,STEEL_,n=10); [B3(c-d*.1,(x+1.0*np.cos(a),y,z+1.0*np.sin(a)),.04,RUST,7) for a in (yaw,yaw+2.1,yaw+4.2)]
dish(4.3,-2.6,1.15,.9,.55); dish(13.4,-1.9,.85,-.4,.62,.9); dish(19.3,-6.2,1.5,.25,.5,1.5)
def mast(x,z,h,arms=()):
    R.tag='roof'; y=HT-.55; B3((x,y,z),(x,y+h,z),.035,STEEL_,7); [B3((x,y+h*.8,z),(x+2.2*np.cos(a),y,z+2.2*np.sin(a)),.008,IRON,4) for a in (.4,2.5,4.6)]
    for q,l in arms: B3((x-l/2,y+h*q,z),(x+l/2,y+h*q,z),.014,STEEL_,5); [B3((x+k*l/2,y+h*q,z-.5),(x+k*l/2,y+h*q,z+.5),.009,STEEL_,4) for k in np.linspace(-1,1,7)]
mast(2.0,-9.4,6.2,((.97,1.7),(.84,2.2))); mast(6.6,-3.2,4.4,((.96,1.2),)); mast(17.3,-2.6,5.2); mast(22.3,-14.,7.,((.95,2.4),))
R.tag='roof'; y=HT-.55; L_=np.array([(20.6+a,y,-18+b) for a,b in ((-.9,-.9),(.9,-.9),(.9,.9),(-.9,.9))]); T_=np.array([(20.6+a*.2,y+9.,-18+b*.2) for a,b in ((-.9,-.9),(.9,-.9),(.9,.9),(-.9,.9))]); [B3(L_[i],T_[i],.04,RUST,6) for i in range(4)]
for k in range(8):
    f=lambda q:L_+(T_-L_)*q; A_,B_=f(k/8),f((k+1)/8); [(B3(A_[i],B_[(i+1)%4],.016,RUST,4),B3(B_[i],B_[(i+1)%4],.018,RUST,4)) for i in range(4)]
B3((20.6,y+9.,-18),(20.6,y+13.,-18),.03,RUST,6)
