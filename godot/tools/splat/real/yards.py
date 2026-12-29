"""yards.py: what makes each house on the street its own: its beds, shrubs and small trees (splats on real stems), what stands about in front of it (drawn here), its door, its lawn.
Early June in Texas, at dawn, on a Sunday. Places are in the house's own frame (plan.py): e toward the garage, f out from the wall, so all of it turns over with a mirrored house.
YARDS says who has what; `who` says why. No two neighbours share a set (check_plan.py looks)."""
import numpy as np,math
from fine_car import Skin,lin
import plan as PL
PLAIN,WOOD,METAL,CLOTH,CONC=8,5,14,8,3
TERRA=lin((.60,.33,.22)); STEEL=np.array([.34,.35,.37]); DARK=np.array([.014,.014,.016]); WHITE=lin((.84,.82,.77)); STONE=lin((.62,.60,.55))
# ---- drawn things. Each stands at 0,0 with its foot on the ground (y=0), its face toward +z
def rod(S,a,b,r,c,k=METAL,seg=8,r2=None):
    a,b=np.array(a,float),np.array(b,float); d=b-a; d/=np.linalg.norm(d); u=np.cross(d,[.31,.2,.93]); u/=np.linalg.norm(u); v=np.cross(d,u); t=np.arange(seg)/seg*2*np.pi; ring=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v; r2=r if r2 is None else r2; S.grid(np.stack([a+ring*r*.98,a+ring*r,b+ring*r2,b+ring*r2*.98]),c,k,np.stack([a-d*.0,a,b,b+d*.0]) if 0 else (a+b)/2 if np.linalg.norm(b-a)<4*r else np.array([a,a,b,b]),closed=True)
def bent(S,P,r,c,k=METAL,seg=8):
    P=np.array(P,float); d=np.gradient(P,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); u=np.cross(d,[.31,.2,.93]); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(d,u); t=np.arange(seg)/seg*2*np.pi; S.grid(P[:,None]+(np.cos(t)[None,:,None]*u[:,None]+np.sin(t)[None,:,None]*v[:,None])*r,c,k,P,closed=True)
def lathe(S,prof,c,k,mid=None,o=(0,0,0),seg=28,sq=None):
    p=np.array(prof,float); t=np.arange(seg)/seg*2*np.pi; o=np.array(o,float); X=np.stack([o[0]+np.outer(p[:,0],np.cos(t)),o[1]+np.repeat(p[:,1:],seg,1),o[2]+np.outer(p[:,0],np.sin(t))],-1); d=np.gradient(p,axis=0); n=np.stack([d[:,1],-d[:,0]],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); N=np.stack([np.outer(n[:,0],np.cos(t)),np.repeat(n[:,1:],seg,1),np.outer(n[:,0],np.sin(t))],-1)
    Xc=np.concatenate([X,X[:,:1]],1); Nc=np.concatenate([N,N[:,:1]],1); a,b,cc,dd=[np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],0) for A in (Xc,)][0]; na,nb,nc,nd=np.stack([Nc[:-1,:-1],Nc[1:,:-1],Nc[1:,1:],Nc[:-1,1:]],0); T=np.concatenate([np.stack([a,b,cc],2).reshape(-1,3,3),np.stack([a,cc,dd],2).reshape(-1,3,3)]); M=np.concatenate([np.stack([na,nb,nc],2).reshape(-1,3,3),np.stack([na,nc,nd],2).reshape(-1,3,3)]); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-10; S.T.append(T[ar]); S.N.append(M[ar]); S.C.append(np.broadcast_to(np.asarray(c,float),T[ar].shape).copy()); S.K.append(np.full(ar.sum(),k))
def block(S,c,h,col,k=PLAIN,r=.008): S.pad(c,h,np.asarray(col,float),k,r)
def pot(S,r=.17,h=.30,c=TERRA,o=(0,0,0)): lathe(S,[(0,.0),(r*.70,.0),(r*.74,.02),(r*.96,h*.80),(r*1.12,h*.82),(r*1.12,h),(r*.98,h),(r*.93,h*.88),(0,h*.88)],c,PLAIN,o=o)
def barrel(S): 
    lathe(S,[(0,0),(.25,0),(.275,.10),(.285,.20),(.285,.34),(.262,.34),(.258,.30),(0,.30)],lin((.40,.29,.20)),WOOD); [lathe(S,[(q,y-.016),(q+.006,y-.015),(q+.006,y+.015),(q,y+.016)],STEEL*.5,METAL) for q,y in ((.268,.07),(.286,.28))]
def birdbath(S):
    lathe(S,[(0,0),(.19,0),(.19,.05),(.15,.07),(.09,.12),(.075,.30),(.09,.46),(.065,.52),(.08,.58),(.13,.62),(.27,.68),(.31,.74),(.315,.76),(.29,.76),(.26,.725),(.15,.70),(0,.695)],STONE*.8,CONC); lathe(S,[(.268,.735),(0,.735)],np.array([.02,.03,.04]),9)
def hose(S,col=(.10,.20,.11)):                          # coiled on a wall hanger
    c=lin(col); t=np.linspace(0,2*np.pi*6.5,190); r=.17+.035*np.sin(t*.31+1); P=np.column_stack([r*np.cos(t)*1.05,.86+r*np.sin(t),.075+.055*(t/t[-1])+.006*np.sin(t*2.7)]); bent(S,P,.0095,c,PLAIN,6); q=np.linspace(0,1,26); bent(S,np.column_stack([.18+.05*np.sin(q*3),.84-.81*q**.8,.12+.10*q+.20*q**3]),.0095,c,PLAIN,6); t2=np.linspace(0,2.4,24); bent(S,np.column_stack([.19+.30*np.sin(t2*1.2),0*t2+.012,.42+.22*(1-np.cos(t2*1.4))]),.0095,c,PLAIN,6)
    block(S,(0,.88,.03),(.05,.09,.03),STEEL*.6,METAL); rod(S,(0,.93,.05),(0,.93,.16),.012,STEEL*.6); rod(S,(.36,.42,0),(.36,.42,.07),.013,STEEL); block(S,(.36,.45,.055),(.028,.006,.010),np.array([.25,.03,.02]),METAL,.004)
def bins(S,col=(.13,.17,.16)):                          # two wheeled bins
    for x,c in ((0,lin(col)),(.66,lin((.16,.24,.34)))):
        P=[]; 
        for y,w,d in ((.07,.21,.20),(.10,.225,.215),(.92,.275,.30),(.95,.285,.31),(.985,.285,.31)): 
            a=np.linspace(0,2*np.pi,33)[:-1]; q=np.sign(np.cos(a))*np.abs(np.cos(a))**.35; z=np.sign(np.sin(a))*np.abs(np.sin(a))**.35; P.append(np.stack([x+w*q,0*a+y,d*z+.02],1))
        S.grid(np.array(P),c,PLAIN,(x,.5,.02),closed=True); a=np.array([(u,v) for u in (-1,1) for v in (-1,1)]); L=np.linspace(0,1,7); u=np.linspace(-1,1,7); S.grid(np.stack([np.broadcast_to(x+.295*u[:,None],(7,7)),1.00+.045*np.sin(np.pi*L)[None]*(1-.25*u[:,None]**2),np.broadcast_to(-.31+.65*L[None],(7,7))],-1),c*1.15,PLAIN,(x,.6,0)); block(S,(x,.985,.02),(.295,.012,.325),c*1.1,PLAIN); rod(S,(x-.22,.97,-.34),(x+.22,.97,-.34),.016,c*.7,PLAIN)
        for sx in (-1,1): lathe_x(S,(x+sx*.245,.10,-.19),.10,.05)
        for q in (-.12,0,.12): block(S,(x+q,.52,.255),(.012,.33,.010),c*.85,PLAIN,.006)
def lathe_x(S,o,r,w,c=None,seg=20,k=PLAIN):             # a wheel on an axle along x
    c=DARK if c is None else c; t=np.arange(seg)/seg*2*np.pi; p=[(-w/2,r*.55),(-w/2,r*.94),(-w*.3,r),(w*.3,r),(w/2,r*.94),(w/2,r*.55)]; S.grid(np.stack([np.stack([0*t+o[0]+a,o[1]+b*np.cos(t),o[2]+b*np.sin(t)],1) for a,b in p]),c,k,o,closed=True); [S.grid(np.stack([np.stack([0*t+o[0]+s*w*.42,o[1]+b*np.cos(t),o[2]+b*np.sin(t)],1) for b in (r*.56,.001)]),STEEL*.7,METAL,o,closed=True) for s in (-1,1)]
def hoop(S):                                            # a basketball hoop on its own foot, the board toward the drive
    block(S,(0,.07,-.30),(.36,.07,.26),np.array([.05,.05,.055]),PLAIN,.04); rod(S,(0,.10,-.24),(0,2.55,-.24),.038,STEEL*.45); rod(S,(0,.14,-.50),(0,1.05,-.25),.018,STEEL*.45); [rod(S,(s*.10,y,-.24),(s*.16,y+.18,.33),.014,STEEL*.45) for s in (-1,1) for y in (2.30,2.62)]
    block(S,(0,2.86,.36),(.56,.37,.016),lin((.80,.80,.78)),2,.010); [block(S,(x,y,.378),h,np.array([.22,.035,.025]),PLAIN,.002) for x,y,h in ((0,3.20,(.55,.016,.003)),(0,2.52,(.55,.016,.003)),(-.54,2.86,(.016,.35,.003)),(.54,2.86,(.016,.35,.003)),(0,3.03,(.24,.014,.003)),(-.23,2.86,(.014,.18,.003)),(.23,2.86,(.014,.18,.003)),(0,2.69,(.24,.014,.003)))]
    t=np.linspace(0,2*np.pi,33); bent(S,np.column_stack([.225*np.cos(t),0*t+2.62,.64+.225*np.sin(t)]),.009,np.array([.45,.09,.02])); block(S,(0,2.62,.40),(.08,.035,.03),np.array([.45,.09,.02]),METAL)
    for i in range(12):                                 # the net: threads that cross
        for sg in (-1,1): q=np.linspace(0,1,7); a=i/12*2*np.pi+sg*q*.75; r=.22-.085*q**.7; bent(S,np.column_stack([r*np.cos(a),2.61-.42*q,.64+r*np.sin(a)]),.0035,WHITE*.8,PLAIN,4)
def bicycle(S,col=(.20,.36,.44),size=.72,lie=False):
    """a kid's bike, along x; lying: on its side in the grass"""
    S2=Skin(); c=lin(col); R=.25; ax,bx=-.42,.42; 
    for x in (ax,bx):
        t=np.linspace(0,2*np.pi,41); bent(S2,np.column_stack([x+R*np.cos(t),R+.02+R*np.sin(t),0*t]),.021,DARK,PLAIN,8); bent(S2,np.column_stack([x+.228*np.cos(t),R+.02+.228*np.sin(t),0*t]),.009,STEEL*1.2,METAL,6); [rod(S2,(x,R+.02,.012*(-1)**i),(x+.225*np.cos(i/16*2*np.pi),R+.02+.225*np.sin(i/16*2*np.pi),0),.0022,STEEL,METAL,4) for i in range(16)]; rod(S2,(x,R+.02,-.05),(x,R+.02,.05),.014,STEEL)
    w=R+.02; bb=(-.05,.25,0); seat=(-.17,.60,0); head=(.27,.62,0)
    for a,b,r in ((bb,seat,.016),(bb,head,.020),((-.15,.54,0),(.255,.58,0),.017),((ax,w,.045),bb,.010),((ax,w,-.045),bb,.010),((ax,w,.045),(-.15,.53,.012),.009),((ax,w,-.045),(-.15,.53,-.012),.009),(head,(.235,.72,0),.018),((bx,w,.05),(.29,.54,.03),.012),((bx,w,-.05),(.29,.54,-.03),.012)): rod(S2,a,b,r,c)
    rod(S2,(.235,.70,0),(.215,.80,0),.012,STEEL); bent(S2,[(.10,.86,-.27),(.17,.86,-.22),(.215,.81,-.08),(.215,.80,0),(.215,.81,.08),(.17,.86,.22),(.10,.86,.27)],.011,STEEL); [rod(S2,(.11,.86,s*.20),(.03,.86,s*.30),.017,np.array([.03,.03,.035]),PLAIN) for s in (-1,1)]
    S2.pad((-.20,.655,0),(.13,.028,.065),np.array([.02,.02,.022]),PLAIN,.024); rod(S2,(-.175,.58,0),(-.185,.64,0),.013,STEEL); t=np.arange(25)/24*2*np.pi; bent(S2,np.column_stack([-.05+.075*np.cos(t),.25+.075*np.sin(t),0*t+.045]),.006,STEEL*.6); [rod(S2,(-.05,.25,s*.05),(-.05+s*.10,.25-.07*s,s*.07),.008,STEEL*.7) for s in (-1,1)]; [S2.pad((-.05+s*.10,.25-.07*s,s*.115),(.045,.011,.042),DARK,PLAIN,.006) for s in (-1,1)]
    k=size/.72; 
    for T,N,C,K in zip(S2.T,S2.N,S2.C,S2.K):
        T,N=T*k,N.copy()
        if lie: a=math.radians(78); M=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); T,N=T@M.T,N@M.T; T=T+[0,.055,0]
        S.T.append(T); S.N.append(N); S.C.append(C); S.K.append(K)
def ball(S,c=(.75,.72,.66),r=.11,dots=True):
    a=np.linspace(-np.pi/2,np.pi/2,13); lathe(S,np.stack([r*np.cos(a),r+r*np.sin(a)],1),lin(c),PLAIN,seg=20)
    if dots:
        g=(1+5**.5)/2; V=np.array([(0,s*1,t*g) for s in (-1,1) for t in (-1,1)]+[(s*1,t*g,0) for s in (-1,1) for t in (-1,1)]+[(t*g,0,s*1) for s in (-1,1) for t in (-1,1)],float); V/=np.linalg.norm(V[0])
        for v in V: u=np.cross(v,[.3,.9,.1]); u/=np.linalg.norm(u); w=np.cross(v,u); t=np.arange(5)/5*2*np.pi; q=v*np.cos(.33)+np.sin(.33)*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*w); T=np.array([[v,q[i],q[(i+1)%5]] for i in range(5)])*r*1.01+[0,r,0]; S.T.append(T); S.N.append(np.broadcast_to(v,T.shape).copy()); S.C.append(np.broadcast_to(DARK*1.5,T.shape).copy()); S.K.append(np.full(5,PLAIN))
def wicker(S,cushion=(.36,.46,.44)):                    # a round-backed wicker chair with a cushion
    c=lin((.62,.50,.34)); t=np.linspace(-.15,np.pi+.15,29); 
    for y,r in zip(np.linspace(.08,.44,8),np.linspace(.27,.30,8)): a=np.linspace(0,2*np.pi,30); bent(S,np.column_stack([r*np.cos(a),0*a+y,r*.92*np.sin(a)]),.011,c*(.85+.3*((y*50)%1)),WOOD,5)
    for i in range(18): a=i/18*2*np.pi; rod(S,(.265*np.cos(a),.0,.245*np.sin(a)),(.30*np.cos(a),.45,.276*np.sin(a)),.008,c*.8,WOOD,5)
    for j,q in enumerate(np.linspace(0,1,11)): top=.45+q*.50; a=np.linspace(np.pi*(1.0+.16*q),np.pi*(2.0-.16*q),24); rr=.305+.05*q; drop=(np.abs((a-1.5*np.pi)/(np.pi*.5))**2.4)*q*.26; bent(S,np.column_stack([rr*np.cos(a),top-drop,rr*.92*np.sin(a)-.02*q]),.012 if j<10 else .022,c*(.8+.35*(j%2)),WOOD,5)
    for a in np.linspace(np.pi*1.04,np.pi*1.96,15): dr=(abs((a-1.5*np.pi)/(np.pi*.5))**2.4)*.26; rod(S,(.30*np.cos(a),.45,.276*np.sin(a)),(.352*np.cos(a),.95-dr,.324*np.sin(a)-.02),.008,c*.8,WOOD,5)
    S.pad((0,.47,.0),(.255,.045,.235),lin(cushion),PLAIN,.042)
def teatable(S):
    lathe(S,[(.0,.50),(.24,.50),(.245,.51),(.24,.52),(0,.52)],lin((.60,.50,.38)),WOOD); [rod(S,(.17*np.cos(a),0,.17*np.sin(a)),(.10*np.cos(a),.50,.10*np.sin(a)),.012,lin((.50,.40,.29)),WOOD) for a in (0.5,2.6,4.7)]; lathe(S,[(0,.522),(.06,.523),(.065,.531),(0,.530)],WHITE,PLAIN,o=(.04,0,.05)); lathe(S,[(.018,.531),(.030,.545),(.034,.585),(.031,.585),(.026,.548),(0,.54)],lin((.70,.76,.80)),PLAIN,o=(.04,0,.05)); t=np.linspace(-1.4,1.4,9); bent(S,np.column_stack([.073+.014*np.cos(t),.561+.014*np.sin(t),0*t+.05]),.003,lin((.70,.76,.80)),PLAIN,5)
def bench(S,c=(.42,.36,.29)):
    c=lin(c); [block(S,(0,.43,-.13+i*.095),(.62,.013,.040),c*(.9+.1*(i%2)),WOOD,.006) for i in range(4)]; [block(S,(0,.60+i*.12,-.215-.018*i),(.62,.045,.012),c*(1-.08*(i%2)),WOOD,.006) for i in range(3)]
    for x in (-.54,.54): bent(S,[(x,0,.18),(x,.40,.17),(x,.415,-.14),(x,.60,-.20),(x,.90,-.27)],.017,STEEL*.35); rod(S,(x,.41,-.14),(x,0,-.24),.016,STEEL*.35); bent(S,[(x,.41,.17),(x,.60,.16),(x,.635,.08),(x,.635,-.20)],.014,STEEL*.35)
def barrow(S):                                          # a wheelbarrow with weeds in it (the weeds are splats), a bucket, a kneeling board
    c=lin((.20,.34,.24)); P=[]; 
    for y,w,a,b in ((.26,.17,-.24,.24),(.30,.20,-.29,.30),(.52,.31,-.38,.45),(.53,.325,-.395,.465),(.515,.30,-.37,.44),(.30,.18,-.27,.28)): t=np.linspace(0,2*np.pi,29)[:-1]; q=np.sign(np.cos(t))*np.abs(np.cos(t))**.5; z=np.sign(np.sin(t))*np.abs(np.sin(t))**.5; P.append(np.stack([w*q,0*t+y,(a+b)/2+(b-a)/2*z],1))
    S.grid(np.array(P[:4]),c,METAL,(0,.45,0),closed=True); S.grid(np.stack([P[5],P[5]*[.01,1,.01]+[0,0,.004]]),c*.6,METAL,N=(0,1,0),closed=True); S.grid(np.array(P[3:]),c*.6,METAL,N=(0,1,0),closed=True); lathe_x(S,(0,.19,.60),.19,.07)
    for s in (-1,1): rod(S,(s*.05,.19,.60),(s*.24,.30,.0),.017,lin((.50,.40,.28)),WOOD); rod(S,(s*.24,.30,.0),(s*.29,.60,-.86),.017,lin((.50,.40,.28)),WOOD); rod(S,(s*.22,.29,-.10),(s*.24,0,-.30),.013,STEEL*.5); rod(S,(s*.284,.565,-.76),(s*.292,.61,-.90),.021,DARK*1.6,PLAIN)
    lathe(S,[(0,0),(.115,0),(.145,.26),(.15,.265),(.14,.265),(.11,.02),(0,.02)],lin((.66,.66,.62)),PLAIN,o=(.72,0,.25)); t=np.linspace(0,np.pi,13); bent(S,np.column_stack([.72+.148*np.cos(t),.26-.10*np.sin(t),.25+.12*np.sin(t)]),.004,STEEL); block(S,(.70,.022,-.30),(.22,.022,.11),lin((.34,.46,.36)),PLAIN,.018)
def flag(S):                                            # the flag at the porch post, hanging in soft folds
    a=np.array([0,0,0.]); b=np.array([0,.62,.98]); rod(S,a,b,.012,lin((.72,.66,.52)),WOOD); lathe(S,[(0,-.01),(.022,0),(.022,.03),(0,.045)],lin((.70,.58,.26)),METAL,o=b); block(S,(0,.0,-.01),(.03,.06,.02),STEEL,METAL)
    L,Hh=.80,.52; nu,nv=40,27; u=np.linspace(0,1,nu); v=np.linspace(0,1,nv); d=(b-a)/np.linalg.norm(b-a); top=b-d*.03; U,V_=np.meshgrid(u,v,indexing='ij')            # u: down from the staff's end along the fly, v: along the staff
    fold=np.sin(V_*9.5+U*2.)*.055*(.25+U)+np.sin(V_*21+1)*.018*U; X=top[None,None]-d*(V_*Hh)[...,None]+np.stack([fold,-U*L*(1-.10*V_),-.10*U*(1-V_)-.26*U*V_],-1); red,wh,bl=np.array([.23,.022,.026]),lin((.80,.78,.72)),np.array([.022,.034,.10]); C=np.where((np.floor(V_*13).astype(int)%2==0)[...,None],red,wh); C=np.where(((V_<7/13)&(U<.40))[...,None],bl,C)
    st=(V_<7/13)&(U<.40)&((np.round(U*nu).astype(int)%4==1)&(np.round(V_*nv).astype(int)%4==1)); C=np.where(st[...,None],wh,C)
    for sg in (1,-1): S.grid(X,C,CLOTH,N=(sg*1.,0,.15))
def gnome(S):
    lathe(S,[(0,0),(.085,0),(.095,.02),(.10,.10),(.085,.18),(.055,.22)],lin((.26,.34,.48)),PLAIN,seg=18); lathe(S,[(.03,.20),(.055,.225),(.058,.26),(.045,.285)],lin((.74,.54,.42)),PLAIN,seg=16); lathe(S,[(.066,.265),(.060,.28),(.035,.36),(.012,.43),(0,.44)],lin((.52,.17,.13)),PLAIN,seg=16); lathe(S,[(.002,.10),(.045,.17),(.056,.21),(.05,.235),(0,.235)],lin((.80,.78,.74)),PLAIN,o=(0,0,.030),seg=14); [S.pad((s*.045,.018,.07),(.034,.022,.05),lin((.24,.16,.11)),PLAIN,.018) for s in (-1,1)]
def paper(S):                                           # the Sunday paper in its sleeve
    a=np.linspace(0,2*np.pi,15)[:-1]; x=np.linspace(-.17,.17,9); r=.032+.004*np.sin(x*40); S.grid(np.stack([np.broadcast_to(x[:,None],(9,14)),.034+np.outer(r,np.sin(a)),np.outer(r*1.15,np.cos(a))],-1),lin((.72,.72,.70)),PLAIN,np.column_stack([x,0*x+.034,0*x]),closed=True); block(S,(.0,.034,0),(.171,.026,.030),lin((.66,.64,.58)),PLAIN,.010); rod(S,(.17,.034,0),(.235,.018,.02),.010,lin((.72,.72,.70)),PLAIN,6,.022)
def board(S,c=(.55,.24,.16)):                           # a skateboard leaning on the wall
    c=lin(c); L=np.linspace(-.40,.40,25); w=.098*np.sqrt(np.clip(1-np.clip((np.abs(L)-.30)/.10,0,1)**2,0,1))+.002; k=.9*np.clip(np.abs(L)-.27,0,1)**1.6; q=np.linspace(-1,1,7)
    for o,cc,sg in ((.006,DARK*1.3,1),(-.006,c,-1)): S.grid(np.stack([np.outer(w,q),np.broadcast_to((.42+L)[:,None],(25,7)),np.broadcast_to((.20-.20*(L+.40)/.80+k*.6)[:,None]+o,(25,7))],-1),cc,WOOD,N=(0,.24*sg,.97*sg))
    for y in (.16,.68): z=.20-.20*(y-.02)/.80; rod(S,(-.075,y,z-.045),(.075,y,z-.045),.008,STEEL); [lathe_x(S,(s*.082,y,z-.05),.027,.034,lin((.74,.70,.58)),14) for s in (-1,1)]
def crate(S,c=(.20,.30,.44)):
    c=lin(c); [block(S,(0,y,z),h,c,PLAIN,.005) for y,z,h in ((.012,0,(.165,.012,.165)),)]; [block(S,(x,y,z),h,c*(.85+.1*(i%2)),PLAIN,.005) for i,(x,y,z,h) in enumerate([(0,y,s*.16,(.165,.018,.008)) for y in (.03,.10,.17,.262) for s in (-1,1)]+[(s*.16,y,0,(.008,.018,.165)) for y in (.03,.10,.17,.262) for s in (-1,1)]+[(sx*.155,.14,sz*.155,(.014,.14,.014)) for sx in (-1,1) for sz in (-1,1)]+[(x,.14,s*.16,(.008,.13,.006)) for x in (-.08,0,.08) for s in (-1,1)]+[(s*.16,.14,x,(.006,.13,.008)) for x in (-.08,0,.08) for s in (-1,1)])]
def feeder(S):                                          # a bird feeder on a crook
    t=np.linspace(0,1,24); bent(S,np.concatenate([np.column_stack([0*t[:12],t[:12]*1.75/t[11],0*t[:12]]),np.column_stack([.16-.16*np.cos(np.pi*t[1:]),1.75+.16*np.sin(np.pi*t[1:]),0*t[1:]])]),.010,DARK*1.5); lathe(S,[(0,1.33),(.10,1.33),(.105,1.345),(.055,1.35),(.055,1.55),(.10,1.56),(.0,1.64)],lin((.38,.28,.20)),WOOD,o=(.32,0,0),seg=16); rod(S,(.32,1.63,0),(.32,1.76,0),.003,STEEL)
def rocks(S,seed=1,n=4,span=1.2):
    r=np.random.default_rng(seed)
    for i in range(n): a=np.linspace(-np.pi/2,np.pi/2,9); b=np.arange(14)/14*2*np.pi; w=r.uniform(.12,.30); o=np.array([r.uniform(-span,span),w*.25,r.uniform(-.18,.18)]); q=np.stack([np.outer(np.cos(a),np.cos(b)),np.outer(np.sin(a),0*b+1)*.62,np.outer(np.cos(a),np.sin(b))*.8],-1); q*=w*(1+.16*np.sin(q[...,:1]*5+i)*np.cos(q[...,2:]*6+i*2)+.08*np.sin(q[...,1:2]*11+i)); S.grid(q+o,STONE*r.uniform(.55,.85),CONC,o,closed=True)
def chimes(S):                                          # hang from y=0 down
    lathe(S,[(0,-.10),(.055,-.10),(.055,-.085),(0,-.085)],lin((.42,.31,.21)),WOOD,seg=16); [rod(S,(0,0,0),(.05*np.cos(a),-.085,.05*np.sin(a)),.0015,DARK) for a in (0,2.1,4.2)]; [rod(S,(.042*np.cos(a),-.12,.042*np.sin(a)),(.042*np.cos(a),-.12-l,.042*np.sin(a)),.007,STEEL*1.5,METAL,8) for a,l in zip(np.arange(6)/6*2*np.pi,(.34,.31,.28,.25,.23,.21))]; rod(S,(0,-.10,0),(0,-.42,0),.0015,DARK); block(S,(0,-.44,0),(.022,.03,.003),lin((.42,.31,.21)),WOOD,.003)
def basket(S):                                          # a hanging basket, from y=0 down
    lathe(S,[(0,-.50),(.08,-.49),(.15,-.42),(.165,-.36),(.15,-.36),(0,-.37)],lin((.30,.24,.17)),WOOD,seg=20); [rod(S,(0,0,0),(.155*np.cos(a),-.365,.155*np.sin(a)),.0025,DARK) for a in (0.3,2.4,4.5)]
def agave(S,n=26,h=.55,c=(.36,.47,.42),seed=3):
    r=np.random.default_rng(seed); c=lin(c)
    for i in range(n):
        a=i*2.39996; q=(i+.5)/n; up=math.radians(82-62*q); L=h*(1.05-.12*q)*r.uniform(.9,1.1); w=.060*h/.55; t=np.linspace(0,1,8); out=np.cos(up)*L*t+.02; y=np.sin(up)*L*t+.10*L*q*t**2*0+.03; y=y-0*t; bend=.10*L*t**2*q; y=y+bend; wd=w*np.sin(np.pi*np.clip(t*.86+.14,0,1))**.7*(1-t**5); d=np.array([np.cos(a),0,np.sin(a)]); s=np.array([-np.sin(a),0,np.cos(a)]); m=np.stack([out,y],1); P=np.stack([m[:,:1]*d+m[:,1:]*np.array([0,1.,0])+s*(wd*k)[:,None]+np.array([0,1.,0])*(abs(k)*wd*.45)[:,None] for k in (-1,-.5,0,.5,1)],1)
        nn=np.array([-np.sin(up),0,0])[0]*d+np.array([0,np.cos(up),0]); S.grid(P,np.where(np.abs(np.array([-1,-.5,0,.5,1]))[None,:,None]>.9,c*1.5,c*r.uniform(.8,1.1)),PLAIN,N=nn/np.linalg.norm(nn))
def tallgrass(S,n=150,h=.55,c=(.52,.48,.30),seed=5,r0=.10):
    r=np.random.default_rng(seed); c=lin(c); a=r.random(n)*2*np.pi; q=r.random(n)**.6; L=h*r.uniform(.7,1.1,n); t=np.linspace(0,1,4); T=[];N=[];C=[]
    for i in range(n):
        d=np.array([np.cos(a[i]),0,np.sin(a[i])]); s=np.array([-d[2],0,d[0]]); b=d*r0*q[i]; P=[b+d*(L[i]*(.15+.65*q[i])*x**2)+np.array([0,L[i]*(x-.30*q[i]*x**3),0]) for x in t]; w=.0055
        for j in range(3): w0,w1=w*(1-t[j]**2),w*(1-t[j+1]**2)+.0004; T+= [[P[j]-s*w0,P[j]+s*w0,P[j+1]+s*w1],[P[j]-s*w0,P[j+1]+s*w1,P[j+1]-s*w1]]; N+=[np.repeat([d*.4+[0,.9,0]],3,0)]*2; C+=[np.repeat([c*(.6+.7*t[j])],3,0)]*2
    S.T.append(np.array(T)); S.N.append(np.array(N)); S.C.append(np.array(C)); S.K.append(np.full(len(T),PLAIN))
def pile(S,col=(.12,.24,.13)):                          # a hose coiled on the grass, its end run back to the wall
    c=lin(col); t=np.linspace(0,2*np.pi*7,230); r=.24+.045*np.sin(t*.37+1)-.004*t; bent(S,np.column_stack([r*np.cos(t),.016+.052*(t/t[-1])+.008*np.sin(t*1.9)**2,r*np.sin(t)]),.0095,c,PLAIN,6); t=np.linspace(0,1,40); bent(S,np.column_stack([.24+.10*np.sin(t*5),.016+0*t,-.05-.85*t]),.0095,c,PLAIN,6); r1=r[-1]; rod(S,(r1,.07,0),(r1+.02,.075,.10),.013,lin((.70,.56,.26)))
def pavers(S):                                          # a small terrace of square stones
    for i in range(4):
        for j in range(3): block(S,(-.60+i*.40,.05,-.40+j*.40),(.192,.05,.192),STONE*(.62+.10*((i*7+j*3)%4)/3),CONC,.012)
def deck(S): Q=Skin(); board(Q); a=-math.radians(90); [S.T.append(np.stack([t[...,1]-.42,.105-t[...,2]*0+(t[...,2]-(.20-.20*(t[...,1]-.02)/.80)),t[...,0]],-1)) or S.N.append(np.stack([n[...,1],n[...,2],n[...,0]],-1)) or S.C.append(np.broadcast_to(c,t.shape).copy()) or S.K.append(k) for t,n,c,k in zip(Q.T,Q.N,Q.C,Q.K)]      # the same board on its wheels
MAKE=dict(pile=pile,pavers=pavers,deck=deck,barrel=barrel,birdbath=birdbath,hose=hose,bins=bins,hoop=hoop,bike=bicycle,bike_down=lambda S:bicycle(S,(.74,.26,.20),.80,True),ball=ball,wicker=wicker,teatable=teatable,bench=bench,barrow=barrow,flag=flag,gnome=gnome,paper=paper,board=board,crate=crate,feeder=feeder,rocks=rocks,chimes=chimes,basket=basket,agave=agave,tallgrass=tallgrass,pot=pot,bigpot=lambda S:pot(S,.24,.40,lin((.28,.36,.40))),lowpot=lambda S:pot(S,.15,.20))
AIR=('flag','chimes','basket')                   # these hang, on a post, a beam or the wall

# ---- what grows: leaves and flowers as splats, stems as real wood. Rows for leaf.py: place, facing, size, turn, kind (1 leaf, 2 flower), colour
G=dict(green=(.045,.122,.036),dark=(.028,.080,.030),grey=(.120,.150,.115),blue=(.060,.112,.075),fresh=(.070,.150,.034),dry=(.150,.130,.050),bronze=(.090,.070,.034))
F={k:lin(v) for k,v in dict(red=(.62,.09,.11),pink=(.82,.40,.50),rose=(.74,.20,.34),white=(.86,.84,.78),orange=(.86,.46,.13),yellow=(.88,.73,.24),purple=(.52,.38,.66),blue=(.34,.36,.66),coral=(.86,.38,.30)).items()}; MIX=[F[k] for k in ('red','orange','yellow','pink','coral')]
class Green:
    def __init__(s,seed,tube): s.R=np.random.default_rng(seed); s.L=[]; s.W=[]; s.tube=tube; s.many=1.; s.big=1.
    def put(s,p,out,size,kind,col):
        n=len(p); nr=out*.9+np.array([0,.45,0])+s.R.normal(size=(n,3))*.6; nr/=np.linalg.norm(nr,axis=1,keepdims=True); col=np.broadcast_to(np.asarray(col,float),(n,3)); s.L.append(np.column_stack([p,nr,size*s.big*s.R.uniform(.7,1.25,n),s.R.random(n)*6.2832,np.full(n,kind),col*s.R.uniform(.72,1.30,n)[:,None]]))
    def dab(s,n): return max(8,int(n*s.many))
    def shrub(s,c,r,h,col='green',n=900,size=.032,flower=None,part=.06,fsize=.030,lobes=6,clip=False,stems=True):
        """a bush: lobes of leaves round a few stems; clip: cut to a ball"""
        c=np.array(c,float); n=s.dab(n*2.9); size=size*1.12; q=[(c+[0,h*.5,0],np.array([r,h*.52,r]))] if clip else [(c+[r*.62*np.cos(a)*(i>0),h*(.42+.20*s.R.random()+.10*(i==0)),r*.62*np.sin(a)*(i>0)],np.array([r*.62,h*.42,r*.62])*s.R.uniform(.8,1.1)) for i,a in enumerate(np.arange(lobes)*2.4)]
        for o,e in q:
            z=max(6,int(26*s.many**.5)); d=s.R.normal(size=(z,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); s.put(o+d*e*.62,d,min(e)*.34/s.big,1,np.array(G[col])*.42)      # the dark inside of it, so that no wall shines through
            m=n//len(q); d=s.R.normal(size=(m,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); p=o+d*e*(s.R.uniform(.93,1.0,m) if clip else s.R.uniform(.70,1.04,m))[:,None]; p[:,1]=np.maximum(p[:,1],.03); s.put(p,d,size,1,np.array(G[col])*(.62+.55*np.clip((p[:,1]-c[1])/h,0,1))[:,None])
            if flower is not None: k=max(1,int(m*part)); d=s.R.normal(size=(k,3)); d[:,1]=np.abs(d[:,1])*.8+.05; d/=np.linalg.norm(d,axis=1,keepdims=True); s.bloom(o+d*e*1.03,d,fsize,flower)
        if stems and not clip: [s.W.append(s.tube(np.array([c+[.02*np.cos(a),0,.02*np.sin(a)],c+[.3*r*np.cos(a),h*.3,.3*r*np.sin(a)],c+[.6*r*np.cos(a),h*.7,.6*r*np.sin(a)]]),[.012,.009,.004],4)) for a in np.arange(5)*1.257+.3]
    def bloom(s,p,d,size,flower):                       # one flower: four or five petals round a middle
        cols=flower if isinstance(flower,list) else [F[flower]]; k=5
        for j in range(k): a=j/k*2*np.pi; u=np.cross(d,[.3,.2,.9]); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(d,u); o=(np.cos(a)*u+np.sin(a)*v)*size*.55; pick=s.R.integers(0,len(cols),len(p)) if j==0 else pick; s.put(p+o,d+o/size*.7,size*.62,2,np.array(cols)[pick])
    def rosebush(s,c,h=.85,flower='red',n=700): s.shrub(c,h*.46,h,'dark',n,.030,None,lobes=5); q=s.R.integers(11,16); a=s.R.random(q)*6.28; r=h*.40*np.sqrt(s.R.random(q)); y=h*s.R.uniform(.62,1.08,q); p=np.array(c)+np.column_stack([r*np.cos(a),y,r*np.sin(a)]); d=np.column_stack([np.cos(a)*.6,0*a+.8,np.sin(a)*.6]); s.bloom(p,d/np.linalg.norm(d,axis=1,keepdims=True),.066,flower); s.bloom(p+[0,.014,0],d/np.linalg.norm(d,axis=1,keepdims=True),.038,flower)
    def crepe(s,c,h=3.4,r=1.15,flower='pink',n=5200,stems=5,bloom=.16,col='green',size=.050):
        """a crepe myrtle, or another small tree: pale stems out of one foot, an open vase of leaves, flowers in bunches at the ends"""
        c=np.array(c,float); tips=[]
        for i in range(stems):
            a=i/stems*6.283+s.R.uniform(-.3,.3); e=c+[r*.55*np.cos(a),h*.62,r*.55*np.sin(a)]; b=c+[.07*np.cos(a),0,.07*np.sin(a)]; t=np.linspace(0,1,7)[:,None]; m=(b+e)/2+[-.10*r*np.cos(a),0,-.10*r*np.sin(a)]; q=(1-t)**2*b+2*t*(1-t)*m+t*t*e; s.W.append(s.tube(q,np.linspace(.034,.017,7)*h/3.4,6))
            for j in range(4): a2=a+s.R.uniform(-.9,.9); f=q[4+j%3]+[r*.55*np.cos(a2),h*s.R.uniform(.16,.36),r*.55*np.sin(a2)]; s.W.append(s.tube(np.array([q[4+j%3],(q[4+j%3]+f)/2+[0,.05,0],f]),[.013,.009,.004],4)); tips.append(f)
        tips=np.array(tips); n=s.dab(n)//len(tips)
        for f in tips:
            d=s.R.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); p=f+d*np.array([.44,.36,.44])*r*.80*(s.R.random(n)**.45)[:,None]; s.put(p,d,size,1,np.array(G[col])*(.65+.5*np.clip((p[:,1]-c[1])/h,0,1))[:,None])
            if flower: k=int(n*bloom*2.2); o=f+[0,.24*r+.04,0]; q=s.R.random((k,3)); ang=q[:,0]*6.283; y=q[:,1]; rr=.17*(1-y*.75)*np.sqrt(q[:,2]); p=o+np.column_stack([rr*np.cos(ang),y*.36,rr*np.sin(ang)]); s.put(p,(p-o)/.2,.040,2,F[flower])
    def flowers(s,c,l,w,h=.28,flower=None,n=900,col='green',turn=0.):     # a strip of bedding plants, l along the wall
        m=s.dab(n*2.4); u=s.R.uniform(-l/2,l/2,m); v=s.R.uniform(-w/2,w/2,m); y=h*(.45+.55*np.sin(u*9+1)*np.sin(v*11)*.5+.25)*s.R.random(m)**.5; s.put(np.array(c)+np.column_stack([u,y+.02,v]),np.tile([0,1.,0],(m,1)),.028,1,np.array(G[col])*(.6+.6*y/h)[:,None]); k=int(l*w*70); p=np.array(c)+np.column_stack([s.R.uniform(-l/2,l/2,k),h*s.R.uniform(.8,1.12,k),s.R.uniform(-w/2,w/2,k)]); s.bloom(p,np.tile([0,1.,.15],(k,1)),.032,flower or MIX)
    def sun(s,c,h=1.7,n=1):                             # sunflowers
        for i in range(n): b=np.array(c)+[(i-(n-1)/2)*.32+s.R.uniform(-.08,.08) if n>1 else 0,0,s.R.uniform(-.08,.08)]; H=h*s.R.uniform(.8,1.1); q=np.array([b,b+[.01,H*.5,.01],b+[.06,H,.0]]); s.W.append(s.tube(q,[.014,.012,.008],5)); y=s.R.uniform(.12,.88,26); a=s.R.random(26)*6.28; d=np.column_stack([np.cos(a),0*a+.3,np.sin(a)]); s.put(b+np.column_stack([.10*np.cos(a),y*H,.10*np.sin(a)]),d,.095,1,G['green']); a=np.arange(16)/16*6.283; f=q[2]+[.04,0,0]; o=np.column_stack([0*a,np.cos(a),np.sin(a)]); s.put(f+o*.085,o*.4+[1.,.1,0],.052,2,F['yellow']); s.put(f+o*.03+[.012,0,0],o*.2+[1.,.1,0],.040,2,(.035,.018,.008))
# places: e counts from the middle of the front door, toward the garage. ('thing',e,f,turn in degrees[,height])
def _y(who,plants=(),props=(),keep=True,door=(.17,.18,.20),lamp=True,lawn=(1.,1.,0.),bed=None,porch=('green','pink')): return dict(who=who,plants=plants,props=props,keep=keep,door=door,lamp=lamp,lawn=lawn,bed=bed,porch=porch)
P=lambda k,e,f,**a: (k,e,f,a)
YARDS={
'Lot1402':_y('a family with a young child',[P('rosebush',-1.42,.60,h=.80,flower='pink'),P('shrub',0,0,at='basket',r=.20,h=.26,col='fresh',n=420,size=.030,stems=False)],[('bike_down',-4.0,2.35,24),('ball',-2.35,2.9,0),('basket',-.40,.95,0,2.70)]),
'Lot1408':_y('teenagers, a sunny bed',[P('shrub',-4.7,.62,r=.46,h=.62,col='green',flower='orange',part=.10),P('shrub',-3.7,.60,r=.42,h=.56,col='green',flower='yellow',part=.10),P('shrub',-2.7,.62,r=.46,h=.62,col='green',flower='orange',part=.10),P('shrub',-1.75,.58,r=.36,h=.50,col='green',flower='yellow',part=.10),P('crepe',-5.6,3.6,h=3.3,flower='pink')],[('hoop',4.95,5.4,-90),('paper',-1.05,6.2,35)],keep=False,door=(.24,.13,.12),porch=('fresh','yellow')),
'Lot1414':_y("Eileen's pots and herbs, Jesse's board, the band's crate",[P('shrub',-4.7,.62,r=.40,h=.70,col='blue',n=1000,size=.024),P('shrub',-3.85,.60,r=.36,h=.55,col='green',flower='red',part=.10,fsize=.022),P('shrub',-3.05,.60,r=.36,h=.58,col='green',flower='red',part=.10,fsize=.022),P('shrub',-2.25,.60,r=.38,h=.66,col='blue',n=1000,size=.024),P('shrub',-1.55,.50,at='pot',r=.17,h=.26,col='fresh',n=420,size=.022,stems=False),P('shrub',-1.22,.86,at='lowpot',r=.13,h=.17,col='grey',n=300,size=.018,stems=False),P('shrub',-1.68,1.02,at='lowpot',r=.13,h=.20,col='blue',n=300,size=.018,stems=False)],[('pot',-1.55,.50,0),('lowpot',-1.22,.86,0),('lowpot',-1.68,1.02,0),('deck',-1.30,3.1,24),('crate',4.86,.30,14)],keep=False,porch=None),
'Lot1420':_y('retired, everything clipped, birds welcome',[*(P('shrub',e,.62,r=.34,h=.62,col='dark',clip=True,n=1100,size=.024) for e in (-4.75,-3.95,-3.15,-2.35,-1.6)),P('crepe',-5.3,4.6,h=3.0,r=1.2,flower=None,col='fresh',stems=3,size=.066,n=3400)],[('birdbath',-2.6,4.4,0)],keep=False,door=(.13,.20,.17),lawn=(.72,1.15,0.),porch=('dark',None)),
'Miller':_y("the Chief's flag, Bianca's roses",[P('rosebush',-4.9,1.05,h=.80,flower='red'),P('rosebush',-3.9,1.10,h=.74,flower='red'),P('rosebush',-2.9,1.05,h=.80,flower='white'),P('rosebush',-1.9,1.10,h=.74,flower='red')],[('flag',-.72,1.50,-38,1.75),('pile',-1.35,1.75,20)],lawn=(.72,1.1,0.),porch=('green','white')),
'Kowalski':_y("Bill weeds the bed by the porch; Anita's bright annuals",[P('flowers',-4.2,.72,l=1.7,w=.62,h=.30),P('flowers',-2.2,.72,l=1.7,w=.62,h=.26),P('shrub',-5.35,.60,r=.40,h=.95,col='green',flower='yellow',part=.08,fsize=.036),P('shrub',0,0,at='barrow',r=.24,h=.22,col='dry',n=420,size=.030,stems=False)],[('barrow',-3.3,2.15,64)],keep=False,lawn=(.70,1.2,0.),porch=('green','red')),
'Salinas':_y('color in pots, a big agave, a ball left out',[P('shrub',-4.55,.62,r=.50,h=.95,col='green',flower='coral',part=.035,fsize=.060),P('shrub',-3.35,.62,r=.46,h=.88,col='green',flower='coral',part=.035,fsize=.060),P('shrub',-1.35,.62,at='bigpot',r=.26,h=.34,col='fresh',flower='red',part=.10,n=600,stems=False),P('shrub',-1.95,.62,at='pot',r=.20,h=.28,col='fresh',flower='rose',part=.10,n=480,stems=False)],[('bigpot',-1.35,.62,0),('pot',-1.95,.62,0),('agave',-6.2,3.1,0),('ball',-3.0,4.6,0)],keep=False,door=(.13,.19,.24),porch=None),
'Caldwell':_y("Linda's wicker chair and tea, old roses, a feeder; the tree in the yard is her pecan",[P('rosebush',-4.75,.70,h=.95,flower='pink'),P('rosebush',-3.85,.66,h=.88,flower='white'),P('rosebush',-3.0,.70,h=.95,flower='coral')],[('pavers',-1.68,1.02,0,.03),('wicker',-1.42,1.05,14,.13),('teatable',-1.98,.95,0,.13),('feeder',-4.3,3.6,20)],keep=False,porch=('fresh','pink')),
'Geller':_y("Don's porch light, first on every morning; barrels in pairs",[P('shrub',-1.55,2.35,at='barrel',r=.30,h=.34,col='green',flower='white',part=.10,n=700,stems=False),P('shrub',1.55,2.35,at='barrel',r=.30,h=.34,col='green',flower='white',part=.10,n=700,stems=False)],[('barrel',-1.55,2.35,0),('barrel',1.55,2.35,0),('chimes',-.42,1.05,0,2.70),('bench',3.6,1.55,0)],lawn=(.75,1.15,0.),porch=None),
'Bulb_NE':_y('a hoop for the whole bulb',[P('crepe',-5.0,4.2,h=3.5,flower='rose'),P('shrub',-3.9,.62,r=.44,h=.72,col='grey',flower='purple',part=.12,fsize=.020),P('shrub',-2.6,.62,r=.44,h=.72,col='grey',flower='purple',part=.12,fsize=.020)],[('hoop',5.0,6.6,-90),('bins',4.75,.45,0)],keep=False,porch=('grey','purple')),
'Bulb_SE':_y('stone, agave and dry grass: little water',[P('shrub',-5.2,.62,r=.40,h=.80,col='grey',flower='purple',part=.12,fsize=.020)],[('agave',-4.1,1.3,0),('tallgrass',-3.2,1.0,0),('tallgrass',-2.5,1.45,40),('agave',-1.9,.95,70),('rocks',-3.1,1.75,0),('bike',4.75,.62,90)],keep=False,door=(.22,.15,.10),bed=(.34,.30,.25),porch=None),
'Block_1396':_y('Texas sage in bloom, a barrel',[*(P('shrub',e,.70,r=.50,h=.95,col='grey',flower='purple',part=.13,fsize=.020) for e in (-5.0,-3.8)),P('shrub',-1.6,.75,at='barrel',r=.30,h=.32,col='green',flower='yellow',part=.10,n=700,stems=False)],[('barrel',-1.6,.75,0),('pile',-3.0,1.75,-30)],keep=False,door=(.20,.14,.11),porch=None),
'Block_1390':_y('nobody mows',[P('shrub',-5.3,.80,r=.62,h=1.35,col='green',n=1500),P('shrub',-3.9,.75,r=.55,h=.90,col='dry'),P('shrub',-2.2,.80,r=.60,h=1.25,col='green',n=1500)],[('bins',4.75,.45,8),('ball',-2.9,5.2,0),('paper',-1.1,4.0,-20)],keep=False,lamp=False,lawn=(1.4,1.0,.05),porch=('dry',None)),
'Block_1384':_y('gravel and agaves',[P('crepe',-5.8,4.0,h=2.9,r=1.0,flower=None,col='grey',n=2600)],[('agave',-5.0,1.2,0),('rocks',-3.9,1.4,0),('tallgrass',-3.1,1.1,0),('agave',-2.1,1.2,50),('birdbath',-3.6,4.2,0)],keep=False,door=(.13,.19,.24),bed=(.34,.30,.25),porch=None),
'Block_1378':_y('a white crepe myrtle, a bench under it',[P('crepe',-5.4,3.9,h=3.6,flower='white'),P('flowers',-3.2,.70,l=2.6,w=.5,flower=[F['white'],F['pink']])],[('bench',-3.4,2.6,0)],door=(.24,.13,.12),porch=('green','white')),
'Block_S1':_y('a rose hedge',[*(P('rosebush',e,.68,h=.84,flower='rose') for e in (-5.4,-4.6,-3.8,-3.0,-2.2,-1.45))],[('birdbath',-3.8,4.3,0)],keep=False,porch=('green','rose')),
'Block_S2':_y('children: hoop and bins',[P('shrub',-4.6,.62,r=.42,h=.60,col='fresh',flower='yellow',part=.08),P('shrub',-2.6,.62,r=.42,h=.60,col='fresh',flower='yellow',part=.08)],[('hoop',4.95,5.0,-90),('bins',4.75,.45,-5),('ball',-3.4,5.6,0)],keep=False,lawn=(1.3,1.0,.02),door=(.13,.20,.17),porch=('fresh','coral')),
'Block_S3':_y('a red crepe myrtle',[P('crepe',-5.2,4.0,h=3.3,flower='red'),*(P('shrub',e,.62,r=.36,h=.52,col='blue',flower='white',part=.12,fsize=.022) for e in (-4.2,-3.0,-1.8))],[('barrel',-1.35,2.3,0)],keep=False,lamp=False,porch=None),
'Block_S4':_y('clipped balls and a gnome',[*(P('shrub',e,.66,r=.40,h=.74,col='dark',clip=True,n=1100,size=.024) for e in (-5.2,-4.0,-2.8,-1.6))],[('gnome',-3.4,1.40,10),('pile',-1.45,1.75,10)],keep=False,lawn=(.75,1.1,0.),door=(.24,.13,.12),porch=('dark',None)),
'Block_S5':_y('sunflowers along the wall',[P('sun',-5.0,.60,n=4),P('sun',-3.4,.60,n=4),P('shrub',-1.7,.62,r=.38,h=.60,col='green',flower='orange',part=.10)],[('bench',-3.9,2.3,0)],keep=False,porch=('fresh','orange'))}
LEAFTOP=dict(basket=-.40,pot=.27,bigpot=.36,lowpot=.18,barrel=.30,barrow=.42)       # how high the earth stands in what holds a plant
def place(n,e,f,y=0.): return PL.out(n,np.array([PL.HOMES[n]['door']+e,y,f]))
def names(): return ['Yard_Prop_%s_%d_%s'%(n,i,p[0]) for n,Yd in YARDS.items() for i,p in enumerate(Yd['props'])]
def things():                                           # {'Yard_Prop_<house>_<nr>_<thing>': (triangles, normals, colours, surfaces) on the street}
    r={}
    for n,Yd in YARDS.items():
        for i,p in enumerate(Yd['props']):
            S=Skin(); MAKE[p[0]](S); T,N,C,K=(np.concatenate(x) for x in (S.T,S.N,S.C,S.K));
            if PL.HOMES[n]['m']<0 and p[0] in ('bike','bike_down'): T=T*[-1,1,1]; N=N*[-1,1,1]        # (a mirrored yard, not a mirrored bicycle)
            C=np.broadcast_to(C,T.shape).copy(); a=math.radians(p[3]); M=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); y=p[4] if len(p)>4 else .036-(.035 if p[0]=='agave' else .045 if p[0]=='deck' else 0); T=T@M.T+[PL.HOMES[n]['door']+p[1],y,p[2]]; r['Yard_Prop_%s_%d_%s'%(n,i,p[0])]=(PL.out(n,T),PL.turn(n,N@M.T),C,K)
    return r
def growth(tube,near):                                  # rows of leaves and flowers, and stems; near(c): how far the camera's way is
    L=[];W=[]
    for j,(n,Yd) in enumerate(YARDS.items()):
        for i,(k,e,f,a) in enumerate(Yd['plants']):
            a=dict(a); at=a.pop('at',None); y=.04
            if at:
                q=[p for p in Yd['props'] if p[0]==at and (not (e or f) or abs(p[1]-e)+abs(p[2]-f)<.01)][0]; e,f=q[1],q[2]; y=LEAFTOP[at]+(q[4] if len(q)>4 else .05)
                if at=='barrow': t=math.radians(q[3]); e,f=e+.03*math.sin(t),f+.03*math.cos(t)
            c=place(n,e,f,y); g=Green(1000+j*50+i,tube); d=near(c); g.many=1. if d<12 else .48 if d<26 else .28; g.big=1. if d<12 else 1.45 if d<26 else 1.9
            if k=='flowers' and PL.HOMES[n]['yaw'] not in (0,180): continue
            getattr(g,k)(c,**a); L+=g.L; W+=g.W
    return np.concatenate(L),W
