"""grow.py (bayou): live oaks limb by limb, cypresses on spread feet with their knees, moss that hangs in strands from both, reeds, palmettos, what grows along the deck, and the far shore's trees. Out: leaf.npz, wood.npz"""
import numpy as np,build as B,leaf as L_
from leaf import norm
R=np.random.default_rng(21); LEAF=[]; COL=[]; L_.R=R
OAK=np.array([.085,.088,.026]); CYP=np.array([.090,.094,.030]); MOSS=np.array([.30,.265,.165]); REED=np.array([.20,.165,.060]); PALM=np.array([.060,.088,.028])
def put(p,n,size,turn,kind,c,vary=.25):
    k=len(p); LEAF.append(np.column_stack([p,norm(n),np.broadcast_to(size,k),np.broadcast_to(turn,k),np.full(k,kind)])); COL.append(np.broadcast_to(c,(k,3))*np.exp(R.normal(0,vary,(k,1)))*np.exp(R.normal(0,.08,(k,3))))
def clump(c,rad,flat,n,size,out,col):
    d=norm(R.normal(size=(n,3))); r=rad*R.random(n)**(1/2.2); p=c+d*r[:,None]*np.array([1,flat,1]); put(p,d*.5+np.array(out)*.4+np.array([0,.7,0])+R.normal(size=(n,3))*.5,size*R.uniform(.7,1.25,n),R.random(n)*6.2832,0,col,.30)
def beard(p,long_,wide,n,size=.085):
    """moss: strands that hang from p, curl a little, thin out toward the tip"""
    for _ in range(n):
        a=R.uniform(0,2*np.pi); l=long_*R.uniform(.35,1.); m=max(3,int(l/(size*1.05))); t=(np.arange(m)+R.random())/m; o=np.array([np.cos(a),0,np.sin(a)])*wide*R.random()**.5; q=p+o*(1-.55*t[:,None])+np.column_stack([.030*np.sin(t*5+a*3)*l,-t*l,.030*np.cos(t*4+a*5)*l]); f=R.uniform(0,np.pi); put(q,np.column_stack([np.cos(f)+R.normal(0,.3,m),R.normal(0,.10,m),np.sin(f)+R.normal(0,.3,m)]),size*(1.15-.55*t)*R.uniform(.8,1.2,m),np.pi/2+R.normal(0,.16,m),5,MOSS,.18)
def along(c,k): l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; return np.array([np.interp(k*l[-1],l,c[:,j]) for j in range(3)])
def oak(x,z,h,wide,seed,near,moss=1.,low=1.9,lean=(0,0),tr=.34,skip=None):
    """wider than it is tall; its long limbs run out low and bow to the ground, its leaves lie in flat shelves over them"""
    o=np.array([x,float(B.ground(x,z)),z]); r=np.random.default_rng(seed); tips=[]
    want=int({0:150,1:80,2:44}[near]*(wide/6)**1.3); tries=0
    while len(tips)<want and tries<9000:
        tries+=1; a=r.uniform(0,2*np.pi); q=r.random()**.55; rr=wide*q*(1+.18*np.sin(a*3+seed)+.10*np.sin(a*5+seed*2)); top=h*(1-.62*q**2.4); y=r.uniform(max(low+.9,top-h*.36),top)-(.9*(q>.82)*r.random()); p=np.array([np.cos(a)*rr+lean[0]*y/h,y,np.sin(a)*rr+lean[1]*y/h])
        if skip is not None and skip(p+o): continue
        if all(((p-t)*[1,1.5,1])@((p-t)*[1,1.5,1])>{0:.62,1:1.0,2:1.7}[near] for t in tips[-400:]): tips.append(p)
    tips=np.array(tips); L_.WOOD.clear() if False else None; L_.oak(o,tips,tr*(h/9)**.6,low,min(near,1),seed)
    mid=np.array([0,h*.45,0]); n={0:420,1:170,2:80}[near]; s={0:.044,1:.085,2:.14}[near]
    for p in tips: clump(p+o+[0,.10,0],{0:.62,1:.85,2:1.15}[near]*r.uniform(.75,1.2),.42,int(n*r.uniform(.6,1.25)),s,norm(p-mid),OAK*r.uniform(.8,1.25))
    for p in tips:
        if r.random()<.62*moss: beard(p+o-[0,.12,0]+r.normal(size=3)*[.25,.05,.25],r.uniform(.45,1.75),.13,int({0:13,1:8,2:5}[near]*r.uniform(.6,1.4)),{0:.075,1:.11,2:.17}[near])
def cypress(x,z,h,seed,near,tr=.26,moss=1.):
    o=np.array([x,min(float(B.ground(x,z)),B.LEVEL-.25),z]); r=np.random.default_rng(seed); t=np.linspace(0,1,40 if near==0 else 14); lean=r.normal(0,.5,2); p=o+np.column_stack([lean[0]*t**1.5+.10*np.sin(t*7+seed),t*h,lean[1]*t**1.5+.08*np.sin(t*6+seed*2)]); seg=40 if near==0 else 12
    a=np.arange(seg)/seg*2*np.pi; rad=tr*(1-.80*t)+.025; foot=np.exp(-t*h/1.05); k=1+foot[:,None]*(1.35+.85*np.abs(np.sin(a*3.5+seed))**.7+.35*np.sin(a*2+seed))+.05*np.sin(a*9+t[:,None]*6); V=p[:,None]+np.stack([np.cos(a)[None]*rad[:,None]*k,0*k,np.sin(a)[None]*rad[:,None]*k],2); W_=np.roll(V,-1,1); L_.WOOD.append(np.concatenate([np.stack([V[:-1],W_[:-1],V[1:]],2).reshape(-1,3,3),np.stack([W_[:-1],W_[1:],V[1:]],2).reshape(-1,3,3)])[:,::-1])
    for i in range(int({0:34,1:22,2:14}[near])):
        u=r.uniform(.34,.99); b=along(p,u); a_=i*2.4+r.uniform(-.5,.5); L=(1-u)**.75*h*.34*r.uniform(.6,1.15)+.5; s=np.linspace(0,1,7)[:,None]; d=np.array([np.cos(a_),0,np.sin(a_)]); c=b+d*L*s+np.array([0,1,0])*(.10*L*s-.34*L*s**2)+np.cumsum(r.normal(size=(7,3))*.03,0)*s; L_.WOOD.append(L_.tube(c,np.linspace(tr*.16*(1.15-u)+.010,.006,7),6 if near==0 else 4))
        for j in range(int({0:6,1:4,2:3}[near])):
            q=along(c,r.uniform(.30,1.)); clump(q+r.normal(size=3)*.12,{0:.34,1:.48,2:.75}[near],.38,int({0:120,1:70,2:36}[near]*r.uniform(.6,1.3)),{0:.046,1:.075,2:.13}[near],d*.4,CYP*r.uniform(.8,1.3))
        for j in range(int(r.integers(2,5)*moss)): beard(along(c,r.uniform(.15,1.)),r.uniform(.5,1.9),.09,int({0:11,1:7,2:4}[near]*r.uniform(.6,1.4)),{0:.075,1:.11,2:.17}[near])
    if near<2:                                           # its knees
        for _ in range(9 if near==0 else 5):
            a_=r.uniform(0,2*np.pi); d=r.uniform(.8,2.2); kx,kz=x+np.cos(a_)*d,z+np.sin(a_)*d; y0=float(B.ground(kx,kz)); hh=max(B.LEVEL-y0,0)+r.uniform(.12,.42); L_.WOOD.append(L_.tube([[kx,y0-.1,kz],[kx+.01,y0+hh*.5,kz],[kx+.02,y0+hh*.9,kz],[kx+.02,y0+hh,kz]],[.10,.060,.034,.006],9))
clear=lambda p: (abs(p[0]+.4)<1.3) and p[1]<4.2 and p[2]<9      # the door's view down to the river stays open
oak(-6.6,6.4,9.2,7.2,3,0,1.15,lean=(1.6,.3),tr=.42,skip=clear); oak(6.9,7.0,8.4,6.0,5,0,1.1,lean=(-.9,.2),tr=.36,skip=clear); oak(-15.5,5.,9.,6.5,8,1,1.); oak(13.5,3.6,8.6,5.6,11,1,1.1,lean=(-.5,0)); oak(10.6,-6.4,9.,6.,13,1,1.); oak(-22,9.,9.5,6.5,14,2,.8); oak(-11,-9.,10,7,15,2,.7); oak(18,-14,10,7,16,2,.7)
for x,z,h,s,n,t in ((2.95,12.0,13.5,1,0,.27),(-3.6,13.6,15.,2,0,.31),(-8.8,14.6,14.,4,0,.27),(5.6,15.2,15.5,6,0,.29),(-1.9,19.5,16.,7,1,.30),(10.4,13.3,14.,9,1,.27),(17.6,8.4,15.,10,1,.29),(21.4,2.,14.,12,1,.27),(-14.6,17.,16.,17,1,.3),(25.,-5.5,15.,18,1,.28),(9.4,21.5,17.,19,1,.3),(-23,19,16,20,2,.3),(28,8,17,21,2,.3)): cypress(x,z,h,s,n,t)
# reeds stand along the edge and a step into the water, thick and thin
n=26000; x=R.uniform(-34,30,n); z=R.uniform(-22,17,n); d=B.shore(x,z); w=np.exp(-((d+.05)/.75)**2)*np.clip(.25+.9*np.sin(x*.8+1.)*np.sin(x*.31+2)+.5*np.sin(z*.9)*(x>10),0,1); w*=~((np.abs(x-.55)<1.5)&(z>9)); k=R.random(n)<w*1.2; n2=None
x,z=R.uniform(-34,30,330000),R.uniform(-22,17,330000); d=B.shore(x,z); w=np.exp(-((d+.05)/.75)**2)*np.clip(.25+.9*np.sin(x*.8+1.)*np.sin(x*.31+2)+.5*np.sin(z*.9)*(x>10),0,1)*(~((np.abs(x-.55)<1.5)&(z>9))); k=R.random(len(x))<w*.55; x,z=x[k],z[k]; y=np.maximum(B.ground(x,z),B.LEVEL-.15); tall=R.uniform(.45,1.25,len(x)); lean=R.normal(0,.20,(len(x),2))
for u in (.18,.50,.80): put(np.column_stack([x+lean[:,0]*tall*u*u,y+tall*u,z+lean[:,1]*tall*u*u]),np.column_stack([R.normal(size=len(x)),R.normal(0,.12,len(x)),R.normal(size=len(x))]),tall*.22*(1.15-.35*u),np.pi/2+lean[:,0]*u*1.3,5,REED*(.75+.6*u)*np.array([1,1,.9]),.22)
m=R.random(len(x))<.05; put(np.column_stack([x[m],y[m]+tall[m]*1.02,z[m]]),np.column_stack([R.normal(size=m.sum()),0*x[m],R.normal(size=m.sum())]),.075,np.pi/2,5,np.array([.10,.045,.018]),.1)
def palmetto(x,z,s,seed):
    r=np.random.default_rng(seed); y=float(B.ground(x,z))
    for i in range(int(r.integers(7,12))):
        a=r.uniform(0,2*np.pi); e=r.uniform(.35,1.25); d=np.array([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)]); L=s*r.uniform(.5,1.); c=np.array([x,y,z])+d*L; L_.WOOD.append(L_.tube([[x,y,z],list((np.array([x,y,z])+c)/2+[0,.03,0]),list(c)],[.008,.006,.004],4)); side=norm(np.cross(d,[0,1,.01])); up=norm(np.cross(side,d))
        for f in np.linspace(-1.35,1.35,17):
            w=d*np.cos(f)+side*np.sin(f); q=c+w*s*.27*np.linspace(.35,1.35,3)[:,None]*(1-.15*abs(f))-np.array([[0,.0,0],[0,.02,0],[0,.06,0]])*s; nn=norm(up+.25*np.cross(w,up)*np.sign(f)); s_=norm(np.cross(nn,[1.,0,0] if abs(nn[1])>.95 else [0,1.,0])); l_=np.cross(nn,s_); put(q,np.tile(nn,(3,1)),s*.19*np.array([1.,1.,.7]),np.arctan2(w@l_,w@s_),5,PALM*r.uniform(.75,1.3),.12)
for x,z,s,q in ((-3.1,2.9,.95,1),(-4.6,4.6,1.1,2),(-2.7,5.1,.8,3),(3.0,3.6,1.0,4),(4.6,4.3,1.15,5),(2.2,6.4,.8,6),(6.4,2.3,.9,7),(7.6,-.8,1.1,8),(8.8,-2.6,1.,9),(-7.4,3.3,1.1,10),(5.3,9.,1.,11),(-5.6,9.2,1.,12),(10.4,.6,1.1,13)): palmetto(x,z,s,q)
def shrub(x,z,y,rx,ry,n,size,c,fl=None):
    d=norm(R.normal(size=(n,3))); d[:,1]=np.abs(d[:,1])*.95-.1; q=np.array([x,y+ry*.15,z])+norm(d)*R.uniform(.55,1.03,(n,1))*np.array([rx,ry,rx]); put(q,d*.9+[0,.4,0]+R.normal(size=(n,3))*.6,size*R.uniform(.7,1.25,n),R.random(n)*6.28,1,c,.28)
    if fl is not None: m=int(n*.10); d=norm(R.normal(size=(m,3))); d[:,1]=np.abs(d[:,1]); put(np.array([x,y+ry*.15,z])+d*np.array([rx,ry,rx])*1.03,d+[0,.4,0],size*.95,R.random(m)*6.28,2,np.array(fl),.15)
g=lambda x,z: float(B.ground(x,z))
for x,z,rx,ry,n,fl in ((-3.3,1.0,.62,.95,3600,None),(-4.3,1.7,.7,1.05,3000,(.46,.12,.20)),(1.75,.75,.55,.72,3000,(.50,.38,.30)),(2.7,.55,.5,.60,2600,None),(3.9,.62,.58,.70,2800,(.46,.12,.20)),(5.2,.7,.6,.9,2600,None),(6.9,-1.1,.6,.82,2600,(.50,.38,.30)),(6.8,-2.6,.6,.9,2400,None)): shrub(x,z,g(x,z),rx,ry,n,.032,np.array([.060,.088,.026]),fl)
for x,z,y,fl in ((-1.75,.45,.24,None),(-1.35,.34,.15,(.46,.12,.20)),(.72,.42,.20,None)): shrub(x,z,y,.20,.26,620,.026,np.array([.062,.092,.028]),fl)
# the far shore: trunks are lost in it; crowns in shelves, lower in front, taller behind, a gap here and there
m=130000; u=R.uniform(-240,300,m); back=R.random(m)**1.4*34; x=u; z0=(88.+back-7.*np.sin(.021*x+1.)-3.*np.sin(.06*x)-.44*x)/.90; top=(8.+9.*np.clip(back/22,0,1)+2.8*np.sin(x*.11+1)*np.sin(x*.043)+2.2*np.sin(x*.29+back*.3)+1.2*np.sin(x*.83))*np.clip(1.05-.0*x,0,2); v=1-(1-R.random(m))**1.5; y=B.LEVEL+.3+top*(.10+.92*v); shelf=np.sin(y*2.1+np.sin(x*.5)*2+x*.9)*np.sin(x*1.7+back); k=shelf+R.normal(0,.5,m)>-.55; p=np.column_stack([x+R.normal(0,.4,m),y,z0+R.normal(0,.8,m)])[k]
near_=np.linalg.norm(p[:,[0,2]]-[0,0],axis=1); keep=p[:,2]>-235; p,near_=p[keep],near_[keep]; put(p,np.column_stack([R.normal(0,.5,len(p)),R.uniform(.1,1.,len(p)),-1+R.normal(0,.5,len(p))]),np.clip(near_/95,.6,1.)*R.uniform(.65,.98,len(p)),R.random(len(p))*6.28,3,np.array([.060,.062,.024]),.34)
# what has come down: on the deck, the steps, the path and under the oaks
x,z=R.uniform(-9,9,26000),R.uniform(.05,11,26000); on=(x>-2.2)&(x<1.05)&(z<1.70); k=R.random(len(x))<np.where(on,.10,np.clip(.16+.5*np.sin(x*1.1)*np.sin(z*1.3),.03,.5)); x,z,on=x[k],z[k],on[k]; y=np.where(on,-.032,B.ground(x,z)+R.uniform(.012,.05,len(x))); put(np.column_stack([x,y,z]),np.column_stack([R.normal(0,.16,len(x)),np.ones(len(x)),R.normal(0,.16,len(x))]),R.uniform(.034,.06,len(x)),R.random(len(x))*6.28,4,np.array([.26,.13,.04]),.35)
L=np.concatenate(LEAF); C=np.concatenate(COL); k=L[:,8].astype(int); W=np.concatenate(L_.WOOD)
np.savez('leaf.npz',P=L[:,:3].astype(np.float32),N=L[:,3:6].astype(np.float32),S=L[:,6].astype(np.float32),A=(L[:,7]%(2*np.pi)).astype(np.float32),K=k.astype(np.uint8),C=C.astype(np.float32)); np.savez('wood.npz',T=W.astype(np.float32)); print('leaves',np.bincount(k),len(k),'wood',len(W))
