"""fine_car.py: the set's sedan and wagon with the same outline, stance and marks as _props/deep_car.py, drawn fine enough to stand beside: one smooth skin with
round arches, a roof that runs into its pillars, glass behind its rubber, wheels with a real tyre. cars() -> {name: (corners n x 3 x 3, normals, colour, surface)}"""
import numpy as np, math
from scipy.interpolate import PchipInterpolator as Pch
BODY,GLASS,RUB,METAL,LAMP_,LENS=13,9,8,14,8,19
SALOONS=('sedan','limo')
KINDS={'limo':dict(L=6.45,hw=.95,sill=.235,r=.355,axle=(1.00,5.10),belt=((0,.62),(.07,.78),(.30,.92),(.70,1.005),(1.30,1.05),(2.6,1.065),(4.6,1.085),(5.70,1.095),(6.25,1.08),(6.40,1.04),(6.45,.96)),glass=((1.36,1.04),(2.16,1.475),(4.72,1.490),(5.34,1.11)),roof=1.505,pillars=(2.66,3.72),rear=.125,front=.085),      # the long black car of Major Arcana 5
 'sedan':dict(L=4.85,hw=.91,sill=.235,r=.345,axle=(.90,3.70),belt=((0,.60),(.07,.74),(.30,.875),(.70,.965),(1.22,1.02),(2.4,1.045),(3.6,1.075),(4.35,1.090),(4.74,1.075),(4.82,1.035),(4.85,.96)),glass=((1.14,1.015),(2.06,1.455),(3.26,1.480),(4.34,1.105)),roof=1.495,pillars=(2.52,),rear=.115,front=.075),      # the car he paints: a long low roof that runs down into a short deck
 'pickup':dict(L=5.7,hw=.98,sill=.44,r=.41,axle=(1.02,4.62),belt=((0,.94),(.07,1.06),(.45,1.12),(1.42,1.15),(2.4,1.16),(3.72,1.16),(3.95,1.155),(5.7,1.15)),glass=((1.34,1.14),(2.00,1.80),(3.50,1.84),(3.74,1.18)),roof=1.86,pillars=(2.72,),rear=.13,front=.075),
 'suv':dict(L=4.5,hw=.92,sill=.34,r=.37,axle=(.90,3.58),belt=((0,.80),(.08,.95),(.45,1.03),(1.20,1.07),(2.4,1.08),(4.2,1.10),(4.42,1.08),(4.5,.98)),glass=((1.10,1.06),(1.72,1.66),(4.02,1.70),(4.40,1.10)),roof=1.72,pillars=(2.36,3.36),rear=.10,front=.075)}
STEPS=((0,0),(.40,.37),(1.10,.98),(1.72,1.50),(1.90,1.62))
PICK=((0,0),(.60,.60),(1.16,1.30),(1.86,1.72),(2.0,1.84))
CARS=[('Home_Jim_Truck_Body',(.17,.18,.21),'pickup',5.6,1,PICK),('Home_Ben_Truck_Body',(.34,.38,.32),'pickup',5.6,-1,((0,0),(1.16,1.16),(1.86,1.76),(2.0,1.9))),('Home_1402_Car_Body',(.34,.36,.40),'sedan',4.65,1,None),('Home_1408_Car_Body',(.46,.16,.14),'suv',4.5,1,STEPS),('Salinas_Car_Body',(.72,.73,.72),'suv',4.4,-1,STEPS),('Home_1420_Car_Body',(.42,.42,.44),'suv',4.1,1,STEPS),('Home_Caldwell_Suv_Body',(.40,.38,.23),'pickup',5.6,-1,((0,0),(1.16,1.16),(1.86,1.76),(2.0,1.9))),('Dawn_Miller_Suv_Body',(.30,.32,.36),'suv',4.5,1,STEPS)]     # (across the street, where he paints it: the olive pickup)
lin=lambda c: np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
class Skin:
    def __init__(s,step=1): s.T=[];s.N=[];s.C=[];s.K=[];s.step=step
    def grid(s,P,col,k,mid=None,closed=False,N=None):
        """a net of points as one smooth sheet; mid: a point (or one per row) it faces away from"""
        P=np.asarray(P,float)
        if s.step>1:                                    # a car the camera never comes near: every second or third line of the net
            pick_=lambda n,most: np.arange(n) if n<=most else np.unique(np.r_[np.arange(0,n,s.step),n-1]); i_=pick_(P.shape[0],4); j_=np.arange(0,P.shape[1],s.step) if closed and P.shape[1]>8 else pick_(P.shape[1],4); sub=lambda A,full: A if np.ndim(A)==0 or np.shape(A)[:full]!=P.shape[:full] else np.asarray(A)[i_][:,j_]; col=sub(col,2) if np.ndim(col)>1 else col; k=sub(k,2) if np.ndim(k)>1 else k; mid=np.asarray(mid,float)[i_] if mid is not None and np.ndim(mid)==2 else mid; P=P[i_][:,j_]
        a=np.roll(P,-1,0)-np.roll(P,1,0); a[0]=P[1]-P[0]; a[-1]=P[-1]-P[-2]; b=np.roll(P,-1,1)-np.roll(P,1,1)
        if not closed: b[:,0]=P[:,1]-P[:,0]; b[:,-1]=P[:,-1]-P[:,-2]
        n=np.cross(a,b); l=np.linalg.norm(n,axis=-1,keepdims=True); n=n/np.maximum(l,1e-12); bad=l[...,0]<1e-10
        if bad.any() and not bad.all(): g=np.argwhere(~bad); q=np.argwhere(bad); j=((q[:,None]-g[None])**2).sum(-1).argmin(1); n[tuple(q.T)]=n[tuple(g[j].T)]
        if N is not None: n=np.broadcast_to(np.asarray(N,float),P.shape).copy()
        elif mid is not None:
            m=np.asarray(mid,float); m=m[:,None] if m.ndim==2 else m; n*=np.where(((P-m)*n).sum(-1,keepdims=True)<0,-1,1)
        c=np.broadcast_to(np.asarray(col,float),P.shape); kk=np.broadcast_to(np.asarray(k),P.shape[:2])
        def q(A):
            if closed: A=np.concatenate([A,A[:,:1]],1)
            p,r,t,u=A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]; return np.concatenate([np.stack([p,r,t],2).reshape((-1,3)+A.shape[2:]),np.stack([p,t,u],2).reshape((-1,3)+A.shape[2:])])
        T,Nn,Cc,Kk=q(P),q(n),q(c),q(kk); g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ok=np.linalg.norm(g,axis=1)>1e-9; T,Nn,Cc,Kk,g=T[ok],Nn[ok],Cc[ok],Kk[ok],g[ok]; f=(g*Nn.sum(1)).sum(1)<0; T[f]=T[f][:,::-1]; Nn[f]=Nn[f][:,::-1]; Cc[f]=Cc[f][:,::-1]; Kk[f]=Kk[f][:,::-1]
        s.T.append(T); s.N.append(Nn); s.C.append(Cc); s.K.append(np.sort(Kk,1)[:,1])
    def pad(s,c,h,col,k,r=.012,to=lambda p:p):
        """a box with rounded edges: centre, half sizes"""
        c,h=np.array(c,float),np.array(h,float); r=min(r,*(h*.98)); a=np.linspace(0,2*np.pi,25)[:-1]; t=np.linspace(-np.pi/2,np.pi/2,9); d=np.stack([np.outer(np.cos(t),np.cos(a)),np.outer(np.cos(t),np.sin(a)),np.outer(np.sin(t),np.ones(24))],-1); 
        e=np.sign(np.where(np.abs(d)<1e-6,1,d)); P=c+e*(h-r)+d*r; s.grid(to(P),col,k,to(c[None,None])[0,0],closed=True,N=None)
NEAR=('Home_1402_Car_Body','Home_1408_Car_Body','Home_Jim_Truck_Body')
PLATE={'Home_Jim_Truck_Body':'HC 14','Home_Ben_Truck_Body':'HC 27','Home_1402_Car_Body':'HC 42','Home_1408_Car_Body':'HC 48','Salinas_Car_Body':'HC 63','Home_1420_Car_Body':'HC 20','Home_Caldwell_Suv_Body':'HC 75','Dawn_Miller_Suv_Body':'HC 86'}      # no two alike
def car(kind,col,S=None,plate='HC 14'):
    K=KINDS[kind]; pick=kind=='pickup'; S=Skin(S or 1); L,hw,sill,r=K['L'],K['hw'],K['sill'],K['r']; R=r+.07; col=lin(col); dim=lambda k: col*k; rub=np.array([.012]*3); dark=np.array([.010]*3); trim=col*.35; rim=np.array([.50,.52,.54]); red=np.array([.30,.012,.010]); lamp=np.array([.62,.62,.56]); (g0,h0),(g1,h1),(g2,h2),(g3,h3)=K['glass']; rz=K['roof']
    bu,bz=np.array(K['belt']).T; belt=Pch(bu,bz); zm=.66+(sill-.26)
    def half(u):                                        # how wide at this place: the ends draw in, round
        f=np.clip(u/.75,0,1); b=np.clip((L-u)/.62,0,1); return hw*(.74+.26*np.sqrt(1-(1-f)**2.4))*((.95+.05*np.sqrt(1-(1-np.clip((L-u)/.12,0,1))**2.4)) if pick else (.80+.20*np.sqrt(1-(1-b)**2.4)))
    def side(u,z):                                      # the flank: a soft swell, a shoulder line above the handles, turning over into the belt
        zt=belt(u)-.02; q=np.clip((z-sill)/np.maximum(zt-sill,.05),0,1); sh=.80; return half(u)-.050*np.clip(1-q/.34,0,1)**2-.004*np.clip((q-.34)/(sh-.34),0,1)**2-np.where(q>sh,.055*np.maximum((q-sh)/(1-sh),0)**1.7,0)+(0 if pick else shape(u,z,q))
    def shape(u,z,q):
        mid_=np.clip((u-.45)/.5,0,1)*np.clip((L-u)/.5,0,1); qc=.60+.10*np.clip((u-.8)/(L-1.2),0,1); f=.012*np.exp(-((q-qc)/.045)**2)*mid_-.014*np.exp(-((q-qc+.17)/.12)**2)*mid_+.012*np.exp(-((q-.10)/.06)**2)*mid_
        for ax in K['axle']: dd=np.hypot(u-ax,z-r); f=f+.020*np.exp(-((dd-R-.03)/.075)**2)*(z>r*.7)
        return f
    us=set(np.r_[np.linspace(0,.10,7),np.linspace(.12,.75,12),np.linspace(.8,L-.7,46),np.linspace(L-.62,L-.10,11),np.linspace(L-.08,L,6)].round(4)); st=[(u,sill+.10*(1-min(1,min(u,L-u)/.12))**2) for u in us]
    for ax in K['axle']: st=[q for q in st if abs(q[0]-ax)>R+.012]+[(ax-R-1e-4,sill),(ax+R+1e-4,sill)]+[(ax-R*math.cos(t),max(r+R*math.sin(t),sill)) for t in np.linspace(0,math.pi,37)]
    st=np.array(sorted(st)); u,zb=st.T; zt=belt(u)-.02; zb=np.minimum(zb,zt-.06); qs=np.r_[np.linspace(0,.30,8),np.linspace(.33,.79,20),[.80,.815,.84,.88,.92,.96,1.0]]
    def endface(e,sg,a0,a1,z0,z1,o,col_,k_,na=14,nz=9):  # a patch of the car's end, o outside of it: a from the middle out to the corner
        ue,nx=(0.,-1) if e<0 else (L,1); i_=0 if e<0 else -1; lo_,hi_=zb[i_],zt[i_]; a=np.linspace(a0,a1,na); z=np.linspace(z0,z1,nz); y=side(np.full(nz,ue),z)[:,None]*a; bow=.045*np.sqrt(np.clip(1-(a**2)*.98,0,1))[None]*np.sin(np.pi*np.clip((z-lo_)/(hi_-lo_)*.9+.05,0,1))[:,None]; S.grid(np.stack([ue+nx*(bow+o),sg*y,np.broadcast_to(z[:,None],y.shape)],-1),col_,k_,(ue-nx,0,.6))
    def tailface(sg,zl):
        h_=.072 if kind in SALOONS else .125; endface(1,sg,.60,1.0,zl-h_,zl+h_,.006,red*1.5,LENS); endface(1,sg,.585,1.0,zl-h_-.008,zl+h_+.008,.003,dark,RUB); endface(1,sg,.66,.93,zl-h_*.42,zl+h_*.02,.0085,np.array([.55,.50,.46]),LENS); [endface(1,sg,.62,.97,zl+h_*q,zl+h_*(q+.10),.0082,red*2.4,LENS) for q in (.30,.58)]
    for sg in (-1,1):
        z=zb[:,None]+0; zz=np.maximum(sill+(zt-sill)[:,None]*qs,zb[:,None]); zz[:,0]=zb; Y=side(u[:,None],zz); P=np.stack([np.broadcast_to(u[:,None],zz.shape),sg*Y,zz],-1); S.grid(P,col,BODY,np.column_stack([np.clip(u,.8,L-.8),0*u,np.full(len(u),.55)]))
        # over the top: the hood and the deck, crowned
        w=side(u,zt); a=np.linspace(0,1,13); y=w[:,None]*(1-a); top=zt[:,None]+.020*np.sqrt(np.clip(1-(1-np.clip(a*w[:,None]/.05,0,1))**2,0,1))+.030*(1-(1-a)**2); P=np.stack([np.broadcast_to(u[:,None],y.shape),sg*y,top],-1); top_=(u<=3.80) if pick else np.full(len(u),True); S.grid(P[top_],col,BODY,np.column_stack([u,0*u,zt-1])[top_])
        if pick:                                        # the bed is open: a rolled rail, the wall inside, the wheel's tub, the ribbed floor
            x=np.linspace(3.80,L-.055,40); yo=side(x,belt(x)-.02); zr=belt(x)-.02; a_=np.linspace(np.pi/2,0,6); b_2=np.linspace(np.pi/2,np.pi,6); pr=[(.022*(1-np.sin(t))*0+0,0) for t in ()]
            rr=np.concatenate([np.stack([0*a_+.0-.018*(1-np.cos(np.pi/2-a_))*0,0*a_],1)[:1],np.stack([-.018+.018*np.cos(np.linspace(0,np.pi/2,6)),.018*np.sin(np.linspace(0,np.pi/2,6))],1),np.stack([-.075-.018*np.sin(np.linspace(0,np.pi/2,6)),.018*np.cos(np.linspace(0,np.pi/2,6))],1)]); S.grid(np.stack([np.broadcast_to(x[:,None],(40,len(rr))),sg*(yo[:,None]+rr[:,0]),zr[:,None]+rr[:,1]],-1),col*.45,RUB,np.column_stack([x,sg*(yo-.045),zr-.05])); zz_=np.array([1.,0.]); S.grid(np.stack([np.broadcast_to(x[:,None],(40,2)),np.broadcast_to(sg*(yo-.093)[:,None],(40,2)),np.stack([zr,0*zr+.76],1)],-1),col*.55,RUB,N=(0,-sg,0)); S.pad((K['axle'][1],sg*(hw-.21),.88),(.46,.13,.13),dark*1.5,RUB,.05)
            if sg>0:
                qx,qy=np.linspace(3.80,L-.05,14),np.linspace(-hw+.08,hw-.08,11); S.grid(np.stack([np.broadcast_to(qx[:,None],(14,11)),np.broadcast_to(qy,(14,11)),np.full((14,11),.76)],-1),dark*1.4,RUB,N=(0,0,1)); [S.pad(((3.8+L)/2,-hw+.24+i*.24,.765),((L-3.9)/2,.05,.010),dark*1.8,RUB,.008) for i in range(7)]
                for xx,nx in ((3.81,1),(L-.058,-1)): ry=np.linspace(-hw+.09,hw-.09,57); rib=nx*.012*np.clip(np.sin((ry+hw)*np.pi/.17)*2.2,0,1)*(np.abs(ry)<hw-.14); S.grid(np.stack([np.broadcast_to(xx+rib,(8,57)),np.broadcast_to(ry,(8,57)),np.broadcast_to(np.linspace(.765,1.135,8)[:,None],(8,57))],-1),col*.85+.006,RUB,(xx-nx,0,.95))
                S.pad((L-.03,0,1.137),(.034,hw-.14,.014),col*.45,RUB,.012); S.pad((L+.040,0,1.02),(.010,.095,.028),rub*1.2,RUB,.008); S.pad((L+.044,0,.80),(.004,.42,.10),col*.93,BODY,.004)
                for sy in (-1,1): S.pad((L+.036,sy*(hw-.185),.90),(.006,.004,.22),dark,RUB,.003)
            z=np.linspace(sill+.03,belt(3.80)-.022,24); S.grid(np.stack([np.stack([np.full(24,3.80+e),sg*(side(np.full(24,3.80+e),z)+.0015),z],-1) for e in (-.007,.007)],1),dark,RUB,(3.8,0,.6))
        # the ends close
        for e,ue,nx in ((0,0.,-1),(-1,L,1)):
            z=np.linspace(zb[e],zt[e],12); a=np.linspace(0,1,10); y=side(np.full(12,ue),z)[:,None]*a; bow=.045*np.sqrt(np.clip(1-(a**2)*.98,0,1))[None]*np.sin(np.pi*np.clip((z-z[0])/(z[-1]-z[0])*.9+.05,0,1))[:,None]; S.grid(np.stack([ue+nx*bow,sg*y,np.broadcast_to(z[:,None],y.shape)],-1),col,BODY,(ue-nx,0,.6)); z2=np.linspace(0,1,3)[:,None]; tp=zt[e]+.020*np.sqrt(np.clip(1-(1-np.clip((1-a)*w[e]/.05,0,1))**2,0,1))+.030*(1-a**2); S.grid(np.stack([np.full((3,10),ue)+nx*bow[-1]*(1-z2),np.broadcast_to(sg*w[e]*a,(3,10)),zt[e]+(tp-zt[e])*z2],-1),col,BODY,(ue-nx,0,.6))
        # the arch's rolled lip, and the dark behind it
        for ax in K['axle']:
            t=np.linspace(-.02,math.pi+.02,45); a=np.linspace(0,np.pi,7); rr=R+.020-.022*np.cos(a); bul=.012*np.sin(a); uu=ax-np.cos(t)[:,None]*rr; z=r+np.sin(t)[:,None]*rr; S.grid(np.stack([uu,sg*(side(uu,np.maximum(z,sill))+bul),z],-1),col*.92,BODY,(ax,0,r)); S.grid(np.stack([np.broadcast_to((ax-np.cos(t)*R)[:,None],(45,2)),np.stack([sg*side(ax-np.cos(t)*R,np.maximum(r+np.sin(t)*R,sill)),np.full(45,sg*(hw-.36))],1),np.broadcast_to((r+np.sin(t)*R)[:,None],(45,2))],-1),dark,RUB); S.grid(np.stack([ax-np.cos(t)[:,None]*np.array([0,R]),np.full((45,2),sg*(hw-.36)),r+np.sin(t)[:,None]*np.array([0,R])],-1),dark,RUB,N=(0,sg,0))
            # tyre, rim, spokes
            wv=hw-.022; w=.215; prof=np.array([(-1,.68),(-1.03,.80),(-1.0,.90),(-.90,.965),(-.70,1.0),(-.23,1.01),(.23,1.01),(.70,1.0),(.90,.965),(1.0,.90),(1.03,.80),(1.0,.70)]); a=np.linspace(0,2*np.pi,57)[:-1]
            def wheel(pr,c,k,mid=None): pr=np.array(pr,float); S.grid(np.stack([ax+np.outer(pr[:,1],np.cos(a)),np.broadcast_to((sg*(wv-w/2+pr[:,0]))[:,None],(len(pr),56)),r+np.outer(pr[:,1],np.sin(a))],-1),c,k,mid,closed=True)
            wheel(np.column_stack([prof[:,0]*w/2,prof[:,1]*r]),rub,RUB,(ax,sg*(wv-w/2),r)); wheel([(w/2-.004,.71*r),(w/2-.002,.685*r),(w/2-.012,.665*r)],rim,METAL,(ax,0,r)); wheel([(w/2-.012,.665*r),(w/2-.10,.62*r)],rim*.4,METAL); wheel([(w/2-.10,.63*r),(w/2-.10,.001)],dark,RUB,(ax,0,r)); wheel([(w/2-.030,.19*r),(w/2-.012,.17*r),(w/2-.006,.10*r),(w/2-.004,.002)],rim,METAL,(ax,0,r))
            wheel([(w/2-.085,.46*r),(w/2-.082,.44*r),(w/2-.082,.16*r)],rim*.55,METAL,(ax,0,r)); ns=10 if kind in SALOONS else 6 if pick else 5
            for i in range(ns):
                an=2*np.pi*i/ns+.3; q=np.linspace(.10,.675,7)*r; hwid=np.interp(q/r,[.1,.4,.675],[.075,.070,.125] if ns==5 else [.060,.052,.085] if ns==6 else [.045,.036,.050])*r; e=np.array([-1,-.86,-.5,0,.5,.86,1]); dp=np.array([-.035,-.006,0,.002,0,-.006,-.035]); c,s_=math.cos(an),math.sin(an); X=q[:,None]*c-hwid[:,None]*e*s_; Z=q[:,None]*s_+hwid[:,None]*e*c; S.grid(np.stack([ax+X,sg*(wv-.022+dp+.010*(q/r)[:,None]),r+Z],-1),rim,METAL,(ax,0,r))
        # door seams, the sill's strip, handles
        belt_=lambda uu,zz,o: np.stack([uu,sg*(side(uu,zz)+o),zz],-1)
        ps=K['pillars']; seams=[g0+.12,ps[0]+.02,(ps[1]-.02) if len(ps)>1 else (3.68 if pick else 3.44)]
        for i,x in enumerate(seams): z=np.linspace(sill+.09,belt(x)-.026,24); lean=x+(.05*(z-sill)/(1-sill) if i else -.06*(1-(z-sill)/.7)*0); lean=np.where((np.abs(lean-K['axle'][1])<R+.04)&(z<r+R+.05),K['axle'][1]-np.sqrt(np.maximum((R+.045)**2-(z-r)**2,0)),lean); S.grid(np.stack([belt_(lean-.0026,z,.0036),belt_(lean+.0026,z,.0036)],1),dark,RUB,(x,0,.6)); S.grid(np.stack([belt_(lean+.0026,z,.0036),belt_(lean+.0048,z,.0050),belt_(lean+.0085,z,.0006)],1),col*1.15,BODY,(x-.02,0,.6)); S.grid(np.stack([belt_(lean-.0085,z,.0006),belt_(lean-.0048,z,.0050),belt_(lean-.0026,z,.0036)],1),col*1.15,BODY,(x+.02,0,.6))
        xs=np.linspace(K['axle'][0]+R+.02,K['axle'][1]-R-.02,40); a=np.linspace(0,1,6); zz=sill+.015+a*.075; S.grid(np.stack([np.broadcast_to(xs[:,None],(40,6)),sg*(side(xs[:,None],zz)+.010*np.sin(np.pi*a)**.5),np.broadcast_to(zz,(40,6))],-1),trim,RUB,np.column_stack([xs,0*xs,0*xs+.4]))
        for x in seams[1:]: zh=belt(x)-.17; t_h=np.linspace(0,2*np.pi,25)[:-1]; [S.grid(np.stack([np.column_stack([x-.17+f_*.062*np.cos(t_h),sg*(side(x-.17+f_*.062*np.cos(t_h),zh+f_*.026*np.sin(t_h))+o_),zh+f_*.026*np.sin(t_h)]) for f_,o_ in ((1.08,.0004),(1.0,.0016),(.02,.0016))]),col*.22,BODY,(x-.17,0,zh),closed=True)]; S.pad((x-.165,sg*(side(x-.165,zh)+.013),zh+.004),(.086,.0075,.0095),np.array([.50,.52,.55]),METAL,.0074)
        if sg>0 and not pick:
            tc=np.linspace(0,2*np.pi,97)[:-1]; xc=K['axle'][1]+.12; zc_=belt(xc)-.13; S.grid(np.stack([np.column_stack([xc+rr_*np.cos(tc),sg*(side(xc+rr_*np.cos(tc),zc_+rr_*np.sin(tc))+.0036),zc_+rr_*np.sin(tc)]) for rr_ in (.078,.0808)]),dark,RUB,(xc,0,zc_),closed=True)
        zz=h0+.10; S.pad((g0+.30,sg*(hw+.105),zz),(.050,.092,.066),col,BODY,.045); S.pad((g0+.32,sg*(hw-.01),zz-.03),(.030,.09,.014),trim,RUB,.012)
        zl=belt(.10)-.10; q=np.linspace(-1,1,9); xx=.012+.0*q; lu=np.linspace(.0,.26,10); pp=np.stack([np.broadcast_to(lu[:,None],(10,9)),np.zeros((10,9)),zl+q*.062*(1-.35*(lu/.26)[:,None])],-1); pp[...,1]=sg*(side(pp[...,0],pp[...,2])+.007+.005*(1-q**2)); S.grid(pp,lamp*.9,LENS,(1.,0,.6)); (S.pad((-.022,sg*hw*.54,zl),(.030,hw*.155,.060),lamp*.9,LENS,.018) if pick else [endface(-1,sg,.50,1.0,zl-.058,zl+.055,.004,dark,RUB),endface(-1,sg,.52,1.0,zl-.050,zl+.048,.008,lamp*.8,LENS)])
        zl=belt(L-.10)-(.20 if pick else .125); lu=np.linspace(L-(.09 if pick else .20),L,10); pp=np.stack([np.broadcast_to(lu[:,None],(10,9)),np.zeros((10,9)),np.broadcast_to(zl+q*(.085 if kind in SALOONS else .15 if pick else .13),(10,9))],-1); pp[...,1]=sg*(side(pp[...,0],pp[...,2])+.007+.005*(1-q**4)); S.grid(pp,red*1.5,LENS,(L-1,0,.6)); pq=pp.copy(); pq[...,1]+=sg*.0060; S.grid(pq[2:8,3:5],np.array([.55,.50,.46]),LENS,(L-1,0,.6)); (S.pad((L+.018,sg*(hw-.105),zl),(.020,.058,.148),red*1.5,LENS,.014) if pick else tailface(sg,zl))
        # bumpers: they follow the body round the corner
        for e,ue in ((-1,0.),(1,L)):
            a=np.linspace(0,1,22); x=np.where(a<.55,0,(a-.55)/.45)**1.0*.46; yy=np.where(a<.55,a/.55*half(np.array(0. if e<0 else L)),half(x if e<0 else L-x)); b=np.linspace(-np.pi/2,np.pi/2,9); o=.052*np.cos(b)**.6; fade=1-np.clip((a-.72)/.28,0,1)**2*(0 if pick else 1); zz=sill+.155+.105*np.sin(b); nx=np.where(a<.5,1,np.clip(1-(a-.5)/.15,0,1)); ny=np.sqrt(1-nx**2); X=(x[:,None]-nx[:,None]*(o+.02)); o=o[None]*fade[:,None]; X=X if e<0 else L-X; bo=.040*(1-np.clip(a/.55,0,1)**2)[:,None]; S.grid(np.stack([X+(-bo if e<0 else bo),sg*(yy[:,None]+ny[:,None]*o*.45),np.broadcast_to(zz,X.shape)],-1),np.array([.42,.43,.45]) if pick else col*.80,METAL if pick else BODY,(1. if e<0 else L-1,0,sill+.15))
    S.pad((-.055,0,belt(.1)-.11),(.02,hw*.40,.055),dark,RUB,.012); [S.pad((-.078,0,belt(.1)-.145+i*.035),(.008,hw*.38,.006),rim,METAL,.005) for i in range(3)]; S.pad((-.115,0,sill+.14),(.006,.155,.055),lamp,RUB,.004); i0_=len(S.T); S.pad((L+.118,0,sill+.155),(.005,.155,.055),np.array([.78,.79,.80]),2,.004) if pick else S.pad((L+.050,0,belt(L-.1)-.17),(.006,.155,.055),np.array([.78,.79,.80]),2,.004)
    def hug():                                          # the car's end is round: the plate leans the way it does, the rest sits where it is; nothing stands off it
        bow_=lambda z: .045*np.sin(np.pi*np.clip((z-zb[-1])/(zt[-1]-zb[-1])*.9+.05,0,1)); zp=belt(L-.1)-.17; z1,z2=zp-.055,zp+.055; b1,b2=bow_(z1),bow_(z2)
        for q_,i_ in enumerate(range(i0_,len(S.T))): T_=np.array(S.T[i_],float); T_[...,0]+=(b1+(b2-b1)*(T_[...,2]-z1)/(z2-z1) if q_<2 else bow_(T_[...,2].mean()))-.045; S.T[i_]=T_
    px,pz=(L+.1236,sill+.150) if pick else (L+.0566,belt(L-.1)-.175); D=digits(plate,.058)*np.array([-1.,1.]); Q=np.stack([np.full(D.shape[:2],px),D[...,0],pz+D[...,1]],-1); T_=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); S.T.append(T_); S.N.append(np.broadcast_to(np.array([1.,0,0]),T_.shape).copy()); S.C.append(np.broadcast_to(lin((.10,.13,.28)),T_.shape).copy()); S.K.append(np.full(len(T_),8))
    if not pick:
        S.pad((L+.052,0,belt(L-.1)-.075),(.006,.036,.022),np.array([.60,.62,.65]),METAL,.006); S.pad((L+.046,0,belt(L-.1)-.108),(.010,.20,.010),np.array([.55,.57,.60]),METAL,.006); hug(); [S.pad((L+.055,sy_*hw*.66,sill+.17),(.006,.085,.018),red*1.3,LENS,.005) for sy_ in (-1,1)]
        [S.pad((L+.012,sy_*(hw-.27),sill+.045),(.085,.036,.030),np.array([.45,.46,.48]),METAL,.028) for sy_ in ((-1,1) if kind in SALOONS else (1,))]; [S.pad((L+.0975,sy_*(hw-.27),sill+.045),(.0012,.028,.022),dark,RUB,.001) for sy_ in ((-1,1) if kind in SALOONS else (1,))]
    S.pad((L/2,0,sill+.10),(L/2-.35,hw-.42,.12),dark,RUB,.02)
    # the glasshouse. O runs up the windscreen, over the roof, down the back; the skin between left and right hangs on it
    b_,t_=hw-.105,hw-.265; wb=lambda z: t_+(b_-t_)*(1-np.clip((z-h0)/(rz-h0),0,1.1)**1.5); from scipy.interpolate import splprep,splev
    ctl=np.array([(g0,h0-.03),(g0+(g1-g0)*.5,h0+(h1-h0)*.53),(g1-.05,h1-.045),(g1+.10,h1+.004),(g1+(g2-g1)*.33,rz),(g1+(g2-g1)*.66,rz-.002),(g2-.10,h2-.008),(g2+.05,h2-.055),(g2+(g3-g2)*.5,h2+(h3-h2)*.47),(g3,h3-.03)]); tk,_=splprep(ctl.T,s=0,k=3); O=np.array(splev(np.linspace(0,1,1500),tk)).T; ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O,axis=0),axis=1))]; tot=ln[-1]; at=lambda s: np.column_stack([np.interp(s,ln,O[:,j]) for j in (0,1)])
    s1=ln[np.abs(O-[g1+.02,h1-.01]).sum(1).argmin()]; s2=ln[np.abs(O-[g2,h2-.02]).sum(1).argmin()]; ss=np.r_[np.linspace(.0,.05,3),np.linspace(.05,s1-.03,22),np.linspace(s1-.03,s1,3)[1:],np.linspace(s1,s2,46)[1:],np.linspace(s2,s2+.03,3)[1:],np.linspace(s2+.03,tot-.06,18),np.linspace(tot-.06,tot,3)[1:]]; ss=np.unique(ss.round(5)); A=at(ss); tg=np.gradient(A,ss,axis=0); nn=np.column_stack([-tg[:,1],tg[:,0]]); nn/=np.linalg.norm(nn,axis=1,keepdims=True); ww=wb(A[:,1]); rad=.055
    for sg in (-1,1):
        e=np.linspace(0,np.pi/2,8); inn=np.linspace(0,1,12)[1:]                                                                   # round over the edge, then across
        off=np.concatenate([np.stack([rad*(np.sin(e)-1)+0*e,rad*(1-np.cos(e))],1),np.stack([np.zeros(11),rad+inn*1.0],1)]); y=np.where(np.arange(len(off))<8,ww[:,None]-off[:,1],(ww[:,None]-rad)*(1-np.r_[np.zeros(8),inn])); up=off[:,0][None]+.030*np.clip(1-(y/ww[:,None])**2,0,1); P=np.stack([A[:,0][:,None]+nn[:,0][:,None]*up,sg*y,A[:,1][:,None]+nn[:,1][:,None]*up],-1)
        fr=(ss<=s1+1e-6); bk=(ss>=s2-1e-6); mid=np.column_stack([np.clip(A[:,0],g1+.3,g2-.3),0*ss,np.full(len(ss),h0-.2)])
        S.grid(P[:,:9],col,BODY,mid); roof=np.where(~fr&~bk)[0]; roof=np.r_[roof[0]-1,roof,roof[-1]+1]; S.grid(P[roof][:,8:],col,BODY,mid[roof])
        for m,cut in ((np.where(fr)[0],0),(np.where(bk)[0],1)):
            G_=P[m][:,8:]; S.grid(np.stack([P[m][:,8],P[m][:,8]-np.array([0,sg*.016,0])],1)+0,rub,RUB,mid[m]); sink=np.column_stack([nn[m][:,0],0*m,nn[m][:,1]])[:,None]*.006; S.grid(G_-sink*(1 if len(G_)>1 else 1),np.array([.012,.014,.017]),GLASS,mid[m])
        # the side: frame, rubber, glass, posts
        sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); wid=.062+(K['front']-.062)*(1-sm(g1-.2,g1+.3,A[:,0]))+(K['rear']-.062)*sm(g2-.75,g2+.25,A[:,0]); I=A-nn*wid[:,None]; I2=A-nn*(wid+.014)[:,None]; low=h0+.004; zz=lambda q: np.maximum(q,low)
        base=lambda x: belt(x)-.004; ok=(I[:,1]>base(I[:,0]))
        yy=lambda z: sg*wb(z); f=np.linspace(0,1,5)[None]; band=lambda p,q,o,c,k: S.grid(np.stack([p[:,0:1]*(1-f)+q[:,0:1]*f,yy(p[:,1:2]*(1-f)+q[:,1:2]*f)+sg*o,p[:,1:2]*(1-f)+q[:,1:2]*f],-1),c,k,np.column_stack([p[:,0]*0+(g1+g2)/2,0*ss,0*ss+h0]))
        A2=A-nn*rad*0; Pedge=np.column_stack([P[:,0,0],P[:,0,2]]); band(Pedge,I,0,col,BODY); band(I,I2,-.002,rub,RUB); band(A-nn*(wid-.010)[:,None],A-nn*(wid+.001)[:,None],.0035,np.array([.55,.57,.60]) if kind in SALOONS else rub,METAL if kind in SALOONS else RUB)
        j=np.where(I2[:,1]>base(I2[:,0])-.03)[0]; X=np.linspace(I2[j[0],0],I2[j[-1],0],60); o=np.argsort(I2[j,0]); ztop=np.interp(X,I2[j,0][o],I2[j,1][o])
        for q in np.linspace(0,1,1): fz=np.linspace(0,1,10); Zg=(belt(X)-.02)[:,None]*(1-fz)+ztop[:,None]*fz; S.grid(np.stack([np.broadcast_to(X[:,None],Zg.shape),sg*(wb(Zg)-.012),Zg],-1),np.array([.012,.014,.017]),GLASS,np.column_stack([X,0*X,0*X+h0]))
        for x in list(ps)+([3.40] if kind in SALOONS else []):
            z=np.linspace(belt(x)-.03,np.interp(x+.03,X,ztop)+.01,12); f3=np.array([-1,-.97,.97,1])[None]*.034; dz=np.array([-.012,-.003,-.003,-.012]); S.grid(np.stack([x+.03*(z[:,None]-z[0])/(z[-1]-z[0])+f3,sg*(wb(z)[:,None]+dz),np.broadcast_to(z[:,None],(12,4))],-1),rub*1.2,RUB,(x,0,h0))
        x=np.linspace(g0+.10,g3-.06,50); a=np.linspace(-np.pi/2,np.pi/2,6); z=belt(x)-.004; S.grid(np.stack([np.broadcast_to(x[:,None],(50,6)),sg*(wb(z)[:,None]+.010+.008*np.cos(a)),z[:,None]+(.007 if kind in SALOONS else .013)*np.sin(a)],-1),np.array([.55,.57,.60]) if kind in SALOONS else rub*1.4,METAL if kind in SALOONS else RUB,np.column_stack([x,0*x,z]))
        if kind=='suv':
            a=np.linspace(0,2*np.pi,11)[:-1]; x=np.linspace(g1+.30,g2-.30,40); lift=.055*np.clip(np.minimum(x-x[0],x[-1]-x)/.10,0,1)**.5; zc=np.interp(x,A[:,0],A[:,1])+.012+lift; S.grid(np.stack([np.broadcast_to(x[:,None],(40,10)),sg*(t_-.09)+.016*np.cos(a)[None]+0*x[:,None],zc[:,None]+.016*np.sin(a)],-1),trim,RUB,np.column_stack([x,sg*(t_-.09)+0*x,zc]),closed=True)
    assert all(np.isfinite(x).all() for x in S.T+S.N)
    return tuple(np.concatenate(x) for x in (S.T,S.N,S.C,S.K))+(L,)
def cars(only=None):
    import build as B; out={}
    for n,col,kind,length,d,steps in CARS:
        if only and n not in only: continue
        T,N,C,K,L=car(kind,col,1 if n in NEAR else 2 if n=='Salinas_Car_Body' else 3,PLATE[n]); v=B.T[B.W==B.N.index(n)].reshape(-1,3); cx=(v[:,0].min()+v[:,0].max())/2; k=length/L; z0=.07; wide=(.96 if d<0 else .95) if kind=='pickup' else .94 if steps else 1.; h=T[...,2]
        if steps: h=Pch(*np.array(steps).T)(np.clip(h,0,1.9))
        mid={'Home_Jim_Truck_Body':-10.3,'Home_Ben_Truck_Body':10.3,'Home_1402_Car_Body':-10.8,'Home_1408_Car_Body':-10.5,'Salinas_Car_Body':9.4,'Home_1420_Car_Body':-10.7,'Home_Caldwell_Suv_Body':10.3,'Dawn_Miller_Suv_Body':-10.6}[n]; along=(length/2-T[...,0]*k)*d
        P=np.stack([cx-d*T[...,1]*wide,z0+h,mid-along],-1); M=np.stack([-d*N[...,1],N[...,2],d*N[...,0]],-1); M/=np.maximum(np.linalg.norm(M,axis=-1,keepdims=True),1e-9); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f=(g*M.sum(1)).sum(1)<0; P[f]=P[f][:,::-1]; M[f]=M[f][:,::-1]; C=C.copy(); C[f]=C[f][:,::-1]; out[n]=(P,M,C,K)
    return out
# ---- the HOA's mailboxes on the north side, which the camera passes at arm's length: same place, same outline, round where it is round, with the house's number
BOXES={'Lot1402_Mailbox':'1402','Lot1408_Mailbox':'1408','Lot1414_Mailbox':'1414','Lot1420_Mailbox':'1420','Salinas_Mailbox':'','Caldwell_Mailbox':'','Kowalski_Mailbox':''}      # (the south side's numbers are nowhere in the text: a plain plate)
def digits(text,tall):
    """the number as thin rows, 0.3 mm high, each as wide as the stroke is there (its ends fall between dots, so the curves come out round): [(right, up)], corners of a row each"""
    import cv2; px=.0003; h=int(tall/px); s=h/21.; im=np.zeros((h*2,h*6),np.uint8); cv2.putText(im,text,(h,h+h//2),cv2.FONT_HERSHEY_DUPLEX,s,255,max(2,int(h*.10)),cv2.LINE_AA); im=cv2.GaussianBlur(im,(0,0),1.2).astype(float); y,x=np.where(im>127); x0=(x.min()+x.max())/2; y0=(y.min()+y.max())/2; R=[]
    for r in range(y.min(),y.max()+1):
        q=im[r]-127.5; k=np.where(q[:-1]*q[1:]<0)[0]; e=k+q[k]/(q[k]-q[k+1])
        for a,b in zip(e[::2],e[1::2]): l,t=(a-x0)*px,(y0-r)*px; w=(b-x0)*px; R.append([[l,t],[w,t],[w,t+px],[l,t+px]])
    return np.array(R)
def mailbox(text):
    S=Skin(); col=lin((.17,.18,.20)); lite=lin((.27,.28,.31)); brass=lin((.60,.60,.62)); plate=lin((.80,.82,.84)); r=.115; b=1.02; MET=14
    def ring(o,low=0.):                                 # the round-topped outline, `o` outside of the sheet
        c=.012; a=np.linspace(0,np.pi,33); q=[(np.sin(t)*0+(-r-o)+c-c*np.cos(t)*1,0) for t in ()]
        pts=[(-r-o+c*(1-np.sin(t)),low-o+c*(1-np.cos(t))) for t in np.linspace(np.pi/2,0,5)][::1]+[(r+o-c*(1-np.sin(t)),low-o+c*(1-np.cos(t))) for t in np.linspace(0,np.pi/2,5)]+[((r+o)*np.cos(t),.13+(r+o)*np.sin(t)) for t in a]; return np.array(pts)
    def tube(prof,c,k=MET,mid=(0,0,b+.11)): S.grid(np.stack([np.column_stack([np.full(len(ring(o)),u),ring(o)[:,0],ring(o)[:,1]+b]) for u,o in prof]),c,k,mid,closed=True)
    def cap(u,o,c,dome,sg):
        R=ring(o); m=np.array([0,.11]); S.grid(np.stack([np.column_stack([np.full(len(R),u+sg*dome*(1-f**2)),*((R-m)*f+m+[0,b]).T]) for f in np.linspace(1,0.001,9)]),c,MET,(0,0,b+.11),closed=True)
    tube([(-.240,-.004),(-.2385,-.001),(-.236,0),(.262,0)],col); cap(-.240,-.004,col,.006,-1)
    tube([(-.222,.0),(-.221,.0022),(-.215,.0022),(-.214,.0)],col)                                               # a pressed rib at the back and one before the door
    tube([(.240,.0),(.241,.0022),(.247,.0022),(.248,.0)],col)
    tube([(.262,.0005),(.263,.007),(.266,.010),(.290,.010),(.296,.008),(.299,.003),(.300,-.004)],lite); cap(.300,-.004,lite,.007,1)      # the door's rim, the door
    S.pad((.316,0,b+.188),(.017,.021,.0045),brass,MET,.004); S.pad((.330,0,b+.180),(.0035,.021,.012),brass,MET,.003)
    for sg in (-1,1): S.pad((.276,sg*(r+.011),b+.012),(.008,.003,.008),brass,MET,.003)
    for o,h0,h1,k in ((.045,.10,.955,8),): S.pad((0,0,(h0+h1)/2),(o,o,(h1-h0)/2),col,k,.006)
    S.pad((0,0,-.02),(.075,.075,.14),col,8,.010); S.pad((0,0,.128),(.056,.056,.010),col,8,.008); S.pad((.03,0,.988),(.232,.036,.030),col,8,.007)
    t=np.linspace(0,1,22); P=np.column_stack([.03+.19*t,0*t,.70+.27*t**1.0-.045*np.sin(np.pi*t)]); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n=np.cross(d,[0,1.,0]); a=np.linspace(0,2*np.pi,15)[:-1]; S.grid(P[:,None]+.020*(np.cos(a)[None,:,None]*n[:,None]+np.sin(a)[None,:,None]*np.array([0,1.,0])),col,8,P,closed=True)
    D=digits(text,.029) if text else None
    for sg in (-1,1):
        S.pad((-.06,sg*(r+.0025),b+.082),(.066,.0032,.034),plate,2,.003)
        if D is None: continue
        way=-1. if sg<0 else 1.                         # read from left to right on either side
        Q=np.stack([-.06+D[...,0]*(1. if sg<0 else -1.)*WAY,np.full(D.shape[:2],sg*(r+.0063)),b+.082+D[...,1]],-1); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); S.T.append(T); S.N.append(np.broadcast_to(np.array([0,sg*1.,0]),T.shape).copy()); S.C.append(np.broadcast_to(lin((.13,.14,.17)),T.shape).copy()); S.K.append(np.full(len(T),8))
        for u in (-.115,-.005): S.pad((u,sg*(r+.006),b+.082),(.0025,.0015,.0025),brass,MET,.0014)
    return tuple(np.concatenate(x) for x in (S.T,S.N,S.C,S.K))
WAY=1.
def boxes():
    import build as B; out={}
    for n,text in BOXES.items():
        T,N,C,K=mailbox(text); v=B.T[B.W==B.N.index(n)].reshape(-1,3); x=(v[:,0].min()+v[:,0].max())/2; z=-5.10
        # u runs to the road (south, +z), v to the east (+x)
        d=1 if v[:,2].mean()<0 else -1; P=np.stack([x+d*T[...,1],.055+T[...,2],d*(z+T[...,0])],-1); M=np.stack([d*N[...,1],N[...,2],d*N[...,0]],-1); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f=(g*M.sum(1)).sum(1)<0; P[f]=P[f][:,::-1]; M[f]=M[f][:,::-1]; C=C.copy(); C[f]=C[f][:,::-1]; out[n]=(P,M,C,K)
    return out
if __name__=='__main__':
    import build as B
    for n,(P,M,C,K) in cars().items(): v=B.T[B.W==B.N.index(n)].reshape(-1,3); print(n,len(P),P.reshape(-1,3).min(0).round(2),P.reshape(-1,3).max(0).round(2),'was',v.min(0).round(2),v.max(0).round(2))
