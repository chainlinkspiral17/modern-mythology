"""lived.py: what a person leaves about. Words on boxes, titles on spines, cups, tins, a kettle, logs, a tripod, a coil of cable: each a shape of its own."""
from things import *
from PIL import Image,ImageDraw,ImageFont
FONT=G+'resources/fonts/'; _F={}
def font(n,px):
    k=(n,int(px)); _F[k]=_F.get(k) or ImageFont.truetype(FONT+n,int(max(px,4))); return _F[k]
def write(a,u,v,say,at,high,f='BebasNeue-Regular.ttf',turn=0.,ink=(.03,.022,.018),much=.9,worn=.25,r=None,mid=True,box=False):
    """letters on a face: at (from its left, from its top) in metres, high in metres"""
    H,W=a.shape[:2]; k=W/u[-1]; kv=H/v[-1]; F=font(f,high*k*3); b=F.getbbox(say); w,h=b[2]-b[0]+12,b[3]-b[1]+12; im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); d.text((6-b[0],6-b[1]),say,255,font=F)
    if box: d.rectangle((1,1,w-2,h-2),outline=255,width=max(2,h//14))
    im=im.rotate(np.degrees(turn),expand=True,resample=Image.BICUBIC); w,h=im.size; im=np.asarray(im.resize((max(1,w//3),max(1,round(h*kv/k/3))),Image.LANCZOS)).astype('f')/255; im=np.clip(im*1.5,0,1) if 'Reenie' in f else im; im=cv2.dilate(im,np.ones((2,2),np.uint8)) if 'Reenie' in f and k>500 else im; h,w=im.shape; x0=int(at[0]*k-(w/2 if mid else 0)); y0=int(at[1]*kv-h/2); m=np.zeros((H,W),'f'); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return a
    m[Y0:Y1,X0:X1]=im[Y0-y0:Y1-y0,X0-x0:X1-x0]
    if worn and r is not None: n=cv2.resize(r.random((max(3,H//5),max(3,W//5))).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC); m=m*np.clip(1.25-worn*2.4*np.clip(n-.35,0,1),0,1)
    m=(m*much)[...,None]; return a*(1-m)+np.array(ink,'f')*m
def both(f,g): return lambda a,u,v,r:g(f(a,u,v,r) if f else a,u,v,r)
def marks(kind,say=None,ink=(.035,.026,.022)):
    """what is printed on a carton's side, and what somebody wrote there"""
    def fn(a,u,v,r):
        W,H=u[-1],v[-1]; pr=np.array((.085,.030,.016)) if kind%2 else np.array((.030,.030,.045))
        if kind in (1,3): a=write(a,u,v,'FRAGILE',(W*.5,H*.80),.042,ink=pr,much=.75,r=r,box=True)
        if kind in (2,3):
            for dx in (-.03,.03):
                k=a.shape[1]/W; x,y=(W-.075+dx)*k,(H*.26)*k; s=.018*k; cv2.fillPoly(a:=np.ascontiguousarray(a),[np.array([[x-s,y],[x+s,y],[x,y-s*1.5]]).astype(np.int32)],tuple(map(float,pr)),cv2.LINE_AA); cv2.rectangle(a,(int(x-s*.36),int(y)),(int(x+s*.36),int(y+s*1.7)),tuple(map(float,pr)),-1)
            k=a.shape[1]/W; cv2.rectangle(a,(int((W-.135)*k),int((H*.26+.040)*k)),(int((W-.015)*k),int((H*.26+.045)*k)),tuple(map(float,pr)),-1)
        if kind in (2,4): a=write(a,u,v,'TIDEWATER MOVING',(W*.5,H*.86),.021,ink=pr,much=.7,r=r); a=write(a,u,v,'& STORAGE',(W*.5,H*.86+.022),.014,ink=pr,much=.7,r=r)
        if say: a=write(a,u,v,say,(W*(.40 if kind in (2,3) else .46),H*.34),.072,f='ReenieBeanie-Regular.ttf',turn=r.uniform(-.06,.09),ink=ink,much=.92,worn=.1,r=r); k=a.shape[1]/W
        return a
    return fn
def stuck(a,u,v,r):
    """a shipper's label: lines of type, a bar code"""
    a=write(a,u,v,'E. MOREAU' if 0 else 'TO:',(.008,.011),.006,f='Inter-Variable.ttf',mid=False,worn=0); k=a.shape[1]/u[-1]; x=.045*k
    for y,n in ((.022,7),(.032,9),(.042,6)):
        q=.008*k
        for _ in range(n): l=r.uniform(.003,.010)*k; cv2.line(a:=np.ascontiguousarray(a),(int(q),int(y*k)),(int(q+l),int(y*k)),(.06,.05,.05),max(1,int(.0016*k))); q+=l+.0022*k
    x=.010*k
    while x<u[-1]*k-.012*k: w=max(1,int(r.choice([1,1,2,3])*.0008*k)); a[int(.056*k):int(.084*k),int(x):int(x)+w]=.03; x+=w+max(1,r.choice([1,1,2])*.0009*k)
    return a
def packed(R,c,size,yaw=0.,y=0.,kind=0,say=None,label=False,side=None):
    """carton(), with what is on it: kind for its front and back, the writing on its front (and on the side one names)"""
    import things; w,h,d=size; B=len(R.L); sp=CARD; f=lambda k,s:V(sp,fn=both(board,marks(k,s)),res=900); e=.0095
    R.box((0,h/2,0),size,sp,r=.007,n=6,bulge=.006,rough=.0022,sides='xXzZY',specs={'Z':f(kind,say),'z':f(kind,None),'X':f(4 if kind else 0,say if side=='X' else None),'x':f(2 if kind else 0,say if side=='x' else None)})
    n=11; u=np.linspace(-w/2-.001,w/2+.001,n); b=lambda x:np.cos(np.clip(2*x/w,-1,1)*pi/2)*.006+.0022; wob=R.r.normal(0,.0006,n); P=np.array([[[x,h+b(x)+wob[i]*(z>0),z+.0015*np.sin(x*21)] for i,x in enumerate(u)] for z in (-.026,0,.026)]); R.add(P,V(TAPE,rot=1)); 
    for s in (-1,1):
        L=R.r.uniform(.07,.14); m=6; q=np.linspace(0,1,m); P=np.array([[[s*(w/2+.0042+.004*np.sin(t*2.6)*(1-t*.3)+(.006*t**6)),h-.002-L*t,z] for z in ((-.026,0,.026) if s<0 else (.026,0,-.026))] for t in q]); R.add(P,TAPE)
    if label: R.flat((-w*.5+.045,h*.70,d/2+e+.0015),(.100,.0025,0),(0,-.092,0),V(PAPER,fn=stuck,res=1400,base=.60))
    turn(R,B,yaw,(c[0],y,c[1]))
TITLES=['TIDEWATER','THE BASIL YEAR','ON LIGHT','LENS & SHADOW','A RIVER LOW','SEVEN DOORS','MOTHS','THE QUIET SET','GRAIN','FIELD NOTES','HOUSE OF SALT','CUTTING ROOM','NIGHT SOIL','THE LONG TAKE','FERNS','SMALL WEATHER','THE HIEROPHANT','WIVES OF THE DELTA','HOW TO MEND','ECHO PARK']
def spine(a,u,v,r):
    """cloth, bands of gilt, and a title that can be read: on a book that lies the letters lie too"""
    a=cloth(a,u,v,r); W,H=u[-1],v[-1]; long_=max(W,H); rot=pi/2 if H>W else 0.; wide=min(W,H); g=(.34,.23,.09) if a.mean()<.18 else (.05,.035,.03); k=a.shape[1]/W
    for f in (.07,.10,.88,.91):
        if rot: a[int(f*a.shape[0]):int(f*a.shape[0])+max(1,int(.0016*k))]=np.array(g)*.85
        else: a[:,int(f*a.shape[1]):int(f*a.shape[1])+max(1,int(.0016*k))]=np.array(g)*.85
    t=TITLES[r.integers(len(TITLES))]; h=min(wide*.34,.62*long_/(len(t)*.45)); return write(a,u,v,t,(W*.5,H*.46) if rot else (W*.46,H*.5),h,f=['IMFellEnglish-Regular.ttf','Cinzel-Regular.ttf','BebasNeue-Regular.ttf','Literata-Variable.ttf'][r.integers(4)],turn=-rot if r.random()<.9 else rot,ink=g,much=.9,worn=.25,r=r)
# ---- small things. Each stands at at=(x,y,z), y the board it stands on
def mug(R,at,tint=(1.1,.95,.75),b=.30,r=.040,h=.092,yaw=0.,full=True):
    B=len(R.L); sp=S('plain',b,tint,fn=cloth,res=760,gloss=1.2,dull=.25,weave=0); R.lathe([(r*.88,h*.97),(r*.94,h),(r,h*.985),(r*1.0,h*.55),(r*.97,h*.12),(r*.80,.004),(0,.002)],(0,0,0),sp,n=26); R.lathe([(0,h*.30),(r*.86,h*.30),(r*.90,h*.97)][::-1] if 0 else [(r*.90,h*.985),(r*.88,h*.70),(r*.86,h*.25)],(0,0,0),V(sp,base=b*.6),n=26)
    R.L[-1]['P']=R.L[-1]['P'][:,::-1]
    if full: R.lathe([(0,h*.74),(r*.89,h*.742)],(0,0,0),S('plain',.02,(1.3,.8,.5),res=420,gloss=2.,dull=.2,weave=0),n=22)
    t=np.linspace(-.5,.5,9)*pi; R.tube(np.stack([r*.92+.026*np.cos(t),h*.52+.028*np.sin(t),0*t],1),[.0062]*9,sp,n=10); turn(R,B,yaw,at)
def tin(R,at,r=.045,h=.11,tint=(1.1,.6,.35),b=.16,say=None):
    def art(a,u,v,q):
        a=cloth(a,u,v,q); H=v[-1]; y=v/H; a[(np.abs(y-.14)<.02)|(np.abs(y-.86)<.02)]*=2.2
        if say: a=write(a,u,v,say,(u[-1]*.5,H*.5),H*.26,f='Lobster-Regular.ttf',ink=(.55,.45,.28),r=q)
        return a
    R.lathe([(0,h),(r*.93,h),(r*.95,h+.004),(r*1.01,h+.003),(r*1.01,h-.012)],at,V(BRASS,base=.16),n=26); R.lathe([(r,h-.010),(r,.003),(r*.97,0)],at,S('plain',b,tint,fn=art,res=1000,gloss=1.,dull=.3,weave=0),n=30,turn=pi)
def jar(R,at,r=.038,h=.10,what='brush'):
    R.lathe([(r*.9,h),(r*.98,h-.004),(r,h*.9),(r,.006),(r*.9,0)],at,S('plain',.09,(.8,1.,.85),res=520,gloss=3.,dull=.1,fn=cloth,weave=0),n=22)
    for i in range(7):
        a=R.r.uniform(0,2*pi); t=R.r.uniform(.05,.20); l=R.r.uniform(.14,.20); p=np.array(at)+[r*.45*np.cos(a),.01,r*.45*np.sin(a)]; q=p+l*np.array([t*np.cos(a),1,t*np.sin(a)]); R.tube([p,(p+q)/2,q],[.0032,.0035,.0028],V(WOOD2,base=R.r.uniform(.08,.3)),n=6)
        if what=='brush' and i%2: e=(q-p)/l; R.tube([q,q+e*.012],.0042,BRASS,n=7); R.tube([q+e*.012,q+e*.026,q+e*.040],[.0045,.0055,.001],S('plain',.05,(1.2,.9,.6),res=600),n=7)
def kettle(R,at,yaw=0.):
    B=len(R.L); E=S('plain',.055,(.55,.85,1.0),fn=cloth,res=640,gloss=2.,dull=.2,weave=0); R.lathe([(0,.168),(.010,.166),(.012,.155),(.006,.148),(.05,.142),(.056,.136),(.085,.118),(.105,.082),(.108,.050),(.098,.014),(.088,0),(0,0)],(0,0,0),E,n=32); R.tube([(.09,.055,0),(.125,.075,0),(.140,.115,0),(.158,.132,0)],[.019,.015,.011,.009],E,n=12); t=np.linspace(0,pi,13); R.tube(np.stack([.080*np.cos(t),.120+.110*np.sin(t),0*t],1),[.004]*4+[.009]*5+[.004]*4,V(WOOD,base=.05),n=10); turn(R,B,yaw,at)
def logs(R,at,n=9,yaw=0.):
    """split wood in a wire basket"""
    B=len(R.L); w,d,h=.42,.30,.26
    for y in (.02,.13,h): R.tube([(-w/2,y,-d/2),(w/2,y,-d/2),(w/2,y,d/2),(-w/2,y,d/2),(-w/2,y,-d/2)],.0045,IRON,n=6)
    for x in np.linspace(-w/2,w/2,8):
        for z in (-d/2,d/2): R.tube([(x,.02,z),(x,h,z)],.003,IRON,n=5)
    k=0
    for j,m in enumerate((4,3,3,2)):
        for i in range(m):
            z=(i-(m-1)/2)*.073; y=.055+j*.066; r=R.r.uniform(.030,.037); a=np.sort(R.r.uniform(0,2*pi,7)); a=np.linspace(0,2*pi,8)+R.r.normal(0,.12,8); rr=r*R.r.uniform(.8,1.1,8); rr[-1]=rr[0]; a[-1]=a[0]+2*pi; L=R.r.uniform(.17,.20); xs=np.linspace(-L,L,4); P=np.array([[[x+R.r.normal(0,.002)*0,y+rr[q]*np.sin(a[q]),z+rr[q]*np.cos(a[q])] for q in range(8)] for x in xs]); R.add(P,V(WOOD2,base=.055,rot=0))
            for s in (-1,1): c=np.array([s*L,y,z]); e=np.array([[c for _ in range(8)],[[s*L,y+rr[q]*np.sin(a[q]),z+rr[q]*np.cos(a[q])] for q in range(8)]]); R.add(e if s<0 else e[:,::-1],S('plain',.30,(1.25,.95,.6),res=700,fn=ringed))
    turn(R,B,yaw,at)
def ringed(a,u,v,r): return cloth(a,u,v,r)*(1+.35*np.sin(v*2*pi/.0045+1))[:,None,None]
def tripod(R,at,h=1.25,spread=.34,yaw=0.,cam=True):
    """legs, a head, and a film camera of the old kind on it"""
    B=len(R.L); M=V(BLACK,base=.03); J=V(BRASS,base=.12)
    for i in range(3):
        a=i*2*pi/3+.5; f=np.array([spread*np.sin(a),0,spread*np.cos(a)]); t=np.array([.03*np.sin(a),h,.03*np.cos(a)]); m=f+(t-f)*.45; R.tube([t,m],.0125,V(WOOD2,base=.09),n=8); R.tube([m,f],.0085,M,n=8); R.lathe([(.014,.02),(.016,.01),(.016,-.02),(.013,-.03)],tuple(m),J,n=10); R.lathe([(.012,.02),(.014,.01),(.006,0)],tuple(f),M,n=8)
    R.lathe([(.040,h+.05),(.042,h+.035),(.045,h-.005),(.030,h-.03),(.014,h-.05),(.014,h-.28),(.01,h-.29)],(0,0,0),M,n=18); R.tube([(0,h+.04,-.02),(.02,h+.02,-.12),(.03,h-.06,-.24)],[.006,.006,.009],M,n=8)
    if cam:
        L=S('plain',.026,(1.1,.95,.85),fn=cloth,edge=1.2,edge_w=.004,res=760,gloss=.5,dull=.4); y=h+.05; R.box((0,y+.075,0),(.085,.15,.20),L,r=.012,n=2); R.box((.05,y+.085,-.02),(.022,.09,.11),L,r=.008)
        for z in (.055,-.060): R.lathe([(0,.016),(.050,.016),(.055,.008),(.055,-.008),(.050,-.016),(0,-.016)],(-.0,y+.205,z),V(M,base=.04),n=26,axis='x')
        R.lathe([(0,.10),(.026,.10),(.030,.108),(.034,.10),(.034,.06),(.028,.05),(.028,0)],(0,y+.085,.10),J,n=22,axis='z'); R.lathe([(0,.098),(.026,.0985)],(0,y+.085,.10),S('plain',.02,(.7,.9,1.4),res=500,gloss=6.,dull=.05,weave=0),n=20,axis='z'); R.tube([(.05,y+.12,-.03),(.08,y+.12,-.03),(.08,y+.08,-.03)],.004,J,n=7)
    turn(R,B,yaw,at)
def coil(R,at,r=.11,n=5,th=.0042,tint=(1,.9,.85),b=.02,tail=None):
    t=np.linspace(0,n*2*pi,n*26); rr=r*(1+.07*np.sin(t*.37+1)+.03*np.sin(t*1.7)); P=np.stack([at[0]+rr*np.cos(t),at[1]+th+np.abs(np.sin(t*1.13))*th*1.6,at[2]+rr*np.sin(t)*.9],1)
    if tail is not None:
        a=P[-1]; b_=np.array(tail,float); k=np.linspace(0,1,16)[1:,None]; P=np.concatenate([P,a+(b_-a)*k+np.concatenate([.05*np.sin(k*7),0*k,.05*np.sin(k*5+.6)],1)*np.sin(k*pi)])
    R.tube(P,th,S('plain',b,tint,res=300,edge=0,weave=0),n=6)
def tapes(R,at,n=3,r=.055):
    y=at[1]
    for i in range(n): x,z=at[0]+R.r.normal(0,.004),at[2]+R.r.normal(0,.004); h=.024; R.lathe([(r*.68,h),(r*.98,h),(r,h-.002),(r,.002),(r*.98,0)],(x,y,z),[S('plain',.30,(1.2,.86,.42),res=500,gloss=.8,dull=.3,weave=0),S('plain',.55,(1.05,.97,.84),res=500,gloss=.4,weave=0),S('plain',.05,(1,.9,.8),res=500,weave=0)][i%3],n=26); R.lathe([(r*.68,0),(r*.68,h)],(x,y,z),V(CARD,base=.3),n=22); y+=h+.0005
def reel(R,at,r=.13,axis='z',yaw=0.,lean=0.,b=.10):
    """a film reel in tin, holes through its sides"""
    B=len(R.L)
    for s in (-1,1):
        for k in range(5):
            a=np.linspace(k*2*pi/5+.14,(k+1)*2*pi/5-.14,7)
        R.lathe([(r*.86,s*.008+.0012),(r,s*.008+.001),(r,s*.008-.001),(r*.86,s*.008-.0012)],(0,0,0),V(BRASS,base=b,tint=np.array([1.,.95,.88],'f')),n=34,axis='z'); R.lathe([(0,s*.008+.0012),(r*.30,s*.008+.0012),(r*.30,s*.008-.0012),(0,s*.008-.0012)],(0,0,0),V(BRASS,base=b,tint=np.array([1.,.95,.88],'f')),n=20,axis='z')
        for k in range(5): a=k*2*pi/5; R.box((r*.58*np.sin(a),r*.58*np.cos(a),s*.008),(r*.16,r*.60,.0022),V(BRASS,base=b,tint=np.array([1.,.95,.88],'f')),r=.0006,tilt=(0,-a))
    R.lathe([(r*.74,-.007),(r*.75,-.006),(r*.75,.006),(r*.74,.007)],(0,0,0),S('plain',.022,(1.1,.9,.8),res=700,gloss=2.,dull=.3,fn=lambda a,u,v,q:a*(1+.5*np.sin(v*2*pi/.0012))[:,None,None],weave=0),n=34,axis='z')
    for s in (-1,1): R.lathe([(r*.28,s*.0062),(r*.745,s*.0062)][::s],(0,0,0),S('plain',.018,(1.1,.9,.8),res=520,fn=lambda a,u,v,q:a*(1+.6*np.sin(v*2*pi/.0016))[:,None,None],weave=0),n=30,axis='z')
    for q in R.L[B:]: P=q['P']; c,s_=np.cos(lean),np.sin(lean); q['P']=np.stack([P[...,0],P[...,1]*c-P[...,2]*s_+r*c,P[...,1]*s_+P[...,2]*c],2)
    turn(R,B,yaw,at)
def dish(R,at,yaw,r=.225,nod=-.12):
    """a photographer's light: a bowl of spun metal, white inside, a shield before the bulb"""
    B=len(R.L); M=S('plain',.17,(1.05,.97,.86),res=560,gloss=3.,dull=.35,fn=lambda a,u,v,q:a*(1+.16*np.sin(v*2*pi/.0021)+.10*np.sin(v*2*pi/.013))[:,None,None],weave=0); W_=S('plain',.62,(1.05,.97,.84),res=420,weave=0); pr=[(r*(1-(1-t)**2.0)**.5,-.155*(1-t)) for t in np.linspace(.0,1,12)]; pr[0]=(.045,-.155)
    R.lathe([(p[0]+.0015,p[1]) for p in pr[::-1]],(0,0,0),M,n=40,axis='z'); R.lathe([(p[0]-.0015,p[1]+.002) for p in pr],(0,0,0),W_,n=40,axis='z')
    a=np.linspace(0,2*pi,49); R.tube(np.stack([r*np.cos(a),r*np.sin(a),0*a],1),.0045,M,n=8); R.lathe([(0,-.035),(.055,-.037),(.060,-.040),(.056,-.043),(0,-.041)],(0,0,0),V(M,base=.3),n=26,axis='z'); [R.tube([(.055*np.sin(q),.055*np.cos(q),-.04),(.10*np.sin(q),.10*np.cos(q),-.115)],.002,M,n=5) for q in (0,2.1,4.2)]
    R.lathe([(.0,-.27),(.040,-.268),(.046,-.26),(.046,-.165),(.050,-.155)],(0,0,0),BLACK,n=24,axis='z'); [R.lathe([(.047,z+.004),(.050,z+.002),(.050,z-.002),(.047,z-.004)],(0,0,0),BLACK,n=24,axis='z') for z in (-.20,-.215,-.23,-.245)]; R.box((0,-.065,-.21),(.030,.05,.03),BLACK,r=.005); R.tube([(0,0,-.268),(.0,-.02,-.31),(.01,-.20,-.33),(.03,-.55,-.20)],.0035,BLACK,n=6)
    c,s=np.cos(nod),np.sin(nod)
    for q in R.L[B:]: P=q['P']; q['P']=np.stack([P[...,0],P[...,1]*c-P[...,2]*s,P[...,1]*s+P[...,2]*c],2)
    turn(R,B,yaw,at)
def dried(R,at,n=26,l=.34,face=(0,0,1)):
    """a bunch of dried stalks hung head down from a nail"""
    x,y,z=at; f=np.array(face,float); R.tube([(x,y+.03,z),(x,y,z)],.0012,S('plain',.3,(1.1,.9,.6),res=200,weave=0),n=4)
    for i in range(n):
        q=R.r.normal(0,.28); k=l*R.r.uniform(.7,1.05); o=R.r.uniform(.2,1); p=np.array([x,y,z])+f*.012; e=p+np.array([np.sin(q)*k*(abs(f[2])+.25),-k*np.cos(q),np.sin(q)*k*(abs(f[0])+.1)])+f*.05*o; m=(p+e)/2+f*.012; R.tube([p+[0,.07,0],p,m,e],.0013,S('plain',.13,(1.2,1.0,.5),res=160,weave=0),n=4)
        for j in range(7): t=R.r.uniform(.62,1.02); c=p+(e-p)*t; leaf(R,c,(R.r.normal(0,1),-.7,R.r.normal(0,1)),R.r.uniform(.018,.032),.014,droop=.3,fold=.3,kind='long')
def slippers(R,at,yaw=0.):
    for s in (-1,1):
        B=len(R.L); n,m=14,11; t=np.linspace(0,1,n); wd=.043*(1-.25*np.abs(t-.35)*1.4)*np.sqrt(np.clip(1-((t-.5)/.5)**8,0.02,1)); P=np.array([[[wd[i]*np.cos(a),.006+(.055*np.sin(a))*np.clip((t[i]-.42)/.22,0,1)**.6*(1-.55*np.clip((t[i]-.6)/.4,0,1)),-.13+.26*t[i]] for a in np.linspace(0,pi,m)] for i in range(5,n)]); R.sheet(P[:,::-1],S('throw',.14,(1.2,.9,.7),crop=(.1,.1,.5,.3),res=900),.004); o=np.linspace(0,2*pi,25); R.add(np.stack([np.stack([0*o,0*o+.013,0*o],1),np.stack([.040*np.cos(o),0*o+.013,.13*np.sin(o)],1)]),S('plain',.20,(1.15,.9,.65),fn=cloth,res=600,weave=2)); R.add(np.stack([np.stack([.040*np.cos(o),0*o+.013,.13*np.sin(o)],1),np.stack([.041*np.cos(o),0*o,.131*np.sin(o)],1)]),S('plain',.05,(1.1,.9,.7),res=400)); turn(R,B,yaw+s*.10,(at[0]+s*.055*np.cos(yaw),at[1],at[2]-s*.055*np.sin(yaw)))
def wireless(R,at,yaw=0.):
    """an old table radio"""
    B=len(R.L); R.box((0,.085,0),(.27,.17,.13),V(WOOD2,base=.09,rot=1,res=800),r=.018,n=3); R.flat((-.115,.150,.0665),(.145,0,0),(0,-.12,0),S('plain',.17,(1.25,.95,.55),fn=lambda a,u,v,r:a*(.75+.35*np.sin(u*2*pi/.0028)[None]*np.sin(v*2*pi/.0028)[:,None])[...,None],res=1100,weave=2))
    def dial(a,u,v,r): return write(write(a,u,v,'88  92  96  100  104  108',(u[-1]*.5,.013),.0062,f='Inter-Variable.ttf',ink=(.09,.04,.02),worn=0),u,v,'54  60  70  90  120  160',(u[-1]*.5,.030),.0062,f='Inter-Variable.ttf',ink=(.09,.04,.02),worn=0)
    R.flat((.040,.145,.0668),(.078,0,0),(0,-.045,0),S('plain',.62,(1.2,.95,.55),fn=dial,res=2200,weave=0)); [R.lathe([(0,.018),(.014,.018),(.016,.012),(.016,0)],(x,.055,.066),BRASS,n=18,axis='z') for x in (.057,.100)]; turn(R,B,yaw,at)
def cushion(R,at,size=(.42,.14,.42),yaw=0.,tilt=(0,0),sp=None):
    w,h,d=size; B=len(R.L); n=17; g=np.linspace(-1,1,n); X,Z=np.meshgrid(g,g); e=(1-X**4)*(1-Z**4); y=h/2*np.maximum(e,0)**.55+.004*np.sin(X*7+Z*4)*e; k=1-.07*(np.abs(X*Z))**0*(1-np.abs(X*Z))*((np.abs(X)>.98)|(np.abs(Z)>.98)); Xp,Zp=X*w/2*k,Z*d/2*k; s_=sp or S('kilim',.15,(1.1,1.,.88),crop=(.3,.1,.62,.5),res=1000); R.add(np.stack([Xp,y,Zp],2),s_); R.add(np.stack([Xp,-y,Zp],2)[:,::-1],s_); ct,st=np.cos(tilt[0]),np.sin(tilt[0])
    for q in R.L[B:]: P=q['P']; q['P']=np.stack([P[...,0],P[...,1]*ct-P[...,2]*st,P[...,1]*st+P[...,2]*ct],2)
    turn(R,B,yaw,at)
