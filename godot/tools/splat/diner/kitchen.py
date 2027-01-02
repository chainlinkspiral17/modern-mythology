# kitchen.py: the cooking line along the south wall, a walk's width behind the pass: the cold room's door, a table for cutting, the griddle, six burners, two fryers, the warm wells, and the hood over all of it
R.tag='cook'; KT=.90; kz0,kz1=5.95,6.72
def unit(x0,x1,h=KT,doors=1,y0=.12,kind='door',d=None):
    z0=d or kz0; R.box(((x0+x1)/2,(h+y0)/2,(z0+kz1)/2+.01),(x1-x0-.006,h-y0-.02,kz1-z0-.02),DIM_,r=.006,n=4); [R.tube([(x,0,z),(x,y0+.01,z)],[.018,.022],CHROME,n=10) for x in (x0+.06,x1-.06) for z in (z0+.07,kz1-.07)]; w=(x1-x0)/doors
    for i in range(doors):
        x=x0+w*(i+.5)
        if kind=='door': R.box((x,(h+y0)/2-.01,z0),(w-.02,h-y0-.06,.026),v_(STEEL,.07),r=.006,n=4); R.tube([(x-w*.30,h-.10,z0-.012),(x-w*.30,h-.10,z0-.045),(x+w*.30,h-.10,z0-.045),(x+w*.30,h-.10,z0-.012)],.009,CHROME,n=9)
        else: [(R.box((x,y0+.03+(h-y0-.08)*(j+.5)/3,z0),(w-.02,(h-y0-.08)/3-.012,.026),v_(STEEL,.07),r=.006,n=4),R.box((x,y0+.03+(h-y0-.08)*(j+.85)/3,z0-.020),(w*.4,.014,.024),CHROME,r=.005)) for j in range(3)]
def slab(x0,x1,h=KT,z0=None,t=.04,sp=None): z0=z0 or kz0; R.box(((x0+x1)/2,h-t/2,(z0+kz1)/2-.01),(x1-x0-.003,t,kz1-z0+.05),sp or STEEL,r=.007,n=8,rough=.0006)
def dials(x0,x1,n,y=.80,z=None): z=z or kz0-.03; R.box(((x0+x1)/2,y,z+.01),(x1-x0-.02,.10,.03),STEEL,r=.008,n=4); [(R.lathe([(0,-.030),(.016,-.029),(.020,-.024),(.022,-.004),(.028,0)][::-1],(x0+(x1-x0)*(i+.5)/n,y,z-.005),BLK,n=18,axis='z'),R.box((x0+(x1-x0)*(i+.5)/n,y+.006,z-.036),(.004,.020,.003),S('plain',.6,(1.3,.3,.2),res=200,weave=0),r=.0006)) for i in range(n)]
# the cold box by the river wall, tall, two doors
fx0,fx1=-8.55,-7.25; R.box(((fx0+fx1)/2,1.02,6.36),(fx1-fx0,1.92,.72),STEEL,r=.014,n=6); [R.box((fx0+(fx1-fx0)*(i+.5)/2,1.06,5.985),((fx1-fx0)/2-.02,1.74,.040),v_(STEEL,.06),r=.010,n=6) for i in (0,1)]; [R.tube([((fx0+fx1)/2+s*.06,1.36,5.965),((fx0+fx1)/2+s*.06,1.36,5.925),((fx0+fx1)/2+s*.06,.92,5.925),((fx0+fx1)/2+s*.06,.92,5.965)],.011,CHROME,n=10) for s in (-1,1)]; [LV.packed(R,(x,6.38),(.40,.26,.36),yaw=a,y=1.98,kind=k) for x,a,k in ((-8.25,.05,1),(-7.75,-.1,2))]
# the cutting table with its board, knives, tins for the line
unit(-7.15,-4.02,doors=5); slab(-7.15,-4.02); R.box((-6.35,KT+.022,6.26),(.62,.044,.42),V(WOODX,base=.10,gloss=.5,dull=.5),r=.006,n=5); R.box((-6.30,KT+.0455,6.20),(.20,.002,.036),CHROME,r=.0008); R.box((-6.46,KT+.052,6.20),(.12,.016,.024),V(WOODX,base=.03),r=.005)
[dishes(-5.72+.29*i,KT,6.42,.13,int(rn.integers(10,26))) for i in range(3)]; [R.box((-4.68+.19*(i%3),KT+.05,6.18+.17*(i//3)),(.18,.10,.16),STEEL,r=.008,n=2) for i in range(6)]; [LV.tin(R,(-6.95+.12*i,KT,6.58),r=.05,h=.15,tint=tuple(rn.uniform(.6,1.4,3)),b=.10) for i in range(5)]; [R.lathe([(0,.030),(.022,.026),(.034,.012),(.030,.002),(0,0)],(-6.15+.07*i,KT+.044,6.34-.02*(i%2)),S('plain',.16,[(1.9,.3,.16),(1.3,1.1,.6)][i%2],res=300,gloss=4.,dull=.12,weave=0),n=18) for i in range(4)]
# the griddle
unit(-3.98,-2.56,h=.80,doors=2); R.box((-3.27,.855,6.32),(1.41,.07,.76),STEEL,r=.008,n=5); R.box((-3.27,.893,6.34),(1.30,.012,.60),V(DIM_,base=.022,gloss=6.,dull=.3),r=.003,n=6,rough=.0008); R.box((-3.27,.95,6.69),(1.41,.16,.03),STEEL,r=.006,n=4); [R.box((-3.27+s*.69,.94,6.40),(.025,.13,.58),STEEL,r=.006,n=3) for s in (-1,1)]; R.box((-3.27,.878,5.985),(1.28,.02,.06),DARK,r=.003); dials(-3.95,-2.60,5); R.box((-2.95,.906,6.20),(.11,.003,.10),CHROME,r=.001,tilt=(0,.05)); R.tube([(-2.95,.91,6.15),(-2.95,.95,6.05),(-2.95,.96,5.94)],[.006,.007,.011],BLK,n=9); [R.lathe([(0,.016),(.030,.015),(.040,.009),(.041,.002),(.038,0)],(-3.62+.11*i,.900,6.42-.02*(i%2)),S('hide',.07,(1.4,.8,.5),res=400,gloss=2.,dull=.3,weave=7),n=24) for i in range(3)]
# six burners, and what stands on them
unit(-2.52,-1.06,h=.80,doors=2); R.box((-1.79,.845,6.32),(1.45,.055,.76),STEEL,r=.008,n=5); R.box((-1.79,.876,6.34),(1.38,.010,.66),DARK,r=.002); dials(-2.50,-1.08,7); R.box((-1.79,1.10,6.705),(1.45,.48,.025),V(STEEL,base=.09),r=.006,n=4)
for i in range(3):
    for j in range(2):
        x,z=-2.27+.48*i,6.17+.32*j; R.lathe([(0,.902),(.040,.901),(.048,.895),(.050,.882)],(x,0,z),IRON,n=22)
        for a in np.arange(4)*pi/2+pi/4: beam(R,(x+.03*np.cos(a),.905,z+.03*np.sin(a)),(x+.19*np.cos(a)*1.12,.905,z+.135*np.sin(a)*1.12),.014,.012,IRON,r=.003)
        [R.box((x,.905,z+s*.15),(.46,.014,.014),IRON,r=.003) for s in (-1,1)]; [R.box((x+s*.225,.905,z),(.014,.014,.30),IRON,r=.003) for s in (-1,1)]
pot(-2.27,.913,6.49,.145,.24); pot(-1.79,.913,6.49,.15,.30,lid=False); pot(-1.31,.913,6.49,.14,.20); pot(-1.79,.913,6.17,.115,.11,lid=False,long=-1.9); pot(-1.31,.913,6.18,.135,.055,lid=False,sp=IRON,long=-1.3); pot(-2.27,.913,6.17,.135,.055,lid=False,sp=IRON,long=-2.1)
for i in range(18): a=i*pi/9; R.tube([(-2.27+.030*np.cos(a),.898,6.49+.030*np.sin(a)),(-2.27+.060*np.cos(a),.908,6.49+.060*np.sin(a))],[.005,.001],S('plain',3.,(.25,.5,1.4),kind='glow',res=160),n=5)
# two fryers with their baskets
for x in (-.76,-.28): R.box((x,.50,6.34),(.45,.80,.74),STEEL,r=.008,n=4); R.box((x,.905,6.32),(.45,.03,.78),STEEL,r=.006,n=3); R.box((x,.923,6.30),(.34,.006,.46),S('plain',.03,(1.7,.95,.35),res=300,gloss=10.,dull=.08,weave=0),r=.001); R.box((x,1.06,6.69),(.45,.30,.05),STEEL,r=.008,n=3); dials(x-.22,x+.22,2); [[B3((x-.12+.03*i,.94,6.16),(x-.12+.03*i,.94,6.46),.0018,CHROME,4) for i in range(9)],[B3((x-.12,.94+y,z),(x+.12,.94+y,z),.0026,CHROME,5) for y in (0,.10) for z in (6.16,6.46)],[B3((x+s*.12,.94,z),(x+s*.12,1.04,z),.0026,CHROME,5) for s in (-1,1) for z in np.linspace(6.16,6.46,7)],[B3((x+a,.94,z),(x+a,1.04,z),.0018,CHROME,4) for a in np.linspace(-.12,.12,7) for z in (6.16,6.46)]]; R.tube([(x,1.04,6.16),(x,1.08,6.04),(x,1.10,5.93)],[.004,.006,.011],BLK,n=8)
# the warm wells with their lids, a place to put things down
unit(0.,2.96,doors=5); slab(0.,2.96)
for i in range(4): x=.22+.37*i; R.box((x,KT+.012,6.34),(.345,.024,.56),STEEL,r=.006,n=3); R.box((x,KT+.030,6.34),(.325,.030,.53),v_(STEEL,.08),r=.012,n=4,bulge=.008); R.tube([(x-.04,KT+.05,6.34),(x-.04,KT+.075,6.34),(x+.04,KT+.075,6.34),(x+.04,KT+.05,6.34)],.006,BLK,n=8)
dishes(1.72,KT,6.38,.13,18); dishes(2.02,KT,6.38,.13,11); pot(2.42,KT,6.42,.16,.26); pot(2.76,KT,6.44,.11,.16,lid=False); LV.tin(R,(2.64,KT,6.14),r=.05,h=.15,b=.12,tint=(1.4,.6,.4),say='LARD'); R.box((2.2,KT+.012,6.12),(.34,.024,.24),STEEL,r=.006,n=3)
# steel on the wall behind the heat; one shelf along it, and the rail where the pans hang
R.box((-1.95,1.32,6.738),(4.15,.86,.012),V(HOOD,base=.085),r=.002,n=8,rough=.0008); [screwed([(x,y,6.731) for x in np.linspace(-3.98,.08,9)],(0,0,-1),r=.005) for y in (.93,1.71)]
R.tag='pass'; R.box((-2.1,1.56,6.60),(9.9,.030,.28),STEEL,r=.006,n=16); [beam(R,(x,1.545,6.48),(x,1.38,6.73),.020,.020,STEEL,r=.003) for x in np.linspace(-6.9,2.7,8)]
x=-6.95
while x<2.6:
    k=rn.random(); y=1.576
    if k<.40: r_=rn.uniform(.10,.14); pot(x+r_+.02,y,6.60,r_*.95,rn.uniform(.12,.26),lid=rn.random()<.6); x+=2*r_+.09
    elif k<.62: dishes(x+.13,y,6.60,.125,int(rn.integers(12,30))); x+=.28
    elif k<.84: [LV.tin(R,(x+.06+.125*i,y,6.60),r=.055,h=.16,tint=tuple(rn.uniform(.5,1.5,3)),b=.10) for i in range(3)]; x+=.40
    else: [bottle(x+.05+.075*i,6.60,[(1.7,.3,.15),(1.2,1.,.3),(.5,.35,.2)][i],h=.25,r=.033,y=y) for i in range(3)]; x+=.26
R.tube([(-7.1,2.12,6.30),(-4.05+.0,2.12,6.30)],.011,CHROME,n=10) if 0 else None
def pan(x,y,z,r,sp,l=.20):
    """hung from its handle's end, its bottom toward the room"""
    R.tube([(x,y,z),(x,y-l*.5,z),(x,y-l,z+.01)],[.007,.006,.008],sp,n=8); c=(x,y-l-r,z); R.lathe([(0,-.022),(r*.80,-.022),(r*.97,.012),(r,.020)][::1][::-1],c,sp,n=36,axis='z'); R.lathe([(r,.020),(r*.95,.014),(r*.78,-.017),(0,-.017)][::-1],c,V(sp,base=sp['base']*.7),n=36,axis='z')
R.tube([(.35,2.02,6.52),(2.85,2.02,6.52)],.010,CHROME,n=10); [R.tube([(x,2.02,6.52),(x,2.05,6.60),(x,2.05,6.74)],.008,CHROME,n=8) for x in (.5,1.6,2.7)]
for i,(r,sp) in enumerate(((.13,IRON),(.11,COPPER_:=S('plain',.20,(1.45,.80,.48),res=420,gloss=16.,dull=.24,weave=0)),(.14,CHROME),(.10,COPPER_),(.12,IRON),(.09,CHROME),(.11,COPPER_))): pan(.55+.34*i,2.01,6.50,r*.85,sp,.14) if 0 else None
# ---- the hood: a long box of steel plates, a gutter under it with the filters, lamps in its belly, two flues
R.tag='high'; hx0,hx1,hy0,hy1,hz=-6.45,1.32,2.14,2.86,5.72; n=6; w=(hx1-hx0)/n
for i in range(n): x=hx0+w*(i+.5); R.box((x,(hy0+hy1)/2,hz+.012),(w-.003,hy1-hy0,.024),v_(HOOD,.05),r=.005,n=8,rough=.0014)
R.box(((hx0+hx1)/2,hy1+.008,6.24),(hx1-hx0+.02,.02,1.06),V(HOOD,base=.06),r=.005,n=8); [R.box((x,(hy0+hy1)/2,6.24),(.024,hy1-hy0,1.03),HOOD,r=.005,n=5) for x in (hx0,hx1)]
for y,t in ((hy0,.030),(hy1,.026)): R.box(((hx0+hx1)/2,y,hz-.004),(hx1-hx0+.03,t,.034),CHROME,r=.008,n=12)
[screwed([(hx0+w*i+s*.03,y,hz-.001) for i in range(n+1) for s in ((1,) if i==0 else (-1,) if i==n else (-1,1))],(0,0,-1),r=.006) for y in np.linspace(hy0+.09,hy1-.07,5)]
R.box(((hx0+hx1)/2,hy0+.30,6.24),(hx1-hx0-.04,.02,1.0),V(DIM_,base=.03),r=.002); R.box(((hx0+hx1)/2,hy0+.045,5.80),(hx1-hx0-.05,.07,.10),STEEL,r=.008,n=10)
for i in range(int((hx1-hx0-.3)/.058)): x=hx0+.17+.058*i; R.box((x,hy0+.15,6.24),(.030,.012,.80),v_(V(STEEL,base=.07),.1),r=.003,tilt=(-.28,0))
for x in np.linspace(hx0+.8,hx1-.8,5): R.lathe([(.060,.0),(.075,-.004),(.078,-.014),(.074,-.016)][::1],(x,hy0+.012,5.93),CHROME,n=26); R.lathe([(0,0),(.060,-.002)][::-1] if 0 else [(.062,.001),(.058,-.012),(0,-.016)],(x,hy0+.004,5.93),BULB(5.5,(1.,.74,.40)),n=24); lamp(x,hy0-.045,5.95,34.,(1.,.68,.34),.05)
for x,z,r in ((-2.25,6.30,.17),(-5.05,6.30,.12)):
    R.lathe([(r,HT),(r,hy1+.06),(r*1.18,hy1+.03),(r*1.2,hy1+.015)],(x,0,z),V(CHROME,base=.24,dull=.25),n=40); [R.lathe([(r*1.01,.010),(r*1.045,.006),(r*1.045,-.006),(r*1.01,-.010)],(x,y,z),CHROME,n=40) for y in (3.02,3.26)]
lamp(-6.9,2.6,6.1,10.,(1.,.66,.34),.1)
# ---- the corner with the sink (closing 2): a bowl of steel let in, its tap, the rack where cups dry; the door side of the kitchen
R.tag='cook'; sx0,sx1,sz0,sz1=3.06,4.90,5.24,5.97; st=.88; hx,hz_,hw,hd=3.36,5.60,.46,.42
for a,b,c,d in ((sx0,hx-hw/2,sz0,sz1),(hx+hw/2,sx1,sz0,sz1),(hx-hw/2,hx+hw/2,sz0,hz_-hd/2),(hx-hw/2,hx+hw/2,hz_+hd/2,sz1)): R.box(((a+b)/2,st-.018,(c+d)/2),(b-a,.036,d-c),STEEL,r=.003,n=5)
q=lambda y,k:[(hx-hw/2*k,y,hz_-hd/2*k),(hx+hw/2*k,y,hz_-hd/2*k),(hx+hw/2*k,y,hz_+hd/2*k),(hx-hw/2*k,y,hz_+hd/2*k)]; A_,B_=q(st,1.),q(st-.21,.90)
for i in range(4): j=(i+1)%4; m=(np.array(A_[i])+np.array(A_[j]))/2; put(R,[[A_[i],A_[j]],[B_[i],B_[j]]],STEEL,np.array([hx,st,hz_])-m)
R.flat(B_[0],np.array(B_[1])-B_[0],np.array(B_[3])-B_[0],STEEL); R.lathe([(0,.004),(.030,.004),(.036,.001)],(hx,st-.210,hz_),CHROME,n=22); R.tube([(hx,st,5.88),(hx,st+.26,5.88),(hx,st+.32,5.84),(hx,st+.33,5.74),(hx,st+.27,5.68)],.012,CHROME,n=14); [(R.lathe([(0,.045),(.010,.044),(.018,.02),(.022,0)],(hx+s*.10,st,5.88),CHROME,n=18),beam(R,(hx+s*.10,st+.042,5.88),(hx+s*.155,st+.048,5.86),.010,.014,CHROME,r=.004)) for s in (-1,1)]
R.box(((sx0+sx1)/2,.47,(sz0+sz1)/2+.02),(sx1-sx0-.02,.78,sz1-sz0-.06),DIM_,r=.006,n=4); [R.box((sx0+(sx1-sx0)*(i+.5)/3,.47,sz0+.012),((sx1-sx0)/3-.02,.72,.024),v_(STEEL,.07),r=.006,n=3) for i in range(3)]; [R.box((sx0+(sx1-sx0)*(i+.5)/3,.76,sz0-.008),(.22,.016,.022),CHROME,r=.005) for i in range(3)]; R.box(((sx0+sx1)/2,st+.05,sz1-.01),(sx1-sx0,.12,.022),STEEL,r=.005,n=4)
rx0,rx1=3.68,4.18
for z in (5.36,5.80): B3((rx0,st+.02,z),(rx1,st+.02,z),.0035,CHROME,6)
for i in range(12): x=rx0+(rx1-rx0)*i/11; R.tube([(x,st+.02,5.36),(x,st+.10,5.40),(x,st+.02,5.47),(x,st+.02,5.69),(x,st+.10,5.74),(x,st+.02,5.80)],.0022,CHROME,n=5)
for i in range(3): R.lathe([(0,.082),(.020,.082),(.030,.074),(.039,.020),(.040,.003),(.038,0)],(rx0+.10+.14*i,st+.026,5.575),CHINA,n=26); R.tube([(rx0+.10+.14*i+.036,st+.090,5.575),(rx0+.10+.14*i+.062,st+.085,5.575),(rx0+.10+.14*i+.062,st+.05,5.575),(rx0+.10+.14*i+.038,st+.045,5.575)],.0042,CHINA,n=7)
R.lathe([(0,.095),(.14,.094),(.15,.088),(.15,.006),(.14,0)],(4.58,st,5.62),CHROME,n=44) if 0 else pot(4.58,st,5.64,.15,.20); R.lathe([(.030,.16),(.012,.155),(.012,.145),(.034,.125),(.036,.01),(.032,0)],(hx-.24+.02,st,5.86),S('plain',.10,(.5,1.6,.55),res=300,gloss=9.,dull=.06,weave=0),n=22)
for y in (1.42,1.80): R.box((4.02,y,5.86),(1.75,.028,.25),STEEL,r=.006,n=6); [beam(R,(x,y-.012,5.76),(x,y-.15,5.99),.018,.018,STEEL,r=.003) for x in (3.25,4.0,4.78)]
[dishes(3.35+.29*i,1.434,5.86,.115,int(rn.integers(8,20))) for i in range(3)]; [LV.tin(R,(4.25+.12*i,1.434,5.86),r=.052,h=.15,tint=tuple(rn.uniform(.5,1.5,3)),b=.10) for i in range(4)]; pot(3.45,1.814,5.86,.11,.17); pot(3.78,1.814,5.86,.10,.13,lid=False); LV.packed(R,(4.28,5.86),(.34,.20,.22),yaw=.05,y=1.814,kind=1)
# a towel bar and a fire's red bottle by the back door, the mop in its bucket
bx(R,EW,11.55,1.25,.40,.02,.014,.05,CHROME,r=.006) ; towel(4.78,.0001,.5,.5,.1) if 0 else None; R.lathe([(0,.47),(.018,.465),(.022,.43),(.05,.41),(.062,.38),(.062,.01),(.056,0)],(4.80,.02,5.02),S('plain',.14,(1.9,.20,.13),res=300,gloss=6.,dull=.1,weave=0),n=26); R.tube([(4.80,.47,5.02),(4.74,.46,5.02),(4.72,.36,5.02),(4.725,.22,5.02)],.008,RUBBER,n=8)
R.lathe([(.155,.31),(.160,.312),(.158,.30),(.130,.01),(.12,0)],(4.42,.03,4.92),S('plain',.30,(1.25,1.0,.25),res=300,gloss=1.4,dull=.3,weave=0),n=34); R.lathe([(.153,.31),(.128,.05),(0,.05)],(4.42,.03,4.92),DARK,n=30); R.tube([(4.44,.10,4.93),(4.66,1.62,5.02)],.012,V(WOOD,base=.10),n=10); [R.tube([(4.44,.34,4.93),(4.44+.07*np.cos(a),.27,4.93+.07*np.sin(a)),(4.44+.09*np.cos(a),.12,4.93+.09*np.sin(a))],.008,V(PAPER,base=.22),n=5) for a in np.arange(22)*.286]
