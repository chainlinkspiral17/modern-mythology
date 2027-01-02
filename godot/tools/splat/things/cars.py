"""cars.py OUTDIR [NAME…]: cars that come and go (draft 1, 2027-01-01): the black pickup, NexCorp's van, the white sedan without a front plate, Sam's Corolla, and the long black car of Major Arcana 5 with a cabin behind for who is driven. The bodies are drawn by
../real/fine_car.py; here they get cabs one can look into, letters, a ladder on the roof. Out: NAME.car.bin, as Ch1Things.gd reads it: front to +z, the middle of it at 0, its wheels on 0."""
import sys,os,json,struct,gzip,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','real')); import fine_car as FC
from fine_car import Skin,lin; out=sys.argv[1]; only=sys.argv[2:]
digits_=FC.digits; FC.digits=lambda t,h:(digits_(t,h)*np.array([-1.,1.]))[:,[1,0,3,2]]      # these cars are turned over from left to right below, so their plates are written backwards here
BODY,GLASS,RUB,METAL,LENS,DULL=13,9,8,14,19,2; blk=np.array([.012]*3); seatc=lin((.16,.155,.15)); dashc=lin((.13,.13,.135)); pale=lin((.42,.40,.37))
FC.KINDS['van']=dict(L=5.75,hw=1.01,sill=.40,r=.37,axle=(.98,4.55),belt=((0,.72),(.06,.90),(.35,1.05),(.95,1.22),(1.3,1.27),(2.6,1.29),(5.5,1.29),(5.70,1.27),(5.75,1.2)),glass=((1.02,1.235),(1.88,2.22),(5.52,2.46),(5.70,1.30)),roof=2.50,pillars=(2.02,),rear=.10,front=.075)
FC.KINDS['wagon']=dict(L=5.30,hw=.95,sill=.255,r=.345,axle=(1.00,4.12),belt=((0,.64),(.07,.78),(.30,.90),(.70,.975),(1.25,1.02),(2.6,1.04),(3.9,1.055),(4.95,1.055),(5.20,1.045),(5.27,1.0),(5.30,.93)),glass=((1.30,1.015),(2.00,1.435),(4.84,1.455),(5.16,1.06)),roof=1.475,pillars=(2.56,3.64),rear=.10,front=.080)      # the station wagon that waits at the Robertses' curb (Major Arcana 6)
if hasattr(FC,'SALOONS'): FC.SALOONS=tuple(FC.SALOONS)+('wagon',)
def wheel(S,c,r=.185,tilt=.42):                         # a steering wheel, its column going down and forward
    a=np.linspace(0,2*np.pi,33)[:-1]; b=np.linspace(0,2*np.pi,9)[:-1]; P=np.stack([np.stack([0*b+0,(r+.014*np.cos(b))*np.cos(t),(r+.014*np.cos(b))*np.sin(t)],-1)+np.stack([.014*np.sin(b),0*b,0*b],-1) for t in a]); P=np.concatenate([P,P[:1]]); R=np.array([[np.cos(tilt),0,np.sin(tilt)],[0,1,0],[-np.sin(tilt),0,np.cos(tilt)]]); mid=np.stack([np.zeros(33),r*np.cos(np.r_[a,a[:1]]),r*np.sin(np.r_[a,a[:1]])],-1)@R.T+c; S.grid(P@R.T+c,blk*1.4,RUB,mid,closed=True); S.pad(np.array(c)+np.array([-.02,0,0]),(.03,.055,.05),blk*1.6,RUB,.02)
    for q in (0.,np.pi,-np.pi/2): d=np.array([0,np.cos(q),np.sin(q)])@R.T; s=np.linspace(.04,r,4); u=np.array([0,-np.sin(q),np.cos(q)])@R.T; S.grid(np.stack([c+d*t+u*w_+np.array([-.008,0,0]) for t in s for w_ in (-.014,.014)]).reshape(4,2,3),blk*1.5,RUB,np.array(c)-[.3,0,0])
    S.pad(np.array(c)+np.array([-.17,0,-.09]),(.16,.03,.03),blk*1.5,RUB,.02)
def cab(S,x0,x1,hw,fl,seat,top,g0,bench,glove=False,sx=None,wx=.62):   # floor, dash, seats, headliner's shade; driver on -y, which is the car's left
    S.pad(((x0+x1)/2,0,fl-.03),((x1-x0)/2,hw-.06,.03),blk*1.6,RUB,.01); S.pad((x0+.14,0,fl+.24),(.05,hw-.07,.26),blk*1.3,RUB,.02)
    dz=g0-.10; S.pad((x0+.30,.0,dz),(.20,hw-.10,.085),dashc,RUB,.05); S.pad((x0+.44,-hw*.44,dz+.055),(.10,.17,.05),dashc*.8,RUB,.03); S.pad((x0+.42,0,dz-.13),(.09,.14,.10),dashc*1.15,RUB,.02); S.pad((x0+.515,0,dz-.10),(.004,.085,.035),lin((.20,.24,.24)),RUB,.003)
    for y in (-hw*.80,-.06,.06,hw*.80): S.pad((x0+.505,y,dz-.005),(.006,.045,.022),blk,RUB,.003)
    gy=hw*.46
    if glove: S.pad((x0+.495,gy,dz-.115),(.006,.165,.065),blk*.5,RUB,.003); S.pad((x0+.535,gy,dz-.195),(.075,.160,.006),dashc*1.1,RUB,.004); S.pad((x0+.40,gy,dz-.175),(.10,.155,.006),blk*1.4,RUB,.003)
    else: S.pad((x0+.50,gy,dz-.115),(.006,.165,.065),dashc*1.1,RUB,.004)
    for y,w in (((hw*.44,.25),(-hw*.44,.25)) if not bench else ((hw*.47,.28),(-hw*.47,.28),(0,.10))):
        q_=x1-.50 if sx is None else sx; S.pad((q_,y,seat-.07),(.25,w,.075),seatc,RUB,.06); S.pad((q_+.30,y,seat+.28),(.075,w*.96,.33),seatc*1.05,RUB,.07); S.pad((q_+.33,y,seat+.69),(.05,.13,.085),seatc*.95,RUB,.05)
    for sg in (-1,1): S.pad(((x0+x1)/2+.1,sg*(hw-.075),(fl+g0)/2+.06),((x1-x0)/2-.15,.022,(g0-fl)/2-.06),dashc*1.1,RUB,.02); S.pad((x0+.75,sg*(hw-.12),g0-.22),(.22,.03,.025),dashc*.8,RUB,.02)
    wheel(S,np.array([x0+wx,-hw*.44,dz+.055]))
def saloon(S):                                          # behind the driver: a wall with a pane in it, a deep seat across the back, doors with their rests, a small lamp each side, carpet
    lea,lea2,wal,car_=lin((.17,.13,.11)),lin((.22,.17,.14)),lin((.30,.17,.09)),lin((.10,.085,.08)); hw=.95; fl=.33
    S.pad((4.02,0,fl-.02),(1.14,hw-.07,.03),car_,RUB,.02); S.pad((2.95,0,.72),(.030,hw-.08,.40),wal,RUB,.02); S.pad((2.99,0,.62),(.012,.62,.20),lea,RUB,.03); S.pad((2.95,0,1.14),(.022,hw-.10,.020),np.array([.40,.40,.41]),METAL,.008); S.pad((2.95,0,1.40),(.022,hw-.24,.035),wal,RUB,.01)
    for sg in (-1,1): S.pad((2.95,sg*(hw-.18),1.25),(.022,.055,.14),wal,RUB,.01)
    for y in (-.56,0,.56): S.pad((4.62,y,.60),(.33,.272,.105),lea2 if y else lea,RUB,.07); S.pad((4.98,y,.93),(.095,.272,.32),lea2 if y else lea,RUB,.07); S.pad((4.90,y,.82),(.02,.20,.004),lea*.5,RUB,.003)
    S.pad((4.62,0,.42),(.33,hw-.10,.10),lea*.7,RUB,.03); S.pad((5.17,0,1.07),(.18,hw-.16,.03),lea*.8,RUB,.02); S.pad((4.66,0,.735),(.26,.085,.045),lea*1.1,RUB,.04)
    for y in (-.56,.56): S.pad((5.03,y,1.30),(.045,.15,.075),lea2,RUB,.045)
    for sg in (-1,1):
        S.pad((3.98,sg*(hw-.085),.72),(.98,.028,.33),lea,RUB,.02); S.pad((3.98,sg*(hw-.118),.97),(.95,.010,.035),wal,RUB,.008); S.pad((4.25,sg*(hw-.15),.80),(.36,.050,.035),lea2,RUB,.03); S.pad((3.70,sg*(hw-.125),.86),(.075,.012,.012),np.array([.50,.50,.51]),METAL,.01); S.pad((5.02,sg*(hw-.20),1.22),(.16,.030,.20),lea*.9,RUB,.03); S.pad((4.86,sg*(hw-.215),1.24),(.022,.012,.035),np.array([1.3,.85,.42]),LENS,.01)
def behind(S):                                          # the wagon's second bench, doors with their rests, the long flat floor behind
    for y in (-.47,.47): S.pad((3.55,y,.555),(.26,.40,.085),seatc*1.5,RUB,.06); S.pad((3.86,y,.86),(.075,.40,.30),seatc*1.55,RUB,.07)
    S.pad((3.55,0,.42),(.25,.84,.09),seatc*.8,RUB,.03); S.pad((3.35,0,.30),(.75,.84,.03),blk*1.6,RUB,.01); S.pad((4.55,0,.66),(.62,.80,.02),seatc*1.1,RUB,.01)
    for sg in (-1,1): S.pad((3.10,sg*.805,.66),(.50,.022,.33),seatc*1.3,RUB,.02); S.pad((3.15,sg*.775,.80),(.22,.03,.025),seatc,RUB,.02); S.pad((4.55,sg*.80,.82),(.60,.03,.20),seatc*1.2,RUB,.02)
    for sg in (-1,1): S.pad((3.55,sg*.60,1.515),(1.15,.012,.012),np.array([.50,.51,.52]),METAL,.010); [S.pad((x,sg*.60,1.492),(.020,.014,.022),np.array([.45,.46,.47]),METAL,.008) for x in (2.45,3.2,3.95,4.65)]
    for x in (2.75,3.35,3.95,4.45): S.pad((x,0,1.512),(.014,.60,.008),np.array([.48,.49,.50]),METAL,.006)
def cut(A,f):                                           # triangles parted along f=0 (a flat cut): the corners are shared out, so that an opening has straight edges
    T,N,C,K=A; d=f(T); mix=(d.min(1)<-1e-6)&(d.max(1)>1e-6); out=[[x[~mix]] for x in A]; q=np.where(mix)[0]
    if len(q):
        t,n,c,k,e=T[q],N[q],C[q],K[q],d[q]; one=np.where((e>0).sum(1)==1,(e>0).argmax(1),(e<=0).argmax(1)); r=np.stack([(one+i)%3 for i in range(3)],1); g=lambda X: np.take_along_axis(X,r[...,None] if X.ndim==3 else r,1); t,n,c,e=g(t),g(n),g(c),g(e); w1=(e[:,0]/(e[:,0]-e[:,1]))[:,None]; w2=(e[:,0]/(e[:,0]-e[:,2]))[:,None]
        for j,X in enumerate((t,n,c)): a,b,c_=X[:,0],X[:,1],X[:,2]; p,s_=a+(b-a)*w1,a+(c_-a)*w2; out[j]+= [np.stack([a,p,s_],1),np.stack([p,b,c_],1),np.stack([p,c_,s_],1)]
        out[3]+=[k]*3
    return [np.concatenate(x) for x in out]
def stroke_letters(S,key,o,right,up,h,col,out_): 
    L=LT[key]*h; P=np.array(o,float)+L[...,:1]*np.array(right,float)+L[...,1:]*np.array(up,float); S.T.append(P); S.N.append(np.broadcast_to(np.array(out_,float),P.shape).copy()); S.C.append(np.broadcast_to(lin(col),P.shape).copy()); S.K.append(np.full(len(P),RUB))
LT=dict(np.load('letters.npz'))      # (../real/lots/letters.py, run in this folder first)
def build(n):
    S=Skin(1)
    if n in('pickup','pickup_pane'): kind,col,plate='pickup',(.085,.085,.09),'LA 27K'
    elif n=='van': kind,col,plate='van',(.90,.90,.88),'NXC 4'
    elif n=='sedan': kind,col,plate='sedan',(.88,.88,.86),'BX 719'
    elif n in('wagon','wagon_door'): kind,col,plate='wagon',(.52,.475,.405),'BX 402'
    elif n=='limo': kind,col,plate='limo',(.055,.055,.06),'LA 1'
    else: kind,col,plate='sedan',(.50,.56,.60),'SAM 08'
    T,N,C,K,L=FC.car(kind,col,1,plate); hw=FC.KINDS[kind]['hw']
    m=T.mean(1); body=lin(col)
    a_,b_,g_={'pickup':(1.45,3.72,1.17),'van':(1.10,5.6,1.24),'sedan':(1.25,3.9,1.02),'limo':(1.46,5.16,1.05),'wagon':(1.42,4.98,1.02)}[kind]; lid=(np.abs(N[:,0,2])>.55)&(m[:,2]>g_-.22)&(m[:,2]<g_+.14)&(m[:,0]>a_)&(m[:,0]<b_)&(np.abs(m[:,1])<hw-.13)&(K!=GLASS); print(n,'the lid over the cab, taken off:',int(lid.sum())); k_=~lid; T,N,C,K,m=T[k_],N[k_],C[k_],K[k_],m[k_]
    if kind=='van':                                     # behind the front doors its sides are steel; glass only there and at the front
        side=(m[:,0]>2.06)&np.isin(K,(GLASS,RUB,METAL))&(m[:,2]>1.25); K[side]=BODY; C[side]=body; open_=(K==GLASS)&(m[:,0]<2.06)&(m[:,1]<-.5)&(np.abs(N[:,0,1])>.5); K[open_]=-1
        st_=lin((.11,.17,.40))
        for sg in (-1,1):
            X=np.linspace(2.35,5.30,40); Z=np.linspace(1.42,1.80,6); g=np.stack(np.meshgrid(X,Z,indexing='ij'),-1); b_,t_=hw-.105,hw-.265; wb=t_+(b_-t_)*(1-np.clip((g[...,1]-1.235)/(2.50-1.235),0,1.1)**1.5); S.grid(np.stack([g[...,0],sg*(wb+.006),g[...,1]],-1),st_,RUB,(3.5,0,1.5))
            slope=-(b_-t_)*1.5*((1.6-1.235)/1.265)**.5/1.265; up_=np.array([0,sg*slope,1.]); up_/=np.linalg.norm(up_); y_=sg*(t_+(b_-t_)*(1-((1.56-1.235)/1.265)**1.5)+.012); right=np.array([-1.,0,0])*sg*-1. if False else np.array([sg*-1.*-1.,0,0]); right=np.array([1.,0,0]) if sg<0 else np.array([-1.,0,0]); o=(2.55 if sg<0 else 5.10,y_,1.57); stroke_letters(S,'name',o,right,up_,.17,(.95,.95,.92),(0,sg,0)); stroke_letters(S,'under',(o[0],y_+sg*.006,1.475),right,up_,.052,(.95,.95,.92),(0,sg,0))
            S.pad((3.6,sg*.62,2.62),(1.6,.014,.014),np.array([.45,.47,.50]),METAL,.012)
        for x in (2.15,3.3,4.5,5.1): S.pad((x,0,2.62),(.014,.64,.014),np.array([.45,.47,.50]),METAL,.012); [S.pad((x,sg*.62,2.53),(.014,.014,.10),np.array([.45,.47,.50]),METAL,.01) for sg in (-1,1)]
        for y in (.10,.46): S.pad((3.7,y,2.665),(1.75,.022,.030),lin((.86,.50,.10)),RUB,.012)
        for x in np.arange(2.1,5.4,.30): S.pad((x,.28,2.665),(.014,.17,.014),np.array([.62,.63,.64]),METAL,.010)
        S.pad((5.765,0,1.35),(.006,.008,.75),blk,RUB,.003); [S.pad((5.755,sg*.47,1.72),(.008,.30,.26),np.array([.012,.014,.017]),GLASS,.006) for sg in (-1,1)]; [S.pad((5.74,sg*.90,1.30),(.03,.055,.24),np.array([.35,.012,.010]),LENS,.02) for sg in (-1,1)]
        cab(S,1.06,2.30,.95,.55,.98,2.1,1.24,False,False,1.93,.48); S.pad((2.42,0,1.45),(.02,.92,.90),pale*.5,RUB,.02)
    if kind=='pickup': cab(S,1.42,3.70,.92,.56,.93,1.8,1.17,True,True,2.74); S.pad((3.66,0,1.25),(.03,.86,.55),pale*.35,RUB,.02)
    if kind=='limo': cab(S,1.36,2.95,.88,.33,.64,1.4,1.05,False,False,2.50); saloon(S)
    if kind=='wagon':
        cab(S,1.31,2.60,.88,.33,.62,1.4,1.02,False,False,2.28); 
        for a in range(len(S.T)): pass
        behind(S)
    if kind=='sedan': cab(S,1.15,3.10,.84,.33,.64,1.4,1.02,False,False,2.42)
    if S.T: T=np.concatenate([T]+S.T); N=np.concatenate([N]+S.N); C=np.concatenate([C]+[np.broadcast_to(c,t.shape) for c,t in zip(S.C,S.T)]); K=np.concatenate([K]+S.K)
    if kind=='wagon':                                   # the door behind the front seat, on the curb's side, is a thing of its own: it opens, somebody gets in
        C=np.broadcast_to(C,T.shape).copy(); N=np.array(N); sl=FC.KINDS[kind]['sill']; lean=lambda P: .05*(P[...,2]-sl)/(1-sl); fs=[lambda P: P[...,0]-lean(P)-2.58,lambda P: 3.62+lean(P)-P[...,0],lambda P: P[...,2]-sl-.085,lambda P: 1.408-P[...,2],lambda P: P[...,1]-.655]
        A=(T,N,C,K); m_=T.mean(1); near=(m_[:,1]>.5)&(m_[:,0]>2.2)&(m_[:,0]<4.1); far=[x[~near] for x in A]; A=[x[near] for x in A]
        for f in fs: A=cut(A,f)
        m_=A[0].mean(1); d_=np.all([f(m_)>0 for f in fs],0); d_&=~((m_[:,2]>.44)&(m_[:,2]<1.2)&(m_[:,1]<.76)&(m_[:,0]>3.2)) ; print('the door:',int(d_.sum()))
        if n=='wagon_door':                             # with its own thickness round the edge
            T,N,C,K=[x[d_] for x in A]; X=Skin(1); W=lambda z: (3.10+.05*(z-sl)/(1-sl)); ys=.845
            for z0,z1 in ((.345,1.00),): X.pad((W(.67),ys-.01,(z0+z1)/2),(.515,.050,(z1-z0)/2),lin(col)*.8,RUB,.02)
            T=np.concatenate([T]+X.T); N=np.concatenate([N]+X.N); C=np.concatenate([C]+[np.broadcast_to(c,t.shape) for c,t in zip(X.C,X.T)]); K=np.concatenate([K]+X.K)
        else: T,N,C,K=[np.concatenate([a_,b_[~d_]]) for a_,b_ in zip(far,A)]
    if n=='sedan': q=~((T.mean(1)[:,0]<.1)&(np.abs(T.mean(1)[:,1])<.19)&(T.mean(1)[:,2]>.3)&(T.mean(1)[:,2]<.62)&(C.mean((1,2))>.3)&(K!=BODY)); print('no front plate:',int((~q).sum())); T,N,C,K=T[q],N[q],C[q],K[q]
    if kind=='pickup':                                  # the driver's window goes up and down: it is a thing of its own
        m_=T.mean(1); w_=(K==GLASS)&(m_[:,1]<-.5)&(np.abs(N[:,0,1])>.5)&(m_[:,0]<FC.KINDS[kind]['L']*.58); print('driver\'s pane:',int(w_.sum()),m_[w_].min(0).round(2) if w_.any() else '',m_[w_].max(0).round(2) if w_.any() else ''); w_=w_ if n=='pickup_pane' else ~w_; T,N,C,K=T[w_],N[w_],C[w_],K[w_]
    k=K>=0; T,N,C,K=T[k],N[k],C[k],K[k]; C=np.broadcast_to(C,T.shape)
    P=np.stack([-T[...,1],T[...,2],L/2-T[...,0]],-1); M=np.stack([-N[...,1],N[...,2],-N[...,0]],-1); M=M/np.maximum(np.linalg.norm(M,axis=-1,keepdims=True),1e-9); P[...,1]-=0. if n in ('pickup_pane','wagon_door') else P[...,1].min()
    g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(g,axis=1); f=(g*M.sum(1)).sum(1)<0; P[f]=P[f][:,::-1]; M[f]=M[f][:,::-1]; C=C.copy(); C[f]=C[f][:,::-1]; q=ar>1e-10; P,M,C,K=P[q],M[q],C[q],K[q]
    full=np.column_stack([np.round(P.reshape(-1,3)/.0005),np.round(M.reshape(-1,3)*50),np.repeat(K,3),np.round(C.reshape(-1,3)*400)]).astype(np.int32); _,i,j=np.unique(full,axis=0,return_index=True,return_inverse=True); p,nn,c,kk,F=P.reshape(-1,3)[i],M.reshape(-1,3)[i],C.reshape(-1,3)[i],np.repeat(K,3)[i],j.reshape(-1,3)
    ao=shade(p,nn,F,kk); gl=kk[F[:,0]]==GLASS; F=np.r_[F[~gl],F[gl]]; raw=p.astype('<f4').tobytes()+nn.astype('<f4').tobytes()+np.column_stack([np.sqrt(np.clip(c,0,1)),kk/32.]).astype('<f4').tobytes()+ao.astype('<f4').tobytes()+F.astype('<i4').tobytes(); z=gzip.compress(raw,6); h=json.dumps(dict(points=len(p),tris=len(F),solid=int((~gl).sum()),raw=len(raw),long=L,wide=hw)).encode(); open('%s/%s.car.bin'%(out,n),'wb').write(b'MMC1'+struct.pack('<I',len(h))+h+z); print(n,len(p),'corners',len(F),'triangles','%.1f MB'%(len(z)/1e6))
def shade(P,N,F,K):                                     # how much of the sky each corner sees, over pale ground
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.max_bounces=2; sc.render.threads_mode='FIXED'; sc.render.threads=3; Z=lambda q: np.column_stack([q[:,0],-q[:,2],q[:,1]])
    def mesh(n,P,F,a): m=bpy.data.meshes.new(n); m.from_pydata(Z(P).tolist(),[],F.tolist()); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o); M=bpy.data.materials.new(n); M.use_nodes=True; M.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(a,a,a,1); m.materials.append(M); m.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); return o
    s=K[F[:,0]]!=GLASS; s=s if s.any() else ~s; o=mesh('car',P+N*.002,F[s],.25); mesh('ground',np.array([[-9,-.001,-9],[9,-.001,-9],[9,-.001,9],[-9,-.001,9.]]),np.array([[0,3,2,1]]),.35); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    at=o.data.color_attributes.new('light','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=at; o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS',margin=0); q=np.empty(len(P)*4,np.float32); at.data.foreach_get('color',q); return np.clip(q.reshape(-1,4)[:,0],0,1)
for n in (only or ['pickup','pickup_pane','van','sedan','corolla']): build(n)
