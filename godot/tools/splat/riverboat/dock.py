# dock.py: the dock between the sea wall and the boat: planks, stringers, piles, rails, the steps up to her and up to the lot, what stands about on it
X0,X1,DZ=-18.70,-7.62,7.0; R.tag='dock'; CREO=S('n_oak',.030,(.95,1.,1.15),res=480,gloss=4.,dull=.26,weave=1); CREOX=V(CREO,rot=1)
z=-DZ; k=0
while z<DZ-.05:                                            # planks across it, from the wall to the boat: every one its own, a little high or low, some cupped
    w=.188*rn.uniform(.94,1.05); zc=min(z+w/2,DZ); cuts=[X0,*sorted(np.linspace(X0,X1,4)[1:-1]+(.9 if k%2 else -.9)+rn.normal(0,.05,2)),X1]
    for a,b in zip(cuts[:-1],cuts[1:]): R.box(((a+b)/2,DOCK-.030+rn.normal(0,.0025),zc),(b-a-.006,.060,w-.011),v_(PLANK,.26),r=.005,n=3,sides='YzZxX',tilt=(rn.normal(0,.006),0)); [R.lathe([(0,.0015),(.006,.001),(.007,0)],(x_,DOCK+.0005,zc+s*w*.24),IRON,n=6) for x_ in (a+.07,b-.07) for s in (-1,1)] if k%2==0 else None
    z+=w; k+=1
R.tag='pile'; put(R,[[(x,DOCK-.12,z) for x in (X0,X1)] for z in (-DZ,DZ)],V(DARK,base=.006),(0,-1,0))
for z in np.linspace(-DZ+.12,DZ-.12,7): R.box(((X0+X1)/2,DOCK-.20,z),(X1-X0,.26,.14),CREO,r=.012,n=4)
for x in (X0+.1,-15.,-11.3,X1-.07): R.box((x,DOCK-.21,0),(.15,.30,2*DZ+.10),CREOX,r=.012,n=5)
def pile(x,z,top,r=.165,rope=False,cap=True):
    R.tag='pile'; h=top+4.2; y=np.linspace(h,0,9); R.lathe([(0,h+.03),(r*.8,h+.025),(r*.97,h-.01)]+[(r*(1+.02*np.sin(i*2.1+x))*(1.+.06*(1-q/h)),q) for i,q in enumerate(y)],(x,-4.2,z),v_(CREOX,.15),n=16)
    if cap: R.lathe([(r*1.03,.0),(r*1.05,-.01),(r*1.05,-.06),(r*1.02,-.065)],(x,top-.05,z),IRON,n=16)
    if rope:
        a=np.linspace(0,2*pi*5,110); R.tube([(x+(r+.022)*np.cos(q),top-.34+.034*q/(2*pi),z+(r+.022)*np.sin(q)) for q in a],.020,V(S('n_board',.10,(.62,1.04,1.45),res=420,gloss=2.,dull=.34)),n=7)
for z in (-DZ,-DZ/3,DZ/3,DZ):
    for x in (-15.,-11.3): pile(x,z,DOCK-.14,cap=False)
for z,rp in ((-DZ,1),(-4.1,1),(4.1,1),(DZ,1)): pile(X1+.12,z,DOCK+.62,.175,rp)
for x in (-18.3,-14.9,-11.3): pile(x,-DZ-.10,DOCK+.34); pile(x,DZ+.10,DOCK+.34) if x>-16.5 or 1 else None
# iron pipe rails on both ends; balls where pipes meet
def piperail(pts,y,h=1.02,every=1.55,sub=3,lastpost=True,r=.030):
    """along pts (x,y,z): two rails and a foot rail, posts, thin bars between"""
    R.tag='rail'; pts=[np.array(p,float) for p in pts]; up=np.array([0,1.,0])
    for p,q in zip(pts[:-1],pts[1:]):
        L=np.linalg.norm(q-p); n=max(1,round(L/every)); 
        for t,r_ in ((h,r),(h*.58,r*.72),(.14,r*.62)): B3(p+up*t,q+up*t,r_,PIPE,10)
        for i in range(n+1):
            c=p+(q-p)*i/n; B3(c,c+up*(h+.005),r*1.06,PIPE,10); J.knob if 0 else None; R.lathe([(0,.046),(.030,.036),(.046,.004),(.034,-.030)],c+up*h,PIPE,n=12); R.lathe([(.034,.055),(.040,.045),(.040,.014),(.075,.012),(.078,0)],c,PIPE,n=12)
            if i<n and sub: [B3(c+(q-p)/n*(j+1)/(sub+1)+up*.14,c+(q-p)/n*(j+1)/(sub+1)+up*h*.58,.010,PIPE,6) for j in range(sub)]
piperail([(X0+.25,DOCK,-DZ+.14),(X1-.10,DOCK,-DZ+.14)],0); piperail([(-15.75,DOCK,DZ-.14),(X1-.10,DOCK,DZ-.14)],0)
# ---- the steps up to her deck: open treads of ribbed iron between two cheeks
R.tag='dock'; GX,GY0,GY1=-6.98,DOCK,Y1; run=3.05; n=7
for i in range(n):
    t=(i+1)/(n+0.); y=GY0+(GY1-GY0)*t-.02; x=GX-run*(1-t)-.02; R.box((x-.10 if i<n-1 else x-.02,y,0),(.40,.035,2.36),V(IRON,base=.024,gloss=8.,dull=.18),r=.010,n=2); R.box((x-.285 if i<n-1 else x-.205,y-.03,0),(.035,.09,2.36),V(IRON,base=.02),r=.010)
    for k_ in range(9): R.box((x-.25+.04*k_ if i<n-1 else x-.17+.04*k_,y+.019,0),(.010,.007,2.28),V(IRON,base=.03),r=.003) if k_%1==0 else None
for s in (-1,1):
    beam(R,(GX-run-.34,GY0+.06,s*1.20),(GX+.05,GY1-.10,s*1.20),.24,.05,V(IRON,base=.022),r=.012); p,q=np.array((GX-run-.20,GY0+.10,s*1.24)),np.array((GX+.02,GY1+.02,s*1.24)); up=np.array([0,1.,0]); R.tag='rail'
    R.tube([p+up*-.05,p+up*.84,p+up*.95+[.06,0,0]]+[p+(q-p)*t+up*.97 for t in np.linspace(.06,1,6)],.027,V(BRASS,base=.13),n=10); B3(p+(q-p)*.03+up*.52,q+up*.52,.016,V(BRASS,base=.12),8)
    for t in (.33,.66,1.): B3(p+(q-p)*t,p+(q-p)*t+up*.97,.020,V(BRASS,base=.12),9)
    R.tag='dock'
# ---- the stair from the dock to the lot, along the wall: plank treads on two stringers
SX,Sz0,Sz1=-17.45,DZ-1.3,DZ+2.6; n=7
for i in range(n): t=(i+1)/n; R.box((SX,DOCK+(0-DOCK+.02)*t-.03,Sz0+(Sz1-Sz0)*(i+.5)/n),(2.05,.060,(Sz1-Sz0)/n+.06),v_(PLANK,.15),r=.008,n=4)
for s in (-1,1): beam(R,(SX+s*1.0,DOCK-.10,Sz0-.1),(SX+s*1.0,-.12,Sz1+.05),.28,.06,CREO,r=.01)
R.box((SX,-.03,Sz1+.55),(2.1,.07,1.15),V(PLANK),r=.01,n=4); [pile(SX+s*.98,Sz1+.95,-.12,cap=False) for s in (-1,1)]; [pile(SX+.98,z_,-.5,.12,cap=False) for z_ in (Sz0+2.1,)]
piperail([(SX+1.05,DOCK+.10,Sz0),(SX+1.05,.0,Sz1),(SX+1.05,.0,Sz1+1.1)],0,every=1.35)
# ---- goods: barrels of staves, crates with crossed boards, bollards with their ropes, a round capstan foot
STAVE=S('n_oak',.040,(.70,1.,1.45),res=620,gloss=4.5,dull=.22,rot=1,weave=1)
def barrel(x,z,h=.92,r=.33,lid=True,tint=None,y=DOCK):
    R.tag='goods'; n=15; sp=STAVE if tint is None else V(STAVE,tint=np.array(tint,'f')); pr=lambda q:r*(1-.20*((q-.5)*2)**2)
    for i in range(n):
        a0,a1=(i+.03)*2*pi/n,(i+.97)*2*pi/n; q=np.linspace(1,0,8); P=np.array([[(x+pr(t)*np.sin(a)*b,y+h*t,z+pr(t)*np.cos(a)*b) for a,b in ((a0,.985),(a0+.02,1.),((a0+a1)/2,1.006),(a1-.02,1.),(a1,.985))] for t in q]); m=(a0+a1)/2; put(R,P,v_(sp,.16),(np.sin(m),0,np.cos(m)))
    for t,b in ((.95,.045),(.80,.035),(.20,.035),(.05,.045)): R.lathe([(pr(t)+.004,b/2),(pr(t)+.0095,b/2-.003),(pr(t)+.0095,-b/2+.003),(pr(t)+.004,-b/2)],(x,y+h*t,z),V(RUST,base=.06),n=30)
    R.lathe([(pr(1)-.022,h-.035),(pr(1)-.018,h),(pr(1)-.002,h)],(x,y,z),sp,n=30); R.tag='goods'
    for i in range(5): w=2*pr(1)/5; c=(i-2)*w; l=2*np.sqrt(max(.01,(pr(1)-.03)**2-c*c)); R.box((x+c,y+h-.045,z),(w-.004,.02,l),v_(V(STAVE,rot=1),.14),r=.003)
def crate(x,z,s=(1.0,.78,.78),yaw=0.,y=DOCK,cross=True,sp=None):
    R.tag='goods'; B=len(R.L); a,h,d=s; sp=sp or S('n_board',.042,(.54,1.03,1.85),res=560,gloss=4.,dull=.26,weave=1)
    for side_ in range(4):
        l,o=(a,d/2) if side_%2==0 else (d,a/2); b0=len(R.L); m=max(4,round(h/.15))
        for i in range(m): R.box((0,h*(i+.5)/m,o-.016),(l-.02,h/m-.007,.020),v_(sp,.16),r=.003)
        for u in (-l/2+.045,l/2-.045): R.box((u,h/2,o),(.09,h,.022),v_(V(sp,rot=1),.14),r=.004)
        for yy in (.045,h-.045): R.box((0,yy,o+.001),(l-.18,.09,.022),v_(sp,.14),r=.004)
        if cross: beam(R,(-l/2+.10,.09,o+.002),(l/2-.10,h-.09,o+.002),.08,.022,v_(sp,.14),r=.004,up=(0,0,1)) if 0 else beam(R,(-l/2+.10,.10,o+.0),(l/2-.10,h-.10,o+.0),.085,.021,v_(sp,.14),r=.004)
        [R.lathe([(0,.004),(.007,.002),(.008,0)],(0,0,0),IRON,n=6) for _ in ()]; c_,s_=np.cos(side_*pi/2),np.sin(side_*pi/2); M=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]])
        for q in R.L[b0:]: q['P']=q['P']@M.T
        for u in (-l/2,): R.box((0,0,0),(.001,.001,.001),IRON) if 0 else None
    for i in range(6): R.box((0,h-.004,(i-2.5)*d/6),(a-.004,.022,d/6-.008),v_(sp,.16),r=.003)
    for u in (-a/2+.05,a/2-.05): R.box((u,h+.018,0),(.09,.022,d-.01),v_(V(sp,rot=1),.14),r=.004)
    turn(R,B,yaw,(x,y,z))
def bollard(x,z,h=.52,r=.17,rope=None):
    R.tag='goods'; R.lathe([(0,h),(r*1.12,h),(r*1.22,h-.02),(r*1.22,h-.09),(r*.98,h-.11),(r*.92,h-.25),(r,.04),(r*1.25,.02),(r*1.25,0)],(x,DOCK,z),v_(CREOX,.1),n=18)
    if rope is not None:
        a=np.linspace(0,2*pi*3,70); HEMP=S('n_board',.11,(.62,1.04,1.45),res=420,gloss=2.,dull=.34); R.tube([(x+(r+.016)*np.cos(q),DOCK+h-.30+.030*q/(2*pi),z+(r+.016)*np.sin(q)) for q in a],.018,HEMP,n=7); p=np.array((x+r,DOCK+h-.22,z)); q=np.array(rope,float); t=np.linspace(0,1,20); R.tube([p+(q-p)*u-np.array([0,.30*4*u*(1-u),0]) for u in t],.018,HEMP,n=7)
def coil_(x,z,r=.34):
    R.tag='goods'; a=np.linspace(0,2*pi*7,200); R.tube([(x+(r-.028*(q/(2*pi)%3.5))*np.cos(q)+.004*np.sin(q*5),DOCK+.022+.036*int(q/(2*pi)/3.5)+.004*np.sin(q*3),z+(r-.028*(q/(2*pi)%3.5))*np.sin(q)) for q in a],.019,S('n_board',.10,(.62,1.04,1.45),res=420,gloss=2.,dull=.34),n=7)
crate(-10.9,-5.6,(1.15,.85,.85),.06); crate(-10.95,-5.6,(1.05,.72,.80),-.05,DOCK+.88); crate(-12.15,-5.75,(.95,.80,.82),-.12); crate(-12.1,-5.7,(.80,.60,.70),.14,DOCK+.83)
crate(-15.9,5.35,(.92,.52,.62),.03) if 0 else None; crate(-13.4,5.9,(.95,.50,.70),.04); crate(-12.3,5.95,(.95,.50,.70),-.03); crate(-11.2,5.9,(.95,.50,.70),.02)
barrel(-13.7,3.2); barrel(-12.95,3.55); barrel(-13.35,4.25,tint=(1.15,.80,.72)); barrel(-9.0,5.5); barrel(-8.95,4.75,.80,.30); barrel(-16.9,-5.9); barrel(-16.1,-6.1,.80,.30,tint=(1.15,.80,.72))
for z,q in ((-5.2,(-7.0,-.35,-6.6)),(-2.4,(-7.0,-.35,-3.6)),(2.4,(-7.0,-.35,3.6)),(5.6,None)): bollard(X1+.52,z,rope=q)
coil_(-8.7,-3.2); coil_(-14.4,-5.9,.30)
R.tag='goods'; R.lathe([(0,.36),(.30,.36),(.32,.345),(.32,.23),(.44,.225),(.46,.21),(.46,.115),(.60,.11),(.62,.095),(.62,0)],(-15.7,DOCK,1.0),V(CREOX,base=.04),n=10,smooth=False); coil_(-15.7,2.05,.26)
# low lanterns on the corner piles, kegs and the head of the steps; two tall ones
for x,y,z in ((X1+.12,DOCK+.62,-DZ),(X1+.12,DOCK+.62,-4.1),(X1+.12,DOCK+.62,4.1),(X1+.12,DOCK+.62,DZ),(-18.3,DOCK+.34,-DZ-.10),(-14.9,DOCK+.34,-DZ-.1),(-14.9,DOCK+.34,DZ+.1),(-11.3,DOCK+.34,DZ+.1)): lantern((x,y+.23,z),w=7.,k=.95)
lantern((-10.4,DOCK+2.85,-DZ+.5),w=16.,k=1.25,foot=DOCK); lantern((-10.0,DOCK+2.85,DZ-.5),w=16.,k=1.25,foot=DOCK)
