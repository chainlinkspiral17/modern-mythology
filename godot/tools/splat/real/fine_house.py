"""fine_house.py: the front of the seven ten-meter houses as Andy paints it: a garage door a car fits through, on the drive; the front door on its own low stoop beside it; a porch roof
over both on square posts with a cap and a foot; a pot by the door. The set's own lamps are kept and moved along. Side fences of real boards.
Local frame: e to the garage's side along the wall, h up, f out from the wall (the wall stands at f = 0)."""
import numpy as np, math
from fine_car import Skin, lin
WHITE,SLATE,CONC,PLAIN,METAL,FENCE,LEAFY=2,1,3,8,14,5,8
import plan as PL
from plan import HOMES,out,inn
BRICK={}                                                # each house's own brick, set by build.py
def box(S,lo,hi,col,k,r=.006,step=.22):
    """a box with chamfered edges, its faces cut into squares so that light can fall off along them"""
    lo,hi=np.array(lo,float),np.array(hi,float); c,h=(lo+hi)/2,(hi-lo)/2; r=min(r,*(h*.9)); g=[np.linspace(-1,1,max(2,int(np.ceil(2*x/step))+1)) for x in h]
    for ax in range(3):
        u,v=[i for i in range(3) if i!=ax]
        for sg in (-1,1):
            A,B=np.meshgrid(g[u]*(h[u]-r),g[v]*(h[v]-r),indexing='ij'); P=np.zeros(A.shape+(3,)); P[...,u]=A; P[...,v]=B; P[...,ax]=sg*h[ax]; n=np.zeros(3); n[ax]=sg; S.grid(c+P,col,k,N=n)
        for su in (-1,1):                               # the four edges that run along ax
            for sv in (-1,1):
                t=g[ax]*(h[ax]-r); P=np.zeros((len(t),2,3)); P[...,ax]=t[:,None]; P[:,0,u]=su*h[u]; P[:,0,v]=sv*(h[v]-r); P[:,1,u]=su*(h[u]-r); P[:,1,v]=sv*h[v]; n=np.zeros(3); n[u]=su; n[v]=sv; S.grid(c+P,col,k,N=n/np.linalg.norm(n))
def garage(S):
    """the garage door, about the middle of its drive"""
    cream=lin((.86,.83,.76)); door=lin((.88,.86,.81)); conc=lin((.62,.61,.58)); dark=lin((.10,.10,.11))
    # trim round it, four rows of four raised panels, a sill that slopes to the drive
    g0,g1,top=-PL.GAR,PL.GAR,PL.GTOP
    S.grid(np.array([[(g0-.11,.126,-.02),(g1+.11,.126,-.02)],[(g0-.11,.126,.070),(g1+.11,.126,.070)],[(g0-.11,.071,.24),(g1+.11,.071,.24)]]),conc,CONC,N=(0,1,.05))
    box(S,(g0-.11,.07,-.02),(g0,top+.11,.075),cream,WHITE); box(S,(g1,.07,-.02),(g1+.11,top+.11,.075),cream,WHITE); box(S,(g0-.11,top,-.02),(g1+.11,top+.13,.085),cream,WHITE); box(S,(g0-.14,top+.13,-.02),(g1+.14,top+.155,.11),cream,WHITE)
    box(S,(g0-.02,.075,-.10),(g1+.02,.095,.03),dark,PLAIN,.004)
    rows=4; hh=(top-.10)/rows; ring=[(0,.012),(.060,.012),(.071,.003),(.083,.003),(.120,.019),(.136,.020)]        # flat, a groove, the panel swells out of it
    def lines(n,w):                                     # where a net line runs, and which step of the ring it is on
        x=[];k=[]
        for i in range(n):
            for j,(o,_) in enumerate(ring): x.append(i*w+o); k.append(j)
            x.append(i*w+w/2); k.append(5)
            for j,(o,_) in list(enumerate(ring))[::-1]: x.append((i+1)*w-o-(.0008 if j==0 else 0)); k.append(j)
        return np.array(x),np.array(k)
    X,kx=lines(4,(g1-g0)/4); Y,ky=lines(rows,hh); z=np.array([q for _,q in ring])[np.minimum(kx[:,None],ky[None])]; seam=(ky==0)[None]&(np.abs((Y/hh+.5)%1-.5)*hh<.004)[None]; z=np.where(seam,.0012,z); S.grid(np.stack([np.broadcast_to(g0+X[:,None],z.shape),np.broadcast_to(.10+Y[None],z.shape),z],-1),door,WHITE,(0,1.1,-9.))
    m=(g0+g1)/2; box(S,(m-.06,.10+hh*1.5-.012,.014),(m+.06,.10+hh*1.5+.012,.040),dark,METAL,.008); box(S,(m-.012,.10+hh*1.5-.05,.014),(m+.012,.10+hh*1.5+.05,.026),dark,METAL,.006)
def entry(S,color=(.17,.18,.20),potted=True):
    """the front door, its slab, step, posts and roof, about the door's middle"""
    cream=lin((.86,.83,.76)); conc=lin((.62,.61,.58)); dark=lin((.10,.10,.11))
    # the front door: dark, two panels below, nine lit panes above, in a cream frame with a sill
    dk=lin(color); x0,x1,y0,y1=-PL.DOOR,PL.DOOR,.255,2.15; Xc=[(x0+.13,(x0+x1)/2-.05),((x0+x1)/2+.05,x1-.13)]
    def net(cells,lo,hi):                                                                                               # grid lines along one side: rails between, a sunk edge and a swell in each panel
        x=[lo];k=[0]
        for a,b in cells:
            for o,q in ((-.0,0),(.010,1),(.022,1),(.050,2)): x.append(a+o);k.append(q)
            for o,q in ((.050,2),(.022,1),(.010,1),(0,0)): x.append(b-o);k.append(q)
        return np.array(x+[hi]),np.array(k+[0])
    U,ku=net(Xc,x0,x1); V,kv=net([(y0+.17,y0+.80)],y0,y0+.92); z=np.array([.012,.003,.010])[np.minimum(ku[:,None],kv[None])]; S.grid(np.stack([np.broadcast_to(U[:,None],z.shape),np.broadcast_to(V[None],z.shape),z],-1),dk,WHITE,(0,1.,-9.))
    gx,gy=np.linspace(x0+.13,x1-.13,4),np.linspace(y0+1.00,y1-.13,4); box(S,(x0,y0+.92,-.01),(x1,gy[0],.012),dk,WHITE,.002); box(S,(x0,gy[3],-.01),(x1,y1,.012),dk,WHITE,.002); box(S,(x0,gy[0],-.01),(gx[0],gy[3],.012),dk,WHITE,.002); box(S,(gx[3],gy[0],-.01),(x1,gy[3],.012),dk,WHITE,.002)
    for q in gx[1:3]: box(S,(q-.011,gy[0],-.008),(q+.011,gy[3],.009),dk,WHITE,.003)
    for q in gy[1:3]: box(S,(gx[0],q-.011,-.008),(gx[3],q+.011,.009),dk,WHITE,.003)
    S.grid(np.array([[(gx[0],gy[0],+.003),(gx[3],gy[0],+.003)],[(gx[0],gy[3],+.003),(gx[3],gy[3],+.003)]]),lin((.98,.80,.50)),11,N=(0,0,1))
    box(S,(x0-.085,.237,-.02),(x0,y1+.085,.050),cream,WHITE); box(S,(x1,.237,-.02),(x1+.085,y1+.085,.050),cream,WHITE); box(S,(x0-.085,y1,-.02),(x1+.085,y1+.09,.056),cream,WHITE); box(S,(x0-.03,.232,-.02),(x1+.03,.258,.075),dark,METAL,.004)
    # the slab, which ends short of the drive, and a step
    box(S,(-PL.SLAB,-.2,-.02),(PL.SLAB,.235,PL.SLABF),conc,CONC,.018); box(S,(-PL.STEP,-.2,PL.SLABF-.05),(PL.STEP,.150,PL.STEPF),conc,CONC,.018)
    # posts: a foot, a shaft with softened corners, a cap
    def post(e,f,foot): box(S,(e-.125,foot,f-.125),(e+.125,foot+.20,f+.125),cream,WHITE,.010); box(S,(e-.105,foot+.20,f-.105),(e+.105,foot+.235,f+.105),cream,WHITE,.012); box(S,(e-.085,foot+.2,f-.085),(e+.085,2.50,f+.085),cream,WHITE,.010); box(S,(e-.105,2.40,f-.105),(e+.105,2.445,f+.105),cream,WHITE,.012); box(S,(e-.125,2.445,f-.125),(e+.125,2.56,f+.125),cream,WHITE,.010)
    post(-PL.POST,PL.POSTF,.235); post(PL.POST,PL.POSTF,.235)
    # the porch's roof: beam, boarded ceiling, shingles with a small fall, gutter
    e0,e1=-PL.ROOF,PL.ROOF; pf=PL.POSTF
    box(S,(e0+.12,2.54,pf-.10),(e1-.12,2.72,pf+.10),cream,WHITE,.008); box(S,(e0+.12,2.56,-.02),(e0+.24,2.72,pf),cream,WHITE,.008); box(S,(e1-.24,2.56,-.02),(e1-.12,2.72,pf),cream,WHITE,.008)
    n=9; w=(e1-e0-.08)/n
    for i in range(n): box(S,(e0+.04+i*w+.002,2.700,0),(e0+.04+(i+1)*w-.002,2.716,1.98),cream*.92,WHITE,.004)
    P=np.array([[(e0,2.86,-.05),(e1,2.86,-.05)],[(e0,2.755,2.02),(e1,2.755,2.02)]]); S.grid(P,lin((.25,.27,.29)),SLATE,N=(0,.9987,.05)); box(S,(e0,2.72,1.98),(e1,2.765,2.03),cream,WHITE,.006)
    for e in (e0,e1): S.grid(np.array([[(e,2.86,-.05),(e,2.755,2.02)],[(e,2.72,-.05),(e,2.72,2.02)]]),cream,WHITE,N=(1 if e>0 else -1,0,0))
    a=np.linspace(-math.pi,0,9); x=np.array([e0-.02,e1+.02]); g=np.stack([np.stack([np.full(9,q),2.735+.055*np.sin(a),2.085+.055*np.cos(a)],-1) for q in x]); S.grid(g,cream,METAL,(0,2.74,2.085)); S.grid(np.array([[(x[0],2.735,2.03),(x[1],2.735,2.03)],[(x[0],2.775,2.03),(x[1],2.775,2.03)]]),cream,METAL,N=(0,0,1)); box(S,(x[0],2.728,2.132),(x[1],2.746,2.150),cream,METAL,.006)
    # knob, bell, number plate, doormat
    box(S,(x0+.035,1.07,.010),(x0+.095,1.27,.024),lin((.30,.26,.18)),METAL,.01); S.pad((x0+.065,1.12,.062),(.028,.028,.028),lin((.62,.50,.28)),METAL,.026); box(S,(-.36,.236,.24),(.36,.250,.72),lin((.22,.19,.15)),PLAIN,.006)
    # the pot on the slab, on the side away from the garage
    if not potted: return
    a=np.linspace(0,2*np.pi,25)[:-1]; pr=np.array([(.0,.235),(.13,.235),(.145,.30),(.185,.50),(.200,.515),(.200,.565),(.180,.565),(.165,.52),(.0,.52)]); c=np.array([POT[0],0,POT[2]]); S.grid(np.stack([c[0]+np.outer(pr[:,0],np.cos(a)),np.repeat(pr[:,1:],24,1),c[2]+np.outer(pr[:,0],np.sin(a))],-1),lin((.46,.24,.17)),PLAIN,(c[0],.40,c[2]),closed=True)
POT=np.array([-.655,.52,.36])
def picket(L,h,seed,rng=None):
    """a run of board fence L long: boards of their own width, lean and tone, rails and posts behind; local x along, y up, z out"""
    S=Skin(); r=np.random.default_rng(seed); x=0.
    while x<L-.05:
        w=min(r.uniform(.128,.150),L-x); t=h+r.uniform(-.018,.018); z=r.uniform(-.004,.004); tone=r.random(); c=np.array([.12,tone,.07]); q=.016; n=S; lean=r.uniform(-.006,.006)
        A=np.array([(x+.004,0),(x+w-.004,0),(x+w-.004,t-q*1.6),(x+w-.004-q*1.6,t),(x+.004+q*1.6,t),(x+.004,t-q*1.6)]); A[:,0]+=lean*A[:,1]
        for sg in (1,-1):
            z_=z+(.011 if sg>0 else -.011); P=np.column_stack([A,np.full(6,z_)]); T=np.array([[P[0],P[1],P[2]],[P[0],P[2],P[3]],[P[0],P[3],P[4]],[P[0],P[4],P[5]]]); S.T.append(T if sg>0 else T[:,::-1]); S.N.append(np.broadcast_to(np.array([0,0,float(sg)]),T.shape).copy()); S.C.append(np.broadcast_to(c,T.shape).copy()); S.K.append(np.full(4,FENCE))
        for i,j in ((1,2),(2,3),(3,4),(4,5),(5,0)):
            a,b=A[i],A[j]; m=np.array([b[1]-a[1],a[0]-b[0],0]); m/=np.linalg.norm(m); Q=np.array([[(*a,z-.011),(*a,z+.011)],[(*b,z-.011),(*b,z+.011)]]); S.grid(Q,c,FENCE,N=m)
        x+=w
    for y in (.38,h-.32): S.pad((L/2,y,-.035),(L/2,.045,.02),np.array([.12,.35,.07]),FENCE,.006)
    for i in range(int(L/2.4)+1): S.pad((min(i*2.4+.05,L-.05),h/2-.1,-.095),(.045,h/2+.02,.045),np.array([.12,.3,.07]),FENCE,.008)
    return tuple(np.concatenate(x) for x in (S.T,S.N,S.C,S.K))
def flip(P,M,C,K):
    g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f=(g*M.sum(1)).sum(1)<0; P[f]=P[f][:,::-1]; M[f]=M[f][:,::-1]; C=C.copy(); C[f]=C[f][:,::-1]; return P,M,C,K
def houses():
    import yards; r={}; S=Skin(); garage(S); gar=tuple(np.concatenate(x) for x in (S.T,S.N,S.C,S.K))
    for n,h in HOMES.items():
        S=Skin(); entry(S,yards.YARDS[n]['door'],yards.YARDS[n]['porch'] is not None)
        for i,(at,(T,N,C,K)) in enumerate(((h['door'],tuple(np.concatenate(x) for x in (S.T,S.N,S.C,S.K))),(h['drive'],gar))):
            if at is not None: r['%s|%d'%(n,i)]=flip(out(n,T+[at,0,0]),PL.turn(n,N),C,K)
    return r
