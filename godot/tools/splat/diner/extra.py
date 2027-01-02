# extra.py: what was added once the room was lit (2027-01-02): three menu boards on the front of the hood, the griddle's own tools over it, a row of cups on hooks. Each carries the light that falls where it hangs,
# measured on the steel behind it, so the room need not be lit again
LH=lambda y:np.array([.40,.24,.108])*(.62+.55*np.clip((2.86-y)/.72,0,1)); LG=lambda y:np.array([.53,.33,.152])*np.interp(y,[.88,1.0,1.3,1.5],[.18,.72,1.15,1.3])
def lit_(l,base,tint=(1.,1.,1.),**k): return S('plain',1.,np.array(tint)*base*l*EXPO/.9,kind='glow',res=520,**k)
def board(name,lines,w,h,px=1500):
    """a black letterboard: felt in grooves, white letters pressed in by hand, none quite straight"""
    from PIL import Image,ImageDraw,ImageFont
    f=TEXD+name+'.png'; H_=int(px*h/w); r=np.random.default_rng(len(name)+sum(map(ord,name))); g=np.zeros((H_,px,3),'f')+np.array([.012,.012,.011]); yy=np.arange(H_)/px*w; g*=(.55+.75*(np.abs((yy/.0062)%1-.5)*2)**.5)[:,None,None]; g*=r.uniform(.85,1.15,(H_,px,1))
    im=Image.fromarray((np.clip(g,0,1)**(1/2.2)*255).astype('u1')); n=len(lines); y=.045*px*h/w*2
    for big,left,right in lines:
        sz=int(px*(.064 if big else .047)); ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf') else FONT,sz)
        def put_(t,x):
            for c in t:
                ww=ft.getlength(c)
                if c!=' ':
                    L_=Image.new('L',(int(sz*1.5),int(sz*1.6)),0); ImageDraw.Draw(L_).text((sz*.2,sz*.15),c,255,font=ft); L_=L_.rotate(float(r.normal(0,1.3)),resample=Image.BICUBIC); v=r.uniform(.66,.80); im.paste((int(255*v**(1/2.2)),int(250*v**(1/2.2)),int(232*v**(1/2.2))),(int(x-sz*.2),int(y-sz*.15+r.normal(0,sz*.018))),L_)
                x+=ww*1.10
            return x
        wl=sum(ft.getlength(c)*1.10 for c in left); put_(left,(px-wl)/2 if big else px*.07)
        if right: wr=sum(ft.getlength(c)*1.10 for c in right); put_(right,px*.93-wr)
        y+=sz*(1.55 if big else 1.42)
    im.save(f); return f
import glob as _g; TEXD=BUNG+'/tex/'; FONT=(_g.glob('/usr/share/fonts/**/LiberationSans-Bold.ttf',recursive=True)+_g.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True))[0]
R.tag='small'; MW,MH=1.04,.54
MENU=[('f_menu1',[(1,'BREAKFAST ALL NIGHT',''),(0,'TWO EGGS, TOAST','3.95'),(0,'HASH, ONE EGG','5.50'),(0,'SHORT STACK','4.25'),(0,'GRITS, BUTTER','2.00'),(0,'BACON OR LINKS','2.75')]),
      ('f_menu2',[(1,'FROM THE GRIDDLE',''),(0,'PATTY MELT','6.75'),(0,'CATFISH PO BOY','8.50'),(0,'GRILLED CHEESE','4.50'),(0,'RED BEANS, RICE','6.25'),(0,'FRIES','2.50')]),
      ('f_menu3',[(1,'PIE & COFFEE',''),(0,'PECAN','3.75'),(0,'LEMON ICEBOX','3.75'),(0,'CHEESECAKE','4.25'),(0,'COFFEE, BOTTOMLESS','1.50'),(0,'NO CREDIT','')])]
for (name,ln),x in zip(MENU,(.67,-1.925,-4.51)):
    f=board(name,ln,MW,MH); yc=2.505; z=hz-.030; fr=lit_(LH(yc),.16,(1.05,1.,.92),gloss=10.,dull=.2)
    R.box((x,yc,z+.014),(MW+.03,MH+.03,.026),fr,r=.004,n=2)
    R.flat((x+MW/2,yc+MH/2,z-.0005),(-MW,0,0),(0,-MH,0),S(f,1.,LH(yc)*EXPO/.9*.80,kind='glow',res=900,fit=True))
    for a,b in (((x-MW/2-.008,yc),(.018,MH+.034)),((x+MW/2+.008,yc),(.018,MH+.034)),((x,yc-MH/2-.008),(MW+.034,.018)),((x,yc+MH/2+.008),(MW+.034,.018))): R.box((a[0],a[1],z-.004),(b[0],b[1],.014),lit_(LH(a[1]),.17,(1.05,1.,.90),gloss=16.,dull=.25),r=.004,n=2)
# the griddle's tools on their rail, on the steel sheet behind it
gz=6.655; ry=1.285; CH=lambda y,b=.34:lit_(LG(y),b,(1.05,1.,.92),gloss=16.,dull=.22); WD=lambda y:lit_(LG(y),.085,(1.2,.9,.62),gloss=3.,dull=.2); BK=lambda y:lit_(LG(y),.03,gloss=8.,dull=.2)
R.tube([(-2.44,ry,gz),(-1.14,ry,gz)],.0075,CH(ry),n=8); [R.tube([(x,ry,gz),(x,ry+.012,gz+.03)],.006,CH(ry),n=6) for x in (-2.40,-1.79,-1.18)]
def hung(x,l,head,hand):
    R.tube([(x,ry-.008,gz-.012),(x,ry+.010,gz-.010),(x,ry+.010,gz+.008)],.003,CH(ry),n=6); R.tube([(x,ry-.006,gz-.012),(x,ry-.13,gz-.014)],.0095,hand,n=8); R.tube([(x,ry-.13,gz-.014),(x,ry-l,gz-.016)],.0042,CH(ry-l*.7),n=6); head(x,ry-l)
spat=lambda w,h:(lambda x,y:R.box((x,y-h/2,gz-.018),(w,h,.0025),CH(y,.40),r=.001,n=3)); ladle=lambda r:(lambda x,y:R.lathe([(r,.0),(r*.96,-r*.35),(r*.7,-r*.72),(r*.3,-r*.9),(0,-r*.94)][::-1],(x,y,gz-.02-r*.5),CH(y,.36),n=20)); 
def sieve(x,y): a=np.linspace(0,2*pi,25); R.tube(np.stack([x+.058*np.cos(a),y-.058+.058*np.sin(a),0*a+gz-.018],1),.003,CH(y),n=5); [R.tube([(x-np.sqrt(.056**2-q*q),y-.058+q,gz-.018),(x+np.sqrt(.056**2-q*q),y-.058+q,gz-.018)],.0009,CH(y,.3),n=4) for q in np.linspace(-.05,.05,9)]; [R.tube([(x+q,y-.058-np.sqrt(.056**2-q*q),gz-.018),(x+q,y-.058+np.sqrt(.056**2-q*q),gz-.018)],.0009,CH(y,.3),n=4) for q in np.linspace(-.05,.05,9)]
def whisk(x,y): [R.tube([(x+.030*np.cos(t)*np.sin(u),y-.12*(1-np.cos(u))/2*1.,gz-.02+.030*np.sin(t)*np.sin(u)) for u in np.linspace(.05,pi*.98,9)]+[(x,y-.12,gz-.02)],.0012,CH(y),n=4) for t in np.linspace(0,2*pi,9)[:-1]]
for x,l,h,k in ((-2.33,.25,spat(.085,.10),BK),(-2.19,.27,ladle(.050),CH),(-2.05,.24,spat(.10,.075),WD),(-1.90,.22,sieve,BK),(-1.66,.26,ladle(.040),CH),(-1.53,.20,whisk,CH),(-1.40,.26,spat(.075,.12),WD),(-1.27,.24,spat(.085,.10),BK)): hung(x,l,h,k(ry))

# a cork board where the tiles stop beside the counter's end: what the night shift leaves for the morning
LC=np.array([.34,.205,.092]); bx0,bx1,by0,by1,bz=.03,1.425,.955,1.43,6.728; kn=np.random.default_rng(77)
def cork(a,u,v,r_): f=lambda n,m:cv2.resize(r_.random((m,n)).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC); return a*np.clip(.45+.65*f(170,95)+.35*f(24,14),.2,1.5)[...,None]
R.flat((bx1,by1,bz),(-(bx1-bx0),0,0),(0,-(by1-by0),0),V(lit_(LC,.150,(1.25,.92,.58),fn=cork),res=560))
for a,b in ((((bx0+bx1)/2,by1),(bx1-bx0+.05,.030)),(((bx0+bx1)/2,by0),(bx1-bx0+.05,.030)),((bx0,(by0+by1)/2),(.030,by1-by0+.02)),((bx1,(by0+by1)/2),(.030,by1-by0+.02))): R.box((a[0],a[1],bz-.006),(b[0],b[1],.024),lit_(LC,.085,(1.25,.82,.50),gloss=4.,dull=.2),r=.005,n=2)
for k,(x,y,w,h,t,b_) in enumerate(((.80,1.25,.15,.21,'f_note',.50),(.63,1.29,.13,.17,'f_note2',.52),(.45,1.28,.19,.12,'f_boat9',.44),(.25,1.27,.14,.20,'f_note',.47),(.74,1.06,.17,.115,'f_boat4',.44),(.54,1.09,.12,.15,'f_note2',.56),(.36,1.08,.13,.16,'f_note',.50),(.22,1.05,.10,.09,'f_note2',.58),(.99,1.28,.16,.20,'f_note2',.50),(1.15,1.22,.12,.17,'f_note',.47),(1.31,1.27,.15,.21,'f_note2',.44),(.95,1.06,.13,.12,'f_note',.52),(1.14,1.05,.17,.11,'f_boat9',.44),(1.33,1.06,.12,.14,'f_note',.46),(.10,1.30,.10,.15,'f_note2',.5))):
    a=kn.normal(0,.05); c_,s_=np.cos(a),np.sin(a); e=np.array([-c_,s_,0]); d=np.array([-s_*1.,-c_,0]); o=np.array([x,y,bz-.004-.0012*k])-e*w/2-d*h/2
    R.flat(o,e*w,d*h,S(t,b_,LC*EXPO/.9*np.array([1.03,1.,.92]),kind='glow',res=900,fit=True)); q=o+e*w/2+d*.014; R.lathe([(0,-.009),(.0055,-.008),(.006,-.004),(.003,.0)],tuple(q),lit_(LC,.30,[(1.6,.25,.15),(.3,.6,1.5),(1.5,1.2,.2)][k%3]),n=10,axis='z')
