"""build.py (works_yard): the country round Frasier's warehouse at dusk, built after Andy's sixteen paintings of it: the kudzu on its chain link, grass and standing water toward the swamp, the cracked road with its poles and wires, the tin sheds and the
scrap across it, freight cars on a rusty spur, the works with their flares to the east and south, cypress with their beards, a few small houses with a lamp lit (draft 1, 2027-01-02). The warehouse itself and its yard (x -25.6..39, z -31..21.6) are a
finer set that stands in this one: tools/splat/warehouse_yard. Measures: v5_cathedral_exterior's less (289, 1.4, -359): x east, z south, the yard at 0.   python3 build.py OUT.real.bin"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__)); W_=open(os.path.join(HERE,'..','river_wharf','build.py')).read().split('# ---- the wharf')[0]
__file__=os.path.join(HERE,'..','river_wharf','build.py'); exec(W_.replace('LEVEL=-5.55','LEVEL=-40.').replace('QY=-2.6','QY=0.')); R=np.random.default_rng(61); up=np.array([0,1.,0]); AM=(1.,.50,.16)
SHINE=[]                                                     # lamps that light what stands near them: place, how much
def glow_on(p,much): SHINE.append((*p,much))
def lit():
    """the light of the lamps near by, laid into the colours once all stands"""
    if not SHINE: return
    L=np.array(SHINE)
    for i in range(len(V)):
        P,Nn=V[i],N[i]; near=(np.abs(P[:,0])<75)&(np.abs(P[:,2])<80)
        if not near.any(): continue
        p,n=P[near],Nn[near]; s=np.zeros(len(p))
        for x,y,z,m in L: d=np.array([x,y,z])-p; r2=(d*d).sum(1); d/=np.sqrt(r2)[:,None]; f=np.abs((n*d).sum(1)) if C[i][0,3]>.3 and C[i][0,3]<.45 else np.maximum((n*d).sum(1),0); s+=m*(.25+.75*f)/(1.5+r2)
        c=C[i].copy(); c[near,:3]*=1+s[:,None]*np.array([1.,.62,.28]); C[i]=c
flat=lambda P,c,k:quad([[P[3],P[2],P[1],P[0]]],c,k)
def ground(x0,x1,z0,z1,y,c,k,step=4.,vary=.15,fall=lambda x,z:0*x):
    xs=np.arange(x0,x1+step*.99,step).clip(x0,x1); zs=np.arange(z0,z1+step*.99,step).clip(z0,z1); X,Z=np.meshgrid(xs,zs); Y=y+fall(X,Z); P=np.stack([X,Y,Z],2); G=np.stack([P[1:,:-1],P[1:,1:],P[:-1,1:],P[:-1,:-1]],2).reshape(-1,4,3); g=np.cross(P[1:,:-1]-P[:-1,:-1],P[:-1,1:]-P[:-1,:-1]).reshape(-1,3) if 0 else None
    quad(G,np.array(c)*R.uniform(1-vary*(1. if k=='stone' else .22),1+vary*(1. if k=='stone' else .22),(len(G),1)),k)
# ---- the lie of the land: the yard is a shelf, the ground west and north of it lies lower and stays wet
def land(x,z): w=np.clip((-26.-x)/7.,0,1); n=np.clip((-32.-z)/8.,0,1); r=np.clip((z-22.5)/2.,0,1); d=np.maximum(w,n); road=np.clip((z-29.)/3.,0,1); return -.62*d*(1-road)+.05*np.sin(x*.31)*np.sin(z*.27+1)*d-.10*r*(1-road)*(1-w)
GR=(.040,.040,.020)
ground(-420,-26.2,-420,31.2,-.03,GR,'ground',7.,.25,land); ground(-26.2,420,-420,-31.5,-.03,GR,'ground',8.,.25,land); ground(39.2,420,-31.5,31.2,-.05,(.048,.042,.026),'ground',6.,.2); ground(-26.2,39.2,21.9,31.2,-.03,(.042,.042,.022),'ground',2.,.2,land)
ground(-420,420,31.2,32.7,-.005,(.052,.045,.032),'ground',1.5,.25); ground(-420,420,32.7,39.3,-.01,(.040,.036,.031),'wet',3.2,.10); ground(-420,420,39.3,40.4,-.005,(.050,.044,.031),'ground',1.5,.25); ground(-420,420,40.4,48.,-.02,(.044,.042,.024),'ground',4.,.22); ground(-420,420,48.,66.,-.01,(.040,.036,.030),'wet',5.,.12); ground(-420,420,66.,420.,-.02,(.042,.040,.025),'ground',9.,.22)
ground(-5.2,3.7,21.6,32.7,.012,(.046,.041,.034),'wet',2.2,.14)                        # the way in, over to the road
for s in (-.11,.11): 
    for x in np.arange(-120,160,7.): ground(x,x+4.2,35.95+s,36.05+s,.0,np.array((.26,.16,.045))*R.uniform(.35,.95),'ground',4.2,.1)
for z in (32.95,39.05):
    for x in np.arange(-120,160,5.): ground(x,x+5*R.uniform(.5,1.),z-.05,z+.05,.0,np.array((.17,.155,.12))*R.uniform(.3,.9),'ground',5.,.1)
# standing water in the low grass
for i in range(46):
    x,z=R.uniform(-75,-30),R.uniform(-60,28); a,b=R.uniform(.8,3.8),R.uniform(.6,2.2); q=np.linspace(0,2*pi,17); k=1+.2*np.sin(q*3+i)+.12*np.sin(q*5+2*i); k[-1]=k[0]; y=float(land(np.array(x),np.array(z)))+.0; P=np.stack([x+a*k*np.cos(q),np.full(17,y+.02),z+b*k*np.sin(q)],1); c=np.repeat([[x,y+.02,z]],16,0); quad(np.stack([P[1:],P[:-1],c,c],1),(.010,.009,.007),'wet')
# ---- grass: blades that stand in tufts and bend with what wind there was
def blades(px,pz,h,col,w=.018,n=None,lean=.35,seed=0,y=None,spread=.12):
    """px,pz: where each tuft stands; n blades each"""
    r=np.random.default_rng(seed); m=len(px); n=n or 7; x=np.repeat(px,n)+r.normal(0,spread,m*n); z=np.repeat(pz,n)+r.normal(0,spread,m*n); hh=np.repeat(h,n)*r.uniform(.45,1.15,m*n); a=r.uniform(0,2*pi,m*n); e=np.stack([np.cos(a),0*a,np.sin(a)],1); b=r.uniform(0,2*pi,m*n); l=np.stack([np.cos(b),0*b,np.sin(b)],1)*(hh*r.uniform(.1,lean*2,m*n))[:,None]+np.array([.10,0,.03])*hh[:,None]; yy=land(x,z)-.04 if y is None else np.full(m*n,y); o=np.stack([x,yy,z],1); ww=w*r.uniform(.6,1.5,m*n)*np.clip(hh/.4,.6,2.2); t1=o+up*(hh*.58)[:,None]+l*.36; t2=o+up*(hh*.96)[:,None]+l; c=np.array(col)*r.uniform(.5,1.5,(m*n,1))*np.stack([r.uniform(.8,1.3,m*n),np.ones(m*n),r.uniform(.6,1.,m*n)],1); nn=np.cross(e,up)*.4+[0,.9,0]
    quad(np.stack([o-e*ww[:,None],o+e*ww[:,None],t1+e*(ww*.75)[:,None],t1-e*(ww*.75)[:,None]],1),c*.62,'leaf',n=nn); quad(np.stack([t1-e*(ww*.75)[:,None],t1+e*(ww*.75)[:,None],t2,t2],1),c,'leaf',n=nn)
def sow(n_t,x0,x1,z0,z1,h,col=(.062,.066,.026),seed=0,keep=None,**k):
    r=np.random.default_rng(seed); x,z=r.uniform(x0,x1,n_t),r.uniform(z0,z1,n_t); f=(np.sin(x*.9+np.sin(z*.7)*1.3)*np.sin(z*.8+1.7)+r.normal(0,.35,n_t))>-.35; x,z=x[f],z[f]
    if keep is not None: q=keep(x,z); x,z=x[q],z[q]
    blades(x,z,h*r.uniform(.55,1.3,len(x))*(1+.35*np.sin(x*.5)*np.sin(z*.6)),col,seed=seed+1,**k)
sow(3600,-44,-26.4,-2,31.3,.62,seed=3,n=6); sow(2600,-44,-26.4,-34,-2,.66,seed=4,n=5); sow(2400,-75,-44,-40,31.3,.75,seed=5,n=4,w=.035); sow(2200,-26,39,21.9,31.,.34,seed=6,keep=lambda x,z:(x<-5.3)|(x>3.8),n=5); sow(1500,-60,60,40.5,48,.42,seed=7,n=5); sow(900,-44,-30,24,31.4,.5,seed=8,n=7); sow(1500,-26,30,-44,-31.6,.7,seed=9,n=5,w=.03); sow(900,39.3,60,-30,31,.45,seed=10,n=5,w=.03)
sow(420,-43,-36,40.5,44,.55,seed=12,n=8)
sow(6500,-26,39,21.9,31.6,.26,seed=13,n=5,w=.026,col=(.070,.066,.028),keep=lambda x,z:(x<-5.3)|(x>3.8)); sow(1300,-75,70,31.3,32.9,.22,seed=14,n=6,keep=lambda x,z:(x<-5.4)|(x>3.9)); sow(1500,-75,70,39.1,40.9,.26,seed=15,n=6); sow(1700,-75,-26,24,31.5,.5,seed=16,n=5)
# the road has split where it was patched, and something grows in every split
for i in range(26):
    x=R.uniform(-62,48); z=R.uniform(33.2,38.8); a=R.uniform(-.5,.5)+(1.57 if R.random()<.45 else 0); l=R.uniform(1.2,4.); t=np.arange(0,l,.13); px=x+np.cos(a)*t+.12*np.sin(t*3+i); pz=z+np.sin(a)*t+.10*np.sin(t*4.3+i); g=(pz>32.8)&(pz<39.2)&(R.random(len(t))<.62); px,pz=px[g],pz[g]
    blades(px,pz,np.full(len(px),.14)*R.uniform(.4,1.3,len(px)),(.060,.064,.026),w=.009,n=4,lean=.5,seed=700+i,y=0.,spread=.06); q=np.stack([x+np.cos(a)*t+.12*np.sin(t*3+i),0*t+.004,z+np.sin(a)*t+.10*np.sin(t*4.3+i)],1); e=np.array([-np.sin(a),0,np.cos(a)])*.022; quad(np.stack([q[:-1]-e,q[:-1]+e,q[1:]+e,q[1:]-e],1),(.008,.007,.005),'ground')
def reeds(x,z,n,h,seed): r=np.random.default_rng(seed); blades(x+r.normal(0,.5,n),z+r.normal(0,.5,n),np.full(n,h),(.070,.060,.028),w=.014,n=3,lean=.15,seed=seed,spread=.05)
for i in range(60): reeds(R.uniform(-62,-29),R.uniform(-40,29),9,R.uniform(.9,1.6),500+i)
# weeds in the yard's joints, along the walls and round whatever has stood there for years
def weeds(pts,h,seed,col=(.058,.066,.024),n=6): pts=np.array(pts); blades(pts[:,0],pts[:,1],np.full(len(pts),h)*np.random.default_rng(seed).uniform(.35,1.3,len(pts)),col,w=.010,n=n,lean=.5,seed=seed,y=0.,spread=.07)
xs=np.linspace(-25.6,39,22); zs=np.linspace(0,21.6,7); J_=[]
for x in xs[1:-1]:
    a=R.random()
    for z in np.arange(.6,21.4,.16):
        if a<.75 and np.sin(z*.8+x*2.)+R.normal(0,.5)>.55: J_.append((x+R.normal(0,.05),z))
for z in zs[1:-1]:
    for x in np.arange(-25.4,38.8,.16):
        if np.sin(x*.55+z*3.)+R.normal(0,.5)>.5 and not(5.2<x<9.8 and z<5): J_.append((x,z+R.normal(0,.05)))
xw=np.linspace(-25.6,0,9); zw=np.linspace(-31,0,10)
for x in xw[1:-1]:
    for z in np.arange(-30.6,-.2,.2):
        if np.sin(z*.7+x*2.)+R.normal(0,.5)>.6: J_.append((x+R.normal(0,.05),z))
for z in zw[1:-1]:
    for x in np.arange(-25.4,-.5,.2):
        if np.sin(x*.6+z*3.)+R.normal(0,.5)>.6: J_.append((x,z+R.normal(0,.05)))
weeds(J_,.17,31); F_=[]
for x in np.arange(.2,23.4,.11):
    if not 5.5<x<9.4: F_.append((x,.42+abs(R.normal(0,.10))))
for z in np.arange(-30.5,-.2,.11): F_.append((-.34-abs(R.normal(0,.12)),z))
weeds(F_,.30,32,n=6); weeds([(3.9+.3*np.cos(a),8.4+.3*np.sin(a)) for a in np.linspace(0,6,16)]+[(-24.7+.35*np.cos(a),-5.2+.35*np.sin(a)) for a in np.linspace(0,6,16)],.36,33); weeds([(x,21.35+R.normal(0,.12)) for x in np.arange(-25.5,39,.1) if not -5.3<x<3.8],.36,34); weeds([(-25.4+R.normal(0,.14),z) for z in np.arange(-31,21.5,.09)],.42,35)
# ---- leaves of the kudzu: three lobes, folded down the middle, turned to the light
def kudzu(p,way,size,seed,col=(.030,.044,.013)):
    """p (n,3) where each leaf sits, way (n,3) or (3,): out of what it grows on"""
    r=np.random.default_rng(seed); p=np.atleast_2d(p); n=len(p); w=np.broadcast_to(np.asarray(way,float),(n,3))+r.normal(0,.55,(n,3))+[0,.25,0]; w/=np.linalg.norm(w,axis=1,keepdims=True); d=np.cross(w,np.cross([0,-1.,0],w))+r.normal(0,.35,(n,3)); d-=w*(d*w).sum(1,keepdims=True); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; s=np.cross(w,d); z=size*r.uniform(.5,1.3,(n,1)); o=p+w*r.uniform(0,.06,(n,1)); m=o+d*z*.55-w*z*.06; tip=o+d*z*1.05-w*z*.16; c=np.array(col)*r.uniform(.45,1.45,(n,1))*np.stack([r.uniform(.8,1.35,n),np.ones(n),r.uniform(.6,1.1,n)],1)
    for q in (-1,1): a=o+s*q*z*.30+d*z*.02+w*z*.04; b=m+s*q*z*.56+w*z*.05; quad(np.stack([o,a,b,m],1)[:,::1 if q<0 else -1],c*(1. if q<0 else .84),'leaf',n=w+s*q*.35); quad(np.stack([m,b,tip+s*q*z*.05,tip],1)[:,::1 if q<0 else -1],c*(1. if q<0 else .84),'leaf',n=w+s*q*.35)
# ---- chain link on pipe posts, and what has grown over it
def fence(a,b,seed,cover,h=1.95,size=.15,mesh=.075,dense=230.,far=False):
    """cover(u): how deep the kudzu lies on it there, 0 to 1"""
    r=np.random.default_rng(seed); a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; E=p3(e,0.); D=np.array([-e[1],0,e[0]]); g=lambda u:p3(a+e*u,0.); y0=lambda u:float(land(np.array((a+e*u)[0]),np.array((a+e*u)[1]))); PC=(.095,.075,.052); n=max(1,round(L/3.)); U=np.linspace(0,L,n+1)
    P=np.array([g(u)+up*y0(u) for u in U]); rod(P,P+up*(h+.05),.034,PC,n=7); [lamp for _ in ()]; rod(P[:-1]+up*h,P[1:]+up*h,.022,PC,n=6); rod(P[:-1]+up*.06,P[1:]+up*.06,.008,PC,n=3)
    if mesh:
        t=np.arange(-h,L,mesh)
        for s in (1,-1):                                    # the wires, each way
            A=np.stack([t,np.zeros_like(t)],1); B=np.stack([t+h,np.full_like(t,h)],1); lo=np.clip(-t/h,0,1); hi=np.clip((L-t)/h,0,1); k=hi>lo+.01; A_=A+(B-A)*lo[:,None]; B_=A+(B-A)*hi[:,None]; A_,B_=A_[k],B_[k]; fx=(lambda x:x) if s>0 else (lambda x:L-x); ya=np.array([y0(float(np.clip(fx(x),0,L))) for x in A_[:,0]]); yb=np.array([y0(float(np.clip(fx(x),0,L))) for x in B_[:,0]]); pa=np.array([g(fx(x)) for x in A_[:,0]])+up*(A_[:,1]+ya)[:,None]+D*.006*s; pb=np.array([g(fx(x)) for x in B_[:,0]])+up*(B_[:,1]+yb)[:,None]+D*.006*s; rod(pa,pb,.0032,(.13,.11,.085),n=3)
    m=int(dense*L*h); u=r.uniform(0,L,m); v=r.uniform(0,1,m); c=cover(u); k=r.random(m)<c*(1-.55*(1-v)*(c<.55)); u,v,c=u[k],v[k],c[k]; side=np.where(r.random(len(u))<.5,1.,-1.); thick=r.uniform(.02,1.,len(u))**.7*(.10+.42*c*(.5+.5*np.sin(u*1.1+v*2.))); top=h*(1.02+.16*c); p=np.stack([(a+e*x) for x in u]); p=np.stack([p[:,0],land(p[:,0],p[:,1])+.05+v*top,p[:,1]],1)+D*(side*thick)[:,None]; kudzu(p,D*side[:,None]*.9+up*.35,size,seed+1)
    w=int(L*5); u=r.uniform(0,L,w)                          # its ropes, and the ends that hang over
    for x in u[:int(L*2.)]:
        if r.random()<cover(np.array([x]))[0]: q=np.linspace(0,1,7); s=r.choice([-1,1]); P=np.array([g(float(np.clip(x+.5*np.sin(t*3+x),0,L)))+up*(y0(float(np.clip(x,0,L)))+t*h*1.02)+D*s*(.05+.10*np.sin(t*9+x)) for t in q]); rod(P[:-1],P[1:],r.uniform(.006,.016),(.050,.040,.024),n=4)
    k=u[int(L*2.):]; k=k[r.random(len(k))<cover(k)*.8]
    for x in k: l=r.uniform(.3,1.1); s=r.choice([-1,1]); q=np.linspace(0,1,6); P=np.array([g(x)+up*(y0(x)+h*1.08-l*t*t)+D*s*(.1+.34*np.sin(t*1.6)) for t in q]); rod(P[:-1],P[1:],.005,(.05,.05,.026),n=3); kudzu(np.repeat(P[1:],3,0)+r.normal(0,.05,(15,3)),D*s+up*.2,size*.8,int(r.integers(1<<30)))
wave=lambda a,b,c=0.:lambda u:np.clip(-.05+1.5*a*np.sin(u*b+c)+.62*np.sin(u*b*2.7+c*2)+.25*np.sin(u*b*5.3+c),0.,1.)
fence((-25.9,21.7),(-25.9,-31.2),71,lambda u:np.clip(.62+.38*np.sin(u*.31+.6)+.25*np.sin(u*.93+1.)-.35*np.exp(-((u-20)/2.2)**2),.03,1.)); fence((-25.9,21.7),(-5.3,21.7),72,lambda u:np.clip(.95*np.exp(-((u-2)/2.2)**2)+.8*np.exp(-((u-11.5)/1.3)**2)+.55*np.exp(-((u-16.2)/.8)**2)+1.*np.exp(-((u-20.4)/.9)**2)+.10*np.sin(u*2.),0,1)); fence((3.8,21.7),(39.2,21.7),73,wave(.5,.42,.4)); fence((39.2,21.7),(39.2,-22.),74,wave(.45,.35,2.),mesh=.11,dense=110,size=.20); fence((-25.9,-31.2),(0,-31.4),75,wave(.3,.4,.2),mesh=.11,dense=120,size=.20)
fence((-46,49),(34,49),76,lambda u:np.where((u>38)&(u<47),0.,wave(.5,.33,2.6)(u)),mesh=.12,dense=90,size=.22) if 0 else (fence((-60,48.6),(-9,48.6),76,wave(.5,.33,2.6),mesh=.12,dense=95,size=.22),fence((-1,48.6),(44,48.6),77,wave(.5,.37,.6),mesh=.12,dense=95,size=.22))
# what has climbed the warehouse: up its west wall, over the corner of the front
def climb(at,w,h,out,n,seed,size=.17,hang=.0):
    """a curtain of it on a wall: at the foot's middle, w wide at the foot, h high; out: the wall's way"""
    r=np.random.default_rng(seed); out=np.array(out,float); e=np.cross(up,out); v=r.uniform(0,1,n)**.85; u=r.normal(0,1,n)*(w/2)*(1-.55*v)*(1+.35*np.sin(v*9+seed)); k=(np.sin(u*2.3+v*7)*np.sin(v*11+u)+r.normal(0,.4,n))>-.45; u,v=u[k],v[k]; p=np.array(at)+e*u[:,None]+up*(v*h)[:,None]+out*(r.uniform(.02,.34,len(u))*(1-.4*v))[:,None]; kudzu(p,out+up*.25,size,seed+1)
    for i in range(int(w*5)): x=r.normal(0,w*.3); q=np.linspace(0,1,12); P=np.array([np.array(at)+e*(x*(1-.4*t)+.25*np.sin(t*6+i))+up*(t*h*r.uniform(.6,1.))+out*.05 for t in q]); rod(P[:-1],P[1:],r.uniform(.008,.024),(.046,.038,.024),n=4)
climb((-.26,0,-13.6),3.4,11.6,(-1,0,0),5200,81); climb((-.24,0,-10.9),1.5,4.2,(-1,0,0),1100,82); climb((23.2,0,.36),1.9,9.6,(0,0,1),2400,83); climb((.9,0,.30),1.1,3.0,(0,0,1),620,84); climb((-.24,0,-.8),.9,2.4,(-1,0,0),420,85); climb((23.75,0,-6.),5.,10.5,(1,0,0),2600,86,.22); climb((14.55,0,.62),1.0,2.2,(0,0,1),380,87)
for i,(x,z,s) in enumerate(((-7.6,21.9,1.3),(6.2,22.1,1.5),(-26.3,8.5,1.2),(-26.4,-12.,1.6),(-2.6,-16.6,.9),(38.4,16.,1.6),(12.5,22.1,1.2),(-20.,22.,1.3),(-1.2,-7.1,.7))):
    r=np.random.default_rng(900+i); d=r.normal(0,1,(int(900*s),3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d[:,1]=np.abs(d[:,1]); kudzu(np.array([x,0,z])+d*r.uniform(.5,1.,(len(d),1))**.5*np.array([.85,.95,.85])*s,d,.17,910+i)
# ---- trees: cypress that stand in the wet with their beards, oaks, and the wall of woods behind
def beard(c,s,n,l,seed):
    """grey moss: thin threads in bunches, each bunch its own length"""
    r=np.random.default_rng(seed); a=r.uniform(0,2*pi,n); k=r.uniform(.15,1.,n)**.5; o=np.stack([c[0]+np.cos(a)*k*s[0],c[1]+r.uniform(-.1,.3,n),c[2]+np.sin(a)*k*s[2]],1); ll=l*r.uniform(.3,1.5,n); m=5; o=np.repeat(o,m,0)+r.normal(0,.07,(n*m,3)); ll=np.repeat(ll,m)*r.uniform(.5,1.1,n*m); w=r.uniform(.012,.035,n*m); t=r.uniform(0,pi,n*m); e=np.stack([np.cos(t),0*t,np.sin(t)],1)*w[:,None]; q=o-np.stack([r.normal(-.04,.05,n*m),ll,r.normal(-.02,.05,n*m)],1); mid=(o+q)/2+r.normal(0,.03,(n*m,3)); cc=np.array((.060,.056,.040))*r.uniform(.55,1.25,(n*m,1)); hn=np.stack([np.cos(t*2),0*t+.25,np.sin(t*2)],1)      # they hang: light comes to them from the side, whether one looks up at them or down
    quad(np.stack([o-e,o+e,mid+e*.9,mid-e*.9],1),cc,'leaf',n=hn); quad(np.stack([mid-e*.9,mid+e*.9,q,q],1),cc*.9,'leaf',n=hn)
moss=lambda c,s,n,l,seed: beard(c,s,max(1,int(n*.34)),l*.8,seed)
def trunk(ax,rr,foot,col,seed,n=26):
    """one trunk, thinning without a step: ax its middle line, rr how thick there, foot how much the folds of its foot stand out there; bark in long strips"""
    r=np.random.default_rng(seed); a=np.linspace(0,2*pi,n+1); w=1+.34*np.sin(a*5+r.uniform(0,6))+.18*np.sin(a*3+r.uniform(0,6))+.08*np.sin(a*8); w[-1]=w[0]; d=np.stack([np.cos(a),0*a,np.sin(a)],1); k=1+foot[:,None]*(w-1)[None]; P=ax[:,None]+d[None]*(rr[:,None]*k)[...,None]; c=np.array(col)*r.uniform(.55,1.45,(1,n,1))*r.uniform(.95,1.05,(len(ax)-1,n,1))*np.clip(.75+.35*(k[:-1,:-1]-1)/.3*foot[:-1,None].clip(.3)+.25,.45,1.4)[...,None]
    m=(d[:-1]+d[1:])/2; nn=np.broadcast_to(m[None]+[0,.06,0],(len(ax)-1,n,3)); quad(np.stack([P[:-1,1:],P[:-1,:-1],P[1:,:-1],P[1:,1:]],2).reshape(-1,4,3),c.reshape(-1,3),'leaf',n=nn.reshape(-1,3))
def cypress(x,z,h,seed,near=1.):
    r=np.random.default_rng(seed); y=float(land(np.array(x),np.array(z)))-.1; B_=(.050,.038,.026); q=np.linspace(0,1,9); lean=r.normal(0,.03,2); ax=np.array([[x+lean[0]*h*t,y+h*.93*t,z+lean[1]*h*t] for t in q]); rr=h*.030*(1-.82*q)+h*.055*np.exp(-q*h/1.3)
    if near>.6:
        y_=np.r_[np.linspace(0,.30,9),np.linspace(.36,1.,9)]; A=np.stack([np.interp(y_,q,ax[:,k]) for k in range(3)],1); A[:,0]+=.012*h*np.sin(y_*9+seed); A[:,2]+=.012*h*np.cos(y_*7+seed*2); trunk(A,h*.030*(1-.93*y_)+h*.060*np.exp(-y_*h/1.15),np.exp(-y_*h/2.2),(.047,.039,.030),seed+5)
    else: rod(ax[:-1],ax[1:],rr[:-1],B_,n=6)
    for i in range(7 if near>.6 else 0): a=r.uniform(0,6.28); d=h*r.uniform(.05,.11); rod([x+d*np.cos(a),y-.1,z+d*np.sin(a)],[x+d*np.cos(a)*.9,y+r.uniform(.3,.9),z+d*np.sin(a)*.9],[.07],B_,n=5)
    m=r.integers(11,16)
    for i in range(m):
        t=.34+.62*(i+r.uniform(0,.6))/m; o=np.array([np.interp(t,q,ax[:,k]) for k in range(3)]); a=i*2.4+r.uniform(-.4,.4); l=h*(.30-.20*(t-.34)/.62)*r.uniform(.7,1.15); e=o+np.array([np.cos(a)*l,h*.045*r.uniform(-.2,1.3),np.sin(a)*l]); mid=(o+e)/2+up*l*.10; rod([o,mid],[mid,e],[h*.0085*(1.2-t),h*.0045],B_,n=5)
        for f in (.55,1.): c=o+(e-o)*f+up*l*.08*(1 if f<1 else 0); s=(l*.40,l*.13,l*.40); leaves(c,s,int((330 if near>.6 else 90)*max(near,.5)),.105*h/11/max(near,.4)**.5,(.026,.032,.012),seed*17+i*2+int(f)); beard(c-up*.1,s,int((15 if near>.6 else 5)*max(near,.5)),h*.11,seed*19+i*2+int(f)) if r.random()<.62 else None
for i,(x,z,h) in enumerate(((-37.5,18.5,13.),(-41.,7.,15.),(-34.5,-9.,12.),(-47.,-3.,16.),(-43.,-19.,14.),(-36.,-27.,15.5),(-52.,14.,15.),(-54.,29.,13.),(-58.,-14.,17.))): cypress(x,z,h,1000+i,1.)
for i in range(34): a=R.uniform(-.2,1.25); d=R.uniform(62,120); cypress(-26-d*np.cos(a),-20-d*np.sin(a)*1.1+30*(a<.1),R.uniform(13,20),1100+i,.5)
for i,(x,z,h) in enumerate(((-52,54,11),(-66,50,12),(48,58,11),(60,24.5,10.),(-31,-46,11))): oak(x,-.1,z,h,1200+i,.8,1.5)
def woods(a,b,seed,rows=3,h=(11,19)):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([e[1],-e[0]]); r=np.random.default_rng(seed)
    for k in range(rows):
        for t in np.arange(0,L,7.):
            q=a+e*(t+r.uniform(-3,3))+n*(k*9+r.uniform(-3,3)); hh=r.uniform(*h)*(1+.12*k)
            for f,wi in ((.42,1.),(.60,1.05),(.77,.8),(.92,.5)):      # a dark heart, and its edge is leaves: a crown has no outline of its own
                c=p3(q+r.normal(0,1.5,2),hh*f); s_=(r.uniform(2.6,4.2)*wi,hh*.13,r.uniform(2.6,4.2)*wi); blob(c,(s_[0]*.72,s_[1]*.8,s_[2]*.72),(.026,.027,.012),int(r.integers(1<<30)),(8,5)); leaves(c,(s_[0]*1.22,s_[1]*1.35,s_[2]*1.22),80 if k<2 else 50,.80,(.030,.032,.014),int(r.integers(1<<30)))
            rod(p3(q,-1),p3(q,hh*.5),.3,(.03,.024,.018)); moss(p3(q,hh*.62),(4.5,hh*.12,4.5),14,3.,int(r.integers(1<<30)))
woods((-150,60),(-150,-90),1300,3); woods((-150,-90),(-60,-170),1301,3); woods((-60,-170),(40,-185),1302,3); woods((-180,150),(-60,170),1303,3); woods((-60,172),(70,178),1304,2)
# ---- poles and their wires along the road, and a line that crosses to the works
PL=[(x,30.0) for x in (-99,-71,-43,-15,13,41,69,97,125,160)]
for x,z in PL:
    o=np.array([x,0.,z]); rod([o,o+up*5],[o+up*5,o+up*10.6],[.17,.14],(.046,.036,.027),n=9); [rod(o+up*y-[0,0,l],o+up*y+[0,0,l],.055,(.046,.036,.027),n=4) for y,l in ((10.0,1.25),(9.1,1.0))]; [rod(o+up*(y+.05)+[0,0,l],o+up*(y+.22)+[0,0,l],.04,(.12,.16,.14),n=5) for y,l in ((10.,-1.15),(10.,-.4),(10.,.5),(10.,1.15),(9.1,-.9),(9.1,.9))]
    if int(x)%56==13 or int(x) in (-43,69): e=o+np.array([.0,8.1,1.9]); rod(o+up*7.9,e,.035,(.05,.045,.04),n=5); lamp(e-up*.1,.50,1.7,AM,1.); glow_on(e-up*.2,170.)
for (x0,z0),(x1,z1) in zip(PL[:-1],PL[1:]):
    u=np.linspace(0,1,13)
    for y,l in ((10.2,-1.15),(10.2,-.4),(10.2,.5),(10.2,1.15),(9.3,-.9),(9.3,.9)): P=np.stack([x0+(x1-x0)*u,y-1.05*4*u*(1-u)*(1+.1*l),np.full(13,z0+l)],1); rod(P[:-1],P[1:],.013,(.012,.011,.010),n=3)
for y,l in ((9.9,-.3),(9.9,.3)): u=np.linspace(0,1,11); P=np.stack([13+(9.6-13)*u,y+(11.4-y)*u-1.1*4*u*(1-u),30+l+(.5-30)*u],1); rod(P[:-1],P[1:],.011,(.012,.011,.010),n=3)
# ---- the tin sheds across the road: ribbed walls, lit windows with what stands in them, roofs of sheet; a tower of water over one
RU=[(.105,.062,.042),(.118,.090,.066),(.096,.072,.054),(.112,.064,.042),(.108,.092,.074),(.080,.054,.040)]
def shed(cx,cz,w,d,h,yaw=0.,wins=(),doors=(),seed=0,lamps=(),rise=None,rib=.30,near=True):
    """its front (long side) toward -D ... w along, d deep; wins/doors: (from the middle, half wide, low, high) on the side that looks at the yard"""
    r=np.random.default_rng(seed); cs,sn=np.cos(yaw),np.sin(yaw); E=np.array([cs,0,-sn]); D=np.array([-sn,0,-cs]); o=np.array([cx,0.,cz]); rs=rise or d*.20
    def wall(c,e,n,l,hh,top=None,holes=()):
        m=int(l/rib); x=np.linspace(-l/2,l/2,m+1); sheet=r.integers(0,len(RU),int(l/.9)+2); k_=r.uniform(.75,1.2,int(l/.9)+2)
        for a,b in zip(x[:-1],x[1:]):
            xm=(a+b)/2; j=int((xm+l/2)/.9); col=np.array(RU[sheet[j]])*k_[j]; ys=[(0.,hh)]
            for ho in holes:
                if ho[0]-ho[1]<xm<ho[0]+ho[1]: ys=[(0.,ho[2]),(ho[3],hh)]
            ta,tb=(top(a),top(b)) if top else (hh,hh)
            for y0,y1 in ys:
                if y1-y0<.02: continue
                ya,yb=(ta,tb) if y1==hh else (y1,y1); q=[c+e*a+up*y0,c+e*(a+rib*.5)+up*y0+n*.05,c+e*b+up*y0]; t=[c+e*a+up*ya,c+e*(a+rib*.5)+up*((ya+yb)/2)+n*.05,c+e*b+up*yb]; lo=.55 if y0==0 else 1.; G=[[q[0],q[1],t[1],t[0]],[q[1],q[2],t[2],t[1]]]; quad(G,np.array([col*.82,col*1.12])*r.uniform(.85,1.1),'iron')
    f=o+D*d/2; wall(f,-E,D,w,h,None,[(-a,b,c,e) for a,b,c,e in wins]+[(-a,b,0.,e) for a,b,e in doors]); wall(o-D*d/2,E,-D,w,h); gb=lambda x:h+rs*(1-abs(x)/(d/2)); wall(o+E*w/2,D if 1 else 0,E,d,h,gb) ; wall(o-E*w/2,-D,-E,d,h,gb)
    for s in (-1,1):                                        # the roof: sheets, each its rust
        for a in np.arange(-w/2-.4,w/2+.4,1.0): e0=o+E*a+D*s*(d/2+.55)+up*(h-.14); e1=e0+E*1.0; t0=o+E*a+up*(h+rs); t1=t0+E*1.0; col=np.array(r.choice([0,1,2])==0 and (.078,.050,.036) or (.068,.060,.050))*r.uniform(.75,1.2); q=[e0,e1,t1,t0] if s>0 else [e1,e0,t0,t1]; m=(np.array(q[0])+q[3])/2,(np.array(q[1])+q[2])/2; quad([[q[0],q[1],m[1],m[0]],[m[0],m[1],q[2],q[3]]],np.array([col,col*r.uniform(.8,1.2)]),'iron'); rod(e0+up*.02,t0+up*.02,.03,col*.8,n=4)
    rod(o-E*(w/2+.4)+up*(h+rs+.03),o+E*(w/2+.4)+up*(h+rs+.03),.10,(.09,.08,.07),n=6); box(o+E*w*.22+up*(h+rs*.9),(1.,1.5,1.),yaw,(.08,.065,.05),'stone')
    for a,b,y0,y1 in wins:                                  # the room behind: a lit back wall, what stands before it, the bars
        c=f+E*a; g=lambda x,y,z:c+E*x+up*y-D*z; lit_=R.uniform(.75,1.15); m=3; quad([[g(b,y0+(y1-y0)*i/m,1.1),g(-b,y0+(y1-y0)*i/m,1.1),g(-b,y0+(y1-y0)*(i+1)/m,1.1),g(b,y0+(y1-y0)*(i+1)/m,1.1)] for i in range(m)],np.array([[.60,.30,.095],[.95,.52,.17],[.85,.44,.13]])*lit_*.62,'glow')
        for s in (-1,1): quad([[g(s*b,y0,0),g(s*b,y0,1.1),g(s*b,y1,1.1),g(s*b,y1,0)]],(.16,.09,.045),'iron')
        quad([[g(b,y0,0),g(-b,y0,0),g(-b,y0,1.1),g(b,y0,1.1)]],(.14,.08,.04),'iron'); x=-b+.1
        while x<b-.2: ww=r.uniform(.15,.7); hh=r.uniform(.2,.75)*(y1-y0); quad([[g(x+ww,y0,.9),g(x,y0,.9),g(x,y0+hh,.9),g(x+ww,y0+hh,.9)]],(.05,.030,.016),'iron'); x+=ww+r.uniform(.05,.5)
        for i in range(r.integers(1,3)): p=g(r.uniform(-b*.7,b*.7),y1-.35,.5); lamp(p,.20,1.2,(1.,.66,.28),1.2)
        n=max(3,int(b*2/.42)); [rod(g(x,y0,0),g(x,y1,0),.022,(.05,.036,.026),n=4) for x in np.linspace(-b,b,n+1)]; [rod(g(-b,y,0),g(b,y,0),.022,(.05,.036,.026),n=4) for y in np.linspace(y0,y1,max(3,int((y1-y0)/.45))+1)]; lamp(c+up*(y0+y1)/2+D*1.2,.9,.42,(1.,.56,.20),1.6); glow_on(c+up*(y0+y1)/2+D*.8,26.*b)
    for a,b,y1 in doors: c=f+E*a-D*.12; quad([[c+E*b,c-E*b,c-E*b+up*y1,c+E*b+up*y1]],(.065,.062,.056),'iron'); [rod(c+E*x+D*.03,c+E*x+D*.03+up*y1,.03,(.05,.048,.044),n=4) for x in np.linspace(-b,b,7)]; rod(f+E*(a-b-.3)+up*(y1+.12)+D*.08,f+E*(a+b+1.6)+up*(y1+.12)+D*.08,.05,(.07,.05,.04),n=5)
    for a,y in lamps: p=f+E*a+up*y+D*.7; rod(f+E*a+up*(y+.1),p+up*.1,.03,(.06,.05,.04),n=5); lamp(p,.42,1.7,AM,1.); glow_on(p-up*.1,90.)
# fronts look to -z (at the yard)
shed(17.,57.,28.,13.,4.9,0.,wins=((-9.5,2.4,1.1,3.6),(6.,1.9,1.1,3.5)),doors=((-3.6,2.,3.7),),seed=1,lamps=((11.5,4.3),(-13.,4.1))); shed(-20.,58.,30.,12.,4.4,0.,wins=((1.5,2.2,1.,3.3),(-11.,1.6,1.2,3.1)),doors=((7.,1.9,3.4),(-6.,1.3,2.9)),seed=2,lamps=((3.9,3.9),)); shed(56.,62.,22.,12.,4.2,.06,wins=((3.,2.2,1.,3.1),),doors=((-4.,2.,3.3),),seed=3,lamps=((-8.,3.8),)); shed(-62.,64.,24.,12.,4.4,-.1,wins=((5.,2.,1.,3.1),),seed=4,lamps=((0.,3.8),))
shed(33.5,47.2,6.,4.,2.6,0.,wins=(),doors=((1.2,.55,2.05),),seed=5,lamps=((0.,2.4),),rise=.6)
def drum_(c,ra,h,col,n=18,cap=.22): a=np.linspace(0,2*pi,n+1); x,y,z=c; S_=lambda r,yy:np.stack([x+r*np.cos(a),np.full(n+1,y+yy),z+r*np.sin(a)],1); K=[S_(ra,0),S_(ra,h*.33),S_(ra,h*.34),S_(ra,h*.67),S_(ra,h*.68),S_(ra,h)]; [quad(np.stack([p[1:],p[:-1],q[:-1],q[1:]],1),np.array(col)*R.uniform(.72,1.2,(n,1)),'iron') for p,q in zip(K[:-1],K[1:])]; A,B=S_(ra*1.02,h),S_(.02,h+ra*cap); quad(np.stack([A[1:],A[:-1],B[:-1],B[1:]],1),np.array(col)*.7,'iron')
def watertower(x,z,h,k=1.,y=0.,col=(.16,.11,.075)):
    c=np.array([x,y,z]); n=6; a=np.arange(n)*2*pi/n+.3; A=np.stack([x+3.4*k*np.cos(a),np.full(n,y),z+3.4*k*np.sin(a)],1); B=np.stack([x+2.5*k*np.cos(a),np.full(n,y+h),z+2.5*k*np.sin(a)],1); I=(.07,.052,.038); rod(A,B,.15*k,I); M=[A+(B-A)*f for f in (.0,.34,.67,1.)]; [rod(p,np.roll(p,-1,0),.07*k,I,n=4) for p in M[1:]]; [(rod(p,np.roll(q,-1,0),.035*k,I,n=3),rod(np.roll(p,-1,0),q,.035*k,I,n=3)) for p,q in zip(M[:-1],M[1:])]; rod(c,c+up*h,.28*k,I,n=8); drum_((x,y+h,z),3.3*k,4.6*k,col,20,.42); q=np.linspace(0,2*pi,21); P=np.stack([x+3.9*k*np.cos(q),np.full(21,y+h+.1),z+3.9*k*np.sin(q)],1); rod(P[:-1]+up*1.,P[1:]+up*1.,.03,I,n=4); rod(P[:-1],P[:-1]+up*1.,.03,I,n=4); P2=P.copy(); P2[:,0]=x+3.2*k*np.cos(q); P2[:,2]=z+3.2*k*np.sin(q); quad(np.stack([P[1:],P[:-1],P2[:-1],P2[1:]],1),I,'iron'); lamp(c+up*(h+6.8*k),.45,.5,(1.,.2,.12),0)
watertower(-33.,74.,11.5,1.,col=(.15,.115,.085)); watertower(92.,-96.,24.,1.1); watertower(-88.,-104.,21.,.9)
# ---- scrap between the sheds: shells of cars, sheet, drums, a van
def wreck(x,z,yaw,col,y=0.,tilt=0.,seed=0):
    n=len(V); sedan(0,0,0,0.,col,seed); c,s=np.cos(tilt),np.sin(tilt); T_=np.array([[1,0,0],[0,c,-s],[0,s,c]]); c,s=np.cos(yaw),np.sin(yaw); M=np.array([[c,0,s],[0,1,0],[-s,0,c]])@T_
    for i in range(n,len(V)): V[i]=V[i]@M.T+[x,y,z]; N[i]=N[i]@M.T
OX=[(.075,.036,.021),(.090,.046,.025),(.056,.032,.021),(.070,.056,.043),(.080,.030,.017)]
for i in range(20): r_=i//8; wreck(-1.4+R.normal(0,2.2),54.5+R.uniform(-3,6),R.uniform(0,6.28),OX[i%5],r_*1.15+R.uniform(0,.3),R.normal(0,.3)+(pi if R.random()<.2 else 0),i)
for i in range(150): q=np.array([-1.4+R.normal(0,3.2),0,54.+R.normal(0,3.)]); q[1]=max(0,2.6-np.hypot(q[0]+1.4,(q[2]-55)*.7)*.62)*R.uniform(.2,1.); box(q,(R.uniform(.3,1.7),R.uniform(.05,.6),R.uniform(.2,1.)),R.uniform(0,6),np.array(OX[i%5])*R.uniform(.5,1.5),'iron',roof='iron',rcol=np.array(OX[i%5])*R.uniform(.5,1.2))
for i in range(26): x,z=(R.uniform(-8,-4.6),R.uniform(50.2,52)) if i<12 else (R.uniform(28,31),R.uniform(49.6,50.6)); drum_((x,0,z),.29,.88,np.array(OX[i%5])*R.uniform(.7,1.4),12,.0)
# ---- the spur: ballast, sleepers, rails with the sky in them; freight cars that have stood a while
def spur(a,b):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; E=p3(e,0.); D=np.array([-e[1],0,e[0]]); o=p3(a,0.); s=np.arange(0,L,.62); G=[[o+E*x+D*-1.9+up*.02,o+E*min(x+4,L)-D*1.9+up*.02,o+E*min(x+4,L)-D*1.1+up*.16,o+E*x-D*1.1+up*.16] for x in np.arange(0,L,4.)]; quad(G,(.075,.066,.052),'ground',n=up); quad([[o+E*x-D*1.1+up*.16,o+E*min(x+4,L)-D*1.1+up*.16,o+E*min(x+4,L)+D*1.1+up*.16,o+E*x+D*1.1+up*.16] for x in np.arange(0,L,4.)],(.070,.060,.048),'ground',n=up); quad([[o+E*x+D*1.1+up*.16,o+E*min(x+4,L)+D*1.1+up*.16,o+E*min(x+4,L)+D*1.9+up*.02,o+E*x+D*1.9+up*.02] for x in np.arange(0,L,4.)],(.075,.066,.052),'ground',n=up)
    for x in s: q=o+E*x; quad([[q-E*.11-D*1.25+up*.20,q+E*.11-D*1.25+up*.20,q+E*.11+D*1.25+up*.20,q-E*.11+D*1.25+up*.20]],np.array((.040,.032,.024))*R.uniform(.7,1.3),'ground',n=up)
    for d in (-.72,.72): rod(o+D*d+up*.28,o+E*L+D*d+up*.28,.045,(.10,.060,.038),n=4); quad([[o+D*(d-.03)+up*.326,o+E*L+D*(d-.03)+up*.326,o+E*L+D*(d+.03)+up*.326,o+D*(d+.03)+up*.326]],(.20,.13,.08),'wet',n=up)
def boxcar(x,z,yaw,col,l=12.4,kind='box',seed=0):
    r=np.random.default_rng(seed); cs,sn=np.cos(yaw),np.sin(yaw); E=np.array([cs,0,-sn]); D=np.array([sn,0,cs]); o=np.array([x,.34,z]); I=(.035,.030,.026); c=np.array(col)
    for e in (-l*.33,l*.33):
        for q in (-.85,.85):
            for d in (-.72,.72): a=np.linspace(0,2*pi,15); P=np.stack([o+E*(e+q)+up*.42+D*d+(E*np.cos(t)+up*np.sin(t))*.42 for t in a]); quad(np.stack([P[1:],P[:-1],P[:-1]+D*np.sign(d)*.12,P[1:]+D*np.sign(d)*.12],1),I,'iron'); m=np.repeat([o+E*(e+q)+up*.42+D*(d+np.sign(d)*.12)],14,0); quad(np.stack([P[1:]+D*np.sign(d)*.12,P[:-1]+D*np.sign(d)*.12,m,m],1),(.06,.042,.030),'iron',n=D*np.sign(d))
        box(o+E*e+up*.35,(2.4,.3,1.6),yaw,I,'iron')
    box(o+up*.82,(l,.26,2.7),yaw,np.array(c)*.5,'iron',roof='iron',rcol=c*.4)
    if kind=='box':
        for s in (-1,1):
            for i,a in enumerate(np.linspace(-l/2,l/2,25)[:-1]): w=l/24; col_=c*r.uniform(.62,1.25); q=o+D*s*1.38+up*1.08; g=[q+E*a,q+E*(a+w),q+E*(a+w)+up*2.7,q+E*a+up*2.7]; quad([g if s>0 else g[::-1]],col_,'iron')
            [rod(o+D*s*1.41+up*1.05+E*a,o+D*s*1.41+up*3.8+E*a,.045,c*.8,n=4) for a in np.linspace(-l/2+.05,l/2-.05,13)]; q=o+D*s*1.45+up*1.1; g=[q-E*1.3,q+E*1.3,q+E*1.3+up*2.55,q-E*1.3+up*2.55]; quad([g if s>0 else g[::-1]],c*1.15,'iron'); [rod(q-E*1.9+up*y,q+E*2.6+up*y,.04,c*.6,n=4) for y in (-.02,2.62)]; [rod(q+E*a,q+E*a+up*2.55,.03,c*.7,n=4) for a in (-1.3,0,1.3)]
        box(o+up*1.08,(l,2.7,2.72),yaw,c*.9,'iron',roof='iron',rcol=c*.5); box(o+up*3.78,(l+.2,.12,2.95),yaw,c*.6,'iron',roof='iron',rcol=(.07,.055,.045)); box(o+up*3.9,(l,.06,.5),yaw,(.06,.045,.035),'iron')
    elif kind=='tank':
        a=np.linspace(0,2*pi,21); K=[(-l/2+.1,.2),(-l/2+.25,1.0),(-l/2+.7,1.32)]+[(q,1.35) for q in np.linspace(-l/2+.8,l/2-.8,7)]+[(l/2-.7,1.32),(l/2-.25,1.0),(l/2-.1,.2)]; S_=[np.stack([o+E*q+up*(2.45+ra*np.cos(t))+D*ra*np.sin(t) for t in a]) for q,ra in K]; [quad(np.stack([p[:-1],q[:-1],q[1:],p[1:]],1),c*r.uniform(.8,1.15,(20,1)),'iron') for p,q in zip(S_[:-1],S_[1:])]; box(o+up*3.7,(1.3,.55,1.2),yaw,c,'iron'); [rod(o+E*q+D*s*1.0+up*1.,o+E*q+D*s*1.3+up*2.2,.06,c*.6,n=4) for q in (-4,0,4) for s in (-1,1)]; rod(o-E*l*.48+up*2.5+D*1.5,o+E*l*.48+up*2.5+D*1.5,.03,c*.5,n=4)
    elif kind=='gondola':
        for s in (-1,1): g=[o+D*s*1.38+up*1.08-E*l/2,o+D*s*1.38+up*1.08+E*l/2,o+D*s*1.38+up*2.5+E*l/2,o+D*s*1.38+up*2.5-E*l/2]; quad([g if s>0 else g[::-1]],c,'iron'); [rod(o+D*s*1.42+up*1.05+E*a,o+D*s*1.42+up*2.5+E*a,.06,c*.8,n=4) for a in np.linspace(-l/2+.05,l/2-.05,11)]
        for s in (-1,1): g=[o+E*s*l/2+up*1.08-D*1.38,o+E*s*l/2+up*1.08+D*1.38,o+E*s*l/2+up*2.5+D*1.38,o+E*s*l/2+up*2.5-D*1.38]; quad([g[::-1] if s>0 else g],c*.8,'iron')
spur((44,-70),(44,31)); spur((49,-140),(49,31.)); spur((-170,45.),(200,45.)) if 0 else None; spur((-160,-52),(40,-60))
CR=[(.072,.028,.019),(.060,.026,.019),(.054,.036,.026),(.038,.038,.035),(.064,.032,.021)]
for i,(x,z,y,k) in enumerate(((49,12,pi/2,'box'),(49,-1.4,pi/2,'box'),(49,-14.8,pi/2,'gondola'),(49,-28.2,pi/2,'box'),(49,-41.6,pi/2,'tank'),(49,-55.,pi/2,'tank'),(44,-38,pi/2,'box'),(44,-51.4,pi/2,'box'))): boxcar(x,z,y+(0),CR[i%5],kind=k,seed=i)
for i,x in enumerate((-8.,-21.5,-35.,-48.5,-62.)): boxcar(x,-53.2+.04*(-x-8)*-1*.0-.0+(-8-x)*.04*0+(-52-60)*0+0.0*i-((x+160)/200*8-4.6)*.0-(x+160)/200*8+6.6*0+1.2,-.04,CR[(i+2)%5],kind=('box','gondola','box','box','tank')[i],seed=20+i)
# ---- next door to the east: a long shed, a tank of rusty plate, a bullet of gas on saddles, pipes on trestles
shed(72.,-20.,46.,16.,6.2,-pi/2,wins=((12.,2.6,1.3,3.9),(-4.,2.4,1.3,3.8),(-16.,2.2,1.3,3.8)),doors=((4.5,2.2,4.2),),seed=8,lamps=((8.,5.2),(-10.,5.2)))
for x,z,ra,h in ((64,-58,9.5,8.2),(88,-64,8.,9.),(70,24,5.5,7.),(84,16,6.5,8.5)): drum_((x,0,z),ra,h,(.105,.084,.064),30,.12); q=np.linspace(0,2*pi,31); P=np.stack([x+ra*np.cos(q),np.full(31,h),z+ra*np.sin(q)],1); rod(P[:-1]+up*1.1,P[1:]+up*1.1,.04,(.08,.06,.045),n=4); rod(P[:-1],P[:-1]+up*1.1,.04,(.08,.06,.045),n=4); lamp((x-ra,h+1.4,z),.45,1.3,AM,1.); glow_on((x-ra-1,h*.6,z+2),60.); [rod([x+(ra+.3)*np.cos(t),h*(t-3.)/1.6,z+(ra+.3)*np.sin(t)],[x+(ra+.3)*np.cos(t+.08),h*(t+.08-3.)/1.6,z+(ra+.3)*np.sin(t+.08)],.07,(.09,.07,.05),n=4) for t in np.arange(3.,4.52,.08)]
def bullet(x,z,yaw,l,ra,y=2.1,c=(.115,.100,.078)):
    cs,sn=np.cos(yaw),np.sin(yaw); E=np.array([cs,0,-sn]); D=np.array([sn,0,cs]); a=np.linspace(0,2*pi,19); t=np.linspace(0,pi/2,6); K=[(-l/2-ra*np.cos(q),ra*np.sin(q)) for q in t]+[(l/2+ra*np.cos(q),ra*np.sin(q)) for q in t[::-1]]; o=np.array([x,y,z]); S_=[np.stack([o+E*q+up*r_*np.cos(u)+D*r_*np.sin(u) for u in a]) for q,r_ in K]; [quad(np.stack([p[:-1],q[:-1],q[1:],p[1:]],1),np.array(c)*R.uniform(.8,1.1,(18,1)),'iron') for p,q in zip(S_[:-1],S_[1:])]; [box(o+E*s*l*.35-up*y,(.5,y-ra*.5,ra*1.6),yaw,(.11,.10,.085),'stone') for s in (-1,1)]
bullet(55.,-7.,pi/2,7.,1.25); bullet(54.,-76.,pi/2,9.,1.5); bullet(58.5,8.,pi/2,6.,1.1)
def trestle(a,b,h=5.2,n=4,every=7.):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; E=p3(e,0.); D=np.array([-e[1],0,e[0]]); o=p3(a,0.); I=(.075,.058,.044)
    for s in np.arange(0,L+.1,every): [rod(o+E*s+D*d,o+E*s+D*d*.9+up*h,.13,I,n=5) for d in (-1.5,1.5)]; rod(o+E*s-D*1.7+up*h,o+E*s+D*1.7+up*h,.14,I,n=5); rod(o+E*s-D*1.7+up*(h-1.5),o+E*s+D*1.7+up*(h-1.5),.11,I,n=5)
    for i in range(n): d=-1.3+2.6*i/(n-1); rod(o+D*d+up*(h+.34),o+E*L+D*d+up*(h+.34),.14+.10*(i%2),(.12+.03*(i%3),.10,.08),n=8); rod(o+D*(d+.2)+up*(h-1.2),o+E*L+D*(d+.2)+up*(h-1.2),.11,(.11,.085,.06),n=7)
    for s in np.arange(3,L,15.): lamp(o+E*s+up*(h+1.9)+D*1.7,.36,1.2,AM,1.); rod(o+E*s+D*1.7+up*h,o+E*s+D*1.7+up*(h+1.8),.04,I,n=4)
trestle((56,-88),(230,-60)); trestle((66,30),(66,-44),4.6,3) if 0 else None; trestle((104,-130),(104,40),6.,4)
# ---- the works: columns with a lamp on every landing, stacks with lights on, spheres, pipes; flares; all the way round from north-east to south-west
def cyl2(x,y,z,ra,h,c=(.072,.050,.036)):
    a=np.linspace(0,2*pi,13); S_=[np.stack([x+f*np.cos(a),np.full(13,yy),z+f*np.sin(a)],1) for f,yy in ((ra/.72,y-.6),(ra,y),(ra,y+h),(ra*.3,y+h+ra*.5))]; [quad(np.stack([p[1:],p[:-1],q[:-1],q[1:]],1),np.array(c)*R.uniform(.8,1.1),'iron') for p,q in zip(S_[:-1],S_[1:])]; rod([x,y+h,z],[x,y+h+2.6,z],.16,c,n=5)
def works(x,z,seed,k=1.,n=26,tall=(46,66),stacks=3):
    r=np.random.default_rng(seed); cyl=lambda px,pz,ra,h,c=(.072,.050,.036),t=.94:[quad(np.stack([a[1:],a[:-1],b[:-1],b[1:]],1),np.array(c)*r.uniform(.8,1.1),'iron') for q in [np.linspace(0,2*pi,15)] for a,b in [[np.stack([px+ra*s*np.cos(q),np.full(15,yy),pz+ra*s*np.sin(q)],1) for s,yy in ((1.,0.),(t,h))]]]
    for i in range(n):
        px,pz=x+r.normal(0,34)*k,z+r.normal(0,40)*k; h=r.choice([12,18,26,34])*r.uniform(.85,1.15); ra=r.uniform(.7,1.9); cyl(px,pz,ra,h*.72,t=1.); cyl2(px,h*.72,pz,ra*.72,h*.28); q=np.linspace(0,2*pi,11)
        for yy in np.arange(4.5,h,4.6): a=r.uniform(0,6.28); P=np.stack([px+(ra+.8)*np.cos(q),np.full(11,yy),pz+(ra+.8)*np.sin(q)],1); rod(P[:-1],P[1:],.10,(.07,.055,.04),n=4); rod(P[:-1]+up*1.1,P[1:]+up*1.1,.05,(.07,.055,.04),n=3); lamp((px+(ra+.9)*np.cos(a),yy+.9,pz+(ra+.9)*np.sin(a)),.42,r.uniform(.6,1.25),AM,0.)
        if r.random()<.6: qx,qz=x+r.normal(0,30)*k,z+r.normal(0,36)*k; yy=r.uniform(5,11); rod([px,yy,pz],[qx,yy,qz],.35,(.09,.07,.055),n=6); rod([qx,0,qz],[qx,yy,qz],.3,(.09,.07,.055),n=6)
        if r.random()<.5: box((px+r.normal(0,8),0,pz+r.normal(0,8)),(r.uniform(5,10),r.uniform(3,7),r.uniform(4,8)),r.uniform(0,3),(.11,.085,.065),'iron'); lamp((px+r.normal(0,8),r.uniform(3,6),pz+r.normal(0,8)),.5,1.2,AM,0.)
    for i in range(stacks): px,pz=x+r.normal(0,30)*k,z+(i-stacks/2)*20*k; h=r.uniform(*tall); cyl(px,pz,1.7,h,(.085,.050,.034),.58); [rod([px+1.75*np.cos(a),yy,pz+1.75*np.sin(a)],[px+1.75*np.cos(a+.52),yy,pz+1.75*np.sin(a+.52)],.09,(.06,.04,.03),n=3) for yy in (h*.35,h*.62,h*.9) for a in np.arange(0,6.2,.52)]; lamp((px+1.4,h-.5,pz),.6,1.0,(1.,.22,.10),0); lamp((px-1.5,h*.62,pz),.5,.8,(1.,.22,.10),0)
    for i in range(4): px,pz=x+r.normal(-16,18)*k,z+r.normal(0,46)*k; drum_((px,0,pz),r.uniform(6,9),r.uniform(6,9),(.090,.072,.054),22,.12); lamp((px-8,8,pz),.5,1.2,AM,0.)
FLARE=[]
def flare(x,z,h):
    rod([x,0,z],[x,h,z],[.5],(.08,.06,.045),n=8); q=np.arange(3)*2.1; [rod([x+5*np.cos(a),0,z+5*np.sin(a)],[x+.8*np.cos(a),h*.94,z+.8*np.sin(a)],.16,(.08,.06,.045),n=4) for a in q]
    for y in np.arange(4,h*.94,4.): P=np.array([[x+(5-4.2*y/h)*np.cos(a),y,z+(5-4.2*y/h)*np.sin(a)] for a in q]); rod(P,np.roll(P,1,0),.09,(.08,.06,.045),n=3)
    FLARE.append([x,h,z]); lamp((x,h+2.5,z),2.4,1.7,(1.,.44,.11),0.); lamp((x+.9,h+5.,z+.4),1.5,1.1,(1.,.60,.20),0.); [lamp((x+1.,y,z),.45,.8,(1.,.5,.16),0.) for y in np.arange(8,h-4,9.)]
works(190,-70,7,.95); works(255,20,8,.9); works(150,-170,9,.9); works(90,-300,10,1.,22); works(-140,190,11,.95); works(-250,120,12,.9,20); works(30,290,13,.9,18); works(-215,-95,14,.7,14); works(330,-150,15,1.1,20)
flare(168,-44,46.); flare(182,-88,38.); flare(-118,168,50.); flare(70,-262,44.)
# one great old stack by the road east of the yard, and its brother west of it, as in every picture
for x,z,h in ((35.,-9.5,34.),(-69.5,46.8,26.)): rod([[x,0,z],[x,h*.5,z]],[[x,h*.5,z],[x,h,z]],[.44,.36],(.105,.060,.038),n=14); [rod([[x+.50*np.cos(a),y,z+.50*np.sin(a)] for a in np.linspace(0,2*pi,13)[:-1]],[[x+.50*np.cos(a),y,z+.50*np.sin(a)] for a in np.linspace(0,2*pi,13)[1:]],.05,(.08,.05,.035),n=4) for y in np.arange(3,h,3.4)]; rod([x+.55,1,z],[x+.47,h,z],.03,(.07,.05,.035),n=4); lamp((x,h+.4,z),.4,.6,(1.,.22,.10),0)
# ---- a few small houses at the edge of the wet, each with its porch and somebody home
def cabin(x,z,yaw,w=8.,d=6.,h=2.7,seed=0,on=True):
    r=np.random.default_rng(seed); y=float(land(np.array(x),np.array(z)))-.1; c=np.array([(.12,.095,.066),(.10,.088,.066),(.11,.072,.048)][seed%3])*r.uniform(.7,1.1); o,E,D=box((x,y+.5,z),(w,h,d),yaw,c,'iron',roof='iron'); t=o+up*h; rs=d*.27; RF=(.075,.060,.048)
    for s in (-1,1): a,b=t-E*(w/2+.4)+D*s*(d/2+.5)-up*.2,t+E*(w/2+.4)+D*s*(d/2+.5)-up*.2; p,q=t-E*(w/2+.4)+up*rs,t+E*(w/2+.4)+up*rs; quad([[a,b,q,p] if s>0 else [b,a,p,q]],RF,'iron')
    for s in (-1,1): a=t+E*s*w/2; quad([[a-D*d/2,a+D*d/2,a+up*rs*.95,a+up*rs*.95]],c*.9,'iron')
    f=o+D*d/2; quad([[f+D*1.9-E*w*.45-up*.05,f+D*1.9+E*w*.45-up*.05,f+E*w*.45-up*.05,f-E*w*.45-up*.05]],(.10,.08,.06),'ground',n=up); a,b=f+D*2.1-E*w*.47+up*2.15,f+D*2.1+E*w*.47+up*2.15; quad([[a,b,f+E*w*.47+up*2.7,f-E*w*.47+up*2.7]],RF,'iron'); [rod(f+D*1.85+E*q*w-up*.5,f+D*1.85+E*q*w+up*2.2,.06,(.16,.13,.10),n=4) for q in (-.43,-.15,.15,.43)]; box(o+E*w*.3+up*(h+rs*.5),(.7,1.5,.7),yaw,(.13,.07,.05),'stone')
    for q,l in ((-.28,1),(.28,r.random()<.6)):
        g=f+E*q*w+D*.03+up*.95; k=[g-E*.45,g+E*.45,g+E*.45+up*1.15,g-E*.45+up*1.15]; quad([k],np.array((.9,.48,.15))*.8 if l and on else (.02,.018,.015),'glow' if l and on else 'iron'); [rod(g+E*u,g+E*u+up*1.15,.03,c*1.2,n=4) for u in (-.45,0,.45)]; rod(g-E*.45+up*.57,g+E*.45+up*.57,.025,c*1.2,n=4); lamp(g+D*.6+up*.6,.6,.7,(1.,.55,.2),.8) if l and on else None
    quad([[f-E*.45+D*.03,f+E*.45+D*.03,f+E*.45+D*.03+up*2.05,f-E*.45+D*.03+up*2.05]],(.07,.05,.04),'iron'); 
    if on: lamp(f+D*.9+up*2.25,.32,1.4,AM,1.); glow_on(f+D*1.2+up*2.,30.)
for i,(x,z,a) in enumerate(((-66,-40,1.1),(-79,-27,1.25),(-58,-58,.9),(-92,-12,1.4),(-88,-48,1.1),(-44,-72,.5),(-104,10,1.5),(-28,-78,.2),(-112,-34,1.3),(-98,36,1.7))): cabin(x,z,a,seed=i); rod([x+5,-.5,z+7],[x+5,7.,z+7],.09,(.045,.035,.027),n=5); lamp((x+5.8,6.7,z+7),.46,1.4,AM,1.) if i%2==0 else None; oak(x-7,-.5,z-3,9.,1500+i,.4,1.2)
# ---- who shines on what: the yard's own lamps, which belong to the finer set
for x,y,z,m in ((3.9-1.55,6.3,8.4,170),(-24.7+1.55,6.,-5.2,150),(-24.7+1.55,6.,-24.,120),(31.,6.3,10.45,150)): lamp((x,y,z),.46,1.6,AM,1.); glow_on((x,y-.2,z),m)
lamp((7.45,6.35,1.05),.34,1.3,(1.,.52,.17),1.); glow_on((7.45,6.2,1.1),95.); glow_on((-1.2,5.6,-5.8),90.); lamp((-4.65,2.3,-21.),.24,1.0,AM,1.); glow_on((-4.7,2.2,-21.),26.)
CARS.append([220,.66,37.6,-220,.66,37.6,.35,-8.5/440.,.24,1.,1.,.80,.50]); CARS.append([-220,.66,34.4,220,.66,34.4,.1,9.5/440.,.24,1.,1.,.80,.50]) if 0 else None
if __name__=='__main__':
    lit(); json.dump(FLARE,open(os.path.join(HERE,'flares.json'),'w')); grid=lambda:np.r_[-20:21:20.]
    save('v5_works_yard',sys.argv[1],[0.,0.],dict(night=1.,haze=[.118,.045,.0175,.0030],exposure=1.0,street_at=0.),grid)
