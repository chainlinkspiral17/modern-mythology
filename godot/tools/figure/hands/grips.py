"""how a hand closes round a thing: the thing's own shape, and the skin of the shared hand, moved until each finger that holds it lies on it and none is in it.
python grips.py all | NAME,NAME [--see]      -> grips.json"""
from where import *
import sys,json,numpy as np,hm,rig
from scipy.optimize import least_squares
from hm import ALL,LONG
L_,G=hm.hand(hm.person(1,.55,.55,.55,.3),.19); r_=rig.Rig(G); r_.pose(rig.POSES['rest0']); S=hm.S1; V0=S@L_; W0=rig.halves(rig.weights(S)); K=V0[:,1]>-.02; V0=V0[K]; W0=W0[K]
def normals():
    V=S@L_; F=hm.F1; n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(4)]; return (N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12))[K]
N0=normals(); idx={b:[i for i in range(len(rig.BONES)) if rig.BONES[i]==b][0] for b in rig.BONES}
# which spots are the soft side of each length of a finger
PAD={}
for f in ALL:
    P=r_.P[f]
    for k in(1,2,3):
        w=W0[:,idx[f'fi_{f}{k}']]; ax=P[k]-P[k-1]; ax/=np.linalg.norm(ax); n=rig.normal(f,ax) if f!='thumb' else np.cross(r_.hinge,ax); n/=np.linalg.norm(n); t=(V0-P[k-1])@ax/np.linalg.norm(P[k]-P[k-1]); lo,hi=(.25,.8) if k<3 else (.30,.9)
        PAD[f,k]=np.where((w>.5)&(N0@n>.72)&(t>lo)&(t<hi))[0]
PAD['palm',0]=np.where((W0[:,idx['hand']]+W0[:,idx['me_ring']]+W0[:,idx['me_pinky']]>.6)&(N0[:,2]>.7)&(V0[:,1]>.03))[0]
PAD['web',0]=np.where((np.linalg.norm(V0-(r_.P['index'][0]*.5+r_.P['thumb'][1]*.5),axis=1)<.016)&(N0[:,1]>.1))[0]
RAD={f:np.array([np.median(np.linalg.norm(np.cross(V0[W0[:,idx[f'fi_{f}{k}']]>.6]-r_.P[f][k-1],(r_.P[f][k]-r_.P[f][k-1])/np.linalg.norm(r_.P[f][k]-r_.P[f][k-1])),axis=1)) for k in(1,2,3)]) for f in ALL}
# ── things: signed distance, in their own space (y up, metres) ──
def cone(y0,y1,a,b,round_=.0015):
    def f(p):
        r=np.hypot(p[:,0],p[:,2]); t=np.clip((p[:,1]-y0)/(y1-y0),0,1); R=a+(b-a)*t; dx=r-R; dy=np.maximum(y0-p[:,1],p[:,1]-y1); return np.minimum(np.maximum(dx,dy),0)+np.hypot(np.maximum(dx,0),np.maximum(dy,0))
    return f
def box(c,h,e=.002):
    c,h=np.array(c),np.array(h)-e
    def f(p): q=np.abs(p-c)-h; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-e
    return f
def cap(a,b,r,r2=None):
    a,b=np.array(a,float),np.array(b,float); r2=r if r2 is None else r2
    def f(p): t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)-(r+(r2-r)*t)
    return f
def path(pts,r): L=[cap(pts[i],pts[i+1],r) for i in range(len(pts)-1)]; return lambda p:np.min([g(p) for g in L],0)
def join(*L): return lambda p:np.min([g(p) for g in L],0)
def handle(R,y0,y1,out,r=.0055,n=10):
    """a cup's ear in the plane z=0 on the +x side"""
    a=np.linspace(np.pi/2,-np.pi/2,n); c=(y0+y1)/2; h=(y1-y0)/2; return [(R-.002+out*np.cos(t)**.8 if np.cos(t)>1e-6 else R-.002,c+h*np.sin(t),0) for t in a]
THINGS={
 'tumbler':cone(0,.105,.033,.038),
 'mug':join(cone(0,.095,.040,.042),path(handle(.041,.024,.086,.040),.0055)),
 'cup':join(cone(0,.062,.026,.042),path(handle(.038,.016,.050,.026),.0036)),
 'phone':box((0,0,0),(.036,.074,.0045),.003),
 'pen':join(cap((0,.006,0),(0,.137,0),.0046),cap((0,-.006,0),(0,.006,0),.0008,.0046)),
 'plate':join(cone(0,.006,.055,.060),lambda p:cone(.008,.0125,.110,.131)(p)),
 'lever':cap((-.06,0,0),(.06,0,0),.0095),
 'card':box((0,0,0),(.030,.045,.0006),.0005),
 'table':lambda p:p[:,1],
}
def rotv(v):
    a=np.linalg.norm(v); return np.eye(3) if a<1e-12 else rig.ax(v,a)
LIM=dict(m=(-12,92),p=(0,108),d=(-12,70),s=(-16,14)); TL=np.array([(-38,42),(-28,62),(-15,62),(-12,58),(-22,78)],float)
def unpack(x,g):
    p={f:[x[3*i],x[3*i+1],x[3*i+2],x[12+i]] for i,f in enumerate(LONG)}; p['thumb']=list(x[16:21]); p['cup']=x[21]; return p
def pack(p): return np.r_[[v for f in LONG for v in p[f][:3]],[p[f][3] for f in LONG],p['thumb'],p.get('cup',0)]
def segs(M):
    out={}
    for f in ALL:
        P=r_.P[f]; out[f]=[(M[f'fi_{f}{k}'][0]@P[k-1]+M[f'fi_{f}{k}'][1],M[f'fi_{f}{k}'][0]@P[k]+M[f'fi_{f}{k}'][1],RAD[f][k-1]) for k in(1,2,3)]
    return out
def segd(a,b,c,d):
    """two lengths: how near they come"""
    u,v,w=b-a,d-c,a-c; A,B,C,D,E=u@u,u@v,v@v,u@w,v@w; q=A*C-B*B; s=np.clip((B*E-C*D)/q,0,1) if q>1e-12 else 0.; t=np.clip((B*s+E)/C,0,1); s=np.clip((B*t-D)/A,0,1); return np.linalg.norm(w+u*s-v*t)
def solve(name,g,say=print):
    sd=THINGS[g['thing']] if g.get('thing') else None; x0=pack(g['start']); R0=np.array(g['axes'],float).T if sd else None; c0=np.array(g['at'],float) if sd else None; free=np.array(g.get('free',[1,1,1,.5,.5,.5]),float); touch=g.get('touch',[]); tot=W0
    hold={f for f,_,_ in touch}; n=len(x0)
    def place(y): return R0@rotv(y[3:]*free[3:]),c0+y[:3]*.02*free[:3]
    def res(z,full=False):
        x=z[:n]*10; y=z[n:]; p=unpack(x,g); M=r_.pose(p); X=rig.skin(V0,W0,M); e=[]; info={}
        if sd:
            R,c=place(y); d=sd((X-c)@R); deep=np.maximum(0,-d-.0010); e.append(deep*900); info['deep']=float(-d.min())
            for f,k,w in touch:
                v=d[PAD[f,k]]; m=np.sort(v)[:max(4,len(v)//6)].mean(); e.append([(m+.0006)*700*w]); info[f'{f}{k}']=round(float(m)*1000,2)
        sg=segs(M); cl=[]
        for i,f in enumerate(ALL):
            for h in ALL[i+1:]:
                if 'thumb'!=h and abs(LONG.index(h)-LONG.index(f))>1: continue
                for a in range(3):
                    for b in range(3):
                        if h!='thumb' and abs(a-b)>1: continue
                        s1,s2=sg[f][a],sg[h][b]; gap=segd(s1[0],s1[1],s2[0],s2[1])-(s1[2]+s2[2])*(.90 if h!='thumb' else .93)
                        if h!='thumb' and a==0 and b==0: gap+=.004
                        if h=='thumb' and b==0: gap+=.006
                        e.append([max(0,-gap)*500]); cl.append(gap)
        info['near']=float(min(cl))
        for (f,a,h,b,w) in g.get('meet',[]):      # one finger's soft side on another finger
            A=X[PAD[f,a]]; B_=X[PAD[h,b]] if (h,b) in PAD and g.get('pads',1) else X[W0[:,idx[f'fi_{h}{b}']]>.6]; dd=np.sqrt(((A[:,None]-B_[None])**2).sum(-1)); e.append([(np.sort(dd.ravel())[:20].mean()-.0035)*500*w]); info[f'meet {f}{h}']=round(float(dd.min())*1000,2)
        for w,fn in g.get('also',[]): e.append([w*fn(X,M,*(place(y) if sd else (None,None)))])
        lo=np.r_[[LIM[q][0] for _ in LONG for q in 'mpd'],[LIM['s'][0]]*4,TL[:,0],0]; hi=np.r_[[LIM[q][1] for _ in LONG for q in 'mpd'],[LIM['s'][1]]*4,TL[:,1],16]
        e.append(np.maximum(0,lo-x)*.6); e.append(np.maximum(0,x-hi)*.6); k_=np.r_[[g.get('stiff',{}).get(f,1.) for f in LONG for _ in range(3)],[g.get('spread',2.)]*4,[g.get('stiff',{}).get('thumb',.6)]*5,.5]; e.append((x-x0)*.012*k_)
        for i,f in enumerate(LONG):      # the end joint goes with the middle one
            e.append([(x[3*i+2]-.58*x[3*i+1]-g.get('dip',0))*.02*g.get('tie',1.)])
        for i in range(3): e.append([(x[3*i]-x[3*i+3])*.008*(0 if name=='point' and i==0 else 1 if (LONG[i] in hold)==(LONG[i+1] in hold) else .2),(x[3*i+1]-x[3*i+4])*.008*(0 if name=='point' and i==0 else 1 if (LONG[i] in hold)==(LONG[i+1] in hold) else .2)])
        e.append(y*.35)
        if full: return p,X,place(y) if sd else None,info
        return np.concatenate([np.atleast_1d(np.asarray(q,float)).ravel() for q in e])
    z=np.r_[x0/10,np.zeros(6)]; s=least_squares(res,z,method='trf',max_nfev=g.get('n',40),diff_step=1e-4,x_scale=1.); p,X,pl,info=res(s.x,True); say(name,'cost %.2f'%s.cost,info); out={f:[round(float(v),1) for v in p[f]] for f in ALL}; out['cup']=round(float(p['cup']),1); return out,X,pl
P_=rig.POSES
def near(f,k,at,w=1.): return (w*300,lambda X,M,R,c:np.linalg.norm((M[f'fi_{f}{k}'][0]@r_.P[f][k]+M[f'fi_{f}{k}'][1])-np.array(at)))
GRIPS={
 'fist':dict(start=P_['fist'],meet=[('thumb',3,'index',2,1.),('thumb',3,'middle',2,.8)],pads=0,stiff={'thumb':.25}),
 'pinch':dict(start=P_['pinch'],meet=[('thumb',3,'index',3,1.5)],stiff={'thumb':.3}),
 'point':dict(start={**P_['fist'],'index':[4,8,5,1]},meet=[('thumb',3,'middle',2,1.)],pads=0,stiff={'thumb':.25,'index':30.},tie=.1),
 'table':dict(thing='table',at=[0,.08,.030],axes=[[-1,0,0],[0,.05,-1],[0,-1,-.05]],start={'index':[6,20,12,4],'middle':[6,22,12,0],'ring':[7,22,12,-3],'pinky':[8,22,12,-9],'thumb':[-22,-6,4,4,4],'cup':0},touch=[(f,3,1) for f in ALL]+[('palm',0,1.)],free=[0,0,1,.5,.5,.5]),
 'pinch_middle':dict(start={**P_['pinch'],'index':[30,26,12,3],'middle':[50,52,22,0],'thumb':[34,34,40,14,16]},meet=[('thumb',3,'middle',3,1.5)],stiff={'thumb':.2,'middle':.5}),
 'pinch_ring':dict(start={**P_['pinch'],'index':[30,26,12,3],'ring':[54,58,26,0],'thumb':[36,44,44,18,20]},meet=[('thumb',3,'ring',3,1.5)],stiff={'thumb':.2,'ring':.5}),
 'pinch_pinky':dict(start={**P_['pinch'],'index':[30,26,12,3],'pinky':[60,54,26,2],'thumb':[36,54,46,20,26]},meet=[('thumb',3,'pinky',3,1.5)],stiff={'thumb':.2,'pinky':.5}),
 'tumbler':dict(thing='tumbler',at=[-.062,.082,.050],axes=[[0,0,1],[1,0,0],[0,1,0]],start={'index':[30,42,22,4],'middle':[34,46,25,0],'ring':[38,50,28,-2],'pinky':[42,50,28,-6],'thumb':[22,10,20,10,20],'cup':6},touch=[('index',3,1),('index',2,.6),('middle',3,1),('middle',2,.6),('ring',3,1),('ring',2,.5),('pinky',3,.8),('thumb',3,1.2)],free=[.2,.3,1,.15,.3,.15]),
 'lever':dict(thing='lever',at=[.0,.088,.026],axes=[[1,0,0],[0,1,0],[0,0,1]],start={'index':[48,70,38,2],'middle':[50,74,40,0],'ring':[52,74,40,-1],'pinky':[54,70,38,-3],'thumb':[10,8,20,20,30],'cup':5},touch=[(f,k,1.) for f in LONG for k in(1,2,3)]+[('thumb',3,.6)],free=[.3,1,1,.3,.3,.3]),
 'phone':dict(thing='phone',at=[.004,.108,.030],axes=[[.80,-.60,.0],[.60,.80,.0],[.0,.0,1.]],start={'index':[16,38,26,4],'middle':[22,46,30,0],'ring':[28,50,32,-3],'pinky':[34,50,32,-8],'thumb':[34,-10,10,18,14],'cup':3},touch=[('index',3,1),('middle',3,1),('ring',3,1),('pinky',3,.7),('thumb',3,.5)],free=[1,1,1,.3,.3,.3],n=60),
 'plate':dict(thing='plate',at=[-.085,.155,.018],axes=[[1,0,0],[0,0,1],[0,-1,0]],spread=12.,start={'index':[2,10,6,6],'middle':[0,8,5,1],'ring':[2,10,6,-4],'pinky':[6,14,8,-10],'thumb':[28,8,10,4,4],'cup':0},touch=[('index',3,1),('middle',3,1),('ring',3,1),('pinky',3,.6),('thumb',3,1.2)],free=[1,1,1,.5,.5,.5]),
 'card':dict(thing='card',at=[.030,.150,.050],axes=[[.9,-.1,.3],[0,1,0],[-.3,0,.95]],start=P_['pinch'],touch=[('index',3,1),('thumb',3,1)],free=[1,1,1,.8,.8,.8],stiff={'thumb':.4}),
}
def done(names,say=print):
    book={}
    out={}
    for n in names:
        g=GRIPS[n]; p,X,pl=solve(n,g,say); b={'pose':p}
        if pl: R,c=pl; b['pos']=[round(float(v),4) for v in c]; b['axes']=[[round(float(v),4) for v in R[:,i]] for i in range(3)]; b['thing']=g['thing']
        out[n]=(p,X,pl); book[n]=b
    json.dump(book,open(HERE+'/grips.json','w'),indent=0); return out
def more():
    B=json.load(open(HERE+'/grips.json')); V=hm.S1@L_; W=rig.halves(rig.weights(hm.S1))
    b=B['lever']; p=json.loads(json.dumps(b['pose'])); bar=np.array(b['pos']); w=np.array([0,.94,.34]); R0=np.stack([-w,[1,0,0],np.cross(-w,[1,0,0])],1); p['pinky'][0]+=14; p['ring'][0]+=22; p['ring'][1]+=16; p['pinky'][1]+=12; p['thumb']=[10,0,15,10,20]
    GRIPS['mug']=dict(thing='mug',at=bar*[0,1,1]+[.015,0,0]-R0@np.array([.079,.055,0]),axes=R0.T,start=p,touch=[(f,k,1.) for f in LONG[:2] for k in(1,2)]+[('index',3,.6),('middle',3,.6),('thumb',3,.8)],free=[1,1,1,.3,.3,.3],stiff={'ring':1.5,'pinky':1.5},n=60)
    p=json.loads(json.dumps(B['pinch']['pose'])); X=rig.skin(V0,W0,r_.pose(p)); c=(X[PAD['thumb',3]].mean(0)+X[PAD['index',3]].mean(0))/2; web=r_.P['index'][0]+np.array([.013,.004,.000]); d=web-c; d/=np.linalg.norm(d); x=np.cross(d,[0,0,1.]); x/=np.linalg.norm(x); p['middle']=[50,52,26,3]; p['ring']=[56,60,34,0]; p['pinky']=[60,60,34,-3]; p['thumb'][0]-=3
    wt=lambda X,M,R,c_:max(0,abs(np.linalg.norm(np.cross(web-c_,R[:,1])))-.003)
    GRIPS['pen']=dict(thing='pen',at=c-d*.030,axes=[x,d,np.cross(x,d)],start=p,touch=[('index',3,1.2),('thumb',3,1.2),('side',3,1.)],free=[1.5,1.5,1.5,1.,.2,1.],stiff={'thumb':.15,'index':.15,'middle':.15},also=[(250,wt),(400,lambda X,M,R,c_:max(0,abs((X[PAD['thumb',3]].mean(0)-X[PAD['index',3]].mean(0))@R[:,1])-.007)),(200,lambda X,M,R,c_:(X[PAD['index',3]].mean(0)-c_)@R[:,1]-.030)],n=60)
k_=W0[:,idx['fi_middle3']]>.5; PAD['side',3]=np.where(k_&(N0[:,0]>.75))[0]
try: more()
except Exception as e_: print('no more yet',e_)
if __name__=='__main__':
    a=sys.argv[1]; done(list(GRIPS) if a=='all' else a.split(','))
