"""build.py (Meadowlark Circle, half an hour on): the same street with the sun up, for the town waking (nodes 114 to 117). The street's own build.py runs as it is; one garage gets an inside and a door that opens."""
import os,sys
STREET=True; _R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'real')
if not os.path.exists(_R): _R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1,_R); _s=open(os.path.join(_R,'build.py')).read(); exec(compile(_s[:_s.index("if __name__=='__main__'")],'street','exec'),globals())
SUN=dict(way=[.46,.125,.875],light=[1.,.62,.30],strength=4.5)
AIR=dict(haze=[.62,.40,.27,.0014],wet=.34,bright=[0.,.45,.35],calmer=.25,dawn=1.35,lamps=1.3,exposure=1.)
LAWN=np.array([1.7,1.5,1.2]); OPENS=['Bulb_NE']            # whose garage door is a piece of its own
PATH=np.array([[-46,-4.2],[-40,-4.4],[-30,-3.7],[-18,-3.6],[-4,-2.6],[12,-2.4],[27,-3.9],[34,-2.2],[41,2.8],[46,2.4]],float)
_more=[]
def _q(n,P,face,col,k): P=np.asarray(P,float); t=np.concatenate([np.stack([P[0],P[1],P[2]])[None],np.stack([P[0],P[2],P[3]])[None]]); _more.append((facing(PL.out(n,t),PL.turn(n,np.array([face],float))[0]),np.array(col,float),'Garage_In_'+n,k))
def _box(n,c,h,col,k=2):
    c,h=np.array(c,float),np.array(h,float)
    for a in range(3):
        for sg in (-1,1): o=np.zeros(3); o[a]=sg; u=np.roll(np.eye(3)[a],1); v=np.roll(u,1); _q(n,[c+(o+u*x+v*y)*h for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],o,col,k)
for _n in OPENS:
    g=PL.HOMES[_n]['drive']; e0,e1,f0,f1,y0,y1=g-1.62,g+1.62,-5.7,-.05,.075,2.42; wall=S.lin((.70,.68,.63)) if hasattr(S,'lin') else srgb_to((.70,.68,.63)); wood=srgb_to((.50,.38,.26))
    _q(_n,[(e0,y0,f0),(e1,y0,f0),(e1,y0,.10),(e0,y0,.10)],(0,1,0),srgb_to((.50,.49,.46)),2); _q(_n,[(e0,y1,f0),(e1,y1,f0),(e1,y1,f1),(e0,y1,f1)],(0,-1,0),wall,2); _q(_n,[(e0,y0,f0),(e1,y0,f0),(e1,y1,f0),(e0,y1,f0)],(0,0,1),wall,2)
    _q(_n,[(e0,y0,f0),(e0,y0,f1),(e0,y1,f1),(e0,y1,f0)],(1,0,0),wall,2); _q(_n,[(e1,y0,f0),(e1,y0,f1),(e1,y1,f1),(e1,y1,f0)],(-1,0,0),wall,2); _q(_n,[(e0,PL.GTOP-.005,f1),(e1,PL.GTOP-.005,f1),(e1,y1,f1),(e0,y1,f1)],(0,0,-1),wall,2)
    for a,b in ((e0,g-PL.GAR),(g+PL.GAR,e1)): _q(_n,[(a,y0,f1),(b,y0,f1),(b,y1,f1),(a,y1,f1)],(0,0,-1),wall,2)
    for y in (.62,1.18,1.74): _box(_n,(g,y,f0+.24),(1.5,.016,.22),wood)                       # shelves along the back, and what is kept on them
    for e in (-1.46,0,1.46): _box(_n,(g+e,.95,f0+.40),(.022,.88,.022),wood)
    r_=np.random.default_rng(6); cols=[(.62,.48,.32),(.58,.45,.30),(.30,.40,.50),(.66,.52,.35),(.52,.22,.18),(.78,.75,.68),(.28,.36,.26)]
    for y in (.636,1.196,1.756):
        x=-1.38
        while x<1.25: w,h,d=r_.uniform(.10,.24),r_.uniform(.09,.20),r_.uniform(.10,.17); _box(_n,(g+x+w,y+h,f0+.05+d),(w,h,d),srgb_to(cols[r_.integers(len(cols))])); x+=2*w+r_.uniform(.02,.16)
    _box(_n,(g+1.50,1.05,-2.6),(.03,.95,.03),srgb_to((.62,.63,.64)),14); _box(_n,(g+1.50,1.05,-2.15),(.03,.95,.03),srgb_to((.62,.63,.64)),14); [_box(_n,(g+1.50,.35+.28*i,-2.375),(.02,.015,.21),srgb_to((.62,.63,.64)),14) for i in range(6)]      # a ladder against the side
    _box(_n,(g,2.40,-2.7),(.07,.012,.07),srgb_to((.8,.8,.78))); _box(_n,(g,2.345,-2.7),(.045,.045,.045),(1.,.84,.54),15)                                     # a bare bulb
    import yards as _Y
    for make,e,f,turn_ in ((lambda S_:_Y.bicycle(S_,(.50,.16,.13),.95),-1.28,-2.9,90),(_Y.bins,1.05,-4.6,-90)):
        S_=_Y.Skin(); make(S_); T_,C_,K_=np.concatenate(S_.T),np.concatenate(S_.C),np.concatenate(S_.K); a=math.radians(turn_); M_=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); T_=T_@M_.T+[g+e,y0,f]; N_=np.concatenate(S_.N)@M_.T; t=PL.out(_n,T_); nn_=PL.turn(_n,N_).mean(1); gg=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); fl=(gg*nn_).sum(1)<0; t[fl]=t[fl][:,::-1]
        for k_ in np.unique(K_): m=K_==k_; _more.append((t[m],np.broadcast_to(C_,T_.shape).mean(1)[m],'Garage_In_'+_n,int(k_)))
_t=np.concatenate([a for a,_,_,_ in _more]); _c=np.concatenate([np.broadcast_to(b_,(len(a),3)) for a,b_,_,_ in _more]); _nn=np.concatenate([np.full(len(a),c,object) for a,_,c,_ in _more]); _k=np.concatenate([np.full(len(a),k) for a,_,_,k in _more])
N=list(N)+sorted(set(_nn)-set(N)); keep=np.r_[keep,np.ones(len(N)-len(keep),bool)]; W=np.r_[W,[N.index(x) for x in _nn]]; T=np.concatenate([T,_t]); C=np.concatenate([C,_c]); nm=np.r_[nm,_nn]; K=np.r_[K,_k]; keepT=np.r_[keepT,np.ones(len(_t),bool)]; s=srgb(C)
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
if __name__=='__main__': solids()
