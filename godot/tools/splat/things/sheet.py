"""sheet.py: the one sheet everything in kit.py wears (draft 1, 2026-12-30): spines with their lettering, wood, cloth, glaze, a leaf, small pictures. Where one of Andy's paintings
shows the stuff flat and large (a shelf's board, a leaf, flowered linen, a photograph), its brushwork is taken from there with the light divided out; the rest is drawn.
  python3 sheet.py PAINTINGS OUT.png        CELL: name -> its corner and far corner, in shares of the sheet"""
import numpy as np
N=2048; CELL={}
for i in range(64): CELL['spine%d'%i]=((i%32)*64+1.5,(i//32)*384+1.5,(i%32+1)*64-1.5,(i//32+1)*384-1.5)
for i,n in enumerate(('wood','white','cloth','glaze','clay','bark','pages','metal')): CELL[n]=(i*256+3,768+3,(i+1)*256-3,1280-3)
for i,n in enumerate(('linen','leaf','knit','quilt')): CELL[n]=(i*256+3,1280+3,(i+1)*256-3,1536-3)
for i,n in enumerate(('pic0','pic1','pic2','pic3')): CELL[n]=(i*256+3,1536+3,(i+1)*256-3,1792-3)
for i,n in enumerate(('delft','label0','label1','label2','tote','ivy','plain','soil')): CELL[n]=(i*256+3,1792+3,(i+1)*256-3,2048-3)
CELL['bedlinen']=(1024+3,1536+3,2048-3,1792-3)      # two metres and a half of flowered sheet, sixty centimetres deep
CELL['cover0']=(1024+3,1280+3,1280-3,1536-3); CELL['cover1']=(1280+3,1280+3,1536-3,1536-3); CELL['cover2']=(1536+3,1280+3,1792-3,1536-3); CELL['cover3']=(1792+3,1280+3,2048-3,1536-3)
CELL={k:tuple(q/N for q in v) for k,v in CELL.items()}
# what the spines look like, (cloth, lettering, how it is laid out): read off the shelves in his paintings: navy, teal, wine, ochre, bone, plum, moss, brick, slate
SPINES=[]; _r=np.random.default_rng(11)
_C=['1f2f4a','24505a','5a1f2c','a8762c','c9bda0','43264a','3c4a2a','8a3f28','37424e','2d6470','7a2f3a','b98a3a','ddd2b8','56345c','20303a','96502e','6c7f86','18202e','a34a30','4a6a5c']; _I=['d9c27a','e6dcc2','c9a24a','1c1a20','e8e0cc','b9c7c9','d98a4a','2a1c18']
for i in range(64): c=_C[int(_r.integers(len(_C)))]; dark=int(c[2:4],16)<140; SPINES.append((c,_I[int(_r.choice([0,1,2,4,5,6]))] if dark else _I[int(_r.choice([3,7]))],int(_r.integers(6))))
TITLES='SIGNAL FIRES|The Long Quiet|NIGHT SKY ATLAS|Hollow Ground|MOONS|Bright Water|THE BONE GARDEN|Low Tide|ORBIT|Paper Wolves|A FIELD GUIDE TO GHOSTS|Static|THE SLOW COMET|Sister Rust|SALT|Undertow|COLD FRONT|Lantern Street|WITCH WEATHER|The Ninth Door|ECLIPSE|Ash & Honey|DEAD RECKONING|Vesper|THE GLASS COUNTY|Small Hours|RADIO SILENCE|Mothlight|TEXAS BIRDS|Red Shift|THE KEEPERS|Good Bones|BLACK DOG|Marrow|TIDEWRACK|Nocturne|THE LAST ORCHARD|Foxglove|HARD WATER|Echo Lake|SEVEN SISTERS|Dust|IRON MOTH|Gravity|THE OTHER HOUSE|Coyote Hour|WAXWING|Penumbra|LOST ROADS|Heliotrope|NEW MOON|Backwater|THE QUIET CAR|Satellites|OLD GODS|Birdsong|WEST OF HERE|Chalk|PERSEIDS|Thistle|NO SIGNAL|Lullaby|STARLING|Fever Dream'.split('|')

def make(paint,out,extra=None):
    import cv2; from scipy.ndimage import gaussian_filter; from PIL import Image,ImageDraw,ImageFont
    import os; FD=os.environ.get('FONTS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','resources','fonts'); r=np.random.default_rng(3); S=np.full((N,N,3),128,np.uint8)
    put=lambda n,a: S.__setitem__((slice(*(int(round(q*N)) for q in (CELL[n][1],CELL[n][3]))),slice(*(int(round(q*N)) for q in (CELL[n][0],CELL[n][2])))),cv2.resize(np.clip(a,0,255).astype(np.uint8),(int(round(CELL[n][2]*N))-int(round(CELL[n][0]*N)),int(round(CELL[n][3]*N))-int(round(CELL[n][1]*N))),interpolation=cv2.INTER_AREA))
    def noise(h,w,sx,sy): a=r.standard_normal((h,w)).astype(np.float32); a=gaussian_filter(a,(sy,sx),mode='wrap'); return a/a.std()
    strokes=lambda h,w,a=1.: .5*noise(h,w,2.2*a,14*a)+.5*noise(h,w,1.,5.)+.5*noise(h,w,9,40)
    hx=lambda s: np.array([int(s[i:i+2],16) for i in (0,2,4)],float)
    ph=lambda k: cv2.imread('%s/v%03d.png'%(paint,k))[...,::-1].astype(np.float32)
    def flat(a,s=18): g=cv2.GaussianBlur(a.mean(2),(0,0),s,borderType=cv2.BORDER_REFLECT); return a/g[...,None]                 # his brush, without his light
    def tile(a,h,w):                                      # grown to a cell by laying it again, turned over, its joins grown together
        while a.shape[0]<h: a=np.concatenate([a,a[::-1]],0)
        while a.shape[1]<w: a=np.concatenate([a,a[:,::-1]],1)
        return a[:h,:w]
    # wood: the bookcase's own lower board, its grain along the length of the cell
    def quad(k,q,w,h,s_=40): return flat(cv2.warpPerspective(ph(k),cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),s_)
    w=quad(8,[[1662,750],[1788,759],[1786,786],[1662,776]],512,112,30); w=np.rot90(tile(w,256,512),1); w=np.maximum(w,0)/w.mean((0,1)); w=w.mean(2,keepdims=True)*.55+w*.45; put('wood',150*w**1.2*(1+.06*strokes(*w.shape[:2]))[...,None])
    a=218*(1+.035*strokes(512,256))[...,None]*np.ones(3); chip=(noise(512,256,1.6,4)+.8*noise(512,256,.8,1.5)>3.3); a[chip]=(118,98,84); e=cv2.dilate(chip.astype(np.uint8),np.ones((3,3)))>0; a[e&~chip]*=.86; put('white',a)
    c=(noise(512,256,.7,.7)*.05+noise(512,256,6,6)*.05+1)*190; c*=1+.03*np.sin(np.arange(256)*np.pi/2)[None]; put('cloth',c[...,None]*np.ones(3))
    g=205*(1+.03*noise(512,256,14,14)+.02*noise(512,256,1.2,1.2)); put('glaze',g[...,None]*np.ones(3))
    c=190*(1+.06*noise(512,256,20,3)+.06*noise(512,256,2,2)); c[noise(512,256,5,5)>1.7]*=1.13; put('clay',c[...,None]*np.ones(3))
    put('bark',(175*(1+.12*strokes(512,256,.7)))[...,None]*np.ones(3)); p=212*(1+.055*noise(1,256,.6,.6)+.03*noise(512,256,1,30)); put('pages',p[...,None]*np.array([1,.985,.95])); put('metal',(185*(1+.09*noise(512,256,10,10)))[...,None]*np.ones(3)); put('plain',np.full((256,256,3),225.)*(1+.02*noise(256,256,3,3))[...,None]); put('soil',np.array([52,38,28])*(1+.35*noise(256,256,3,3))[...,None])
    # a leaf of the plant that hangs by her desk, held flat: stem's end above, tip below
    L=ph(12); q=np.float32([[1445,232],[1412,262],[1478,262],[1449,312]]); t=np.float32([[128,42],[22,96],[234,96],[128,250]]); M=cv2.getPerspectiveTransform(q,t); l=cv2.warpPerspective(L,M,(256,256),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); l=.65*l+.35*l[:,::-1]; y,x=np.mgrid[0:256,0:256]; u=np.abs(x-128)/128.; v=(y-30)/220.; inside=np.clip((1.02-np.sqrt(np.clip((u/np.clip(1.02-np.clip(v-.25,0,1)**1.4*1.25,.05,1))**2,0,4)))*6,0,1)*np.clip((v+.06)*12,0,1); inside=cv2.GaussianBlur(inside.astype(np.float32),(0,0),3)[...,None]; g=l.mean(2,keepdims=True)*.8+l*.2; mid=(g*inside).sum((0,1))/inside.sum(); g=np.clip(g/mid,.35,1.9); l=g*inside+(1-inside); vein=np.exp(-(u/.022)**2)
    for k in range(6): vy=50+k*30; vein=np.maximum(vein,.55*np.exp(-((y-vy-u*70)/2.4)**2)*(u<.9))
    l=165*l*(1+.05*noise(256,256,4,4))[...,None]*(1+.12*vein)[...,None]; put('leaf',l); iv=165*(1+.07*noise(256,256,4,6)+.42*vein)[...,None]*np.array([1.,1.,.93]); put('ivy',iv)
    def flowers(w,h,n,z):                                 # the small brown and ochre sprigs of her sheets, as his painting of the bed has them, scattered evenly
        q=3; im=Image.new('RGB',(w*q,h*q),(214,205,200)); d=ImageDraw.Draw(im); at=[]
        for _ in range(n*30):
            p=r.random(2)*[w,h]
            if all(np.hypot(*(p-o))>z*1.55 for o in at): at.append(p)
            if len(at)>=n: break
        for p in at:
            x,y=p*q; c=[(150,112,74),(122,84,62),(168,134,86),(112,92,98),(140,92,70)][int(r.integers(5))]; a0=r.random()*6; m=z*q*r.uniform(.30,.42)
            for j in range(3): a=a0+2.2+j*.9; ex,ey=x+np.cos(a)*m*2.1,y+np.sin(a)*m*2.1; d.line([x,y,ex,ey],fill=(126,122,96),width=max(1,q//2)); d.ellipse([ex-m*.45,ey-m*.3,ex+m*.45,ey+m*.3],fill=(132,128,98))
            for j in range(5): a=a0+j*1.2566; ex,ey=x+np.cos(a)*m*.7,y+np.sin(a)*m*.7; d.ellipse([ex-m*.48,ey-m*.48,ex+m*.48,ey+m*.48],fill=tuple(int(v*r.uniform(.85,1.12)) for v in c))
            d.ellipse([x-m*.3,y-m*.3,x+m*.3,y+m*.3],fill=(206,168,96))
        a=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32); return a*(1+.03*noise(h,w,3,6)+.02*noise(h,w,.8,.8))[...,None]
    put('linen',flowers(256,256,62,19)); put('bedlinen',flowers(1018,250,210,19))
    k=quad(10,[[842,602],[896,592],[896,628],[846,634]],160,110,25); k=k/k.mean((0,1)); put('quilt',175*tile(k,256,256)); y,x=np.mgrid[0:256,0:256]; put('knit',(178*(1+.12*np.sin(x*.8+np.sin(y*.5)*.9)*np.sin(y*.55)+.05*noise(256,256,2,2)))[...,None]*np.ones(3))
    y,x=np.mgrid[0:256,0:256]; q=np.arctan2(y-120,x-128); rr=np.hypot(y-120,x-128); b=((np.sin(q*17+noise(256,256,5,5)*.9)+.55*np.sin(q*31+rr*.09)>.05)&(rr>16)&(rr<100+9*np.sin(q*9)))|(rr<10); t=np.where(b[...,None],np.array([34.,30,34]),np.array([196.,178,150])*(1+.05*noise(256,256,.8,.8))[...,None]); put('tote',t)
    # small pictures: his own photographs on her wall, flat
    def pic(n,k,q): q=np.float32(q); put(n,np.clip(cv2.warpPerspective(ph(k),cv2.getPerspectiveTransform(q,np.float32([[0,0],[255,0],[255,255],[0,255]])),(256,256),flags=cv2.INTER_CUBIC)*1.55,0,255))
    for n,k,q in (extra or []): pic(n,k,q)
    ft=lambda f,s: ImageFont.truetype(os.path.join(FD,f),s)
    for i,(c,ink,how) in enumerate(SPINES):
        h,w=384*2,64*2; c_=hx(c); c_=c_*.80+c_.mean()*.20; a=c_[None,None]*(1+.07*strokes(h,w)+.05*noise(h,w,1.5,1.5))[...,None]; ex=np.minimum(np.arange(w),w-1-np.arange(w))/12.; a*=(.72+.28*np.clip(ex,0,1))[None,:,None]; ey=np.minimum(np.arange(h),h-1-np.arange(h))/10.; a=a*(np.clip(ey,0,1))[:,None,None]+(a*.8+28)*(1-np.clip(ey,0,1))[:,None,None]
        im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); I=tuple(int(v) for v in hx(ink)); T=TITLES[i]; fn=['BebasNeue-Regular.ttf','IMFellEnglish-Regular.ttf','Cinzel-Regular.ttf','Rajdhani-Medium.ttf','Literata-Italic-Variable.ttf','Lobster-Regular.ttf'][how]
        if how in (0,3): d.rectangle([0,60,w,70],fill=I); d.rectangle([0,h-120,w,h-112],fill=I)
        if how in (1,2,5): [d.line([10,y_,w-10,y_],fill=I,width=4) for y_ in (54,64,h-84,h-74)]
        if how==4: d.rectangle([12,90,w-12,h-190],fill=tuple(int(v*.55) for v in hx(c)) if hx(c).mean()>90 else tuple(int(min(255,v*1.7+18)) for v in hx(c)))
        if how==2: d.ellipse([w/2-22,h-180,w/2+22,h-136],outline=I,width=5)
        if how==0: d.polygon([(w/2,h-190),(w/2+22,h-150),(w/2-22,h-150)],fill=I)
        s=86; long=h-330
        while True:
            F=ft(fn,s); b=F.getbbox(T)
            if b[2]-b[0]<long and b[3]-b[1]<w*.62: break
            s-=3
        t=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(t).text((4-b[0],4-b[1]),T,font=F,fill=235); t=t.rotate(-90,expand=True); im.paste(Image.new('RGB',t.size,I),(int((w-t.size[0])/2),110),t)
        a=np.asarray(im).astype(np.float32); wear=noise(h,w,1.2,3)+.8*noise(h,w,6,9)>2.0; a[wear]=a[wear]*.6+hx('b9ad98')*.32; put('spine%d'%i,a)
    for i in range(4):
        c=hx(SPINES[i*7+3][0]); a=c*(1+.06*strokes(256,256)+.04*noise(256,256,2,2))[...,None]; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); I=tuple(int(v) for v in hx(SPINES[i*7+3][1])); d.rectangle([14,14,241,241],outline=I,width=4); F=ft('Cinzel-Regular.ttf',30); T=TITLES[i*7+3]; b=F.getbbox(T); z=min(1,205/(b[2]-b[0])); F=ft('Cinzel-Regular.ttf',int(30*z)); b=F.getbbox(T); d.text(((256-b[2])/2,40),T,font=F,fill=I); d.ellipse([88,110,168,190],outline=I,width=5); d.ellipse([108,104,176,172],fill=tuple(int(v) for v in np.clip(c,0,255))); put('cover%d'%i,np.asarray(im).astype(float)) if i or True else None
    if out: cv2.imwrite(out,S[...,::-1])
    return S,put,noise
if __name__=='__main__':
    import sys; make(sys.argv[1],sys.argv[2],[('pic0',12,[[1828,11],[2012,14],[1971,205],[1792,196]]),('pic1',12,[[1710,257],[1890,270],[1848,444],[1682,417]]),('pic2',12,[[1700,247],[1906,260],[1852,480],[1666,449]]),('delft',10,[[166,250],[245,247],[263,386],[186,391]]),('label0',10,[[259,411],[330,405],[340,517],[268,526]]),('label1',8,[[169,562],[243,555],[249,670],[176,685]]),('label2',4,[[553,332],[615,335],[618,436],[561,432]]),('pic3',8,[[1720,402],[1770,402],[1770,446],[1720,446]])])
