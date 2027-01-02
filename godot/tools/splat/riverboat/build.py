"""D'Ambrosio's from outside, at night after rain: the boat, its dock, the wet lot over it, out of Andy's eighteen painted angles of the riverfront (v5_riverfront). Measures of that place: x east over the river, z south (her wheel), the lot
at 0, the dock at -1.10, the river at -2.50. What is farther off than the lot stands in the built city (tools/splat/real/river_front). Parts: boat.py (hull, decks, cabins, windows, lamps), top.py (roof, pilothouse, stacks, the neon, the wheel),
dock.py (planks, piles, rails, goods), lot.py (the sea wall, the lot, its lamps, the parked cars)."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung','../jude')]; from where import *
RIV=WORK+'/river'; sys.path[:0]=[RIV,BUNG,WORK+'/jude']
from frame import *
import joinery as J, things as T, lived as LV
from things import turn
RES={'board':.62,'trim':.62,'deck':.56,'rail':.46,'ceil':.34,'hull':.40,'roof':.24,'lamp':.9,'sash':.8,'room':.40,'cloth':.5,'wheel':.56,'stack':.34,'pilot':.5,'neon':.6,'dock':.60,'goods':.62,'pile':.42,'lot':.34,'wall':.40,'car':.56,'street':.44}; WIDE=16384; RS=.52; EXPO=2.0; GRADE=[1.,1.,1.]; FLOOR=.003; GLOW=1.0; AROUND=((-14.,.8,-1.),(-24.,1.6,10.),(-11.,.2,18.))
R=Room(77); R.lights=[]; R.leaves=[]; rn=np.random.default_rng(31); WATER=-2.5; DOCK=-1.10
R.sky=[]; R.suns=[dict(e=.012,c=(.55,.68,1.),way=(-.52,-.62,.58))]; R.world=(.20,.27,.42,.0035)         # the moon behind torn cloud, and what the cloud gives back of the town
PW=lambda b,t=(1.36,1.03,.66),**k: S('p_white',b,t,res=560,**k)
BOARD=PW(.33,gloss=.25,soft=.7,dull=.5,weave=1); TRIM=PW(.37,(1.34,1.03,.68),gloss=.5,dull=.42,edge=.25,edge_w=.006,weave=1); TRIMX=V(TRIM,rot=1); POST=V(TRIMX,base=.36)
PLANK=S('n_board',.046,(.52,1.04,1.95),res=620,gloss=6.,dull=.16,weave=1); PLANKX=V(PLANK,rot=1); CEIL=S('p_green',.13,(1.75,1.,.70),res=420,gloss=.3,dull=.5,weave=1)
IRON=S('plain',.014,(1.05,1.,.92),res=420,gloss=4.,dull=.28,weave=0); PIPE=S('w_rust',.055,(1.15,1.,.80),res=520,gloss=7.,dull=.22,weave=0); HULL=S('w_steel',.045,(1.20,.98,.76),res=420,gloss=3.,dull=.3,weave=0); RUST=S('w_rust',.07,(1.25,.95,.70),res=420,gloss=2.,dull=.34,weave=0)
MAHOG=S('mahog',.11,(1.25,.92,.66),res=620,gloss=2.,dull=.26,edge=.5,edge_w=.004,weave=1); MAHOGX=V(MAHOG,rot=1); RED=S('w_rust',.05,(2.3,.34,.28),res=520,gloss=5.,dull=.22,edge=.6,edge_w=.006,weave=0); REDX=V(RED,rot=1); BRASS=S('plain',.20,(1.25,.88,.42),res=420,gloss=14.,dull=.2,weave=0)
TAR=S('p_roof',.030,(1.5,1.,.72),res=300,gloss=3.,dull=.26,weave=0); DARK=S('plain',.004,(1.,.95,.9),res=40,weave=0); PANE=S('plain',.5,(1.,.97,.9),kind='glass',res=40,gloss=12.,dull=.04); GLOWS=lambda p,t=(1.,.62,.25),res=260:S('plain',p,t,kind='glow',res=res)
PAPER=S('o_paper',.30,(1.25,.90,.55),res=300,gloss=.1,dull=.7,weave=0); CURT=S('brocade',.50,(1.25,1.02,.70),res=300,kind='cloth',weave=2); CARPET=S('o_carpet',.12,(1.2,.9,.8),res=200,weave=3)
v_=lambda sp,k=.14: V(sp,base=sp['base']*float(np.clip(rn.normal(1,k),.6,1.5)),off=None)
B3=lambda p,q,r,sp,n=8: bar3(R,p,q,r,sp,n)
def light(p,w,c=(1.,.50,.155),r=.05): R.lights.append(dict(at=tuple(map(float,p)),w=w,c=c,r=r))
def joist(u,every,g=.012):
    """dark gaps between planks that run along the piece's height (u across them), and each plank its own tone"""
    return u
def planked(w=.145,g=.007,along='v',tone=.22,seed=0):
    """a surface of planks: seams, tones, nail heads; along which way they run in the piece"""
    def fn(a,u,v,r):
        x=u if along=='v' else v; n=int(x[-1]/w)+2; i=(x/w).astype(int); t=r.normal(1,tone,n+1)[i].clip(.5,1.6); h=r.normal(0,.04,(n+1,3))[i]; d=np.minimum(x%w,w-x%w); k=np.where(d<g/2,.10,1.)*(1-.35*np.exp(-(d/(g*1.6))**2)); m=(t*k)[:,None]*(1+h); return a*(m[None] if along=='v' else m[:,None])
    return fn
exec(open('boat.py').read())
if os.environ.get('ONLY','')!='boat':
    for p in ('top.py','dock.py','lot.py'):
        if os.path.exists(p): exec(open(p).read())
    exec(open('extra.py').read())
exec(open(BUNG+'/tail.py').read())
