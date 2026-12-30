"""maya.py: what stands on Maya's shelves, her sill and the head of her bed, and what hangs from her ceiling, as things (draft 1, 2026-12-30), from Andy's paintings v000, v003, v008, v010, v012.
Metres are the set's own (assets/3d/locales/maya_bedroom.glb); each thing stands where the set's plain block stood, and that block is dropped (rb/maya/fix.json)."""
import numpy as np, sys
from kit import Kit,lin,rot
from sheet import SPINES
k=Kit(5); r=k.r; WOOD=lin('665864')/.30; WHITE=lin('b9a9a2')/.70; CLAY=lin('a8593a')/.52
GREEN=[lin(c)/.38 for c in ('55642f','46562a','636f38','384a28','7a7f42','4b5c2c')]; IVY=[lin(c)/.38 for c in ('3a4a2a','2f3f27','465530','273521','515e34')]
mute=lambda c: c*.8+c.mean()*.2
kinds=[i for i in range(64)]; r.shuffle(kinds); turn=[0]
def nxt(): turn[0]+=1; return kinds[turn[0]%64]
def bk(w=None,h=None,d=None,s=None):
    s=nxt() if s is None else s; return s,(w or r.uniform(.016,.040)),(h or r.uniform(.17,.245)),(d or r.uniform(.12,.165))
class Shelf:                                             # a board: from corner o along `a` (left to right as one faces it), its front edge there, `b` the way into the room
    def __init__(s,o,turn_): s.o=np.asarray(o,float); s.R=rot(0,turn_,0)
    def at(s,x,y=0,z=0,R=None): k.place(s.o+s.R@np.array([x,y,z],float),s.R if R is None else s.R@R)
    def row(s,x0,x1,room,lean=True,h=(.17,.245)):        # upright books from x0 to x1, the last ones leaning on the rest
        x=x0; last=None
        while True:
            sp,w,hh,d=bk(h=min(room-.015,r.uniform(*h)))
            if x+w>x1-(.05 if lean else 0): break
            s.at(x,0,-r.uniform(.004,.028)); k.book(w,hh,d,'spine%d'%sp,mute(lin(SPINES[sp][0]))/.5); x+=w+r.uniform(.0003,.0016)
        if lean and x1-x>.035:
            sp,w,hh,d=bk(w=r.uniform(.016,.026)); hh=min(hh,room-.03); a=min(.42,np.arcsin(min(.9,max(.05,(x1-x-w-.004)/hh)))); s.at(x+hh*np.sin(a)+.001,0,-.012,rot(0,0,a)); k.book(w,hh,d,'spine%d'%sp,mute(lin(SPINES[sp][0]))/.5)
        return x
    def stack(s,x,n,face=0):                             # lying books, spines out
        y=0
        for i in range(n):
            sp,w,hh,d=bk(w=r.uniform(.018,.034),h=r.uniform(.16,.215)); q=rot(0,r.normal(0,.05)+face,0)@rot(0,0,-np.pi/2); s.at(x+r.uniform(0,.012),y+w,-.012-r.uniform(0,.015),q); k.book(w,hh,d,'spine%d'%sp,mute(lin(SPINES[sp][0]))/.5); y+=w+.0005
        return y
def case(lo,hi,boards,front,back,sides,skirt,top):       # the bookcase itself, of boards; front: which way it opens (+1 z, -1 -z)
    (x0,z0),(x1,z1)=lo,hi; k.place([0,0,0]); T=lambda a,b,f=1.: k.box(a,b,'wood',WOOD*f*r.uniform(.92,1.08),.035,.9)
    zf,zb=(z1,z0) if front>0 else (z0,z1); T([x0,0,min(zf,zb)],[x0+sides,top-.036,max(zf,zb)]); T([x1-sides,0,min(zf,zb)],[x1,top-.036,max(zf,zb)])
    b0,b1=sorted((zb,zb+front*.012)); n=5; w=(x1-x0-2*sides)/n
    for i in range(n): T([x0+sides+i*w,0,b0],[x0+sides+(i+1)*w,top-.036,b1],.72)
    for y in boards: a,b=sorted((zb+front*.012,zf-front*.004)); T([x0+sides,y-.028,a],[x1-sides,y,b])
    a,b=sorted((zb,zf+front*.014)); T([x0-.014,top-.036,a],[x1+.014,top,b]); a,b=sorted((zf-front*.022,zf-front*.004)); T([x0+sides,.02,a],[x1-sides,skirt,b],.92)
    for q in (.3,.7): k.place([x0+(x1-x0)*q,skirt*.5+.01,zf+front*.006]); k.ball(.012,'metal',lin('a08a4a')/.45,n=6,m=10)
def potted(at,rad,h,kind,cell='clay',tint=None,leaves=16,size=.075,rise=.10,saucer=True,seg=22):
    tint=CLAY if tint is None else tint; k.place(at); y=0
    if saucer: k.lathe([(rad*.3,0),(rad*.98,.001),(rad*1.06,.014),(rad*.98,.016),(rad*.9,.008)],cell,tint*.9,seg); y=.008
    k.lathe([(0,y),(rad*.70,y),(rad*.72,y+.004),(rad*.92,y+h*.74),(rad*.93,y+h*.76),(rad*1.03,y+h*.77),(rad*1.05,y+h),(rad*.97,y+h),(rad*.93,y+h*.86)],cell,tint,seg); k.lathe([(0,y+h*.88),(rad*.95,y+h*.87)],'soil',(1,1,1),seg); y+=h*.87
    for i in range(leaves):
        a=r.uniform(0,2*np.pi) if kind!='fern' else i*2.4; o=np.array([np.cos(a),0,np.sin(a)]); up=r.uniform(.35,1.5); d=o+np.array([0,up,0]); d/=np.linalg.norm(d); L=rise*r.uniform(.55,1.15); q=np.array([0,y,0])+o*rad*.25; p2=q+d*L; k.tube([q,(q+p2)/2+np.array([0,.012,0]),p2],.0014,'bark',lin('5d6d30'),4,[0,.1,.25]); g=(IVY if kind=='ivy' else GREEN); c=g[r.integers(len(g))]*r.uniform(.8,1.2); e=o*.9+np.array([0,r.uniform(-.45,.35),0]); k.leaf(p2,e,np.array([0,1.,0])+o*.25,size*r.uniform(.7,1.2),c,'long' if kind in('long','fern') else 'heart',.25)
    return y
def wallbox(lo,hi): lo,hi=np.array(lo,float),np.array(hi,float); return lambda q: np.clip(q,lo,hi)

# --- the bookcase beside the window -------------------------------------------------------------------------------------------------------------------------------------------
x0,x1,zb,zf=1.062,1.97,-5.497,-5.222; lv=[.322,.722,1.075,1.448]; case((x0,zb),(x1,zf),lv,1,0,.03,.294,1.82); L=lambda y: Shelf([1.094,y,zf-.012],0)
s=L(1.448); a=s.row(.004,.27,.33,False); s.at(.305,0,-.07); k.lathe([(0,0),(.021,0),(.022,.05),(.020,.058),(.012,.060),(0,.058)],'plain',lin('cdb48a')/.75,16); k.tube([[0,.058,0],[.001,.068,0]],.0012,'bark',(.05,.04,.03),4); s.at(.345,0,-.05,rot(-.12,0,0)); k.frame(.21,.165,'pic3',lin('241a16')/.3); s.row(.585,.842,.33,True)
s=L(1.075); s.row(.004,.44,.33,True); y=s.stack(.475,4); s.at(.55,y,-.07); k.lathe([(0,0),(.016,0),(.030,.012),(.033,.030),(.026,.050),(.024,.052),(.027,.034),(0,.02)],'glaze',lin('7fa09a')/.6,18); s.at(.745,.0,-.085); k.lathe([(0,0),(.030,0),(.032,.006),(.018,.014),(.036,.030),(.050,.055),(.036,.082),(.022,.090)],'glaze',lin('d8d0c8')/.62,20); s.at(.745,.135,-.085); k.ball(.050,'glaze',lin('dcd6d2')/.62)
s=L(.722); s.row(.004,.21,.31,True); s.at(.275,0,-.085); k.lathe([(0,0),(.042,0),(.044,.008),(.020,.018),(.010,.034),(.012,.044)],'wood',lin('5a3a28')/.3,18); s.at(.275,.108,-.085,rot(0,0,.4)); k.ball(.062,'metal',lin('8a5b45')/.42); a=np.linspace(-2.2,1.2,16); k.tube(np.c_[np.cos(a)*.069,np.sin(a)*.069,a*0],.0028,'metal',lin('b08a4a')/.45,6); s.row(.36,.842,.31,True)
s=L(.322); s.row(.004,.21,.35,False,h=(.2,.27)); s.at(.225,0,0); k.box([0,0,-.17],[.23,.20,-.02],'cloth',lin('2a3350')/.5,.04,.3); k.box([-.003,.158,-.173],[.233,.2,-.017],'cloth',lin('35406a')/.5,.04,.3); s.at(.34,.13,-.018); k.box([-.022,-.012,0],[.022,.012,.003],'metal',lin('a99a72')/.45,.05); s.at(.225,.2,0); s2=Shelf(s.o+np.array([.23,.2,0]),0); s2.stack(.012,2); s.row(.475,.842,.35,True,h=(.2,.27))
t=Shelf([x0,1.82,zf+.0],0); y=t.stack(.10,3); t.stack(.40,2); potted([1.56,1.82,-5.33],.052,.085,'heart',leaves=16,size=.062,rise=.10); potted([1.665,1.82,-5.36],.045,.075,'long',leaves=14,size=.09,rise=.09,tint=CLAY*.8); k.place([1.10,1.82,-5.36]); k.lathe([(0,0),(.034,0),(.036,.07),(.032,.075),(.030,.02)],'glaze',lin('6f8a8c')/.6,18)
for i in range(7): a=r.uniform(-.3,.3); k.tube([[0,.02,0],[np.sin(a)*.05,.14+r.uniform(0,.05),r.uniform(-.02,.02)]],.0028,'bark',lin(['8a5a3a','2a3a5a','a03a3a','c9b07a'][i%4])/.45,5)
# the ivy at its right shoulder: a pot on top and long stems over the side and the front
potted([1.86,1.82,-5.33],.062,.10,'ivy','glaze',lin('4a3a44')/.6,26,.06,.10,False)
wb=wallbox([1.0,.10,-5.485],[2.285,2.4,-5.10])
def shoulder(q): q=wb(q); return np.array([max(q[0],1.985),q[1],q[2]]) if q[1]<1.80 and q[2]<zf+.012 and q[0]>1.90 else (np.array([q[0],q[1],max(q[2],zf+.012)]) if q[1]<1.835 and q[0]<1.985 else (np.array([q[0],max(q[1],1.826),q[2]]) if q[0]<1.985 and q[2]<zf+.014 else q))
k.place([0,0,0])
for i in range(13): a=r.uniform(-.6,1.5); k.vine([1.86+r.uniform(-.02,.03),1.915,-5.33+r.uniform(-.02,.03)],r.uniform(.55,1.55),[.35,0,1],shoulder,.052,.032,IVY,drift=(r.normal(0,1.),.2),first=[np.sin(a)*.9+.25,.12,np.cos(a)*.7+.2])
k.mark('bookcase')
# --- the narrow bookcase in the corner by the door: it opens to the north ----------------------------------------------------------------------------------------------------------
X0,X1=-2.115,-1.555; case((X0,-.42),(X1,-.1),[.235,.675,1.085,1.565],-1,0,.035,.2,2.08); L=lambda y: Shelf([-1.592,y,-.408],np.pi)
s=L(1.565); s.row(.004,.22,.42,False,h=(.2,.27)); s.at(.25,0,-.06,rot(-.1,.1,0)); k.frame(.12,.15,'pic1',lin('6a4a2c')/.3); s.row(.385,.486,.42,False)
s=L(1.085); s.row(.004,.30,.42,True,h=(.2,.27)); s.at(.31,0,0); s.stack(.31,4); s.at(.40,.118,-.08); k.box([-.055,0,-.03],[.055,.068,.03],'cloth',lin('25242a')/.5,.03,.3); k.box([-.052,.05,-.028],[.052,.074,.028],'metal',lin('9a9690')/.45,.03,.3); s.at(.40,.150,-.052,rot(np.pi/2,0,0)); k.lathe([(0,.03),(.020,.028),(.024,.022),(.024,0)],'metal',lin('3a3a40')/.45,16)
s=L(.675); s.row(.004,.19,.36,True); s.at(.245,0,-.075); k.lathe([(0,0),(.032,0),(.034,.004),(.046,.05),(.030,.10),(.018,.118),(.024,.128)],'glaze',lin('7a4a50')/.6,18); s.row(.31,.486,.36,True)
s=L(.235); s.row(.004,.486,.38,True,h=(.21,.28)); t=Shelf([-1.6,2.08,-.40],np.pi); t.stack(.24,2)
potted([-1.66,2.08,-.27],.075,.115,'ivy','clay',CLAY,30,.066,.12,True)
wb2=wallbox([-2.28,.12,-.62],[-1.25,2.58,-.115])
def corner(q):
    q=wb2(q); 
    if q[1]<2.085 and q[0]<-1.53 and q[2]>-.445: q=np.array([q[0],q[1],-.445]) if q[2]<-.40 else np.array([-1.53,q[1],q[2]])
    return q
for i in range(20): a=r.uniform(-1.7,.5); k.place([0,0,0]); k.vine([-1.655+r.uniform(-.03,.03),2.20,-.27+r.uniform(-.03,.03)],r.uniform(.7,1.85),[.8,0,-.6],corner,.056,.034,IVY,drift=(r.normal(0,1.2),0),first=[np.cos(a)*.9+.1,.12,np.sin(a)*.8])
k.mark('corner')
# --- what hangs from the ceiling: by the window, and over the desk -----------------------------------------------------------------------------------------------------------------
def hanging(c,top,rad,n,longest,walls,out,size):
    k.place([0,0,0]); c=np.array(c,float); hook=np.array([c[0],2.598,c[2]]); k.lathe([(0,0)],'metal') if 0 else None
    for a in (0,2.1,4.2): q=c+np.array([np.cos(a)*rad*1.0,top,np.sin(a)*rad*1.0]); k.tube([q,(q+hook)/2+np.array([0,-.004,0]),hook],.0022,'bark',lin('8a7452')/.4,5)
    k.place(hook-np.array([0,.012,0])); k.ball(.012,'metal',lin('7a6a4a')/.45,n=6,m=8); k.place(c); k.lathe([(0,0),(rad*.55,.002),(rad*.82,top*.3),(rad*.98,top*.72),(rad*1.0,top*.9),(rad*1.06,top*.92),(rad*1.06,top),(rad*.96,top),(rad*.92,top*.85)],'clay',lin('7d3f30')/.5,26); k.lathe([(0,top*.88),(rad*.95,top*.86)],'soil',(1,1,1),20); k.place([0,0,0])
    for i in range(34): a=r.uniform(0,2*np.pi); o=np.array([np.cos(a),0,np.sin(a)]); q=c+np.array([0,top*.88,0])+o*rad*.4; p2=walls(q+(o*r.uniform(.4,1.)+np.array([0,r.uniform(.5,1.3),0]))*rad*.95); k.tube([q,(q+p2)/2+np.array([0,.012,0]),p2],.0014,'bark',lin('66702f')/.4,4,[0,.05,.15]); g=GREEN[r.integers(6)]*r.uniform(.8,1.2); k.leaf(p2,o+np.array([0,r.uniform(-.9,.2),0]),np.array([0,1.,0])*.8+o*.6,size*r.uniform(.8,1.25),g,'heart',.2)
    for i in range(n):
        a=i*2*np.pi/n+r.normal(0,.2); o=np.array([np.cos(a),0,np.sin(a)]); st=c+np.array([0,top*.98,0])+o*rad*.9
        def w(q,o=o): q=walls(q); d=q-c; h=np.hypot(d[0],d[2]); lim=rad*1.10 if q[1]<c[1]+top*1.02 and q[1]>c[1]-.01 else 0; return q if h>=lim else np.array([c[0]+d[0]/max(h,1e-6)*lim,q[1],c[2]+d[2]/max(h,1e-6)*lim])
        k.vine(st,longest*r.uniform(.35,1.)*(1. if (o@np.asarray(out,float))>-.3 else .7),np.asarray(out,float)+o*.8,w,size,.036,GREEN,drift=(r.normal(0,1.6),0),first=o*.8+np.array([0,.25,0]))
hanging([-1.55,2.20,-5.33],.155,.105,24,1.42,wallbox([-2.28,.75,-5.487],[-1.03,2.59,-5.02]),[.35,0,1],.070); k.mark('hanging')
hanging([2.16,2.0,-1.2],.15,.095,22,1.10,wallbox([1.8,.85,-1.7],[2.285,2.59,-.8]),[-1,0,.1],.076); k.mark('desk plant')
# --- the sill -----------------------------------------------------------------------------------------------------------------------------------------------------------------------
Y=.900; potted([-.86,Y,-5.385],.066,.105,'long',leaves=26,size=.12,rise=.11); wb3=wallbox([-1.30,.40,-5.487],[-.70,1.3,-5.20])
def ledge(q): q=wb3(q); return np.array([q[0] if q[0]<-1.012 else (-1.012 if q[2]<-5.345 else q[0]),q[1],q[2]]) if q[1]<.905 and q[2]<-5.340 else q
k.place([0,0,0])
for i in range(9): k.vine([-.88+r.uniform(-.03,.02),1.015,-5.38],r.uniform(.28,.72),[-.5,0,1],ledge,.050,.032,GREEN,first=[-1.,.05,r.uniform(-.1,.7)])
potted([-.70,Y,-5.380],.042,.062,'heart','glaze',lin('c9bdb2')/.62,12,.052,.06); potted([-.575,Y,-5.378],.048,.082,'long','clay',CLAY*1.15,18,.085,.09)
k.place([-.47,Y,-5.375],rot(-.15,.18,0)); k.frame(.085,.125,'pic1',lin('a88a52')/.3,.009,.01); t=Shelf([-.30,Y,-5.352],0); t.stack(0,3); k.place([-.04,Y,-5.375],rot(-.13,-.1,0)); k.frame(.10,.075,'pic2',lin('cfc4b4')/.3,.006,.008)
k.place([.17,Y,-5.38]); k.lathe([(0,0),(.018,0),(.020,.03),(.012,.045),(.015,.060),(.010,.078),(.013,.085),(0,.094)],'glaze',lin('8a6a4a')/.6,14); k.place([.25,Y,-5.38]); k.lathe([(0,0),(.022,0),(.023,.038),(.020,.044),(0,.041)],'plain',lin('d6c7a4')/.75,16)
potted([.47,Y,-5.380],.052,.092,'long','glaze',lin('2c5a72')/.6,20,.085,.12,True); k.place([.60,Y,-5.372],rot(-.15,-.15,0)); k.frame(.075,.10,'pic0',lin('5a3a28')/.3,.008,.01); k.place([.75,Y,-5.385]); k.lathe([(0,0),(.012,0),(.013,.02),(.007,.035),(.008,.055),(.004,.06)],'glaze',lin('6a8a7a')/.6,12); k.mark('sill')
# --- the bed: its frame, the linen at its head, the pillows and the rabbit --------------------------------------------------------------------------------------------------------------
k.place([0,0,0]); T=lambda a,b,f=1.: k.box(a,b,'white',WHITE*f*r.uniform(.95,1.04),.05,1.1)
T([-.922,.889,-5.345],[.678,.921,-5.235]); [T([x,0,-5.331],[x+.07,.889,-5.261]) for x in (-.915,.600)]; T([-.845,.80,-5.322],[.600,.889,-5.270]); T([-.845,.10,-5.318],[.600,.19,-5.274])
n=9; w=(1.445)/n; [T([-.845+i*w+.001,.19,-5.312],[-.845+(i+1)*w-.001,.80,-5.284],.94) for i in range(n)]
for x in (-.586,.557): T([x,0,-3.42],[x+.085,.37,-3.33]); T([x-.006,.37,-3.426],[x+.091,.385,-3.324])
T([-.505,.138,-3.398],[.560,.352,-3.352]); T([-.582,.13,-5.265],[-.548,.30,-3.42]); T([.59,.13,-5.265],[.624,.30,-3.42]); k.mark('bed frame')
def drape(z0,z1,half,top,low,cell,tint,rz=0.,n=54,m=9,ruf=.008,bulge=0.,th=0.):   # cloth over the bed from side to side
    a=.045; path=[(-half,low)]+[(-half,low+(top-a-low)*t) for t in np.linspace(.12,1,8)]+[(-half+a*(1-np.cos(q)),top-a+a*np.sin(q)) for q in np.linspace(.3,np.pi/2,5)]; path+=[(x,top) for x in np.linspace(-half+a,0,14)[1:]]; path=np.array(path); path=np.r_[path,(path*[-1,1])[::-1][1:]]; q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; V=np.linspace(0,1,m); ph=r.random(8)*6; P=[]; UV=[]
    for v in V:
        for (x,y),l in zip(path,q):
            e=sum(np.sin(l*(6+5*i)+ph[i]+v*(1.5+i))*np.cos(v*(2+2*i)+ph[i+4]) for i in range(4))*ruf; side=y<top-.02; roll=th*np.sin(np.pi*v)**.6; P.append([x+(np.sign(x)*(e*1.4+roll*.7) if side else 0),y+(0 if side else e*.7+roll+bulge*np.sin(np.pi*v)),z0+(z1-z0)*v+(np.sin(l*7+ph[1])*.006 if 0<v<1 else np.sin(l*5+ph[2])*.010)]); UV.append([(l/.42)%1,(v*(z1-z0)/.42)%1])
    P=np.array(P); w=len(path); G=P.reshape(m,w,3); N=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)).reshape(-1,3); i=np.arange(m*w).reshape(m,w); A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); from sheet import CELL; x0,y0,x1,y1=CELL['bedlinen']; l=np.tile(q,m)/2.44; vv=np.repeat(V*(z1-z0)/.70,w); k.place([0,0,0]); k.add(P,N,np.c_[x0+(x1-x0)*l,y0+(y1-y0)*vv],np.r_[np.c_[A,C,B],np.c_[A,D,C]],tint)
LIN=lin('d9cbc4')/.62; drape(-5.262,-4.60,.592,.552,.27,'linen',LIN,ruf=.004); drape(-4.83,-4.47,.668,.655,.30,'linen',LIN*1.02,ruf=.006,th=.012); k.mark('linen')
for x,y,z,ry,rz in ((-.335,.695,-5.115,.03,.02),(.315,.69,-5.12,-.05,-.03)): k.place([x,y,z],rot(-.80,ry,rz)); k.pillow(.62,.40,.17,'linen',LIN,26,.55,.007,.98)
k.place([-.36,.70,-4.945],rot(-.72,.10,.05)); k.pillow(.44,.34,.15,'quilt',lin('5a3050')/.42,24,.55,.005); k.place([.20,.705,-4.955],rot(-.70,-.10,-.04)); k.pillow(.52,.35,.16,'knit',lin('2f5a5c')/.44,24,.55,.006); k.mark('pillows')
B=lin('8f827c')/.44; O=np.array([-.055,.665,-4.80]); R_=rot(-.12,.12,0)
def b(p,rad,sq,R=np.eye(3),t=1.): k.place(O+R_@np.array(p,float),R_@R); k.ball(rad,'knit',B*t,sq,12,16)
b([0,.055,0],.05,(1,1.15,.9)); b([0,.135,.008],.038,(1,.95,.95)); b([0,.127,.040],.016,(1.1,.8,.8),t=1.12)
for sg in (-1,1): b([sg*.052,.118,.002],.048,(.36,1.35,.22),rot(.12,0,sg*.34),t=.97); b([sg*.050,.060,.022],.034,(.5,1.05,.5),rot(-.5,0,sg*.6)); b([sg*.036,.014,.058],.036,(.62,.55,1.25),rot(0,sg*.35,0)); b([sg*.014,.143,.040],.0042,(1,1,.7),t=.06)
b([0,.133,.054],.0045,(1.3,.8,.7),t=.25); k.mark('rabbit')
# --- her bag on its peg --------------------------------------------------------------------------------------------------------------------------------------------------------------
k.place([-1.265,1.08,-.150],rot(0,np.pi,.02)); k.pillow(.29,.36,.055,'tote',(1,1,1),20,.40,.004,.95); k.place([0,0,0])
for z in (-.168,-.134): k.tube([[-1.34,1.245,z],[-1.325,1.45,z],[-1.27,1.755,-.165],[-1.215,1.45,z],[-1.19,1.245,z]],.006,'cloth',lin('3a3436')/.5,6)
k.place([-1.27,1.77,-.112]); k.box([-.05,-.05,0],[.05,.05,.012],'wood',lin('8a5a34')/.3,.05,.6); k.place([-1.27,1.755,-.14],rot(np.pi/2,0,0)); k.lathe([(0,-.035),(.011,-.035),(.011,-.026),(.007,-.02),(.007,.03)],'metal',lin('8a7444')/.45,10); k.mark('tote')

# --- the corner between the window and the tapestry: a milk crate of records, the turntable on it, a square fan, her photographs on the wall ---------------------------------------------
BL=lin('2a2830')/.5; cx0,cx1,cz0,cz1=-2.225,-1.785,-5.425,-4.825; k.place([0,0,0])
def lattice(a,u,v,n):                                    # one side of the crate: a rim and slanting bars, of plastic
    a,u,v,n=(np.array(q,float) for q in (a,u,v,n)); t=.012; bar=lambda p,q,w: k.tube([p,q],w,'cloth',BL,4)
    for p,q in ((a,a+u),(a+v,a+u+v),(a,a+v),(a+u,a+u+v),(a+v*.33,a+u+v*.33),(a+v*.66,a+u+v*.66)): bar(p,q,.012)
    m=8
    for r_ in range(3):
        for i_ in range(m): lo=a+v*(r_*.33); bar(lo+u*i_/m,lo+u*(i_+1)/m+v*.33,.0045); bar(lo+u*(i_+1)/m,lo+u*i_/m+v*.33,.0045)
lattice([cx0,.02,cz1],[cx1-cx0,0,0],[0,.45,0],[0,0,1]); lattice([cx1,.02,cz0],[0,0,cz1-cz0],[0,.45,0],[1,0,0]); lattice([cx0,.02,cz0],[0,0,cz1-cz0],[0,.45,0],[-1,0,0]); k.box([cx0,.0,cz0],[cx1,.02,cz1],'cloth',BL,.1,.5)
z=cz0+.03; i_=0
while z<cz1-.03:                                         # the records in it, on edge, one behind the other, leaning a little back
    w=r.uniform(.0035,.006); c=mute(lin(SPINES[nxt()][0]))/.5; k.place([-2.165,.025,z],rot(-.05+r.normal(0,.01),0,0)); k.box([0,0,0],[.315,.315,w],'cloth',c,.08,.5,tints={'+y':lin('b7a98c')/.5}); z+=w+r.uniform(.001,.012); i_+=1
k.place([-2.16,.03,cz1-.028],rot(-.06,0,0)); k.side([0,0,0],[.315,0,0],[0,.315,0],'pic1',(1,1,1),.05)
k.place([-2.225,.485,-5.40]); k.box([0,0,0],[.44,.105,.52],'wood',lin('5a3a2a')/.3,.04,.6); k.box([.0,.105,0],[.44,.112,.52],'cloth',lin('2c2a2e')/.5,.05,.4)
k.place([-2.02,.600,-5.15]); k.lathe([(.158,0),(.160,.004),(.160,.018),(.150,.020),(0,.020)],'metal',lin('77747a')/.45,40); k.lathe([(.151,.020),(.152,.023),(.140,.0235),(.120,.0238),(.100,.0236),(.052,.0238),(.050,.0238)],'cloth',lin('16151a')/.5,48); k.lathe([(.050,.0242),(.004,.0242),(.003,.034),(0,.034)],'plain',lin('a3543a')/.75,24)
k.place([-1.845,.597,-5.31]); k.lathe([(.028,0),(.028,.014),(.018,.018),(.012,.045),(0,.047)],'metal',lin('8d8a8c')/.45,16); k.tube([[0,.040,-.03],[0,.042,.03],[-.012,.040,.13],[-.055,.032,.205]],.0045,'metal',lin('b5b1b0')/.45,7); k.place([-1.905,.624,-5.100],rot(0,-.35,0)); k.box([-.009,-.006,-.012],[.009,.008,.022],'cloth',lin('202024')/.5,.05)
CR=lin('cfc3b2')/.62; k.place([-1.29,0,-4.44],rot(0,.42,0)); H=.44; hw=.215; dp=.17
def rounded(n=44,p=4.2): a=np.linspace(0,2*np.pi,n+1); c_,s_=np.cos(a),np.sin(a); return np.c_[np.sign(c_)*np.abs(c_)**(2/p),np.sign(s_)*np.abs(s_)**(2/p)],a
R4,a_=rounded(); CY=.245
def ring(rows,cell,tint):                                # rings that go from the shell's square mouth to its round one
    P=np.concatenate([np.c_[q[0][:,0],q[0][:,1]+CY,np.full(len(a_),q[1])] for q in rows]); m=len(a_); G=P.reshape(len(rows),m,3); N=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0)).reshape(-1,3); mid=np.array([0,CY,0]); sg=np.sign((N*(P-mid)).sum(1)); 
    F=[]
    for q in range(len(rows)-1):
        for j in range(m-1): p=q*m+j; F+=[[p,p+1,p+m+1],[p,p+m+1,p+m]]
    from sheet import CELL; x0_,y0_,x1_,y1_=CELL[cell]; k.add(P,N,np.c_[x0_+(x1_-x0_)*np.tile(np.linspace(0,1,m),len(rows)),y0_+(y1_-y0_)*np.repeat(np.linspace(0,1,len(rows)),m)],F,tint)
C1=np.c_[np.cos(a_),np.sin(a_)]; SQ=R4*[hw,CY-.03]
ring([(SQ*.90,-dp),(SQ*.985,-dp+.010),(SQ,-dp+.03),(SQ,-.04),(SQ,.0),(SQ,dp-.03),(SQ*.985,dp-.010),(SQ*.94,dp)],'white',CR*.9)
ring([(SQ*.94,dp),(SQ*.6+C1*.172*.4,dp+.001),(C1*.172,dp)],'white',CR*.9); ring([(C1*.172,dp),(C1*.166,dp-.012),(C1*.163,-.03),(C1*.160,-dp+.02)],'white',CR*.55)
k.place(k.at,k.R); base=k.at.copy(); Rb=k.R.copy()
for q in np.linspace(.025,.160,9): k.place(base,Rb); k.tube(np.c_[np.cos(np.linspace(0,2*np.pi,33))*q,np.sin(np.linspace(0,2*np.pi,33))*q+CY,np.full(33,dp-.018)],.0016,'metal',CR*.8,4)
for q in np.linspace(0,np.pi,7)[:-1]: k.place(base,Rb); k.tube([[np.cos(q)*.163,np.sin(q)*.163+CY,dp-.020],[-np.cos(q)*.163,-np.sin(q)*.163+CY,dp-.020]],.0018,'metal',CR*.8,4)
for q in range(4):                                       # its blades, still
    k.place(base+Rb@np.array([0,CY,.03]),Rb@rot(0,0,q*np.pi/2+.4)@rot(.5,0,0)); k.side([-.045,.02,0],[.09,0,0],[0,.125,0],'metal',lin('6d727c')/.45,.04)
k.place(base+Rb@np.array([0,CY,.055]),Rb@rot(np.pi/2,0,0)); k.lathe([(.028,-.03),(.028,.01),(.020,.018),(0,.019)],'metal',CR*.6,14); k.place(base,Rb)
for x in (-.15,.15): k.box([x-.02,0,-.10],[x+.02,.032,.10],'cloth',lin('3a3638')/.5,.06,.4)
def photo(x,y,w,h,cell,tilt,z=-5.494): k.place([x,y,z],rot(0,0,tilt)); k.box([-w/2,-h/2,0],[w/2,h/2,.0018],'plain',lin('cfc4ba')/.75,.05,.4); b_=.012; k.side([-w/2+b_,-h/2+b_*2.6,.0024],[w-2*b_,0,0],[0,h-b_*3.6,0],cell,(1,1,1),.05); [ (k.place([x+np.cos(tilt)*sx-np.sin(tilt)*(h/2-.009),y+np.sin(tilt)*sx+np.cos(tilt)*(h/2-.009),z+.004]),k.ball(.0045,'metal',lin('b8924a')/.45,n=5,m=8)) for sx in (-w/2+.01,w/2-.01)]
photo(-2.13,1.72,.17,.23,'label1',.03); photo(-1.93,1.86,.19,.25,'delft',-.04); photo(-2.08,1.40,.18,.22,'label0',-.02); photo(-1.88,1.52,.15,.18,'pic1',.05); photo(-1.15,1.95,.17,.23,'label2',.03); photo(-1.17,1.62,.16,.19,'pic0',-.05); photo(-1.90,1.18,.17,.21,'label2',.04); photo(-1.16,1.33,.16,.20,'label1',.02); photo(-1.68,1.30,.15,.19,'delft',-.03); k.mark('window corner')
k.save('maya.solid.npz')
