"""the real hand closed round everything anyone holds in the staged scenes (PropDump.gd wrote their shapes down).
A thing was staged where it looks right, with the old hands. Here it is asked how the new hand holds it best at much the same place: a grip
of the same kind that was fitted by hand (real_hands.json) is carried over to it, in the turn nearest to how it was held, and then closed on its own skin.
python holds.py all | NAME,NAME      -> things/holds.json"""
from where import *
import json,sys,os,numpy as np
from scipy.spatial import cKDTree
import grips,rig; from grips import LONG,ALL
R_=GODOT+'/resources/figures/'; REAL=json.load(open(R_+'real_hands.json')); OLD=json.load(open(R_+'hands.json'))['holds']
KIND=dict(wrap='tumbler cup_maya powerade lens_short bourbon decanter wine',phone='phone phone_chief phone_ear phone_read sams_phone her_phone her_phone_ask her_phone_lit her_phone_sent her_phone_type flip_read flip_ear',
 pen='pen pen_maya pen_ben iron fork',sheet='calling_card card_read dean_note dean_note_his dean_note_open hundred hundred_his mirror_shard mirror_shard_two script_page envelope_plain print concha_top lighter patty concha',
 tray='paper_bag labyrinths check_folder menus wine_lists order_pad basket plate hal_book comic pretzels snickers riverboat cup page_l page_flat comic_l',ear='mug_chief weaver',hoop='coffee_ear teacup_only_l',bar='wrench percolator driftwood handset vape spatula jug pot_chief watering_can watering_can_pours')
kind={n:k for k,v in KIND.items() for n in v.split()}
EAR=dict(coffee_ear=(.0655,.045,0),teacup_only_l=(.067,.050,0),mug_chief=(.066,.052,0),weaver=(.068,.053,0)); REAL_EAR=(.072,.055,0)
BAR=dict(driftwood=(0,(-.03,.014,.010)),wrench=(1,(0,-.045,0)),percolator=(1,(.104,.115,0)),vape=(1,(0,.0,0)),handset=(1,(0,0,-.012)),paper_bag=(0,(0,.335,0)),spatula=(2,(0,0,0)),jug=(1,(.108,.105,0)),pot_chief=(1,(.108,.08,0)),watering_can=(0,(-.03,.166,0)),watering_can_pours=(0,(-.03,.166,0)))
def mesh(n,flip,whole=False):
    d=json.load(open(WORK+'/things/%s.json'%n)); T=np.array(d['tris']).reshape(-1,3,3)
    if n.startswith('flip_') and not whole: T=T[T[:,:,1].max(1)<.05]      # the half with the keys is the half in the hand
    if n=='paper_bag' and not whole: T=T[T[:,:,1].min(1)>.295]      # it hangs from its gathered top
    if flip: T=T*([1,1,-1] if kind[n] in('ear','hoop') else [-1,1,1]); T=T[:,::-1]
    return T
def field(T,n=60000):
    """how far from a thing's skin, less than nothing inside it"""
    a,b,c=T[:,0],T[:,1],T[:,2]; nr=np.cross(b-a,c-a); ar=np.linalg.norm(nr,axis=1)/2; k=ar>1e-10; a,b,c,nr,ar=a[k],b[k],c[k],nr[k],ar[k]; nr/=2*ar[:,None]; rng=np.random.default_rng(0); i=np.repeat(np.arange(len(a)),np.maximum(1,rng.poisson(ar/ar.sum()*n))); t=rng.random((len(i),2)); z=t.sum(1)>1; t[z]=1-t[z]; X=a[i]+(b-a)[i]*t[:,:1]+(c-a)[i]*t[:,1:]; N=-nr[i]      # Godot's faces wind the other way round
    tr=cKDTree(X); ext=X.max(0)-X.min(0)
    def f(p):
        d,j=tr.query(p,5); v=p[:,None]-X[j]; s=(v*N[j]).sum(-1); ins=(s<0).mean(1)>.7; return np.where(ins,-np.minimum(d[:,0],.012),d[:,0])
    return f,X,N
def wind(T,Q,chunk=2000):
    """how many times a thing's skin goes round a point: a half and more is inside one of its pieces"""
    out=np.zeros(len(Q))
    for i in range(0,len(Q),chunk):
        q=Q[i:i+chunk,None]; a,b,c=T[None,:,0]-q,T[None,:,1]-q,T[None,:,2]-q; la,lb,lc=(np.linalg.norm(v,axis=-1) for v in(a,b,c)); n=np.einsum('ijk,ijk->ij',a,np.cross(b,c)); d=la*lb*lc+(a*b).sum(-1)*lc+(b*c).sum(-1)*la+(c*a).sum(-1)*lb; out[i:i+chunk]=np.arctan2(n,d).sum(1)/(2*np.pi)
    return np.abs(out)
def solid(T,at,X,h=.002,reach=.13):
    """the distance on a fine grid round the spot where it is held, less than nothing inside any piece of it"""
    lo=np.maximum(X.min(0)-.03,at-reach); hi=np.minimum(X.max(0)+.03,at+reach); ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); sh=P.shape[:3]; P=P.reshape(-1,3); tr=cKDTree(X); d=tr.query(P)[0]; k=d<.014
    from scipy.ndimage import label; d3=d.reshape(sh); open_=d3>.0018; L,_=label(open_); rim=np.unique(np.r_[L[0].ravel(),L[-1].ravel(),L[:,0].ravel(),L[:,-1].ravel(),L[:,:,0].ravel(),L[:,:,-1].ravel()]); big=np.bincount(L.ravel()).argmax(); rim=rim[rim>0] if big==0 else np.r_[rim[rim>0],big]; d=np.where(open_&~np.isin(L,rim),-d3,d3).ravel()      # what the air outside doesn't reach is inside it
    from scipy.interpolate import RegularGridInterpolator as I; g=I(ax,d.reshape(sh),bounds_error=False,fill_value=None); return lambda p:np.where(np.all((p>lo)&(p<hi),1),g(np.clip(p,lo,[a[-1] for a in ax])),tr.query(p)[0])
def turned(X):
    """a round thing as a solid one: what its outside measures at each height, its ear left off"""
    y0,y1=X[:,1].min(),X[:,1].max(); ys=np.linspace(y0,y1,60); an=np.arctan2(X[:,2],X[:,0]); r=np.hypot(X[:,0],X[:,2]); R=[]
    for y in ys:
        k=np.abs(X[:,1]-y)<max(.003,(y1-y0)/60); b=((an[k]+np.pi)/(2*np.pi)*24).astype(int)%24; R.append(np.median([r[k][b==j].max() for j in range(24) if (b==j).any()]) if k.any() else np.nan)
    R=np.array(R); k=np.isfinite(R); R=np.interp(ys,ys[k],R[k]); pr=np.concatenate([np.stack([np.linspace(0,R[0],20),np.full(20,y0)],1),np.stack([np.interp(np.linspace(y0,y1,400),ys,R),np.linspace(y0,y1,400)],1),np.stack([np.linspace(R[-1],0,20),np.full(20,y1)],1)]); tr=cKDTree(pr)
    def f(p): q=np.stack([np.hypot(p[:,0],p[:,2]),p[:,1]],1); d=tr.query(q)[0]; return np.where((q[:,1]>y0)&(q[:,1]<y1)&(q[:,0]<np.interp(q[:,1],ys,R)),-d,d)
    return f,ys,R
def leaf(X,thin,mid,long,side=0):
    """paper, glass, a card: how far from the middle of it at that spot, its edge included"""
    tr=cKDTree(X[:,[mid,long]]); 
    def f(p):
        d,j=tr.query(p[:,[mid,long]],8); z=X[j][:,:,thin]; m=(z.max(1)+z.min(1))/2; h=(z.max(1)-z.min(1))/2+.0002; u=np.maximum(0,d[:,0]-.002); v=(np.abs(p[:,thin]-m) if not side else np.maximum((p[:,thin]-m)*side,-.012))-h; return np.where(u>0,np.hypot(u,np.maximum(v,0)),v)
    return f
def quat(R): from scipy.spatial.transform import Rotation as Q; return Q.from_matrix(R).as_rotvec()
def near_turn(R,Rold,axis,steps=72):
    """turned about one of the thing's own axes until it lies most as it did"""
    best=None
    for s in np.linspace(0,2*np.pi,steps,endpoint=False):
        r=R@rig.ax(np.eye(3)[axis],s); q=np.linalg.norm(quat(r.T@Rold)); best=min(best or (9,0),(q,s)); 
    return R@rig.ax(np.eye(3)[axis],best[1])
def perm(T):
    """a flat thing's own axes: across, along, through"""
    X=T.reshape(-1,3); e=X.max(0)-X.min(0); o=np.argsort(e); thin,mid,long=o[0],o[1],o[2]; return thin,mid,long,(X.max(0)+X.min(0))/2,e
import glob,re
def logged():
    """where every thing was held in every line, and the elbow of the arm that held it (SplatStage.gd with GRIPLOG), as if all hands were right ones"""
    out={}; num=lambda t:np.array([float(v) for v in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?',t.split('(',1)[1])])
    for f in glob.glob(WORK+'/g/grips_*.txt'):
        for l in open(f):
            n,side,who,tr,sh,el,ha,_=json.loads(l[5:]); t=num(tr); R=t[:9].reshape(3,3); R/=np.linalg.norm(R,axis=0); c=t[9:]; E=num(el); A=num(sh)
            if side=='l': m=np.diag([-1.,1,1]); R=m@R@(np.diag([1.,1,-1]) if kind.get(n) in('ear','hoop') else m); c=m@c; E=m@E; A=m@A
            L=out.setdefault(n,[]); 
            if all(np.linalg.norm(c-q[1])+.1*np.linalg.norm(R-q[0])>.02 for q in L): L.append((R,c,E,A))
    return out
def easy(n,R,c,Ro,co,say=None):
    """how hard a wrist has it that holds the thing so, in all its lines"""
    q=0; B=[]
    for Rp,tp,E,A in LOG.get(n,[])[:60]:
        H=Rp@R.T; W=tp-H@c; H0=Rp@Ro.T; W0_=tp-H0@co; E=E+(W-W0_)*.5; f=W-E; f/=np.linalg.norm(f); b=np.degrees(np.arccos(np.clip(f@H[:,1],-1,1))); far=max(0,np.linalg.norm(W-A)-.50); B.append(b); q+=(max(0,b-15)/22)**2+(np.linalg.norm(W-W0_)/.09)**2*.3+(far/.03)**2
    k=max(1,len(B)); turn=np.linalg.norm(quat(R.T@Ro)) if not B else 0
    if B: q+=k*.5*(max(0,max(B)-60)/20)**2
    return q/k+turn*.5+np.linalg.norm(quat(R@Ro.T))*.12,(max(B) if B else -1)
LOG=logged()
def go(n,say=print):
    k=kind[n]; d=json.load(open(WORK+'/things/%s.json'%n)); T=mesh(n,d['side']=='l'); sd,X,N=field(T);  grips.THINGS['it']=sd; o=OLD.get(n) or dict(OLD['phone_chief']); Ro=np.array(o['axes'],float).T; co=np.array(o['pos'],float); thin,mid,long,c0,e=perm(T); touch_of=grips.GRIPS
    def real(name): h=REAL['holds'][name]; return np.array(h['axes'],float).T,np.array(h['pos'],float),json.loads(json.dumps(REAL['poses'][h['pose']]))
    g=dict(thing='it',n=36,keep=4.)
    if k=='wrap':
        R,c,p=real('tumbler'); g1=np.array([0,.095,.045]); yo=((g1-co)@Ro)[1]; grips.THINGS['it'],ys,Rs=turned(X); rad=float(np.interp(yo,ys,Rs))
        if n=='wine': yo=max(yo,.09)
        hgt=float(np.clip(yo,X[:,1].min()+.035,X[:,1].max()-.03)); axis=c+R[:,1]*(.055)      # the middle of the glass where the fitted hand has it
        out=np.array([0,0,1.]); axis=axis+out*(rad-.0345); piv=axis-R[:,1]*hgt; best=min(((easy(n,R@rig.ax(np.eye(3)[1],t),piv,Ro,co)[0],t) for t in np.radians(np.arange(0,360,10))) if n!='decanter' else ((easy(n,R@rig.ax(np.eye(3)[1],t),piv,Ro,co)[0],t) for t in np.radians(np.arange(0,360,90)))); R=R@rig.ax(np.eye(3)[1],best[1]); g.update(at=piv,axes=R.T,start=p,touch=touch_of['tumbler']['touch'],free=[.3,.6,1,.3,.3,.15],spread=4.,n=40); k_=(.0345-rad)/.0345
        for f in LONG: p[f]=[p[f][0]+10*k_,p[f][1]+34*k_,p[f][2]+20*k_,p[f][3]]
    elif k=='phone':
        R,c,p=real('phone'); ax=[mid,long,thin]; best=None
        for s1 in(1,-1):
            for s2 in(1,-1):
                P=np.zeros((3,3)); P[ax[0],0]=s1; P[ax[1],1]=s2; P[:,2]=np.cross(P[:,0],P[:,1]); r=R@P.T; cc_=c0.copy(); q=easy(n,r,c-r@cc_,Ro,co)[0]+.3*np.linalg.norm(quat(r.T@Ro)); best=min(best or (1e9,None),(q,(s1,s2)),key=lambda v:v[0]); say('way',s1,s2,round(q,2))
        s1,s2=best[1]; P=np.zeros((3,3)); P[ax[0],0]=s1; P[ax[1],1]=s2; P[:,2]=np.cross(P[:,0],P[:,1]); R=R@P.T; yo=((np.array([0,.085,.03])-co)@Ro); cc=c0.copy(); lo,hi=X[:,ax[1]].min()+.055,X[:,ax[1]].max()-.05; cc[ax[1]]=np.clip(yo[ax[1]],min(lo,hi),max(lo,hi)) if e[ax[1]]>.13 else c0[ax[1]]; c=c-R@cc+R@(P[:,2]*0); g.update(at=c+np.array([0,0,(e[thin]-.009)/2]),axes=R.T,start=p,touch=touch_of['phone']['touch'],free=[.5,1,1,.4,.4,.6],stiff={'thumb':.6})
    elif k=='pen':
        R,c,p=real('pen'); tip=np.array([0,-.0675,0]) if 'pen' in n else np.array([0,-.139,0]) if n=='iron' else np.array([0,0,-.10]); ln=1 if n!='fork' else 2; P=np.eye(3) if ln==1 else rig.ax(np.array([1.,0,0]),np.pi/2); R=R@P.T; R=min((R@rig.ax(np.eye(3)[ln],t) for t in np.radians(np.arange(0,360,10))),key=lambda r:easy(n,r,c-r@tip,Ro,co)[0]); pt=c+(R@P)[:,1]*(.0) if False else c; g.update(at=c-(R@tip)+(np.array(REAL['holds']['pen']['axes'])[1]*0),axes=R.T,start=p,touch=touch_of.get('pen',{}).get('touch',[('index',3,1.2),('thumb',3,1.2)]),free=[1,1,1,.5,.5,.5],stiff={'thumb':.3,'index':.3,'middle':.3})
    elif k=='sheet':
        R,c,p=real('card'); M=grips.r_.pose(p); S=rig.skin(grips.V0,grips.W0,M); tch=(S[grips.PAD['index',3]].mean(0)+S[grips.PAD['thumb',3]].mean(0))/2; nz=R[:,2]; best=None
        for s in(1,-1):
            z=np.eye(3)[thin]*s; r0=np.linalg.svd(np.outer(nz,z))[0] if False else None
            # bring the sheet's thin way onto the way the two fingers press, by the shortest turn from how it lay
            v=Ro@z; ang=np.cross(v,nz); sn=np.linalg.norm(ang); cs=v@nz; r=(rig.ax(ang/sn,np.arctan2(sn,cs)) if sn>1e-6 else np.eye(3))@Ro; q=np.linalg.norm(quat(r@Ro.T)); best=min(best or (9,None),(q,r),key=lambda v:v[0])
        lo,hi=X.min(0),X.max(0); R0s=[]; tops=[]
        for s_ in(1,-1):
            v=Ro@(np.eye(3)[thin]*s_); ang=np.cross(v,nz); sn=np.linalg.norm(ang); cs=v@nz; R0s.append((rig.ax(ang/sn,np.arctan2(sn,cs)) if sn>1e-6 else np.eye(3))@Ro)
        flat=cKDTree(X[:,[mid,long]]); thick={}
        for a in(mid,long):
            for sd_ in(1,-1):
                for w_ in(.2,.35,.5,.65,.8):
                    oth=long if a==mid else mid; pt=np.zeros(3); pt[a]=(hi[a]-.012) if sd_>0 else lo[a]+.012; pt[oth]=lo[oth]+w_*e[oth]; j=flat.query(pt[[mid,long]],40); z=X[j[1],thin]; thick[a,sd_,w_]=np.ptp(z)*300+(5 if j[0][10]>.008 else 0)
        out_=np.array([.35,.75,.5]); out_/=np.linalg.norm(out_)      # the paper lies away from the hand, past the finger tips
        for R1 in R0s:
            for t in np.radians(np.arange(0,360,15)):
                R2=rig.ax(nz/np.linalg.norm(nz),t)@R1
                for a in(mid,long):
                    oth=long if a==mid else mid
                    for sd_ in(1,-1):
                        for w_ in(.2,.35,.5,.65,.8):
                            if n=='paper_bag' and (a!=1 or sd_<0 or w_!=.5): continue      # by the middle of its shut top
                            pt=np.zeros(3); pt[a]=(hi[a]-.012) if sd_>0 else lo[a]+.012; pt[oth]=lo[oth]+w_*e[oth]; pt[thin]=c0[thin]; c2=tch-R2@pt; q=easy(n,R2,c2,Ro,co)[0]+max(0,.6-(-R2[:,a]*sd_)@out_)*3+abs(w_-.5)*.3+thick[a,sd_,w_]; tops.append((q,a,sd_,w_,R2,pt))
        q,a,side,w_,R,pt=min(tops,key=lambda v:v[0]); pt[thin]=X[np.argsort(np.linalg.norm(np.delete(X-pt,thin,1),axis=1))[:40],thin].mean(); g.update(at=tch-R@pt,axes=R.T,start=p,touch=[('index',3,1.),('thumb',3,1.),('middle',3,.3)],free=[1,1,1,.5,.5,.5],stiff={'thumb':.4}); g['edge']=(a,side)
    elif k=='tray':
        R,c,p=real('plate'); nz=R[:,1]; top=np.array([0,0,1.]); best=None
        both=[]
        for s in(1,-1):
            z=np.eye(3)[thin]*s; v=Ro@z; ang=np.cross(v,nz); sn=np.linalg.norm(ang); cs=v@nz; r=(rig.ax(ang/sn,np.arctan2(sn,cs)) if sn>1e-6 else np.eye(3))@Ro; q=np.linalg.norm(quat(r@Ro.T)); both.append((r,s)); best=min(best or (9,None),(q,r,s),key=lambda v:v[0])
        R=best[1]; s=best[2]; M=grips.r_.pose(p); S=rig.skin(grips.V0,grips.W0,M); tch=(S[grips.PAD['middle',2]].mean(0)); was=(tch-co)@Ro; lo,hi=X.min(0),X.max(0); pt=np.clip(was,lo,hi); h=np.linalg.norm((X-pt)[:,[mid,long]],axis=1)<.02; under=(X[h][:,thin]*s).min() if h.any() else lo[thin]*s; th=S[grips.PAD['thumb',3]].mean(0); tops=[]; dn=np.array([.35,-.94,0]); dn/=np.linalg.norm(dn)
        for Rb,sb_,t in((a_,b_,t_) for a_,b_ in(both if n in('check_folder',) else [(R,s)]) for t_ in np.radians(np.arange(0,360,10))):
            R2=rig.ax(nz/np.linalg.norm(nz),t)@Rb
            for a in(mid,long):
                oth=long if a==mid else mid
                for sd_ in(1,-1):
                    if R2[:,a]@dn*sd_<(.93 if n=='check_folder' else .8) or (n=='check_folder' and a==mid): continue      # a folder stands on the hand, all fingers behind it
                    for w_ in(.3,.5,.7):
                        if n=='paper_bag' and (a!=1 or w_!=.5): continue
                        in_=.040 if n=='check_folder' else .016; pt=np.zeros(3); pt[a]=(hi[a]-in_) if sd_>0 else lo[a]+in_; pt[oth]=lo[oth]+max(min(w_,1-.05/e[oth]),.05/e[oth])*e[oth] if e[oth]>.1 else c0[oth]; c2=th-R2@pt; tops.append((easy(n,R2,c2,Ro,co)[0]+abs(w_-.5)*.4,t,R2,pt,c2,sb_))
        if n in('page_l','comic_l'):      # the hand that keeps an open notebook still: round its outer edge, four fingers under it, the thumb on the paper
            f_=np.array([-.72,0,-.69]); f_/=np.linalg.norm(f_); z_=np.array([0,1.,0]); Rf=np.stack([np.cross(f_,z_),f_,z_]); pt=np.array([hi[0]-.022,hi[1],.005]); tops=[(0,0,Rf,pt,th-Rf@pt,1)]
        q,_,R,pt,c,s=min(tops,key=lambda v:v[0]); mp=(tch-c)@R; h=np.linalg.norm((X-mp)[:,[mid,long]],axis=1)<.02; under=(X[h][:,thin]*s).min() if h.any() else lo[thin]*s; c=c+R[:,thin]*((mp[thin]-under*s)); g.update(at=c,axes=R.T,start=p,touch=touch_of['plate']['touch'],free=[.6,1,1,.4,.4,.4],stiff={'thumb':1.},spread=8.)
    elif k=='hoop':      # a small cup by its ear, between the thumb and two fingers
        R,c,p=real('card'); S=rig.skin(grips.V0,grips.W0,grips.r_.pose(p)); tch=(S[grips.PAD['index',3]].mean(0)+S[grips.PAD['thumb',3]].mean(0))/2; nz=R[:,2]; best=None
        for s_ in(1,-1):
            v=Ro[:,2]*s_; ang=np.cross(v,nz); sn=np.linalg.norm(ang); r=(rig.ax(ang/sn,np.arctan2(sn,v@nz)) if sn>1e-6 else np.eye(3))@Ro
            for t in np.radians(np.arange(-90,91,10)):      # the cup itself has to lie beyond the fingers, not in the hand
                r2=r@rig.ax(np.array([0,0,1.]),t); body=(r2@np.array([-1.,0,0])); q=easy(n,r2,tch-r2@np.array(EAR[n]),Ro,co)[0]+max(0,.75-body@np.array([.35,.9,0]))*3; best=min(best or (9,None),(q,r2),key=lambda v:v[0])
        R=best[1]; g.update(at=tch-R@np.array(EAR[n]),axes=R.T,start=p,touch=[('index',3,1.),('thumb',3,1.),('middle',3,.3)],free=[1,1,1,.5,.5,.5],stiff={'thumb':.4})
    elif k=='ear':      # her mug is the police chief's with a wider ear: his grip is the better start
        R,c,p=real('mug_chief_held' if n=='weaver' else 'mug'); m=EAR[n]; ce=np.array(EAR['mug_chief'] if n=='weaver' else REAL_EAR); g.update(at=c+R@(ce-np.array(m)),axes=R.T,start=p,touch=touch_of['mug']['touch'],free=[1,1,1,.4,.4,.4],stiff={'ring':1.5,'pinky':1.5},keep=3.)
    elif k=='bar':
        R,c,p=real('lever'); ax,ce=BAR[n]; P=np.zeros((3,3)); P[ax,0]=1; P[(ax+1)%3,1]=1; P[(ax+2)%3,2]=1; R=R@P.T
        if n=='spatula':      # a tool lies slantwise through the hand, its blade ahead of the thumb, the palm over it
            t_=np.radians(50); d_=np.array([np.cos(t_),np.sin(t_),.05]); d_/=np.linalg.norm(d_); y_=np.array([0,0,1.]); y_-=d_*(y_@d_); y_/=np.linalg.norm(y_); Ro=np.stack([np.cross(y_,d_),y_,d_],1); c=c+np.array([.004,-.006,0]); co=c.copy(); R=Ro.copy()
        elif n=='handset':      # a receiver lies slantwise too, or the wrist has to come from behind the head
            t_=np.radians(40); y_=np.array([np.cos(t_),np.sin(t_),0]); z_=np.array([0,.09,.995]); z_-=y_*(y_@z_); z_/=np.linalg.norm(z_); Ro=np.stack([np.cross(y_,z_),y_,z_],1); c=c+np.array([.002,-.004,0]); co=c.copy(); R=Ro.copy()
        else: R=min((R@rig.ax(np.eye(3)[(ax+1)%3],f_)@rig.ax(np.eye(3)[ax],t) for f_ in(0,np.pi) for t in np.radians(np.arange(0,360,10))),key=lambda r:easy(n,r,c-r@np.array(ce),Ro,co)[0]+max(0,-.2-((c0-np.array(ce))@r.T)@np.array([0,.8,.6])/max(.05,np.linalg.norm(c0-np.array(ce))))*4)
        g.update(at=c-R@np.array(ce),axes=R.T,start=p,touch=touch_of['lever']['touch'],free=[.5,1,1,.3,.6,.3])
    if k=="sheet" and (e[thin]<.03 or n=='paper_bag') and n not in('vape','lighter','concha_top'): 
        sd_=1 if (S[grips.PAD['thumb',3]].mean(0)-S[grips.PAD['index',3]].mean(0))@R[:,thin]>0 else -1; grips.THINGS['it']=leaf(X,thin,mid,long); grips.THINGS['it_f']=leaf(X,thin,mid,long,-sd_); grips.THINGS['it_t']=leaf(X,thin,mid,long,sd_); g['sides']=('it_f','it_t','it')
    if n in('lighter','concha_top','fork') or k in('hoop','ear','bar','tray'): at_=np.array(g['axes'])@(np.array([0,.09,.03])-g['at']); near_=np.linalg.norm(T.mean(1)-at_,axis=1)<.25; grips.THINGS['it']=solid(T,at_,field(T[near_],120000)[1])
    if n.startswith('flip_'): grips.THINGS['it']=grips.box(c0,e/2,.002)
    pose,Xh,pl=grips.solve(n,g,say); R,c=pl; say('bend %.0f'%easy(n,R,c,Ro,co)[1],'was %.0f'%easy(n,Ro,co,Ro,co)[1],'lines',len(LOG.get(n,[]))); return dict(pose=pose,pos=[round(float(v),4) for v in c],axes=[[round(float(v),4) for v in R[:,i]] for i in range(3)],kind=k)
def one(n):
    try:
        L=[]; h=go(n,lambda *a:L.append(' '.join(map(str,a)))); return n,h,L
    except Exception as e: import traceback; return n,None,[traceback.format_exc()[-400:]]
if __name__=='__main__':
    from multiprocessing import Pool
    a=sys.argv[1]; N=list(kind) if a=='all' else a.split(','); f=WORK+'/things/holds.json'; B=json.load(open(f)) if os.path.exists(f) else {}
    with Pool(3) as q:
        for n,h,L in q.imap_unordered(one,N): print(n,kind[n],*[l[:330] for l in L],flush=True); B=json.load(open(f)) if os.path.exists(f) else {}; B.update({n:h} if h else {}); json.dump(B,open(f,'w'),indent=0)
