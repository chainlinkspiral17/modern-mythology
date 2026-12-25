"""sam_kwik_stop.py — the Kwik Stop: the palms in its windows become the plan's own live oaks, a dark broad row behind the lot; plus the plate on the
door mat, the 8 on the red sign and the bare rods under the ceiling. Made against angles 1, 5 and 9 (v000, v004, v008), the ones at hand.
Angles 11 and 12 (v010, v011), painted on the set built again: the hanging banner for the cash machine had come out as a second name sign. It is blank again, as the set has it."""
from touch import *
OF={0:'76889c28de582a799bbd8a5c6f495ed2',4:'49cd9f75d1fbcda8e92fa0dfb638f337',8:'46d2db9145dae450c91e92dbe06eba68',
    10:'8fa07e960240c9bb3183271bd1f2dafa',11:'89a0d5229a9719728fc3fbca8f2eff31'}

def noise(shape,seed,sig):
    n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,shape).astype(np.float32),(0,0),sig); return n/n.std()
_oaks={}
def liveoak(seed):
    """a broad oak against the light: shade 0..1 (clumps lit from above, sun coming through) and alpha, large"""
    if seed not in _oaks:
        _,a=fulloak(sx=.86+.05*(seed%3),sy=.8+.05*(seed%2),seed=seed,amp=7); h,w=a.shape; Y=np.arange(h)[:,None]/h
        n=noise((h,w),seed+7,24)+.45*noise((h,w),seed+6,11); up=n-np.roll(n,-13,0); up/=up.std(); f=.6*noise((h,w),seed+8,5.)+.8*noise((h,w),seed+5,2.6)         # clumps: bright on top, dark beneath
        s=np.clip(.36+.17*up+.17*f+.42*(.40-Y),0,1); hole=np.clip((.6*noise((h,w),seed+9,5.)+noise((h,w),seed+10,14)-1.7)*2.2,0,1)*(Y<.6)
        _oaks[seed]=(s.astype(np.float32),(a*(1-.75*hole)).astype(np.float32))
    return _oaks[seed]
def stand(p,x,y,w,h,dark,light,seed=2,flip=False,blur=.6,alpha=1.,low=None,gr=1.3,sharp=.9):
    """an oak with its box at x,y,w,h; low = (BGR, height share) warms the foot of it with the haze over the lot"""
    s,a=liveoak(seed); W,H=int(w),int(h); s=cv2.resize(s*a,(W,H),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); s=s/np.maximum(a,1e-3)
    if sharp: s,a=sharpen(s,a,sharp,1.3,1.+.5*sharp); s=np.clip(s,0,1)
    c=np.array(dark,np.float32)*(1-s[...,None])+np.array(light,np.float32)*s[...,None]
    if low is not None:
        t=np.clip((np.arange(H)/H-low[1])/(1-low[1]),0,1)[:,None,None]; c=c*(1-t)+np.array(low[0],np.float32)*t
    c=c+noise((H,W),seed+3,.7)[...,None]*gr
    p.place(c.astype(np.float32),a.astype(np.float32),int(x),int(y),W,H,blur=blur,flip=flip,alpha=alpha)
def glass(p,*polys):
    """only what lies inside the panes may change"""
    g=np.zeros(p.keep.shape,bool)
    for q in polys: g|=poly(p.o,q)
    p.keep=~g; return g

def rod(p,x0,y0,x1,y1,*bands):
    """take a rod off the ceiling: box, then (down to row, dx, dy) with each donor along the ceiling lines that run behind it there"""
    top=y0; parts=[]; m=rect(p.o,x0,y0,x1,y1)
    for y,dx,dy in bands: parts.append((rect(p.o,x0,top,x1,min(y,y1)),dx,dy)); top=y
    p.fill(parts,bad=m)

def floor_of(at,x0,z0,x1,z1,S,W=2048,H=1152):
    """the floor as the camera at (x, height, z, pitch, turn, view) sees it: plan (S px a metre, corner x0,z0) to picture"""
    x,y,z,b,t,v=at; f=H/2/np.tan(np.radians(v)/2)
    R=np.array([[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]])@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])
    q=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]; d=[R.T@np.array([a-x,-y,c-z]) for a,c in q]
    return cv2.getPerspectiveTransform(np.float32([((a-x0)*S,(c-z0)*S) for a,c in q]),np.float32([(W/2+f*e[0]/-e[2],H/2-f*e[1]/-e[2]) for e in d]))
def quilt(tex,ok,h,w,B=40,ov=14,seed=1,pick=6):
    """texture synthesis: blocks of tex (only where ok) sewn together along the least visible seam"""
    r=np.random.default_rng(seed); st=B-ov; nh,nw=(h-1)//st+1,(w-1)//st+1; out=np.zeros((nh*st+ov,nw*st+ov,tex.shape[2]),np.float32); done=np.zeros(out.shape[:2],np.float32)
    good=cv2.erode(ok.astype(np.uint8),np.ones((B,B),np.uint8),anchor=(0,0),borderValue=0)[:tex.shape[0]-B+1,:tex.shape[1]-B+1]>0
    for i in range(nh):
        for j in range(nw):
            y,x=i*st,j*st; o=out[y:y+B,x:x+B].copy(); m=done[y:y+B,x:x+B].copy()
            if m.any(): e=cv2.matchTemplate(tex,o,cv2.TM_SQDIFF,mask=np.repeat(m[...,None],tex.shape[2],2))
            else: e=r.random(good.shape).astype(np.float32)
            e=np.where(good,e,np.inf).ravel(); k=np.argpartition(e,pick)[:pick]; k=k[r.integers(pick)]; sy,sx=divmod(int(k),good.shape[1]); b=tex[sy:sy+B,sx:sx+B]
            M=np.ones((B,B),np.float32)
            for ax in(0,1):                                                                   # the seam: a least-cost path through the overlap
                if (i if ax else j)==0: continue
                c=((o-b)**2).sum(2); c=(c.T if ax else c)[:,:ov]; C=c.copy()
                for q in range(1,B):
                    pr=np.pad(C[q-1],1,constant_values=np.inf); C[q]+=np.minimum(np.minimum(pr[:-2],pr[1:-1]),pr[2:])
                t=int(np.argmin(C[-1])); cut=np.zeros((B,B),np.float32)
                for q in range(B-1,-1,-1):
                    cut[q,t:]=1
                    if q: lo=max(0,t-1); t=lo+int(np.argmin(C[q-1,lo:t+2]))
                M*=(cut.T if ax else cut)
            M=cv2.GaussianBlur(M,(0,0),.8)*1.; M=np.where(m>0,M,1.)[...,None]
            out[y:y+B,x:x+B]=o*(1-M)+b*M; done[y:y+B,x:x+B]=1
    return out[:h,:w]

def STAND(o):
    """angle 9: the stand of small boxes by the lens, in front of the mats"""
    return poly(o,[(330,745),(405,733),(412,735),(415,742),(416,752),(421,764),(424,778),(431,779),(453,769),(464,769),(469,776),(474,800),(482,840),(490,872),(498,908),(508,950),(520,1000),(330,1000)])
def PLATE(o):
    """angle 9: the white plate with the tray that lies in it"""
    return poly(o,[(416,744),(428,728),(431,718),(443,716),(449,709),(454,714),(460,717),(480,727),(503,740),(513,754),(560,772),(604,764),(608,776),(612,790),(616,798),(618,811),(632,838),(668,858),(686,861),(704,869),(704,878),(690,884),(512,956),(500,960),(415,800)])&~STAND(o)
def MESS(o):
    """angle 9: all that is no bare mat there"""
    return dil(PLATE(o)|STAND(o),4)|poly(o,[(570,560),(690,560),(700,600),(704,690),(706,790),(686,800),(686,868),(652,868),(650,812),(624,812),(600,790),(584,680)])|poly(o,[(395,560),(500,560),(502,692),(395,716)])

def v000(p):
    o=p.o; k=p.keep.copy()
    # the end window
    m=rect(o,417,481,433,487); p.fill([(m,18,0)],bad=m)
    glass(p,[(379,484),(487,486),(487,584),(379,584)])
    pole=line(o,[(468,500),(470,522),(472,552)],3)|line(o,[(463,507),(473,507)],4)|line(o,[(462,520),(477,521)],4)
    t=tile(o,382,488,402,514,4)
    palms=poly(o,[(400,484),(452,484),(452,522),(447,534),(434,539),(434,546),(379,546),(379,512),(400,508)])
    low=rect(o,379,546,420,560)|rect(o,418,540,434,584)|rect(o,392,556,402,584)
    p.fill([(palms,0,0,t)],block=rect(o,434,519,460,548)|rect(o,378,546,460,548)|low,bad=palms|low); p.fill([(low&~palms,15,0)],block=rect(o,378,530,460,546),bad=low|palms)
    p.keep|=pole
    stand(p,473,527,50,42,(178,189,196),(214,225,231),5,blur=.7)
    stand(p,350,522,68,62,(158,170,180),(203,217,226),3,True)
    stand(p,378,509,97,73,(145,161,172),(196,214,225),2,low=((160,174,190),.7))
    # the glass doors at the left
    glass(p,[(114,488),(168,492),(170,588),(114,586)],[(218,482),(240,486),(240,600),(218,600)])
    t=tile(o,116,490,140,508,3); a=poly(o,[(130,509),(157,509),(157,526),(152,552),(131,552)])
    p.fill([(a,0,0,t)],block=rect(o,131,545,160,553)|rect(o,154,526,160,553),bad=a)
    b=rect(o,217,504,232,542)|rect(o,228,525,241,548); p.fill([(b,0,0,t)],block=rect(o,217,540,242,549),bad=b)
    stand(p,122,518,49,44,(170,182,192),(203,215,222),3,blur=.7); stand(p,204,515,46,42,(172,183,191),(204,215,221),5,blur=.7)
    # bare rods that hold no sign
    p.keep=k
    X=np.arange(o.shape[1])[None,:]; Y=np.arange(o.shape[0])[:,None]; edge=X<625.5-Y*.0155                    # the ceiling rail's right edge
    r=(X>610.5+Y*.031)&(X<628)&(Y<227)
    p.fill([(r&~edge,13,2)],block=edge,bad=r); p.fill([(r&edge,0,0)],block=~edge&~r,bad=r); p.im+=(r&edge)[...,None]*grain(o.shape,1.6)
    p.wire([(625,0),(621.8,226)],(52,56,62),1.1,.55)
    rod(p,675,76,692,230,(94,17,4),(230,17,2))
    c=rect(o,910,116,926,256); q=poly(o,[(909,197),(927,175),(927,188),(909,207)])&c; up=c&~q&(Y<197-(X-909)*1.22); a=up&(Y>=146)
    p.fill([(up&~a,15,2),(a,-16,-3),(c&~q&~up,15,2),(q,15,-18)],bad=c)
    rod(p,1268,180,1283,297,(264,14,2),(297,14,-5))
    rod(p,1415,204,1430,314,(243,14,-6),(282,14,2),(314,14,-4))
    rod(p,643,362,652,424,(415,-9,1),(424,-9,0)); rod(p,940,318,950,359,(359,10,-5)); rod(p,982,388,991,435,(402,9,-4),(435,9,0)); rod(p,1004,388,1013,436,(395,9,-4),(436,9,0))

def v004(p):
    o=p.o; X=np.arange(o.shape[1])[None,:]; Y=np.arange(o.shape[0])[:,None]
    # the glass door at the far end
    g=glass(p,[(442,467),(541,467),(541,552),(472,552),(472,535),(450,535),(442,541)],[(466,530),(498,530),(498,588),(480,588),(472,576),(472,545)])
    t=tile(o,443,468,464,494,3)
    a=poly(o,[(464,467),(541,467),(541,508),(533,512),(531,517),(525,519),(508,520),(501,520),(486,520),(478,508),(464,500)])
    p.fill([(a,0,0,t)],block=rect(o,442,517,542,552),bad=a)
    b=rect(o,488,517,500,588); c=rect(o,524,516,533,541)
    p.fill([(b&(Y>=552),-7,0),(b&(Y<552),11,0),(c,-9,0)],block=rect(o,440,460,545,518),bad=b|c|rect(o,509,500,520,556))
    stand(p,508,500,48,44,(150,172,192),(190,214,230),5,blur=.7)
    stand(p,448,487,86,80,(108,131,157),(168,196,218),2,low=((128,148,176),.72))
    # the red sign is plain: the 8 goes
    p.keep[:]=False; e=poly(o,[(1148,-5),(1204,-5),(1206,60),(1198,72),(1184,72),(1160,64),(1146,46),(1146,24)])
    n=e&(o[...,1]>o[...,2]*.62); n=ero(dil(n,13),9)&e
    p.fill([(n,0,0,tile(o,1130,72,1170,100,4))],bad=n)

def v008(p):
    o=p.o; X=np.arange(o.shape[1])[None,:]; Y=np.arange(o.shape[0])[:,None]
    # the end window: the same oaks, pole and all, as angle 1 sees through it
    p.fill([(rect(o,429,289,449,297),-20,1)],bad=rect(o,429,289,449,297))
    glass(p,[(386,295),(491,291),(500,351),(397,359)]); p.keep|=(lum(o)<112)
    t=tile(o,395,298,413,318,3); a=poly(o,[(386,290),(461,290),(461,326),(457,338),(386,346),(386,316),(408,316)])
    pole=line(o,[(475,306),(478,323),(485,354)],2)|line(o,[(471,312),(480,310)],2)|line(o,[(473,324),(484,323)],2)
    p.fill([(a,0,0,t)],block=rect(o,380,336,505,362),bad=a)
    p.keep|=pole
    stand(p,482,331,44,36,(148,164,180),(194,212,226),5,blur=.7)
    stand(p,364,315,64,47,(142,160,178),(194,214,228),3,True)
    stand(p,388,308,86,56,(124,143,163),(182,204,221),2,low=((140,158,176),.7))
    # the second window past the shelves
    p.keep[:]=False; m=rect(o,854,257,868,264); p.fill([(m,14,0)],bad=m)
    glass(p,[(836,262),(885,262),(886,315),(844,308),(844,290),(838,286)]); p.keep|=lum(o)<112
    a=rect(o,845,263,883,301); p.fill([(a,0,0,t)],block=rect(o,830,300,900,320)|(X>882)|(lum(o)<190)&~a,bad=a)
    stand(p,862,285,36,34,(152,172,192),(200,220,235),5,blur=.7); stand(p,836,277,43,39,(128,148,170),(186,208,226),3,low=((142,162,184),.7))
    # the white plate and the fallen tray over the door mats: the two mats go on underneath, worked on in plan view
    p.keep[:]=False; S=260; x0,z0,x1,z1=-1.1,-2.,1.7,.1; G=floor_of((5.2,2.9,-.6,-.38,.95,68),x0,z0,x1,z1,S); w,h=int((x1-x0)*S),int((z1-z0)*S)
    R=cv2.warpPerspective(p.im,np.linalg.inv(G),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    U=np.arange(w)[None,:]/S+x0; V=np.arange(h)[:,None]/S+z0; joint=.47-.157*(V+1.7)
    clean=cv2.warpPerspective((~MESS(o)).astype(np.uint8),np.linalg.inv(G),(w,h),flags=cv2.INTER_NEAREST)>0
    up=(U>-1.0)&(U<joint-.03); lo=(U>joint+.04)&(U<1.515)
    M=np.zeros_like(R); D=smooth(R,clean,2.6*S/100)[0]; fine=R-D; amp=np.sqrt(np.maximum(smooth((fine**2).mean(2,keepdims=True)*np.ones(3,np.float32),clean,9)[0][...,:1],1)); tex=(fine/amp).astype(np.float32)
    for zone,seed,B,k,pc,pk in((up,3,44,.95,70,6),(lo,12,30,1.05,45,40)):
        ok=ero(clean&zone&(V>-1.71)&(V<-.1),2); dark=ok&(lum(D)<np.percentile(lum(D)[ok],pc)); ok=ero(dil(ero(dark,1),4),3)&ok; q=quilt(tex,ok,h,w,B,B//3,seed,pk)
        c=np.median(D[dark],0)*(1. if seed==3 else .84); far=np.clip((V+1.)/1.,0,1)[...,None]; base=c*(1.02+.10*far)+noise((h,w),seed+20,42)[...,None]*1.6
        M=np.where((zone|(U>=joint if seed>3 else U<joint))[...,None],base+np.clip(q,-3,1.9 if seed>3 else 3)*np.median(amp[dark])*k,M)      # rims and joint: plain dark rubber, below
    n=noise((h,w),31,1.5)[...,None]; ramp=lambda t: np.clip(t/.022+.5,0,1); rim=np.maximum(ramp(U-1.515),ramp(U-joint+.03)*ramp(joint+.04-U))[...,None]; M=M*(1-rim)+(np.array((30,25,22),np.float32)+3*n)*rim
    M+=np.array((26,30,33),np.float32)*(np.exp(-((U-1.522)/.007)**2)+.7*np.exp(-((U-joint-.045)/.007)**2))[...,None]*(.75+.25*n)
    up1=lambda m: cv2.warpPerspective(m.astype(np.float32),G,(o.shape[1],o.shape[0]),flags=cv2.INTER_LINEAR)
    L=cv2.warpPerspective(M,G,(o.shape[1],o.shape[0]),flags=cv2.INTER_CUBIC); mat=up1(np.clip((1.555-U)/.012+.5,0,1)*np.ones_like(V)); pl=PLATE(o)
    a=cv2.GaussianBlur((pl|STAND(o)|(mat<.5)&dil(pl,6)).astype(np.float32),(0,0),.8)*(1-cv2.GaussianBlur(STAND(o).astype(np.float32),(0,0),1.1))
    fl=dil(pl,2)&(mat<.97)&~STAND(o)&(X>480); p.fill([(fl,7,18)],block=(mat>=.97)|STAND(o),bad=dil(pl,2)|STAND(o))
    p.put(L+grain(o.shape,1.2),a*mat*(dil(pl,2)))
    # the rack's foot: a round iron plate on the mat
    t=np.linspace(0,2*np.pi,60); at=lambda r,lift=0: cv2.perspectiveTransform(np.float32([[((1.385+r*np.cos(k)-x0)*S,(-1.15+r*np.sin(k)-z0)*S) for k in t]]),G)[0]-np.float32([0,lift])
    def disc(q,blur):
        m=np.zeros((o.shape[0]*4,o.shape[1]*4),np.uint8) if 0 else np.zeros((160*4,200*4),np.uint8); cv2.fillPoly(m,[np.round((q-np.float32([570,790]))*4).astype(np.int32)],255)
        a=np.zeros(o.shape[:2],np.float32); a[790:950,570:770]=cv2.resize(m,(200,160),interpolation=cv2.INTER_AREA)/255.; return cv2.GaussianBlur(a,(0,0),blur)
    pole=poly(o,[(660,790),(669,790),(677,858),(676,862),(671,863),(668,860)]); p.keep=pole; flat=lambda c: np.ones_like(p.im)*np.array(c,np.float32)
    p.put(flat((22,18,16)),.55*disc(at(.145)+np.float32([-3,3]),3)); p.put(flat((48,44,42)),disc(at(.108),.5)); g=np.clip((X-640)/60.,0,1)[...,None]
    p.put(np.array((92,86,84),np.float32)*(1.12-.35*g)+grain(o.shape,2.2),disc(at(.105,3),.5)); p.keep[:]=False; p.put(flat((40,36,35)),.5*disc(at(.045,3)+np.float32([0,1]),1.2)*(~pole))

def blank(p,plate,grow=3):
    """the red letters off a cream plate: its own paint carried on under them, with its light and its grain"""
    o=p.o; q=poly(o,plate); red=(o[...,2]-o[...,1]>34)&q; m=dil(red,grow)&q; ok=q&~dil(red,grow+1); base,W=smooth(o,ok,9); wide,_=smooth(o,ok,26); k=np.clip(W*4,0,1)[...,None]
    fine=o-smooth(o,ok,3)[0]; s=float(np.clip(fine[ok],-9,9).std()); new=base*k+wide*(1-k)+.8*s*noise(ok.shape,11,1.1)[...,None]+.9*noise(ok.shape,12,14.)[...,None]
    p.put(new.astype(np.float32),cv2.GaussianBlur(m.astype(np.float32),(0,0),.9))
def v010(p): blank(p,[(964,121),(1254,142),(1253,207),(964,199)])
def v011(p): blank(p,[(749,381),(960,398),(960,435),(749,424)],2)
