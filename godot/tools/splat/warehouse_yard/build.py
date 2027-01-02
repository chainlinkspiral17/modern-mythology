"""Frasier's warehouse from outside, at dusk after rain: the brick hulk, its lit window and its shutter, the yard with its lamps and the old trucks, out of Andy's sixteen painted angles (v5_cathedral_exterior). Measures: that place's, less
(289, 1.4, -359): x east along the front, z south toward the road, the yard at 0, the corner with the big window at 0. What is farther off (fences, weeds, the road, the sheds, the works, the swamp) stands in the built country round it
(tools/splat/real/works_yard). Parts: hull.py (walls, windows, shutter, roof), yard.py (slabs, lamps, sheds, trucks, drums)."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung','../jude')]; from where import *
WY=WORK+'/wyard'; sys.path[:0]=[WY,BUNG,WORK+'/jude']
from frame import *
import joinery as J, things as T, lived as LV
from things import turn
RES={'brick':.52,'stone':.50,'steel':.62,'glass':.8,'room':.40,'roof':.24,'pipe':.5,'shutter':.9,'lamp':.9,'yard':.40,'shed':.56,'truck':.80,'goods':.66,'pole':.40}; WIDE=16384; RS=.60; EXPO=2.0; GRADE=[1.,1.,1.]; FLOOR=.003; GLOW=1.0; AROUND=((-8.,1.6,8.),(8.,1.7,9.),(-18.,1.5,1.))
R=Room(91); R.lights=[]; R.leaves=[]; rn=np.random.default_rng(47)
R.sky=[]; R.suns=[dict(e=.30,c=(1.,.46,.17),way=(.60,-.26,-.76))]; R.world=(1.,.56,.31,.085)          # the last of the light from behind the sheds across the road, and the cloud that holds it
IRON=S('plain',.016,(1.05,1.,.92),res=420,gloss=4.,dull=.28,weave=0); PIPE=S('w_rust',.070,(1.15,1.,.80),res=520,gloss=5.,dull=.24,weave=0); RUST=S('w_rust',.085,(1.25,.95,.70),res=420,gloss=2.,dull=.36,weave=0); RUSTX=V(RUST,rot=1); STEEL=S('w_steel',.060,(1.10,1.,.84),res=420,gloss=4.,dull=.28,weave=0)
ROOF=S('w_roof',.055,(1.05,.92,.78),res=420,gloss=3.,dull=.3,weave=0); DARK=S('plain',.004,(1.,.95,.9),res=40,weave=0); WOOD=S('n_oak',.085,(1.15,1.02,.82),res=480,gloss=1.5,dull=.4,weave=1); WOODX=V(WOOD,rot=1); CREO=S('n_oak',.034,(.95,1.,1.15),res=480,gloss=3.,dull=.3,weave=1); CREOX=V(CREO,rot=1)
CONC=S('w_floor',.10,(1.14,1.,.82),res=420,gloss=2.,dull=.4,weave=4); PANE=S('plain',.5,(1.,.95,.84),kind='glass',res=40,gloss=10.,dull=.06); GLOWS=lambda p,t=(1.,.62,.25),res=260:S('plain',p,t,kind='glow',res=res)
v_=lambda sp,k=.14: V(sp,base=sp['base']*float(np.clip(rn.normal(1,k),.6,1.5)),off=None)
B3=lambda p,q,r,sp,n=8: bar3(R,p,q,r,sp,n)
def light(p,w,c=(1.,.52,.17),r=.05): R.lights.append(dict(at=tuple(map(float,p)),w=w,c=c,r=r))
cub=lambda a,r,u,v,lo=0: cv2.resize(r.random((max(3,int(v)),max(3,int(u)))).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
def bricks(h=.0745,l=.232,g=.011,seed=0,black=.35,pale=.0,spots=()):
    """courses of brick, half a brick over; burnt ones, patched ones, soot under every ledge, lime that has run"""
    def fn(a,u,v,r):
        i=(v/h).astype(int); n=i.max()+2; ro=(i%2)*.5+r.normal(0,.03,n)[i]; fv=v%h; o=np.empty(a.shape[:2],'f'); tone=np.empty((*a.shape[:2],3),'f'); m=int(u[-1]/l)+3; B=r.normal(1,.17,(n,m)); hue=r.normal(0,.07,(n,m)); burn=r.random((n,m))<.10; B=np.where(burn,B*.55,B)
        for k in range(n-1):
            w=np.nonzero(i==k)[0]
            if not len(w): continue
            x=u/l+ro[w[0]]+1; j=x.astype(int); fx=(x-j)*l; du=np.minimum(fx,l-fx); dv=np.minimum(fv[w],h-fv[w]); e=np.minimum(du[None],dv[:,None]); mort=np.clip((g*.62-e)/(g*.35),0,1); t=B[k][j]; hh=hue[k][j]; c=np.stack([t*(1+hh),t*(1-.3*hh),t*(1-hh*.8)],1); tone[w]=c[None]*(1-mort[...,None])+mort[...,None]*np.array([.72,.92,1.05],'f')*.9; tone[w]*=(1-.35*np.exp(-np.clip(e-g*.6,0,1)/.006))[...,None]
        s=cub(a,r,u[-1]*1.1,v[-1]*.55); f=cub(a,r,u[-1]*5,v[-1]*4); drip=cub(a,r,u[-1]*6,v[-1]*.7); k=(1-black*np.clip((s-.42)/.35,0,1))*(.78+.44*f)*(1-.30*np.clip((drip-.55)/.3,0,1)); a=a*tone*k[...,None]
        if pale: q=np.clip((cub(a,r,u[-1]*3,v[-1]*.5)-.66)/.2,0,1)*pale; a=a*(1-q[...,None])+np.array([.24,.20,.15],'f')*q[...,None]
        return a
    return fn
BR=S('w_rust',.165,(1.18,.86,.66),res=620,gloss=.6,dull=.5,soft=.45,weave=0,fn=bricks()); BRL=V(BR,fn=bricks(pale=.5,black=.25)); STONE=S('w_floor',.15,(1.15,1.,.80),res=420,gloss=.6,dull=.5,weave=4)
def corr(w,h_,pitch=.075,deep=.011,up=True):
    """a corrugated sheet: places (rows, columns) in its own plane, and how far out each stands"""
    n=int(round(w/pitch))*4+1; u=np.linspace(0,w,n); return u,deep*np.cos(u/pitch*2*pi)
def tin(W_,u0,u1,y0,y1,sp,out=0.,pitch=.075,deep=.011,sheet=.9,keep=None,tag='shed',ragged=.03):
    """a wall of corrugated sheets, lapped, each its own rust"""
    R.tag=tag; u=u0; E_,N_=E3(W_)
    while u<u1-.05:
        w=min(sheet,u1-u); w=round(w/pitch)*pitch or pitch; us,o=corr(w,0,pitch,deep); lo=y0+(rn.uniform(0,ragged) if ragged else 0); ys=np.linspace(y1,lo,3); P=np.array([[pt(W_,u+x,y,out+d+(.004 if int(u/sheet)%2 else 0)) for x,d in zip(us,o)] for y in ys]); put(R,P,v_(sp,.22),N_,w=w*1.12,h=y1-lo); u+=w
RT=S('w_rust',.085,(1.15,1.02,.84),res=480,gloss=1.5,dull=.34,weave=0,rot=1); ZINC=S('w_roof',.10,(1.02,1.,.90),res=480,gloss=3.,dull=.28,weave=0)
exec(open('hull.py').read())
if os.environ.get('ONLY','')!='hull': exec(open('yard.py').read())
exec(open(BUNG+'/tail.py').read())
