"""far.py: what stands far off over water, built: houses, towers, quays with their lamps, trees, a long bridge, cars (draft 1, 2027-01-02). river_city and river_wharf are made with it: each runs this in
its own names (LEVEL, how high its water lies, set before), builds, then calls save(). real_city.gdshader, real_light_far.gdshader and real_car_far.gdshader draw it; RealPlace.gd reads it ("city")."""
import sys,os,json,gzip,struct,numpy as np
pi=np.pi; R=np.random.default_rng(21); LEVEL=globals().get('LEVEL',-6.4)
V,N,C,U,F=[],[],[],[],[]; n_=0                           # corners: place, way, colour and kind, metres along and up with the house's own number
LAMPS=[]; CARS=[]; CHUNK=[]
KIND=dict(wall=0,roof=1,ground=2,leaf=3,iron=4,stone=5,glow=6,wall2=7)
def quad(P,c,k,uv=None,own=0.,n=None):
    """P (m,4,3): corners round, seen from in front"""
    global n_; P=np.asarray(P,float).reshape(-1,4,3); m=len(P); nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]) if n is None else np.broadcast_to(np.asarray(n,float),(m,3)).copy(); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; V.append(P.reshape(-1,3)); N.append(np.repeat(nn,4,0)); c=np.broadcast_to(np.asarray(c,float),(m,3)); C.append(np.repeat(np.column_stack([c,np.full(m,KIND[k]/8.)]),4,0))
    if uv is None: uv=np.zeros((m,4,2))
    own=np.broadcast_to(np.asarray(own,float),(m,)); U.append(np.column_stack([np.asarray(uv,float).reshape(-1,2),np.repeat(own,4)])); i=np.arange(m)[:,None]*4+n_; F.append(np.concatenate([i+[0,1,2],i+[0,2,3]],1).reshape(-1,3)); n_+=m*4
def box(c,size,yaw,col,k='wall',roof=None,own=None,y0=None,rcol=None,sides=True,base=0.):
    """a house: c its foot's middle (x,y,z), size (along, up, deep)"""
    cx,y,cz=c; a,h,d=size; cs,sn=np.cos(yaw),np.sin(yaw); E=np.array([cs,0,-sn]); D=np.array([sn,0,cs]); o=np.array([cx,y,cz]); own=R.uniform(1,90) if own is None else own; f=[(-E*a/2+D*d/2,E,a),(E*a/2+D*d/2,-D,d),(E*a/2-D*d/2,-E,a),(-E*a/2-D*d/2,D,d)]; up=np.array([0,h,0.])
    P=[];T=[]
    for p,e,l in f: P.append([o+p,o+p+e*l,o+p+e*l+up,o+p+up]); T.append([[0,base],[l,base],[l,base+h],[0,base+h]])
    if sides: quad(P,col,k,T,own+np.arange(4)*.0)
    p=o+up; quad([[p-E*a/2+D*d/2,p+E*a/2+D*d/2,p+E*a/2-D*d/2,p-E*a/2-D*d/2]],rcol if rcol is not None else np.array(col)*.45,roof or 'roof',None,own); return o,E,D
def rod(a,b,r,col,k='iron',n=5):
    a,b=np.atleast_2d(np.asarray(a,float)),np.atleast_2d(np.asarray(b,float)); d=b-a; l=np.linalg.norm(d,axis=1,keepdims=True); d=d/np.maximum(l,1e-9); u=np.where(np.abs(d[:,1:2])>.9,[[1.,0,0]],[[0,1.,0]]); s=np.cross(d,u); s/=np.linalg.norm(s,axis=1,keepdims=True); t=np.cross(d,s); r=np.broadcast_to(np.asarray(r,float),(len(a),))[:,None]
    for i in range(n):
        p,q=[(s*np.cos(x)+t*np.sin(x))*r for x in (2*pi*i/n,2*pi*(i+1)/n)]; quad(np.stack([a+p,a+q,b+q,b+p],1),col,k)
def lamp(p,r=.55,much=1.,c=(1.,.62,.27),streak=1.): LAMPS.append([*map(float,p),r*1.25,much*1.5,c[0],c[1]*.88,c[2]*.72,streak])
def blob(c,s,col,seed,n=(9,6)):
    """a tree's crown: a lumpy ball"""
    r=np.random.default_rng(seed); u=np.linspace(0,2*pi,n[0]+1); v=np.linspace(0,pi,n[1]+1); k=1+r.uniform(-.24,.24,(n[1]+1,n[0]+1)); k[:,-1]=k[:,0]; k[0]=k[0,0]; k[-1]=k[-1,0]; P=np.stack([np.sin(v)[:,None]*np.cos(u)*k,np.cos(v)[:,None]*k,np.sin(v)[:,None]*np.sin(u)*k],2)*np.array(s)+np.array(c); q=np.stack([P[:-1,1:],P[:-1,:-1],P[1:,:-1],P[1:,1:]],2).reshape(-1,4,3); nn=q.mean(1)-np.array(c); quad(q,np.array(col)*r.uniform(.75,1.15,(len(q),1)),'leaf',n=nn)
BRICK=[(.19,.085,.060),(.16,.075,.055),(.22,.13,.085),(.24,.19,.14),(.13,.095,.080),(.26,.23,.19),(.18,.14,.115),(.10,.085,.080)]
def house(x,y,z,yaw,w,h,d,style=None):
    """front toward +D (yaw)"""
    c=np.array(BRICK[R.integers(len(BRICK))])*R.uniform(.8,1.15); own=R.uniform(1,90); o,E,D=box((x,y,z),(w,h,d),yaw,c,own=own); up=np.array([0,1.,0]); cs=c*1.25
    box(o+up*h+D*.0,(w+.5,.55,d+.5),yaw,cs,'stone',own=own); st=style if style is not None else R.integers(5)
    if h>7: box(o+up*(h*.0+4.0)+D*(d/2+.10),(w+.05,.30,.22),yaw,cs,'stone')
    if st==0 and w>7:                                       # a gable
        t=o+up*(h+.5); H=min(w,d)*.32; q=E*w/2; dd=D*d/2; quad([[t-q+dd,t+q+dd,t+dd+up*H,t+dd+up*H],[t+q-dd,t-q-dd,t-dd+up*H,t-dd+up*H]],c,'stone'); quad([[t+q+dd,t+q-dd,t-dd+up*H,t+dd+up*H],[t-q-dd,t-q+dd,t+dd+up*H,t-dd+up*H]],(.045,.045,.05),'roof')
    elif st==1:                                             # a tank on legs
        t=o+up*(h+.5)+E*R.uniform(-.25,.25)*w; g=np.array([[1,1],[1,-1],[-1,-1],[-1,1]])*1.2; L=np.array([t+E*a+D*b for a,b in g]); rod(L,L+up*3.,.10,(.05,.04,.035)); a=np.linspace(0,2*pi,11); P=np.stack([t+up*3.+E*1.9*np.cos(q)+D*1.9*np.sin(q) for q in a]); Q=P+up*3.4; quad(np.stack([P[1:],P[:-1],Q[:-1],Q[1:]],1),(.11,.075,.05),'iron'); T=np.repeat([t+up*7.6],10,0); quad(np.stack([Q[1:],Q[:-1],T,T],1),(.06,.05,.045),'roof')
    elif st==2: box(o+up*(h+.5)+E*R.uniform(-.2,.2)*w,(w*.35,2.6,d*.4),yaw,c*.8,'stone')
    for _ in range(R.integers(1,4)): box(o+up*(h+.5)+E*R.uniform(-.42,.42)*w+D*R.uniform(-.3,.3)*d,(.9,R.uniform(1.2,2.4),.7),yaw,c*.7,'stone')
def tower(x,y,z,yaw,w,h,d,lit=False,spire=False,steps=3):
    c=np.array(BRICK[R.choice([3,5,6,7])])*R.uniform(.7,1.1); own=R.uniform(1,90); yy=y; hh=h
    for i in range(steps): k=1-.20*i; q=h*[.62,.24,.14][i]/(1 if steps==3 else .9); box((x,yy,z),(w*k,q,d*k),yaw,c,'wall2' if lit else 'wall',own=own,base=yy-y); box((x,yy+q,z),(w*k+.9,.9,d*k+.9),yaw,c*1.25,'stone'); yy+=q
    if spire:
        box((x,yy,z),(w*.36,h*.09,d*.36),yaw,(.55,.45,.30),'glow',own=own); a=np.linspace(0,2*pi,9); t=np.array([x,yy+h*.09,z]); P=np.stack([t+[w*.20*np.cos(q),0,w*.20*np.sin(q)] for q in a]); T=np.repeat([t+[0,h*.10,0]],8,0); quad(np.stack([P[1:],P[:-1],T,T],1),(.16,.22,.18),'roof'); rod(t+[0,h*.10,0],t+[0,h*.16,0],.12,(.1,.1,.1)); lamp(t+[0,h*.16,0],.8,.7,(1.,.20,.12),0)
    elif R.random()<.5: rod([x,yy,z],[x,yy+h*.16,z],.14,(.08,.08,.08)); lamp((x,yy+h*.16,z),.8,.55,(1.,.20,.12),0)
def stack_(x,y,z,h=46.):
    a=np.linspace(0,2*pi,13); yy=np.linspace(0,h,6); r=np.linspace(2.5,1.5,6); P=np.stack([[[x+r[i]*np.cos(q),y+yy[i],z+r[i]*np.sin(q)] for q in a] for i in range(6)]); quad(np.stack([P[:-1,1:],P[:-1,:-1],P[1:,:-1],P[1:,1:]],2).reshape(-1,4,3),(.16,.09,.07),'stone'); lamp((x+1.7,y+h,z),.8,.6,(1.,.2,.12),0)
def bank(line,side,tall=1.,deep=5,seed=0,trees=1.,gaps=()):
    """a shore along line (points x,z): a stone quay with lamps, a street, rows of houses behind; side: which way the land lies (+1 left of the line's own way)"""
    line=np.array(line,float); d=np.linalg.norm(np.diff(line,axis=0),axis=1); s=np.concatenate([[0],np.cumsum(d)]); L=s[-1]; at=lambda t:np.array([np.interp(t,s,line[:,0]),np.interp(t,s,line[:,1])]); dirn=lambda t:(lambda v:v/np.linalg.norm(v))(at(min(t+2,L))-at(max(t-2,0))); inn=lambda t:np.array([-dirn(t)[1],dirn(t)[0]])*side; top=LEVEL+3.1
    p3=lambda q,y:np.array([q[0],y,q[1]]); ts=np.arange(0,L+1,7.)
    for a,b in zip(ts[:-1],ts[1:]):
        A,B=at(a),at(b); ia,ib=inn(a),inn(b); w=R.uniform(.85,1.15); g=[p3(A,LEVEL-1),p3(B,LEVEL-1),p3(B+ib*.5,top),p3(A+ia*.5,top)]; quad([g if side<0 else g[::-1]],np.array((.085,.076,.066))*w,'stone',[[[a,0],[b,0],[b,4.1],[a,4.1]]])
        for o0,o1,c,y0,y1 in ((.5,4.5,(.13,.12,.105),top,top),(4.5,14.,(.045,.045,.048),top-.12,top-.12),(14.,20.,(.10,.095,.085),top,top),(20.,230.,(.05,.055,.04),top,top+6.)): g=[p3(A+ia*o0,y0),p3(B+ib*o0,y0),p3(B+ib*o1,y1),p3(A+ia*o1,y1)]; quad([g if side<0 else g[::-1]],c,'ground')
        q=[p3(A+ia*.7,top),p3(A+ia*.7,top+1.),p3(B+ib*.7,top+1.)]; rod(q[1],q[2],.05,(.03,.03,.03),n=4); rod(q[0],q[1],.06,(.03,.03,.03),n=4)
    for t in np.arange(6,L,23.):
        q=at(t)+inn(t)*2.2; rod(p3(q,top),p3(q,top+5.2),.10,(.03,.03,.03)); lamp(p3(q,top+5.4),.60,1.15,(1.,.70,.36),1.) if R.random()<.94 else None
        if R.random()<.8*trees: u=at(t+11)+inn(t)*R.uniform(15,18); hh=R.uniform(5.5,9.5); rod(p3(u,top),p3(u,top+hh*.5),.22,(.05,.04,.03)); [blob(p3(u+R.normal(0,1.2,2),top+hh*R.uniform(.62,.9)),(R.uniform(2.2,3.4),R.uniform(1.9,2.8),R.uniform(2.2,3.4)),(.050,.070,.030),int(R.integers(1<<30))) for _ in range(3)]
    for t in np.arange(0,L,41.): q=at(t)+inn(t)*14.6; lamp(p3(q,top+6.2),.55,.8,(1.,.56,.22),.8)
    for row in range(deep):
        off=27+row*31.; t=R.uniform(0,6)
        while t<L:
            w=R.uniform(8,19)+row*1.5; h=R.choice([7.5,10.5,10.5,13.8,17.])*R.uniform(.92,1.1)*(1+.18*row)*tall; dd=R.uniform(11,17); q=at(min(t+w/2,L))+inn(t)*(off+R.uniform(-1.5,1.5)); e=dirn(t); yaw=np.arctan2(-e[1],e[0])+(0 if side<0 else pi); y=top+(off-20)/210*6.
            if any(a<t<b for a,b in gaps) and row<3: t+=w; continue
            if R.random()<.90: house(q[0],y-.3,q[1],yaw,w,h,dd)
            if R.random()<.35: u=q+inn(t)*12; blob(p3(u,y+R.uniform(4,7)),(3.4,3.2,3.4),(.045,.062,.028),int(R.integers(1<<30)))
            if R.random()<.55: lamp(p3(at(min(t,L))+inn(t)*(off-10),y+R.uniform(4,6.)),.5,R.uniform(.35,.8),(1.,.60,.26),.6)
            t+=w+R.choice([.4,.4,2.,7.])
    return at,inn,top
def bridge(a,b,deck=13.5,rise=27.,towers=(.10,.36,.62,.88)):
    """over the river from a to b (x,z): stone piers, lattice towers, cables with lamps on them, a truss under the road, cars"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; E=np.array([e[0],0,e[1]]); D=np.array([-e[1],0,e[0]]); up=np.array([0,1.,0]); o=np.array([a[0],LEVEL,a[1]]); at=lambda s,y,d=0.:o+E*np.asarray(s,float)[...,None]+up*np.asarray(y,float)[...,None]+D*np.asarray(d,float)[...,None] if np.ndim(s) else o+E*s+up*y+D*d; W=6.4; I=(.085,.075,.065); yaw=np.arctan2(-e[1],e[0])
    c=o+E*L/2+up*(deck-.5); box(c,(L,.9,2*W),yaw,(.05,.05,.052),'iron',roof='ground',rcol=(.05,.05,.053))
    n=int(L/6.); s=np.linspace(0,L,n+1)
    for d in (-W,W):
        rod(at(s[:-1],0*s[:-1]+deck-3.4,0*s[:-1]+d),at(s[1:],0*s[1:]+deck-3.4,0*s[1:]+d),.20,I,n=4); rod(at(s,0*s+deck-.3,0*s+d),at(s,0*s+deck-3.4,0*s+d),.13,I,n=4); rod(at(s[:-1],0*s[:-1]+deck-3.4,0*s[:-1]+d),at(s[1:],0*s[1:]+deck-.3,0*s[1:]+d),.12,I,n=4); rod(at(s[:-1],0*s[:-1]+deck+1.1,0*s[:-1]+d*.98),at(s[1:],0*s[1:]+deck+1.1,0*s[1:]+d*.98),.07,I,n=4)
        for q in s[::3]: lamp(at(float(q),deck+1.9,d*.98),.42,.85,(1.,.62,.26),.9)
    T=[t*L for t in towers]; H=deck+rise
    for t in T:
        box(at(t,-2.),(7.5,deck-1.5,2*W+6),yaw,(.085,.078,.068),'stone')
        for d in (-W-.6,W+.6):
            for g in (-1.5,1.5): rod(at(t+g,deck-3.5,d),at(t+g*.55,H,d),.42,I,n=4)
            m=np.linspace(deck-2,H,8); g=1.5-.67*(m-deck)/(rise); rod(at(t-g[:-1],m[:-1],0*m[1:]+d),at(t+g[1:],m[1:],0*m[1:]+d),.13,I,n=4); rod(at(t+g[:-1],m[:-1],0*m[1:]+d),at(t-g[1:],m[1:],0*m[1:]+d),.13,I,n=4)
        for y in (H,H-7.,deck+8.5): box(at(t,y-.8),(2.0,1.3,2*W+2.4),yaw,I,'iron')
        for d in (-W-.6,W+.6): box(at(t,H,d),(1.9,1.9,1.9),yaw,np.array(I)*1.3,'iron'); lamp(at(t,H+2.8,d),.75,1.1,(1.,.66,.32),1.)
        for d in (-W-.6,W+.6): lamp(at(t,deck+4,d*.9),1.0,.55,(1.,.55,.2),.5)
    K=[-.04*L]+T+[1.04*L]; Y=[deck+1.]+[H+.6]*len(T)+[deck+1.]
    for d in (-W-.3,W+.3):
        for i in range(len(K)-1):
            m=max(8,int((K[i+1]-K[i])/4.)); u=np.linspace(0,1,m+1); x=K[i]+(K[i+1]-K[i])*u; sag=(rise-2.2) if 0<i<len(K)-2 else 3.; y=Y[i]+(Y[i+1]-Y[i])*u-sag*4*u*(1-u); P=at(x,y,0*x+d); rod(P[:-1],P[1:],.16,(.06,.055,.05),n=4); q=(x>0)&(x<L)&(y>deck+1.6); rod(P[q],at(x[q],0*x[q]+deck+.9,0*x[q]+d),.045,(.05,.045,.04),n=3)
            st=np.arange(.0,1.0001,8.5/(K[i+1]-K[i])); [lamp(at(float(K[i]+(K[i+1]-K[i])*k),float(Y[i]+(Y[i+1]-Y[i])*k-sag*4*k*(1-k)+.5),d),.40,.95,(1.,.66,.30),1.) for k in st if 0<K[i]+(K[i+1]-K[i])*k<L]
    for d,w,cl in ((-3.2,1,(1.,.90,.72)),(-1.2,1,(1.,.90,.72)),(1.2,-1,(1.,.10,.05)),(3.2,-1,(1.,.10,.05))):
        for k in range(7): p,q=(at(0.,deck+.95,d),at(L,deck+.95,d)); CARS.append([*map(float,p),*map(float,q),float((k+R.uniform(0,.7))/7),float(w*R.uniform(10,14)/L),.32 if w>0 else .26,1.0 if w>0 else .7,*cl])
def drive(at,inn,top,L,off,n,way):
    """cars along a quay, in straight runs of it"""
    k=max(1,int(L/90)); 
    for i in range(k):
        a,b=at(L*i/k)+inn(L*(i+.5)/k)*off,at(L*(i+1)/k)+inn(L*(i+.5)/k)*off
        for j in range(n): cl=(1.,.90,.72) if way>0 else (1.,.10,.05); CARS.append([a[0],top+.7,a[1],b[0],top+.7,b[1],float(R.uniform()),float(way*R.uniform(7,11)*k/L),.24,.8,*cl])
# ---- put together, in blocks for the eye's sake
def save(place,out,flow,air,grid=None):
    V,N,C,U,F=[np.concatenate(x) for x in (globals()['V'],globals()['N'],globals()['C'],globals()['U'],globals()['F'])]; mid=V[F].mean(1); key=np.floor((np.arctan2(mid[:,0],-mid[:,2])+pi)/(2*pi)*24).astype(int)*4+np.clip((np.hypot(mid[:,0],mid[:,2])/220).astype(int),0,3); o=np.argsort(key,kind='stable'); cells=[]; body=b''; parts={}; VV,NN,CC,UU,FF=[],[],[],[],[]; nv=nf=0
    for k in np.unique(key):
        f=F[key==k]; u,i=np.unique(f,return_inverse=True); VV.append(V[u]); NN.append(N[u]); CC.append(C[u]); UU.append(U[u]); FF.append(i.reshape(-1,3)); cells.append([nv,len(u),nf,len(f)*3]); nv+=len(u); nf+=len(f)*3
    def put(n,a):
        nonlocal body; parts[n]=[len(body),a.nbytes]; body+=a.tobytes()
    put('city.v',np.concatenate(VV).astype('<f4')); put('city.n',np.concatenate(NN).astype('<f4')); put('city.c',np.concatenate(CC).astype('<f4')); put('city.u',np.concatenate(UU)[:,:2].astype('<f4')); put('city.o',np.column_stack([np.concatenate(UU)[:,2],np.zeros(nv)]).astype('<f4')); put('city.i',np.concatenate(FF).astype('<i4'))
    # the river's skin: finer near by
    g=grid or (lambda: np.r_[-700:-160:20.,-160:-40:8.,-40:40:3.,40:160:8.,160:701:20.]); X,Z=np.meshgrid(g(),g()); P=np.stack([X,np.full_like(X,LEVEL),Z],2); q=np.stack([P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,:-1],P[1:,1:],P[:-1,1:]],2).reshape(-1,3); put('water.v',q.astype('<f4')); put('water.d',np.full(len(q),30.,'<f4'))
    head=dict(place=place,parts=parts,city=cells,water=dict(level=LEVEL,flow=flow),lights=LAMPS,cars=CARS,lamps=[],panes=[],air=air); j=json.dumps(head).encode(); z=gzip.compress(body,6); open(out,'wb').write(b'MMR1'+struct.pack('<III',len(j),len(body),len(z))+j+z); print('corners',nv,'triangles',nf//3,'lamps',len(LAMPS),'cars',len(CARS),'%.1f MB'%(os.path.getsize(out)/1e6))
