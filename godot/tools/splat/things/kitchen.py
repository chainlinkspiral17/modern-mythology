"""kitchen.py: what stands in the Millers' kitchen, as things (draft 1, 2026-12-30), from Andy's paintings v002, v008, v010, v012, v013: the dresser with its plates and jugs, the fridge and
everything stuck to it, the wall of cupboards, tiles, the coffee things, what stands on the counters, the lamps over the island."""
import numpy as np; import sheet_kitchen
from kit import Kit,lin,rot
from sheet import SPINES
k=Kit(12); r=k.r; GREEN=lin('525957')/.30; PINE=1.3*lin('78533b')/.30; CREAM=lin('d5cdbd')/.62; BLUE=lin('6f86a0')/.62; SAGE=lin('8a9a92')/.62; STONE=lin('b9a98f')/.62; CLAY=lin('9e6e55')/.52; STEEL=lin('a09891')/.45; BLACK=lin('3a3734')/.5; IRON=lin('4a463f')/.45; WICK=lin('8d6c4e')/.30; MARB=lin('d8cfc2')/.62; BRASS=lin('9a825c')/.45; WALN=lin('5c3a24')/.30
LEAF=[lin(c)/.38 for c in ('4d6138','3f5230','5c6e40','33452a','6c7a48','48593a')]; mute=lambda c: c*.8+c.mean()*.2
P0=np.zeros(3); up=lambda *a: np.array(a,float)
def at(x,y,z,R=None): k.place([x,y,z],R); return k
def potted(x,y,z,rad,h,kind='heart',tint=CLAY,cell='clay',leaves=22,size=.07,rise=.12,saucer=True,low=-.45):
    at(x,y,z); b=0
    if saucer: k.lathe([(rad*.3,0),(rad*1.0,.001),(rad*1.1,.014),(rad*1.0,.016),(rad*.9,.008)],cell,tint*.9,22); b=.008
    k.lathe([(0,b),(rad*.70,b),(rad*.72,b+.004),(rad*.92,b+h*.74),(rad*.93,b+h*.76),(rad*1.03,b+h*.77),(rad*1.05,b+h),(rad*.97,b+h),(rad*.93,b+h*.86)],cell,tint,24); k.lathe([(0,b+h*.88),(rad*.95,b+h*.87)],'soil',(1,1,1),20); b+=h*.87
    for i in range(leaves):
        a=i*2.4+r.normal(0,.3); o=up(np.cos(a),0,np.sin(a)); d=o+up(0,r.uniform(.35,1.7),0); d/=np.linalg.norm(d); q=up(0,b,0)+o*rad*.25; p2=q+d*rise*r.uniform(.5,1.15); k.tube([q,(q+p2)/2+up(0,.012,0),p2],.0014,'bark',lin('566a34')/.4,4,[0,.05,.12]); e=o*.9+up(0,r.uniform(low,.35),0); k.leaf(p2,e,up(0,1.,0)+o*.3,size*r.uniform(.7,1.25),LEAF[r.integers(6)]*r.uniform(.8,1.2),'long' if kind=='long' else 'heart',.12)
def sprigs(x,y,z,n,h,size,c0=0):                         # cut branches in a vase
    k.place(P0)
    for i in range(n):
        a=i*2.4; o=up(np.cos(a),0,np.sin(a))*r.uniform(.2,.6); q=up(x,y,z); p2=q+(o+up(0,1,0))*h*r.uniform(.6,1.); mid=(q+p2)/2+o*.02; k.tube([q,mid,p2],.0016,'bark',lin('5d6440')/.4,4)
        for j in range(9): u=.35+.65*j/8; b=q*(1-u)**2+mid*2*u*(1-u)+p2*u*u; sd=up(np.cos(a+1.57*(1 if j%2 else -1)+r.normal(0,.5)),r.uniform(.1,.7),np.sin(a+1.57*(1 if j%2 else -1))); k.leaf(b,sd,up(0,1.,0)+o,size*r.uniform(.7,1.2)*(1.2-u*.5),LEAF[r.integers(6)]*r.uniform(.9,1.25),'long',.10)
def trail(p,L,out,wall,n,size=.05):
    k.place(P0)
    for i in range(n): a=r.uniform(-1.2,1.2); k.vine(p+r.uniform(-.03,.03,3)*[1,0,1],L*r.uniform(.4,1.),out,wall,size,.036,LEAF,drift=(r.normal(0,1.2),0),first=[np.sin(a),.15,np.cos(a)*np.sign(out[2])])
def knob(x,y,z,R=None): at(x,y,z,R); k.ball(.015,'metal',BRASS,n=8,m=12)
# ------------------------------------------------------------------------------------------ the dresser: it stands with its back to the south wall and looks north (-z)
S=rot(0,np.pi,0); X0,X1,ZB,ZF=-3.96,-2.72,-.135,-.53; T=lambda a,b,f=1.: (k.place(P0),k.box(np.minimum(a,b),np.maximum(a,b),'pine',PINE*f*r.uniform(.93,1.07),.045,.9))
T([X0,0.09,ZB],[X0+.03,.85,ZF]); T([X1-.03,.09,ZB],[X1,.85,ZF]); T([X0+.03,.09,ZF+.02],[X1-.03,.12,ZB]); T([X0-.035,.85,ZB],[X1+.035,.885,ZF-.035]); T([X0+.02,0,ZF+.03],[X1-.02,.09,ZB],.8)
for i in range(2): x=X1-.03-i*.59; at(x,.62,ZF-.001,S); k.panel(.585,.20,'pine',PINE,(.2925,.10),.045); at(x,.13,ZF-.001,S); k.panel(.585,.47,'pine',PINE*1.03,(.05 if i else .535,.24),.07)
for a,b in ((X0,X0+.028),(X1-.028,X1)): T([a,.885,ZB],[b,2.06,-.395])
n=8; w=(X1-X0-.056)/n; [T([X0+.028+i*w,.885,ZB],[X0+.028+(i+1)*w,2.06,ZB-.014],.72) for i in range(n)]
for y in (1.25,1.57,1.88): T([X0+.028,y-.022,ZB-.014],[X1-.028,y,-.385]); k.place(P0); k.tube([[X0+.03,y+.030,-.372],[X1-.03,y+.030,-.372]],.005,'pine',PINE,6)
T([X0+.0,2.0,-.395],[X1,2.06,-.375]); T([X0-.03,2.06,ZB],[X1+.03,2.10,-.425]); T([X0-.06,2.10,ZB],[X1+.06,2.135,-.455])
def stand(x,y,rad,cell,lean=.20): at(x,y+rad*np.cos(lean)+.004,-.175-rad*np.sin(lean)*1.0+.0,rot(-np.pi/2-lean+np.pi,0,0) if 0 else rot(-(np.pi/2-lean),0,0)); k.plate(rad,cell)
def shelfplates(y,L):
    for x,rad,cell in L: stand(x,y,rad,cell)
shelfplates(1.25,[(-3.80,.118,'plateA'),(-3.55,.122,'plateC'),(-3.30,.118,'plateB'),(-3.06,.122,'plateA'),(-2.84,.105,'plateC')])
shelfplates(1.57,[(-3.76,.105,'plateB'),(-3.53,.112,'plateA'),(-2.93,.105,'plateB')])
at(-3.27,1.57,-.27); k.lathe([(0,0),(.045,0),(.05,.006),(.078,.045),(.075,.075),(.045,.098),(.02,.104),(.014,.112),(.018,.120),(0,.126)],'glaze',CREAM,26); a=np.linspace(-1.2,1.3,9); k.tube(np.c_[.066+np.cos(a)*.036,.055+np.sin(a)*.034,a*0],.006,'glaze',CREAM,6); k.tube([[-.065,.035,0],[-.10,.055,0],[-.118,.090,0]],[.013,.009,.006],'glaze',CREAM,8)
at(-3.08,1.57,-.30); k.jug(.062,.125,CREAM,turn=.3)
for i in range(4): x=-3.75+i*.24; at(x,1.80,-.33,rot(0,0,.35)); k.mug(.036,.075,[BLUE,CREAM,CREAM*.96,BLUE*.9][i],turn=1.2+i*.3)
at(-3.80,1.88,-.27); k.jug(.055,.12,SAGE,turn=2.6); at(-3.62,1.88,-.26); k.lathe([(0,0),(.048,0),(.052,.09),(.05,.115),(.054,.12),(.052,.128),(0,.13)],'glaze',BLUE,22); at(-3.44,1.88,-.28); k.mug(.05,.10,CREAM,turn=.2)
x=-3.30
for i in range(5): w_=r.uniform(.022,.034); h=r.uniform(.12,.165); s_=int(r.integers(32)); at(x+w_,1.88,-.33,rot(0,np.pi,0)); k.book(w_,h,.12,'spine%d'%s_,mute(lin(SPINES[s_][0]))/.5); x+=w_+.001
for j in range(4): at(-3.02,1.88+j*.017,-.27); k.plate(.075,'plateA' if j%2 else 'plateC',seg=22,deep=.30)
at(-2.86,1.88,-.27); k.jug(.052,.11,CREAM*.95,turn=.4)
at(-3.80,.885,-.33); k.lathe([(0,.002),(.045,0),(.05,.008),(.082,.075),(.080,.12),(.045,.165),(.040,.19),(.052,.21),(.046,.21),(.034,.19),(0,.17)],'glaze',BLUE*1.05,28); sprigs(-3.80,1.05,-.33,15,.26,.055)
at(-3.55,.885,-.30,S@rot(-.16,-.25,0)); k.frame(.155,.205,'sam',lin('5a3420')/.3,.016,.014,'pine'); at(-3.36,.885,-.27); k.lathe([(0,0),(.06,0),(.066,.01),(.078,.05),(.070,.075),(.076,.082),(.06,.098),(.02,.112),(.016,.122),(0,.128)],'glaze',STONE,24); at(-3.16,.885,-.24,S@rot(-.16,.2,0)); k.frame(.17,.135,'land',lin('5a3420')/.3,.014,.012,'pine'); at(-2.92,.885,-.33); k.basket(.27,.12,.20,WICK); at(-2.92,.985,-.33); [ (at(-2.98+i*.05,.965+i*.006,-.33,rot(0,.1*i,.03*i)),k.box([-.05,0,-.07],[.05,.035,.07],'towel',(.95,.95,.95),.04,.5)) for i in range(3)]
potted(-3.66,2.135,-.29,.085,.135,'heart',CLAY,'clay',34,.075,.15); trail(up(-3.66,2.26,-.31),.62,[0,0,-1],lambda q: up(np.clip(q[0],-4.1,-2.6),q[1] if q[2]<-.462 else max(q[1],2.142),min(q[2],-.16) if q[1]>2.14 else min(q[2],-.462)),10)
at(-3.20,2.135,-.29); k.basket(.20,.14,.18,WICK*1.1); at(-2.93,2.135,-.29); k.basket(.27,.15,.20,WICK*.85); k.place(P0); k.box([X0+.031,.121,ZF+.004],[X1-.031,.849,ZF+.018],'cloth',(.05,.035,.025),.1,.5); k.mark('dresser')
# ------------------------------------------------------------------------------------------ the fridge and what is stuck to it
FX0,FX1,FZ=-4.36,-3.50,-6.055; k.place(P0); k.box([FX0,.05,-6.895],[FX1,1.80,FZ-.045],'steel',STEEL*.62,.06,1.6); k.box([FX0+.02,0,-6.8],[FX1-.02,.05,-6.12],'cloth',BLACK,.1,.5)
def door(x0,x1,y0,y1): k.place(P0); g=.006; k.box([x0+g,y0+g,FZ-.045],[x1-g,y1-g,FZ-.006],'steel',STEEL,.045,1.6); k.side([x0+g+.006,y0+g+.006,FZ],[x1-x0-2*g-.012,0,0],[0,y1-y0-2*g-.012,0],'steel',STEEL*1.02,.04,1.6)
mid=(FX0+FX1)/2; door(FX0,mid,.62,1.80); door(mid,FX1,.62,1.80); door(FX0,FX1,.06,.61); k.place(P0)
for x in (mid-.045,mid+.045): k.tube([[x,.80,FZ+.004],[x,.80,FZ+.040],[x,.83,FZ+.048],[x,1.62,FZ+.048],[x,1.65,FZ+.040],[x,1.65,FZ+.004]],.010,'steel',STEEL*1.15,8)
k.tube([[FX0+.12,.545,FZ+.004],[FX0+.12,.545,FZ+.040],[FX0+.15,.545,FZ+.048],[FX1-.15,.545,FZ+.048],[FX1-.12,.545,FZ+.040],[FX1-.12,.545,FZ+.004]],.010,'steel',STEEL*1.15,8)
def sheet_on(x,y,w,h,cell,tilt=0.,mag=None,border=.0,z=FZ+.0015,curl=.006,tint=(1,1,1)):      # paper under a magnet, its lower edge a little off the door
    at(x,y,z,rot(0,0,tilt)); m=7; V=np.linspace(0,1,m); U=np.linspace(0,1,5); P=np.array([[(u-.5)*w,-v*h,.0008+curl*v**2*(1+.5*np.sin(u*3))] for v in V for u in U]); from sheet import CELL; x0,y0,x1,y1=CELL[cell]; i=np.arange(35).reshape(m,5); A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); N=np.tile([0,.12,1.],(35,1)); b=border
    if b: k.add(P-[0,0,.0004],N,np.full((35,2),np.array([CELL['plain'][0]+.02,CELL['plain'][1]+.02])),np.r_[np.c_[A,B,C],np.c_[A,C,D]],lin('d8cfbe')/.75); P=P*[1-2*b/w,1-2*b/h,1]+[0,-b,.0004]
    k.add(P,N,[[x0+(x1-x0)*u,y0+(y1-y0)*v] for v in V for u in U],np.r_[np.c_[A,B,C],np.c_[A,C,D]],tint)
    if mag is not None: q=k.at+k.R@up(0,-.018,.004); at(*q,rot(np.pi/2,0,0)); k.lathe([(0,.006),(.012,.006),(.013,.004),(.013,-.003)],'glaze',mag,14)
RED=lin('9b4e49')/.62; YEL=lin('d0a23e')/.62; TEAL=lin('3f7a80')/.62; WHT=lin('e0d8c8')/.62
for x,y,w,h,c,t,m,b in ((-4.27,1.70,.075,.095,'sam',.04,RED,.006),(-4.16,1.72,.075,.095,'dog',-.05,YEL,.006),(-4.28,1.53,.085,.075,'land',-.03,TEAL,.005),(-4.17,1.51,.075,.09,'chief',.05,RED,.006),(-4.25,1.34,.12,.165,'note1',.02,WHT,0),(-4.11,1.30,.085,.12,'note2',-.06,YEL,0),(-4.22,1.10,.13,.13,'kid2',.03,TEAL,0),
    (-3.80,1.72,.085,.10,'land',.05,YEL,.006),(-3.68,1.71,.10,.12,'dog',-.04,RED,.006),(-3.78,1.55,.075,.09,'sam',-.03,TEAL,.006),(-3.67,1.52,.13,.18,'note1',.05,RED,0),(-3.79,1.37,.10,.14,'note2',.03,WHT,0),(-3.68,1.24,.16,.16,'kid1',-.05,YEL,0),(-3.80,1.10,.11,.11,'kid2',.04,RED,0)): sheet_on(x,y,w,h,c,t,m,b)
at(-3.555,1.60,FZ+.006); 
for sg in (-1,1): at(-3.675+sg*.011,1.575,FZ+.008,rot(0,0,sg*.75)); k.ball(.018,'glaze',RED,(1.,1.5,.45),8,12)       # a heart, a magnet
# its side: a hook with the striped towel (the way the coffee maker's painting has it)
at(-3.495,1.40,-6.38); k.box([0,-.018,-.045],[.010,.018,.045],'metal',IRON,.05); at(-3.480,1.392,-6.38); k.ball(.009,'metal',IRON,n=6,m=8)
def hangcloth(p,w,h,out,cell='towel',tint=(1,1,1),folds=5,top=.35,dep=.016):       # a cloth that hangs from a point or a bar: p its top's middle, out the way it faces
    out=up(*out); sd=np.cross([0,1.,0],out); m,n=15,17; P=[];UV=[]; from sheet import CELL; x0,y0,x1,y1=CELL[cell]
    for v in np.linspace(0,1,m):
        W=w*(top+(1-top)*min(1,v*2.2)**.7)
        for u in np.linspace(-1,1,n): P.append(up(*p)+sd*u*W/2+up(0,-v*h,0)+out*(dep*(1+np.cos(u*np.pi*folds))*(.5+.5*v)*.5+.004)); UV.append([x0+(x1-x0)*(u+1)/2,y0+(y1-y0)*v])
    P=np.array(P); G=P.reshape(m,n,3); N=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)).reshape(-1,3); N*=np.sign((N@out).sum()); i=np.arange(m*n).reshape(m,n); A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); k.place(P0); k.add(P,N,UV,np.r_[np.c_[A,B,C],np.c_[A,C,D]],tint)
hangcloth((-3.488,1.395,-6.38),.17,.30,(1,0,0),folds=3,top=.18); k.mark('fridge')
# ------------------------------------------------------------------------------------------ cupboards on the wall: doors with panels, a cornice, brass knobs; the light strip under them
def upper(x0,x1,y0,y1,doors,z=-6.558,crown=True,ends=''):
    k.place(P0); k.box([x0,y0,-6.898],[x1,y1,z-.002],'green',GREEN*.95,.05,.9,'+z'); k.box([x0,y0,z-.03],[x1,y1,z-.02],'green',GREEN*.5,.1,.9); w=(x1-x0)/doors
    for i in range(doors): at(x0+i*w+.002,y0+.012,z+.020); k.panel(w-.004,y1-y0-.024,'green',GREEN*r.uniform(.96,1.05),(w-.034 if i%2==0 and doors>1 else .030,.09),.062)
    k.place(P0); k.box([x0,y0-.042,z-.02],[x1,y0,z+.002],'green',GREEN,.05,.9)
    if crown: k.box([x0-.012,y1,-6.898],[x1+.012,y1+.028,z+.030],'green',GREEN,.05,.9); k.box([x0-.026,y1+.028,-6.898],[x1+.026,y1+.066,z+.052],'green',GREEN*1.03,.05,.9)
upper(-4.36,-3.50,1.865,2.36,2); upper(-3.48,-2.70,1.46,2.20,2); upper(-1.90,-1.43,1.46,2.20,1)
# the glazed one, by the window: open shelves behind bars, with the mugs in it
gx0,gx1=.22,1.02; k.place(P0); GR=lambda a,b,f=1.: k.box(a,b,'green',GREEN*f,.05,.9)
GR([gx0,1.46,-6.898],[gx0+.02,2.20,-6.558]); GR([gx1-.02,1.46,-6.898],[gx1,2.20,-6.558]); GR([gx0,1.46,-6.898],[gx1,1.48,-6.558]); GR([gx0,2.18,-6.898],[gx1,2.20,-6.558]); GR([gx0+.02,1.48,-6.898],[gx1-.02,2.18,-6.888],.6); GR([gx0,1.418,-6.58],[gx1,1.46,-6.556])
for y in (1.71,1.95): GR([gx0+.02,y-.015,-6.888],[gx1-.02,y,-6.59],.85)
for i in range(2):
    a=gx0+i*.40+.002; b=a+.396; z0,z1=-6.556,-6.538; GR([a,1.472,z0],[a+.05,2.188,z1]); GR([b-.05,1.472,z0],[b,2.188,z1]); GR([a+.05,1.472,z0],[b-.05,1.527,z1]); GR([a+.05,2.133,z0],[b-.05,2.188,z1]); GR([(a+b)/2-.008,1.527,z0+.003],[(a+b)/2+.008,2.133,z1-.003]); [GR([a+.05,y-.008,z0+.003],[b-.05,y+.008,z1-.003]) for y in (1.73,1.93)]; knob(b-.022 if i==0 else a+.022,1.60,-6.522)
for y in (1.48,1.71,1.95):
    for i in range(6): x=gx0+.075+i*.13; at(x,y,-6.68+r.uniform(-.02,.02)); k.mug(.040,.085,[CREAM,STONE,CREAM*.95,BLUE,CREAM,SAGE][int(r.integers(6))],turn=r.uniform(-.8,.8)); (i%2==0 and y<1.9) and (at(x,y+.086,-6.68),k.mug(.039,.080,CREAM*.97,turn=r.uniform(-.8,.8)))
upper(1.03,1.92,1.46,2.20,2); k.place(P0); GR([gx0-.012,2.20,-6.898],[gx1+.02,2.228,-6.528]); GR([gx0-.026,2.228,-6.898],[gx1+.02,2.266,-6.506]); 
# what stands on top of them
top=2.266; at(-4.12,2.426,-6.70); k.basket(.34,.15,.24,WICK*.9); potted(-3.74,2.426,-6.70,.075,.12,'heart',STONE,'glaze',26,.08,.13); at(-3.30,top,-6.70); k.jug(.085,.19,SAGE,turn=2.8); at(-3.09,top,-6.72); k.jug(.07,.15,BLUE*.95,turn=.4); at(-2.89,top,-6.70); k.jug(.085,.18,CREAM,turn=.1); at(-1.76,top,-6.70); k.jug(.085,.16,CLAY*1.2,'glaze',turn=2.6); potted(-1.54,top,-6.72,.055,.09,'long',CREAM,'glaze',16,.08,.10)
at(.42,top,-6.70); k.basket(.36,.17,.25,WICK*.85); at(.70,top,-6.70); k.lathe([(0,0),(.055,0),(.066,.05),(.060,.12),(.044,.15),(.050,.17),(.040,.165),(0,.14)],'glaze',STONE*1.05,22); at(.84,top,-6.71); k.lathe([(0,0),(.05,0),(.058,.045),(.050,.10),(.038,.115),(.043,.13),(0,.11)],'glaze',STONE,22); at(.97,top,-6.71); k.lathe([(0,0),(.05,0),(.055,.09),(.05,.10),(0,.09)],'glaze',BLUE,22); potted(1.24,top,-6.70,.085,.13,'heart',CREAM,'glaze',34,.085,.16); trail(up(1.24,2.40,-6.68),.40,[0,0,1],lambda q: up(q[0],q[1] if q[2]>-6.498 else max(q[1],top+.006),max(q[2],-6.86) if q[1]>top else max(q[2],-6.498)),7); potted(1.62,top,-6.70,.07,.09,'long',CLAY,'clay',18,.09,.09); k.mark('cupboards')
# ------------------------------------------------------------------------------------------ the hood
k.place(P0); hx0,hx1,hz1=-2.69,-1.91,-6.41; H=STEEL*1.02; k.box([hx0,1.60,-6.898],[hx1,1.655,hz1],'steel',H,.05,1.4); c0,c1,cz=-2.47,-2.13,-6.64
for a,u,v,w_ in (([hx0,1.655,hz1],[hx1-hx0,0,0],[c0-hx0,.275,cz-hz1],(c1-c0)/(hx1-hx0)),([hx1,1.655,hz1],[0,0,-6.898-hz1],[c1-hx1,.275,cz-hz1],(-6.898-cz)/(-6.898-hz1)),([hx0,1.655,-6.898],[0,0,hz1+6.898],[c0-hx0,.275,0],(cz+6.898)/(hz1+6.898))):
    a,u,v=up(*a),up(*u),up(*v); m,n=8,13; from sheet import CELL; x0,y0,x1,y1=CELL['steel']; P=[];UV=[]
    for q in np.linspace(0,1,m):
        for s_ in np.linspace(0,1,n): P.append(a+v*q+u*s_*(1-q*(1-w_))); UV.append([x0+(x1-x0)*s_,y0+(y1-y0)*q])
    N=np.cross(u,v); i=np.arange(m*n).reshape(m,n); A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); k.add(P,np.tile(N,(m*n,1)),UV,np.r_[np.c_[A,B,C],np.c_[A,C,D]],H)
k.box([c0,1.925,-6.898],[c1,2.748,cz],'steel',H,.05,1.4); [ (at(x,1.628,hz1+.004,rot(np.pi/2,0,0)),k.lathe([(0,.004),(.008,.004),(.009,0)],'metal',IRON,12)) for x in (-2.36,-2.30,-2.24)]; k.mark('hood')
# ------------------------------------------------------------------------------------------ tiles, each its own, with its worn edges, from the counter up
tz=-6.888; tw,th=.152,.076
def tiles(x0,x1,y0,y1):
    row=0; y=y0
    while y<y1-.004:
        h=min(th,y1-y); x=x0-(tw/2 if row%2 else 0)
        while x<x1-.004:
            a,b=max(x,x0),min(x+tw,x1)
            if b-a>.012:
                g=.0022; dz=r.normal(0,.0006); e=.006; c=CREAM*r.uniform(.93,1.05)*[1,.985,.95]; p=[(a+g,y+g),(b-g,y+g),(b-g,y+h-g),(a+g,y+h-g)]; q=[(a+g+e,y+g+e),(b-g-e,y+g+e),(b-g-e,y+h-g-e),(a+g+e,y+h-g-e)]; k.place(P0); k.side([q[0][0],q[0][1],tz+dz],[q[1][0]-q[0][0],0,0],[0,q[2][1]-q[1][1],0],'glaze',c,.055,.5)
                x_,y_,X_,Y_=CELL['glaze']
                for j in range(4): A,B,C_,D_=p[j],p[(j+1)%4],q[(j+1)%4],q[j]; P=np.array([[*A,tz-.005],[*B,tz-.005],[*C_,tz+dz],[*D_,tz+dz]]); n=np.cross(P[1]-P[0],P[3]-P[0]); n/=np.linalg.norm(n); k.add(P,np.array([n+[0,0,.5],n+[0,0,.5],[0,0,1.]+n*.6,[0,0,1.]+n*.6]),[[x_+.02,y_+.02],[x_+.05,y_+.02],[x_+.05,y_+.03],[x_+.02,y_+.03]],[[0,1,2],[0,2,3]],c)
            x+=tw
        y+=th; row+=1
    k.place(P0); k.side([x0,y0,tz-.0045],[x1-x0,0,0],[0,y1-y0,0],'cloth',lin('a59880')/.5,.08,.5)
tiles(-3.48,-2.69,.982,1.46); tiles(-2.69,-1.91,.982,1.60); tiles(-1.91,-1.48,.982,1.46); tiles(.29,1.92,.982,1.46); k.mark('tiles')
# ------------------------------------------------------------------------------------------ the counter, the cooker's top
k.place(P0); MB=lambda a,b: k.box(a,b,'marble',MARB,.045,.8)
MB([-3.482,.942,-6.898],[-2.684,.981,-6.246]); MB([-1.916,.942,-6.898],[-1.004,.981,-6.246]); MB([-.196,.942,-6.898],[1.922,.981,-6.246]); MB([-1.004,.942,-6.898],[-.196,.981,-6.812]); MB([-1.004,.942,-6.388],[-.196,.981,-6.246])
k.box([-2.682,.941,-6.898],[-1.918,.984,-6.217],'steel',STEEL*.9,.05,1.4); k.box([-2.66,.984,-6.84],[-1.94,.988,-6.27],'cloth',BLACK*.9,.05,.5); k.box([-2.682,.984,-6.898],[-1.918,1.03,-6.862],'steel',STEEL*.9,.05,1.4)
for cx,cz_ in ((-2.49,-6.43),(-2.49,-6.70),(-2.30,-6.565),(-2.11,-6.43),(-2.11,-6.70)): at(cx,.988,cz_); k.lathe([(.052,0),(.052,.010),(.045,.014),(.030,.014),(.028,.020),(0,.020)],'metal',IRON*.9,20)
k.place(P0)
for i in range(3):                                       # three iron grates, side by side
    a,b=-2.655+i*.24,-2.425+i*.24; y=1.018; k.tube([[a,y,-6.83],[b,y,-6.83],[b,y,-6.28],[a,y,-6.28],[a,y,-6.83]],.0065,'metal',IRON,6); k.tube([[(a+b)/2,y,-6.83],[(a+b)/2,y,-6.28]],.006,'metal',IRON,6); [k.tube([[a,y,z],[b,y,z]],.006,'metal',IRON,6) for z in (-6.70,-6.565,-6.43)]; [k.tube([[x,y,z],[x,.988,z]],.006,'metal',IRON,6) for x in (a,b) for z in (-6.83,-6.28)]
at(-2.11,1.025,-6.70); k.lathe([(0,0),(.090,0),(.104,.012),(.108,.045),(.092,.095),(.055,.125),(.050,.130),(.048,.134),(.018,.142),(.010,.150),(.014,.160),(0,.168)],'glaze',lin('474b4a')/.62,30); a=np.linspace(0,np.pi,15); k.tube(np.c_[np.cos(a)*.085,.105+np.sin(a)*.125,a*0],[.006]*4+[.010]*7+[.006]*4,'cloth',BLACK,7); k.tube([[-.085,.06,.0],[-.13,.095,.0],[-.150,.125,.0]],[.020,.013,.009],'glaze',lin('474b4a')/.62,9)
# ------------------------------------------------------------------------------------------ the coffee things, as painted
at(-3.03,.981,-6.70); k.box([-.115,0,-.14],[.115,.045,.16],'cloth',BLACK,.035,.4); k.box([-.10,.012,.1605],[.10,.036,.164],'steel',STEEL*.5,.05,1.4); k.box([-.075,.018,.164],[-.045,.030,.166],'glaze',lin('d8482c')/.62,.05); at(-2.985,1.005,-6.532,rot(np.pi/2,0,0)); k.lathe([(0,.010),(.009,.010),(.010,0)],'metal',STEEL,14)
at(-3.03,1.026,-6.645); k.lathe([(0,.002),(.072,.002),(.074,0)],'metal',IRON,26); k.lathe([(0,.004),(.060,.004),(.074,.030),(.078,.060),(.070,.095),(.052,.120),(.050,.128),(.056,.132),(.054,.134),(0,.128)],'glaze',lin('2a1d17')/.62,30); k.lathe([(.0745,.026),(.0785,.034),(.0785,.042)],'metal',STEEL,30); k.lathe([(.056,.118),(.060,.124),(.060,.140),(.052,.146),(0,.148)],'cloth',BLACK,26); a=np.linspace(-1.2,1.35,10); k.tube(np.c_[np.sin(.9)*(.060+np.cos(a)*.052),.078+np.sin(a)*.052,np.cos(.9)*(.060+np.cos(a)*.052)],.008,'cloth',BLACK,7)
at(-3.03,1.026,-6.75); k.box([-.112,0,-.09],[.112,.31,.012],'steel',STEEL*.8,.045,1.4); k.box([-.116,.205,-.09],[.116,.315,.175],'steel',STEEL,.045,1.4); k.box([-.118,.315,-.092],[.118,.335,.178],'cloth',BLACK,.045,.4); k.box([-.085,.335,-.06],[.085,.345,.14],'cloth',BLACK*1.3,.045,.4); k.box([-.03,.342,.145],[.03,.350,.172],'cloth',BLACK*.8,.05); k.box([-.118,.197,-.092],[.118,.207,.177],'cloth',BLACK,.045,.4); at(-3.03,1.19,-6.645); k.lathe([(.030,0),(.056,.042)],'cloth',BLACK,22)
def canister(x,z,rad,h,band=None):
    at(x,.981,z); pr=[(0,.001),(rad*.92,0),(rad*.98,h*.03),(rad,h*.12)]; pr+=[(rad*1.0,h*.40),(rad*1.0,h*.405,band),(rad*1.0,h*.66,band),(rad*1.0,h*.665)] if band is not None else []; pr+=[(rad,h*.92),(rad*.95,h)]; k.lathe(pr,'glaze',STONE*1.15,30); k.lathe([(rad*1.0,h),(rad*1.03,h+.006),(rad*1.03,h+.022),(rad*.96,h+.028),(rad*.25,h+.030),(rad*.16,h+.036),(rad*.24,h+.050),(rad*.16,h+.058),(0,h+.058)],'pine',lin('786555')/.3,30)
canister(-2.815,-6.735,.062,.155,lin('56707a')/.62); canister(-2.745,-6.63,.052,.115)
at(-3.235,.981,-6.70); k.mug(.040,.085,CREAM*.95,turn=.2); at(-3.235,1.067,-6.70); k.mug(.040,.085,lin('718684')/.62,turn=1.3); at(-3.31,.981,-6.60); k.mug(.041,.088,lin('7d504a')/.62,turn=2.7)
at(-2.80,1.215,-6.884); k.box([-.036,-.058,0],[.036,.058,.006],'plain',lin('cfc4b0')/.75,.05); [k.box([-.017,y-.014,.006],[.017,y+.014,.008],'plain',lin('bdb19c')/.75,.05) for y in (-.024,.024)]; k.box([-.010,-.034,.008],[.010,-.014,.030],'cloth',BLACK,.05); k.tube([[0,-.026,.03],[-.01,-.09,.035],[-.05,-.17,.03],[-.11,-.225,.02]],.0035,'cloth',BLACK,6)
# spoons in their crocks, the boards, the pots by the window
def crock(x,z,rad,h,tint,n):
    at(x,.981,z); k.lathe([(0,.001),(rad*.86,0),(rad*.94,h*.05),(rad,h*.4),(rad*.97,h*.9),(rad*1.02,h),(rad*.92,h),(rad*.90,h*.2)],'glaze',tint,26)
    for i in range(n):
        a=i*2.4; b=up(np.cos(a)*rad*.45,.02,np.sin(a)*rad*.45); e=up(np.cos(a)*rad*1.35,h+r.uniform(.10,.19),np.sin(a)*rad*1.1); w_=[lin('80674f')/.3,lin('654d3a')/.3,lin('917b62')/.3][i%3]; at(x,.981,z); k.tube([b,e],.0055,'wood',w_,7); d=(e-b)/np.linalg.norm(e-b); k.place(up(x,.981,z)+e+d*.025); k.ball(.026,'wood',w_,(.75,1.35,.35) if i%3 else (.95,1.2,.22),8,12)
crock(-1.80,-6.76,.060,.135,CREAM,7); crock(-1.655,-6.75,.056,.125,BLUE,6); at(-1.53,.981,-6.80,rot(-.16,0,0)); k.box([-.085,0,-.012],[.085,.25,.006],'wood',lin('997552')/.3,.04,.5); k.box([-.022,.25,-.012],[.022,.31,.006],'wood',lin('997552')/.3,.04,.5); at(-1.49,.981,-6.755,rot(-.2,.1,0)); k.box([-.06,0,-.010],[.06,.17,.006],'wood',lin('6f4d37')/.3,.04,.5)
Y=1.0; potted(-1.10,Y-.019,-6.70,.060,.10,'heart',CLAY,'clay',24,.065,.13); potted(-1.25,Y-.019,-6.74,.045,.075,'long',STONE,'glaze',16,.07,.09); potted(-.16,Y-.019,-6.71,.068,.11,'heart',CLAY*1.05,'clay',30,.075,.15)
at(-.565,.981,-6.845); k.lathe([(.030,0),(.030,.010),(.018,.018),(.015,.06)],'metal',lin('6a5742')/.45,18); a=np.linspace(np.pi,0,14); k.tube(np.r_[[[0,.05,0]],[[0,.22,0]],np.c_[a*0,.24+np.sin(a)*.075,.075+np.cos(a)*.075],[[0,.20,.15]]],.012,'metal',lin('6a5742')/.45,9); k.tube([[.012,.045,0],[.045,.055,.0],[.085,.085,.0]],.006,'metal',lin('6a5742')/.45,7); at(-.24,.981,-6.835); k.lathe([(0,0),(.027,0),(.028,.10),(.022,.12),(.009,.128),(.009,.15),(0,.15)],'glaze',lin('7a8f5e')/.62,18); k.tube([[0,.15,0],[0,.165,0],[0,.165,.035]],.004,'metal',IRON,6)
at(.055,.981,-6.70); k.lathe([(0,0),(.07,0),(.07,.012),(0,.014)],'wood',WALN,24); k.lathe([(.056,.016),(.058,.02),(.058,.285),(.054,.288),(.02,.288),(.02,.27)],'linen' if 0 else 'cloth',lin('ddd5c8')/.5,30); k.tube([[0,.01,0],[0,.33,0]],.008,'wood',WALN,8); at(.055,1.318,-6.70); k.ball(.016,'wood',WALN)
k.place(P0); rx0,rx1,rz0,rz1=.215,.635,-6.74,-6.42; wire=lambda p,w_=.003: k.tube(p,w_,'metal',IRON,5)
for y in (.995,1.075): wire([[rx0,y,rz0],[rx1,y,rz0],[rx1,y,rz1],[rx0,y,rz1],[rx0,y,rz0]],.004)
[wire([[x,.983,z],[x,1.085,z]],.004) for x in (rx0,rx1) for z in (rz0,rz1)]; [wire([[x,.995,rz0],[x,.995,rz1]]) for x in np.linspace(rx0,rx1,13)[1:-1]]; [wire([[x,.995,-6.62],[x,1.06,-6.62]]) for x in np.linspace(rx0+.03,rx1-.10,8)]
for i,(c,rad) in enumerate((('plateC',.125),('plateB',.125),('plateB',.115),('plateA',.105))): at(rx0+.075+i*.062,.998+rad*.97,-6.60,rot(0,0,-np.pi/2+.16)); k.plate(rad,c)
at(.56,1.000,-6.50); k.mug(.040,.085,BLUE,turn=1.)
at(.95,.981,-6.60); k.lathe([(0,.004),(.055,0),(.060,.006),(.115,.050),(.150,.085),(.146,.088),(.105,.056),(.05,.016),(0,.014)],'wood',lin('6c4833')/.3,34)
for x,y,z,rad,c in ((-.05,.050,-.02,.042,'a5372c'),(.045,.052,-.035,.040,'b8542f'),(.0,.052,.055,.042,'9c2f2a'),(.02,.105,.0,.040,'b8862f'),(-.065,.07,.05,.036,'8f9a3c')): at(.95+x,.981+y,-6.60+z); k.ball(rad,'glaze',lin(c)/.62,(1,.92,1),12,16); at(.95+x,.981+y+rad*.86,-6.60+z); k.tube([[0,0,0],[.004,.016,.002]],.0018,'bark',lin('4a3420')/.4,5)
at(1.36,.981,-6.66); k.box([-.255,.012,-.19],[.255,.30,.17],'steel',STEEL*.92,.05,1.4); k.box([-.235,.032,.170],[.115,.280,.174],'glaze',lin('17181a')/.62,.05,.5); k.tube([[.128,.05,.176],[.128,.05,.196],[.128,.26,.196],[.128,.26,.176]],.007,'steel',STEEL*1.1,8); k.box([.145,.032,.170],[.240,.280,.173],'cloth',BLACK*.9,.05,.4); k.box([.158,.235,.173],[.228,.265,.174],'glaze',lin('4a7a5a')/.62,.05); [k.box([.158+i*.026,.06+j*.036,.173],[.178+i*.026,.082+j*.036,.1745],'plain',lin('8f8b84')/.75,.05) for i in range(3) for j in range(4)]; at(1.30,1.281,-6.68); k.lathe([(0,0),(.05,0),(.09,.03),(.086,.032),(.045,.008),(0,.006)],'wood',lin('8e6c4d')/.3,24); at(1.50,1.281,-6.70); k.lathe([(0,0),(.04,0),(.044,.05),(.04,.055),(0,.045)],'glaze',CLAY,20)
potted(1.76,.981,-6.62,.062,.10,'heart',CLAY,'clay',28,.065,.13); k.mark('counter')
# ------------------------------------------------------------------------------------------ the lamps that hang over the island and the table: domes of dark brass, bright inside
def dome(x,y,z,rad,h,tint):
    at(x,y,z); inn=lin('e8c88a')/.45; k.lathe([(rad,0),(rad*1.012,.004),(rad*.99,h*.16),(rad*.90,h*.40),(rad*.72,h*.64),(rad*.46,h*.83),(rad*.22,h*.93),(rad*.18,h*.95),(rad*.17,h*1.18),(rad*.10,h*1.22),(.010,h*1.26)],'metal',tint,40); k.lathe([(rad*.985,.002,inn*1.5),(rad*.965,h*.16,inn*2.2),(rad*.87,h*.39,inn*3.6),(rad*.69,h*.62,inn*5.),(rad*.42,h*.80,inn*6.),(0,h*.86,inn*6.)],'metal',(1,1,1),40); k.tube([[0,h*1.2,0],[0,2.735-y,0]],.0075,'metal',tint*.8,8); at(x,2.748,z,rot(np.pi,0,0)); k.lathe([(.055,0),(.055,.012),(.03,.024),(.01,.026)],'metal',tint*.8,20); at(x,y+h*.42,z); k.ball(.030,'plain',lin('fff0cf')/.75*9.,(1,1.15,1),10,14)
for x in (-1.90,-.50): dome(x,1.70,-4.60,.158,.165,lin('665641')/.45)
dome(2.70,1.52,-3.40,.265,.25,1.35*lin('5c4a38')/.45); k.mark('lamps')
# ------------------------------------------------------------------------------------------ his pictures along the hall, up the stairs and by the telephone: a moulded frame, a mount, the picture set into it
DARK=lin('46311f')/.30
def hung(way,plane,a0,a1,y0,y1,cell,mat=.045,t=.034,wood=DARK):
    w,h=a1-a0,y1-y0; at(*{'+x':(plane,y0,a1),'-x':(plane,y0,a0),'-z':(a1,y0,plane)}[way],rot(0,{'+x':np.pi/2,'-x':-np.pi/2,'-z':np.pi}[way],0)); d,b=.030,.013; wood=wood*r.uniform(.85,1.15)
    for a,b_ in (([0,0,0],[w,t,d]),([0,h-t,0],[w,h,d]),([0,t,0],[t,h-t,d]),([w-t,t,0],[w,h-t,d])): k.box(a,b_,'wood',wood,.06,.7)
    e=t*.62
    for a,b_ in (([e,e,d],[w-e,t,d+.006]),([e,h-t,d],[w-e,h-e,d+.006]),([e,t,d],[t,h-t,d+.006]),([w-t,t,d],[w-e,h-t,d+.006])): k.box(a,b_,'wood',wood*1.25,.06,.7)
    k.side([t,t,b],[w-2*t,0,0],[0,h-2*t,0],'plain',lin('d3c6ae')/.75,.05,.6); m=t+mat; k.side([m,m,b+.0012],[w-2*m,0,0],[0,h-2*m,0],cell,(1,1,1),.05)
    for a,b_ in (([m-.005,m-.005,b+.0006],[w-2*m+.01,h-2*m+.01]),): k.side(a,[b_[0],0,0],[0,b_[1],0],'plain',lin('8f8470')/.75,.05,.6)
for a0,a1,y0,y1,c,m in ((-2.030,-1.375,1.225,1.975,'cover0',.060),(-2.790,-2.405,1.335,1.800,'cover2',.014),(-3.340,-2.955,1.335,1.800,'chief',.014),(-3.890,-3.505,1.335,1.800,'sam',.014)): hung('+x',-6.480,a0,a1,y0,y1,c,m,.040)
hung('-z',4.888,-5.285,-4.675,1.125,1.875,'cover3',.075)
for a0,a1,y0,y1,c in ((-3.735,-3.065,1.035,2.005,'cover1'),(-4.78,-4.32,1.08,1.44,'pic1'),(-5.9,-5.54,1.14,1.42,'pic3'),(-5.35,-4.95,1.2,1.72,'cover2'),(-6.45,-6.05,1.25,1.75,'cover0'),(-.78,-.32,1.26,1.84,'cover0'),(-.08,.38,1.26,1.84,'cover2'),(.62,1.08,1.26,1.84,'sam'),(1.32,1.78,1.26,1.84,'cover1'),(-5.9,-5.54,1.48,1.84,'pic0'),(-4.78,-4.32,1.48,1.84,'pic2')): hung('-x',-4.612,a0,a1,y0,y1,c,.045 if y1-y0>.4 else .032,.034 if y1-y0>.4 else .026)
for i,(a0,a1,y0,y1) in enumerate(((-.644,-.356,1.286,1.524),(-.698,-.342,1.597,2.033),(.356,.644,1.981,2.219),(-.228,.188,2.139,2.475),(.322,.638,2.292,2.668),(1.356,1.644,2.615,2.853),(.782,1.178,2.734,3.21),(1.302,1.658,2.926,3.362),(2.356,2.644,3.31,3.548),(1.772,2.188,3.468,3.804),(2.322,2.638,3.621,3.997),(2.782,3.178,4.063,4.539))): hung('+x',-6.484,a0,a1,y0,y1,('pic1','cover2','pic2','cover3','sam','pic3','cover0','chief','pic0','knit','cover2','cover1')[i],.026,.024)
for a0,a1,y0,y1,c in ((-3.139,-2.901,1.301,1.539,'quilt'),(-3.139,-2.901,1.651,1.949,'tote'),(-3.974,-3.626,1.726,1.994,'knit'),(-6.042,-5.358,1.978,2.342,'cover3')): hung('+x',-4.388,a0,a1,y0,y1,c,.034,.024,lin('6b4a2e')/.3)
k.place(P0); q0,q1=up(-6.425,1.060,-.934),up(-6.425,3.939,3.399); u=(q1-q0)/np.linalg.norm(q1-q0); k.tube([q0+(q1-q0)*i/24 for i in range(25)],.034,'wood',DARK*1.15,14)     # the rail on the wall, on its brackets
for q in (q0,q1): k.place(q); k.ball(.0345,'wood',DARK*1.15,n=10,m=14)
for f in (.06,.27,.48,.69,.90): q=q0+(q1-q0)*f; k.place(P0); k.tube([q+up(0,-.018,0),q+up(0,-.062,0),q+up(-.022,-.080,0),q+up(-.064,-.080,0)],.0075,'metal',IRON,8); at(-6.501,q[1]-.080,q[2],rot(0,0,-np.pi/2)); k.lathe([(0,.008),(.022,.008),(.026,.003),(.026,0)],'metal',IRON,16)
k.mark('pictures')
k.save('kitchen.solid.npz')
