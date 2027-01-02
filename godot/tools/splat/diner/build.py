"""The diner on D'Ambrosio's boat (chapter 0), out of Andy's twelve paintings of it (diner_counter). x east, z south, metres of the stage, floor 0. The counter, the booths, the stools and the jukebox stand where they always stood, since John and
Frasier were staged round them; the kitchen behind is deeper than it was, so that somebody can work in it. Parts: room.py (floor, walls, windows, doors, the lamps), counter.py (the counter and what stands on it, the pass behind it),
kitchen.py (the cooking line, its hood, the shelves), seats.py (booths, tables, stools, the jukebox)."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung','../jude')]; from where import *
DIN=WORK+'/cafe'; sys.path[:0]=[DIN,BUNG,WORK+'/jude']
from frame import *
import joinery as J, things as T, lived as LV
from things import turn
RES={'floor':.9,'wall':.66,'ceil':.42,'rooms':.5,'wood':.72,'lamp':.8,'top':1.1,'small':1.05,'pass':.72,'cook':.60,'high':.5,'seat':.86,'juke':1.1,'pics':.8}; WIDE=16384; RS=.74; EXPO=2.0; GRADE=[1.,1.,1.]; FLOOR=.004; LIFT=(1.5,.045); GLOW=1.0; AROUND=((-.9,1.6,3.2),(-.9,1.2,3.5),(-.9,1.6,2.4))
R=Room(61); R.lights=[]; R.leaves=[]; rn=np.random.default_rng(23); HT=3.4; XW,XE,ZN,ZS=-9.,4.95,-6.,6.75
NW=((XW,ZN),(XE,ZN)); EW=((XE,ZN),(XE,6.)); SW=((3.,ZS),(XW,ZS)); SX=((XE,6.),(3.,6.)); WW=((XW,ZS),(XW,ZN))          # each seen from within: its normal looks into the room
STEEL=S('f_top',.050,(1.03,1.,.95),res=700,gloss=16.,dull=.25,weave=0); HOOD=S('f_top',.054,(1.03,1.,.95),res=520,rot=1,gloss=16.,dull=.31,weave=0); STEELX=V(STEEL,rot=1); DIM_=V(STEEL,base=.036,gloss=16.,dull=.38); CHROME=S('plain',.105,(1.03,1.,.95),res=420,gloss=16.,dull=.13,weave=0)
WOOD=S('n_desk',.019,(1.02,.94,.90),res=620,gloss=2.2,dull=.20,weave=1); WOODX=V(WOOD,rot=1); FRONT=S('f_front',.022,(1.14,.90,.74),res=560,gloss=1.8,dull=.26,weave=1); PLAS=S('f_plaster',.20,(1.06,1.,.84),res=420,gloss=.8,dull=.42,weave=4); CEIL=S('f_ceil',.17,(1.04,1.,.90),res=420,gloss=1.2,dull=.36,weave=4)
LIGHT=S('f_light',.088,(1.05,1.,.90),res=620,gloss=4.,dull=.20,edge=.5,edge_w=.004,weave=0); BLACK=S('f_dark',.030,(1.02,1.,.96),res=620,gloss=4.5,dull=.18,edge=.5,edge_w=.004,weave=0); DARK=S('plain',.008,(1.,.95,.9),res=80,weave=0); GROUT=S('plain',.030,(1.,.95,.85),res=160,weave=0)
SEAT=S('hide',.016,(1.0,1.30,1.20),res=640,gloss=3.2,dull=.17,weave=7); BRASS=S('plain',.19,(1.25,.88,.42),res=420,gloss=16.,dull=.18,weave=0); IRON=S('plain',.022,(1.05,1.,.93),res=420,gloss=2.2,dull=.34,weave=0); BLK=S('plain',.014,(1.05,1.,.92),res=420,gloss=4.,dull=.2,weave=0)
WHIT=S('plain',.46,(1.05,1.,.90),res=420,gloss=1.,dull=.3,weave=0); PAPER=S('plain',.56,(1.03,.97,.84),res=700,weave=5); TILE=S('plain',.13,(1.10,.96,.72),res=420,gloss=5.,dull=.12,weave=0); CHINA=S('plain',.25,(1.02,1.,.93),res=420,gloss=4.,dull=.12,weave=0); RUBBER=S('plain',.014,(1.,1.,1.),res=320,gloss=.8,dull=.5,weave=0); CLEAR=S('plain',.5,(1.,1.,1.),kind='glass',res=60,gloss=12.,dull=.05)
BULB=lambda p,t=(1.,.66,.30):S('plain',p,t,kind='glow',res=300,weave=0); v_=lambda sp,k=.14: V(sp,base=sp['base']*float(np.clip(rn.normal(1,k),.6,1.5)),off=None); B3=lambda p,q,r,sp,n=8: bar3(R,p,q,r,sp,n)
def lamp(x,y,z,w,c=(1.,.62,.28),r=.05): R.lights.append(dict(at=(x,y,z),w=w,c=c,r=r))
def rect(W_,u0,u1,y0,y1,sp,off=0.,n=1,m=1): E_,_=E3(W_); R.flat(pt(W_,u0,y1,off),E_*(u1-u0),(0,-(y1-y0),0),sp,n=n,m=m)
def walls(W_,u0,u1,y0,y1,sp,holes=()): R.wall(along(W_,u0,u1)[0],along(W_,u0,u1)[1],y0,y1,sp,holes=[(a-u0,b-u0,c,d) for a,b,c,d in holes])
def dishes(x,y,z,r,n,sp=None):
    """a stack of plates, each its own"""
    for i in range(n): j=rn.normal(0,.0016,2); R.lathe([(0,.0125),(r*.62,.0125),(r*.70,.0140),(r*.98,.0205),(r,.0190),(r*.66,.0015),(0,.0015)] if i==n-1 else [(r*.90,.0190),(r*.98,.0205),(r,.0190),(r*.80,.0095)],(x+j[0],y+i*.0098,z+j[1]),sp or CHINA,n=40)
def pot(x,y,z,r,h,lid=True,sp=None,long=None,k=True):
    sp=sp or CHROME; R.lathe([(r*.985,h),(r*1.02,h+.003),(r*1.02,h-.006),(r,h-.010),(r,.012),(r*.96,.002),(r*.9,0)],(x,y,z),V(sp,dull=.22),n=40)
    if lid: R.lathe([(0,h+.045),(.018,h+.044),(.020,h+.034),(.008,h+.030),(.008,h+.022),(r*.5,h+.019),(r*.96,h+.006),(r*.99,h)],(x,y,z),V(sp,dull=.26),n=40)
    else: R.lathe([(0,h*.72),(r*.97,h*.72),(r*.985,h)][::-1],(x,y,z),V(sp,base=.10),n=36)
    if long is not None: a=long; d=np.array([np.cos(a),0,np.sin(a)]); R.tube([np.array([x,y+h*.72,z])+d*r,np.array([x,y+h*.80,z])+d*(r+.07),np.array([x,y+h*.86,z])+d*(r+.20)],[.008,.007,.010],sp,n=9)
    elif k:
        for s in (-1,1): R.tube([(x+s*r,y+h*.78,z-.035),(x+s*(r+.030),y+h*.79,z-.032),(x+s*(r+.030),y+h*.79,z+.032),(x+s*r,y+h*.78,z+.035)],.006,sp,n=8)
def screwed(pts,out,sp=None,r=.006):
    for p in pts: R.lathe([(0,r*.7),(r*.7,r*.55),(r,0)],tuple(p),sp or CHROME,n=9,axis={0:'x',1:'y',2:'z'}[int(np.argmax(np.abs(out)))]) if np.sum(out)>0 else R.lathe([(r,0),(r*.7,-r*.55),(0,-r*.7)],tuple(p),sp or CHROME,n=9,axis={0:'x',1:'y',2:'z'}[int(np.argmax(np.abs(out)))])
exec(open('room.py').read())
if not os.environ.get('BARE'): exec(open('counter.py').read()); exec(open('kitchen.py').read()); exec(open('seats.py').read()); exec(open('extra.py').read())
exec(open(BUNG+'/tail.py').read())
