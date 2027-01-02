"""Frasier's warehouse by the river, out of Andy's ten paintings of it (magician_cathedral). x east, z south, metres of the stage, floor 0. The city on its table stands where it always stood, house for house (scripts/vn/CityLights.gd
sets the places of the Arcana among them), and so does his bench. Parts: shell.py (floor, walls, windows, roof, lamps), city.py (the table), bench.py (his bench and what lies on it), goods.py (all the rest)."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung','../jude')]; from where import *
WAR=WORK+'/ware'; sys.path[:0]=[WAR,BUNG,WORK+'/jude']
from frame import *
import joinery as J, things as T, lived as LV
from things import turn
RES={'floor':.60,'wall':.44,'high':.28,'roof':.22,'steel':.34,'sash':.36,'next':.24,'lamp':.8,'city':.88,'table':.72,'bench':1.0,'small':1.05,'goods':.52,'far':.38}; WIDE=16384; RS=.72; EXPO=1.9; GRADE=[1.,1.,1.]; FLOOR=.004; GLOW=1.0; AROUND=((0.,1.7,1.6),(0.,1.2,-.7),(4.,1.6,1.))
R=Room(57); R.lights=[]; rn=np.random.default_rng(12); XW,XE,ZN,ZS,HT=-12.,12.,-9.,9.,7.
NW=((XW,ZN),(XE,ZN)); EW=((XE,ZN),(XE,ZS)); SW=((XE,ZS),(XW,ZS)); WW=((XW,ZS),(XW,ZN))          # each seen from within: its normal looks into the room
def rained(a,u,v,r):
    """old plaster over steel: cloudy, with what sixty winters of rain have brought down it"""
    h,w=a.shape[:2]; n=lambda fy,fx,k:cv2.resize(r.random((max(2,int(v[-1]*fy)),max(2,int(u[-1]*fx)))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)*k; c=n(.9,.8,.5)+n(2.6,2.2,.3)+n(7,6,.2); s=np.clip((n(.5,9,1.)-.52)/.3,0,1)*np.clip(n(.7,1.4,1.3),0,1); return a*((.52+.96*c)*(1-.62*s))[...,None]*(1+(c[...,None]-.5)*np.array([.10,0,-.16],'f'))
WALL=S('w_wall',.048,(1.12,1.,.80),res=520,gloss=.25,dull=.6,weave=4,soft=.38,fn=rained); FLO=S('w_floor',.046,(1.06,1.,.92),res=560,gloss=5.5,dull=.17,weave=4); TOP=S('w_top',.050,(1.05,1.,.90),res=700,gloss=1.6,dull=.32,weave=0)
STEEL=S('w_steel',.042,(1.04,1.,.94),res=560,gloss=1.5,dull=.34,edge=.8,edge_w=.004,weave=0); STEELX=V(STEEL,rot=1); RUST=S('w_rust',.040,(1.10,1.,.86),res=560,gloss=.8,dull=.42,weave=0); RUSTX=V(RUST,rot=1); TIN=S('w_roof',.045,(1.04,1.,.94),res=420,gloss=.9,dull=.42,weave=0); GREEN=S('w_green',.028,(1.14,.96,.96),res=600,soft=.55,gloss=1.6,dull=.30,edge=.9,edge_w=.0035,weave=0)
IRON=S('plain',.020,(1.05,1.,.93),res=420,gloss=1.8,dull=.36,weave=0); DARK=S('plain',.006,(1.,.95,.9),res=60,weave=0); BRASS=S('plain',.19,(1.25,.88,.42),res=420,gloss=16.,dull=.22,weave=0); COPPER=S('plain',.14,(1.45,.80,.48),res=420,gloss=16.,dull=.28,weave=0); CHROME=S('plain',.24,(1.,1.,1.02),res=420,gloss=16.,dull=.16,weave=0)
OAK=S('n_oak',.040,(.80,1.,1.36),res=620,gloss=.9,dull=.40,edge=.7,edge_w=.004,weave=1); OAKX=V(OAK,rot=1); DEAL=S('n_board',.046,(.80,1.,1.36),res=560,gloss=.4,dull=.55,weave=1); DEALX=V(DEAL,rot=1); CARD=S('card',.085,(1.0,.97,.90),res=520,gloss=.1,dull=.7,weave=3); HIDE=S('hide',.030,(1.15,.95,.85),res=620,gloss=1.2,dull=.36,weave=7); PAPER=S('plain',.56,(1.03,.97,.84),res=700,weave=5); RUBBER=S('plain',.016,(1.,1.,1.),res=320,gloss=.6,dull=.5,weave=0)
PANE=S('plain',.5,(.9,.95,1.),kind='glass',res=60,gloss=10.,dull=.05); BULB=lambda p,t=(1.,.66,.30):S('plain',p,t,kind='glow',res=300)
v_=lambda sp,k=.14: V(sp,base=sp['base']*float(np.clip(rn.normal(1,k),.6,1.5)),off=None)
B3=lambda p,q,r,sp,n=8: bar3(R,p,q,r,sp,n)
def rivets(pts,out,r=.011,sp=None):
    """round heads, standing out from a plate; many at once: one piece"""
    out=np.array(out,float); out/=np.linalg.norm(out); a=np.array([0,1,0.]) if abs(out[1])<.9 else np.array([1.,0,0]); s_=np.cross(a,out); s_/=np.linalg.norm(s_); t_=np.cross(out,s_); k=7; an=np.arange(k)/k*2*pi; P,F,uv=[],[],[]
    for p in pts:
        b=len(P); p=np.array(p,float); P.append(p+out*r*.62); uv.append((r,r)); [(P.append(p+(s_*np.cos(x)+t_*np.sin(x))*r+out*.0004),uv.append((r+r*np.cos(x),r+r*np.sin(x)))) for x in an]; F+=[(b,b+1+i,b+1+(i+1)%k) for i in range(k)]
    if P: R.soup(P,uv,F,V(sp or STEEL,res=700),2*r,2*r)
def hang(at,yaw,B): turn(R,B,yaw,at)
exec(open('shell.py').read())
if not os.environ.get('BARE'):
    exec(open('city.py').read()); exec(open('bench.py').read()); exec(open('goods.py').read())
exec(open(BUNG+'/tail.py').read())
