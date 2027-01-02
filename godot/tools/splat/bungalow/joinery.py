"""joinery.py: what a joiner, a brass founder and a glass cutter bring to a fine room (draft 1, 2027-01-02). On top of kit.py, for D'Ambrosio's dining room and Dante's office.
Andy's paintings have deep mitred mouldings round every panel, brass with the room in it, cut crystal, cloths that hang in points. Each is a shape here, none a line drawn on a board.
  run(R,a,b,y,prof,spec)               a moulding along a wall, prof: (how far up, how far out) from the top down
  ring(R,o,right,down,out,prof,spec)   one round a rectangle, mitred; prof: (how far in, how far out)
  panel(R,a,b,u0,u1,y0,y1)             a raised and fielded panel in such a ring
Metal is gloss 14 and over (painted_set.gdshader has the room in it)."""
import numpy as np,cv2
from kit import S,V
pi=np.pi
MAH=S('mahog',.034,(1.14,.83,.70),res=620,gloss=2.6,dull=.16); MAHX=V(MAH,rot=1); MAHL=V(MAH,base=.040,gloss=3.0,dull=.14); MAHLX=V(MAHL,rot=1)
BRASS=S('plain',.34,(1.32,.90,.40),res=420,gloss=16.,dull=.20); SILVER=S('plain',.46,(1.03,1.,.94),res=420,gloss=16.,dull=.12); BRONZE=V(BRASS,base=.20,dull=.34); STONE=S('marble',.52,(1.02,.96,.88),res=700,gloss=2.0,dull=.14)
HIDE=S('hide',.021,(1.2,.95,1.05),res=620,gloss=1.1,dull=.40,weave=7); PILE=S('pile',.040,(1.3,.9,.95),res=560,gloss=.15,dull=.6,weave=2); CRYSTAL=S('plain',.5,kind='glass',res=40,gloss=13.,dull=.06)
def arc(*p):
    """a line through p, rounded: each turn gets a few points of its own"""
    p=np.array(p,float); o=[p[0]]
    for i in range(1,len(p)-1): a,b,c=p[i-1],p[i],p[i+1]; q=b+(a-b)*.38; r=b+(c-b)*.38; o+=[(1-t)**2*q+2*t*(1-t)*b+t*t*r for t in (0,.5,1)]
    return np.array(o+[p[-1]])
CROWN=arc((.0,.0),(0,.112),(-.018,.116),(-.030,.104),(-.052,.094),(-.082,.060),(-.104,.034),(-.112,.030),(-.120,.034),(-.132,.030),(-.136,.014),(-.168,.012),(-.172,0))
CHAIR=arc((.0,0),(.0,.034),(-.007,.042),(-.018,.042),(-.024,.034),(-.030,.026),(-.046,.020),(-.056,.022),(-.064,.018),(-.068,0))
BASE=arc((0,0),(0,.010),(-.010,.016),(-.022,.026),(-.032,.030),(-.040,.026),(-.046,.030),(-.160,.032),(-.168,.032))
PLATE=arc((0,0),(0,.020),(-.008,.026),(-.020,.026),(-.026,.016),(-.044,.013),(-.048,0))
def run(R,a,b,y,prof,spec=None,k=1.,ends=(0,0)):
    """ends: how much longer at its front edge than at the wall, a mitre at a corner (-1 inside, 1 outside)"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); p=np.asarray(prof)*k; P=np.zeros((len(p),2,3)); q=max(2,int(L/.9)+1); P=np.zeros((len(p),q,3)); t=np.linspace(0,1,q)
    for i,(h,o) in enumerate(p): u=-o*ends[0]+(L+o*ends[1]+o*ends[0])*t; c=a+e*u[:,None]+n*o; P[i]=np.stack([c[:,0],np.full(q,y+h),c[:,1]],1)
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); return R.add(P,spec or MAHX,L,s[-1],W=s/s[-1])
BOLECTION=arc((0,0),(.001,.010),(.008,.015),(.014,.014),(.022,.022),(.032,.031),(.044,.032),(.054,.026),(.060,.015),(.066,.012),(.073,.012),(.078,.005))
BEAD=arc((0,0),(.001,.006),(.006,.009),(.011,.006),(.012,0))
def ring(R,o,right,down,out,prof,spec,spec2=None):
    o,r,d,n=[np.array(x,float) for x in (o,right,down,out)]; w,h=np.linalg.norm(r),np.linalg.norm(d); r/=w; d/=h; p=np.asarray(prof); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])
    for c,e,i_,l,up in ((o,r,d,w,0),(o+r*w,d,-r,h,1),(o+r*w+d*h,-r,-d,w,0),(o+d*h,-d,r,h,1)):
        P=np.stack([np.stack([c+e*q+i_*q+n*z,c+e*(l-q)+i_*q+n*z]) for q,z in p]); R.add(P,spec2 or V(spec,rot=1),l,s[-1],W=s/s[-1])      # the grain runs along every side of it, up as well as across
def panel(R,a,b,u0,u1,y0,y1,k=None,field=.011,spec=None,bare=False,lift=0.):
    """on the wall from a to b (x,z), seen from in front, between u0 and u1 along it"""
    sp=spec or MAH; a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); n=np.array([-e[1],0,e[0]]); E=np.array([e[0],0,e[1]]); at=lambda u,y,z=0.:np.array([a[0],0,a[1]])+E*u+np.array([0,y,0])+n*(z+lift); w,h=u1-u0,y1-y0; k=k or float(np.clip(min(w,h)/.62,.32,1.)); p=BOLECTION*[k,min(1,k*1.15)]; ring(R,at(u0,y1),E*w,[0,-h,0],n,p,sp)
    i0=p[-1,0]; z0=p[-1,1]; g=.030*k; bv=.034*k; f=field*k+.003
    if bare or min(w,h)<2*(i0+g+bv)+.02: R.flat(at(u0+i0,y1-i0,z0),E*(w-2*i0),[0,-(h-2*i0),0],sp); return
    ring(R,at(u0+i0,y1-i0,0),E*(w-2*i0),[0,-(h-2*i0),0],n,np.array([(0,z0),(g,z0),(g+.002,z0+.0015),(g+bv,f),(g+bv+.001,f+.002)]),sp); i1=i0+g+bv+.001; R.flat(at(u0+i1,y1-i1,f+.002),E*(w-2*i1),[0,-(h-2*i1),0],sp)
# ---- brass and silver
def knob(R,at,r,sp=None,n=18,foot=True):
    x,y,z=at; R.lathe([(0,y+r)]+[(r*np.sin(t),y+r*np.cos(t)) for t in np.linspace(.3,pi-.5,8)]+([(r*.42,y-r*.95),(r*.42,y-r*1.25),(r*.66,y-r*1.35),(r*.66,y-r*1.6)] if foot else []),(x,0,z),sp or BRASS,n=n)
def bar(R,path,w,t,sp,up=(0,1,0),n=8):
    """a flat thing along a path, w wide and t thick there: cutlery. up: which way its flat side looks"""
    p=np.array(path,float); m=len(p); w=np.broadcast_to(np.asarray(w,float),m); t=np.broadcast_to(np.asarray(t,float),m); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); u=np.array(up,float); s=np.cross(d,u); s/=np.linalg.norm(s,axis=1,keepdims=True); v=np.cross(s,d); a=np.linspace(0,2*pi,n+1); c,q=np.cos(a),np.sin(a); c=np.sign(c)*np.abs(c)**.7; q=np.sign(q)*np.abs(q)**.7
    return R.add(p[:,None]+(w[:,None]*c[None])[...,None]*s[:,None]/2+(t[:,None]*q[None])[...,None]*v[:,None]/2,sp,2*w.max()+2*t.max())
def _lay(R,B,at,yaw):
    c,s=np.cos(yaw),np.sin(yaw); M=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    for q in R.L[B:]: q['P']=q['P']@M.T+np.array(at,float)
def handle(R,z0,z1,y=.004,sp=None,k=1.):
    """from the thing (z0) to its end toward who eats (z1)"""
    t=np.linspace(0,1,11); w=np.interp(t,[0,.15,.45,.8,.93,1],[.0050,.0042,.0068,.0155,.0165,.006])*k; th=np.interp(t,[0,.3,.8,1],[.0042,.0040,.0030,.0018]); yy=y+.006*np.sin(pi*np.clip(t*1.15,0,1))**1.2*(1-t*.3); bar(R,np.stack([0*t,yy,z0+(z1-z0)*t],1),w,th,sp or SILVER)
def fork(R,at,yaw=0.,k=1.,sp=None):
    sp=sp or SILVER; B=len(R.L); handle(R,-.005*k,.118*k,.005,sp,k); t=np.linspace(0,1,7); bar(R,np.stack([0*t,.005+.0035*t-.005*t*t,-.005*k-.030*k*t],1),np.interp(t,[0,.35,.7,1],[.005,.014,.0235,.0240])*k,.0026,sp)
    for i in range(4): u=(i-1.5)*.0066*k; s=np.linspace(0,1,6); bar(R,np.stack([u*(1-.06*s),.0035+.0005+.0045*s-.0015*s**2,(-.0345-.046*s)*k],1),np.interp(s,[0,.7,1],[.0040,.0033,.0012])*k,np.interp(s,[0,1],[.0024,.0012]),sp,n=6)
    _lay(R,B,at,yaw)
def spoon(R,at,yaw=0.,k=1.,sp=None):
    sp=sp or SILVER; B=len(R.L); handle(R,-.008*k,.115*k,.005,sp,k); t=np.linspace(0,1,10); v=np.linspace(-1,1,9); w=.0205*k*np.sqrt(np.clip(np.sin(pi*np.clip(t*.93+.035,0,1)),0,1))*(1+.12*np.sin(pi*t)); P=np.stack([np.stack([w[i]*v,np.full(9,.0075)-.0068*(1-v**2)*np.sin(pi*t[i])**.7,np.full(9,(-.004-.066*t[i])*k)],1) for i in range(10)]); R.sheet(P,sp,two=.0011); _lay(R,B,at,yaw)
def knife(R,at,yaw=0.,k=1.,sp=None):
    sp=sp or SILVER; B=len(R.L); t=np.linspace(0,1,9); bar(R,np.stack([0*t,np.full(9,.0060),(.0+.095*t)*k],1),np.interp(t,[0,.06,.5,.9,1],[.010,.0125,.0135,.0165,.010])*k,np.interp(t,[0,.5,1],[.0078,.0084,.0060]),sp); t=np.linspace(0,1,12); w=np.interp(t,[0,.06,.55,.85,.96,1],[.011,.0185,.0205,.0175,.010,.002])*k; x=np.interp(t,[0,.85,1],[0,0,.0045])*k; bar(R,np.stack([x,np.full(12,.0030),(-.004-.130*t)*k],1),w,np.interp(t,[0,1],[.0024,.0012]),sp,n=6); _lay(R,B,at,yaw)
# ---- glass
def eased(p,k=3):
    """a turned outline with no corners in it: k points for each of p's"""
    from scipy.interpolate import PchipInterpolator as C; p=np.array(p,float); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); q=np.linspace(0,len(d)-1,(len(d)-1)*k+1); s=np.interp(q,range(len(d)),d); return np.stack([C(d,p[:,0])(s),C(d,p[:,1])(s)],1)
def cut(R,prof,at,sp=None,n=48,rows=None,waves=12,deep=.0011,band=(0.,1.),wine=None):
    """a vessel turned out of crystal, diamonds cut into it between the heights band[0] and band[1]; prof (r,y) from the rim down"""
    p=np.array(prof,float); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); m=rows or max(12,int(d[-1]/.0045)); s=np.linspace(0,d[-1],m); r,y=np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1]); a=np.linspace(0,2*pi,n+1); A,Y=np.meshgrid(a,y); inn=np.clip((Y-band[0])/.004,0,1)*np.clip((band[1]-Y)/.004,0,1); q=(Y-band[0])/max(2*pi*r.max()/waves,1e-4); f=A*waves/(2*pi); dia=np.minimum(np.abs(((f+q)%1)-.5),np.abs(((f-q)%1)-.5))*2; RR=r[:,None]-deep*inn*np.clip(1-dia*2.6,0,1)
    return R.add(np.stack([at[0]+RR*np.sin(A),at[1]+Y,at[2]+RR*np.cos(A)],2),sp or CRYSTAL)
WINE=S('plain',.05,(2.2,.18,.2),res=260,gloss=3.,dull=.06); WATER=V(CRYSTAL,gloss=6.)
def stem(R,at,h=.19,r=.037,full=None,sp=None,n=40):
    """a wine glass: bowl, cut stem, foot"""
    b=h*.44; bowl=[(r*.90,h),(r*.98,h*.90),(r*1.02,h*.80),(r*1.0,h*.70),(r*.86,h*.60),(r*.58,h*.52),(r*.24,h*.465),(.0055,b)]; near=n>=30; cut(R,eased(bowl,5),at,sp,48 if near else n,rows=34 if near else 9,band=(h*.47,h*.80),waves=11); R.lathe(eased([(.0055,b),(.0040,b*.88),(.0034,b*.70),(.0033,b*.45),(.0036,b*.22),(.0060,b*.085),(r*.30,.0062),(r*.62,.0042),(r*.90,.0026),(r*.94,.0012),(r*.935,0)],3 if near else 1),at,sp or CRYSTAL,n=28 if near else 10)
    i=[(r*.86,h),(r*.95,h*.88),(r*.985,h*.79),(r*.96,h*.70),(r*.80,h*.61),(r*.50,h*.535),(.004,h*.49)]; i=[tuple(q) for q in eased(i,3 if near else 1)]
    R.lathe(i,at,V(sp or CRYSTAL,gloss=7.),n=32 if near else 10)
    if full is not None: q=[(r_,y_) for r_,y_ in i if y_<h*.75]; rr=np.interp(h*.74,[y_ for _,y_ in i[::-1]],[r_ for r_,_ in i[::-1]]); R.lathe([(0,h*.74),(rr*.98,h*.74)]+[(r_*.985,y_) for r_,y_ in q],at,full,n=32)
def tumbler(R,at,h=.095,r=.036,full=None,sp=None): cut(R,[(r,h),(r*.98,h*.7),(r*.95,h*.35),(r*.92,.010),(r*.86,.002),(0,.001)],at,sp,40,band=(.008,h*.62),waves=11); R.lathe([(r*.93,h),(r*.91,h*.5),(r*.86,.014),(0,.012)],at,V(sp or CRYSTAL,gloss=7.),n=20); full is not None and R.lathe([(0,h*.62),(r*.90,h*.62),(r*.85,.015),(0,.013)],at,full,n=20)
def decanter(R,at,full=None,s=1.,kind=0):
    P=[[(.014,.200),(.012,.192),(.013,.16),(.020,.145),(.046,.115),(.052,.075),(.050,.02),(.046,.002),(0,.001)],[(.017,.205),(.012,.195),(.012,.15),(.034,.140),(.040,.134),(.041,.012),(.038,.002),(0,.001)],[(.015,.19),(.011,.18),(.012,.12),(.030,.085),(.066,.045),(.074,.02),(.070,.003),(0,.001)]][kind%3]; P=np.array(P)*s; cut(R,P,at,None,48,band=(.006*s,.120*s),waves=12,deep=.0016); top=P[0,1]; R.lathe([(0,top+.052*s),(.012*s,top+.046*s),(.019*s,top+.030*s),(.013*s,top+.014*s),(.010*s,top+.004*s),(.016*s,top)],at,CRYSTAL,n=8)
    if full is not None: q=P[P[:,1]<.115*s]; r_=np.interp(.10*s,P[::-1,1],P[::-1,0]); R.lathe([(0,.10*s),(r_*.90,.10*s)]+[(a*.90,b) for a,b in q if b<.10*s]+[(0,.006*s)],at,full,n=24)
# ---- china, linen
def gilt_rim(r0,c=(.50,.31,.10)):
    def f(a,u,v,r):
        k=1-v/v[-1]; 
        for m,w in ((.10,.030),(.27,.008)): a[np.abs(k-m)<w]=c
        t=(np.abs(k-.19)<.035)[:,None]&(np.abs(np.sin(u/u[-1]*pi*36))[None]>.55); a[t]=(.20,.26,.20); return a
    return f
CHINA=S('plain',.66,(1.03,.98,.90),res=640,gloss=1.8,dull=.10)
def plate(R,at,r=.134,n=48): x,y,z=at; R.lathe([(r,.0185),(r*.985,.0200),(r*.80,.0125),(r*.70,.0095),(r*.66,.0060),(r*.60,.0050),(0,.0052)][::-1],at,V(CHINA,fn=gilt_rim(r)),n=n); R.lathe([(r*.5,.000),(r*.72,.006),(r*.99,.0165),(r,.0185)][::-1],at,CHINA,n=n)
LINEN=S('plain',.62,(1.03,.975,.90),res=420,weave=11)
def napkin(R,at,yaw=0.,kind=0,sp=None):
    """folded: 0 a mitre that stands, 1 flat and thrice over"""
    sp=sp or LINEN; B=len(R.L)
    if kind==1:
        for i in range(3): R.box((.002*i,.006+.0085*i,0),(.105-.004*i,.0095,.20-.006*i),sp,r=.0042,n=3,rough=.0008)
    else:
        for k,(h,s,lean) in enumerate(((.125,1.,.10),(.115,.96,-.10))):
            a=np.linspace(-1,1,17); v=np.linspace(0,1,9); P=np.stack([np.stack([np.sin(a*1.9)*.040*s*(1-.10*q),np.full(17,q*h)*(1-.72*np.abs(a)**1.4*q),(np.cos(a*1.9)*.030-.012)*(1 if k==0 else -1)*(1-.55*q)+lean*.14*q],1) for q in v[::-1]]); R.sheet(P,sp,two=.0016)
    _lay(R,B,at,yaw)
# ---- cloths that hang: one fall of a square of linen over a table, reckoned by Blender and kept
def fall(r,side,h,sq=False,seed=0,n=84,folder=None):
    """n+1 by n+1 places of a cloth, side metres wide, over a top of radius r (sq: half its side) at height h; the floor at 0"""
    import os,hashlib; from where import WORK
    f=folder or WORK+'/falls'; os.makedirs(f,exist_ok=True); k=f+'/%s.npy'%hashlib.md5(repr((r,side,h,sq,seed,n,3)).encode()).hexdigest()[:12]
    if not os.path.exists(k): import subprocess,sys; subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'fall.py'),k,str(r),str(side),str(h),str(int(sq)),str(seed),str(n)],check=True,stdout=subprocess.DEVNULL)
    return np.load(k)
def cloth(R,x,z,r,side=1.55,h=.7625,sq=False,seed=0,yaw=None,sp=None):
    P=fall(r,side,h,sq,seed).copy(); yaw=(seed*.9 if not sq else 0.) if yaw is None else yaw; c,s=np.cos(yaw),np.sin(yaw); P=P@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T+[x,0,z]; return R.add(P,sp or LINEN,side,side)
