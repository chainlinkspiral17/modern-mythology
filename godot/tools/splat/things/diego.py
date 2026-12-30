"""diego.py: what lies about in Diego's room, as things (draft 1, 2026-12-30), from Andy's paintings v002, v004, v005, v012: his desk with the schoolbooks, the laptop and the lamp, his boots, the packed bag with books on it, the pillows."""
import numpy as np; import sheet_diego
from kit import Kit,lin,rot,loft
k=Kit(5); r=k.r; P0=np.zeros(3); up=lambda *a: np.array(a,float); OAK=lin('70523e')/.30; DARK=lin('3c3a38')/.5; ALU=lin('8d8a86')/.45; LIN=lin('c4bdae')/.5
def at(x,y,z,R=None): k.place([x,y,z],R); return k
FLAT=np.array([[0,0,-1.],[1,0,0],[0,-1,0]])                  # a book on its back: its spine to the west (the chair), its title the right way up from there
def lying(x,z,y,w,h,d,sp,cov=None,turn=0.):                  # x its spine, z its head
    R=rot(0,turn,0)@FLAT; at(x,y,z,R); c=lin(sheet_diego.BOOKS[sp][0])/.5; k.book(w,h,d,'spine%d'%sp,c)
    if cov is not None: at(x,y+w+.0006,z,rot(0,turn,0)); k.side([.003,0,-.003],[d-.006,0,0],[0,0,-(h-.006)],cov,(1,1,1),.04)
# the desk: planks with a worn front edge
for i in range(5): z0=-3.485; k.place(P0); a=1.522+i*.1164; k.box([a,.7165,z0],[a+.1158,.7225,-2.435],'oak',OAK*r.uniform(.9,1.1),.05,.5)
k.box([1.520,.688,-3.487],[1.5235,.7222,-2.433],'oak',OAK*.95,.05,.5); k.box([1.5235,.688,-3.4885],[2.10,.7222,-3.484],'oak',OAK*.95,.05,.5); k.mark('desk')
T=.7228; lying(1.735,-3.135,T,.036,.300,.235,1,None,.03); lying(1.742,-3.150,T+.0365,.042,.285,.225,0,'cover0',-.05); k.mark('schoolbooks')
at(1.955,T,-3.085); k.lathe([(0,0),(.066,0),(.070,.006),(.066,.014),(.030,.020),(.016,.030),(.013,.060),(.019,.075),(.013,.090),(.012,.215),(.018,.222),(.012,.23)],'metal',lin('453c35')/.45,28); at(1.955,T+.205,-3.085); k.lathe([(.148,0),(.149,.004),(.092,.178),(.091,.180)],'cloth',lin('d2c6ae')/.5,40); k.lathe([(.146,.002),(.090,.178)],'cloth',lin('dfd2b6')/.5,40); k.mark('lamp')
k.place(P0); k.box([1.676,T,-3.055],[1.902,T+.014,-2.745],'plain',ALU*.55,.05,.6); k.box([1.752,T+.0142,-3.040],[1.888,T+.0152,-2.760],'cloth',DARK*.8,.05,.4)
for a in range(5):
    for b in range(11): x=1.757+a*.0262; z=-3.036+b*.0252; k.box([x,T+.0152,z],[x+.0222,T+.0180,z+.0214],'cloth',DARK*r.uniform(1.0,1.2),.05,.3)
k.box([1.688,T+.0142,-2.955],[1.742,T+.0148,-2.845],'plain',ALU*.55*.88,.05,.5); L=rot(0,0,-.12); at(1.900,T+.013,-3.055,L); k.box([0,0,0],[.007,.212,.310],'plain',ALU*.55*.9,.05,.6); at(1.8994,T+.013,-3.055,L@rot(0,-np.pi/2,0)); k.side([.004,.004,.0006],[.302,0,0],[0,.204,0],'cloth',DARK*.7,.05,.3); k.side([.014,.016,.0012],[.282,0,0],[0,.182,0],'screen',(1.6,1.6,1.6),.05); k.mark('laptop')
lying(1.80,-2.50,T,.014,.21,.155,3,None,.10); at(1.80,T+.0148,-2.50,rot(0,.10,0)); k.side([.004,0,-.006],[.147,0,0],[0,0,-.198],'pages',lin('d3cbb9')/.62,.04,.6); at(1.612,T+.0006,-2.505,rot(0,-.12,0)); k.side([0,0,0],[.150,0,0],[0,0,-.215],'plain',lin('d6ccb6')/.75,.04,.6)
for i in range(11): k.side([.014,.0004,-.018-i*.0165],[.120*r.uniform(.6,1),0,0],[0,0,-.0035],'plain',lin('4a4e60')/.75,.05,.3)
at(1.70,T+.0045,-2.60,rot(.06,.5,0)); k.tube([[0,0,-.07],[0,0,.055],[0,0,.066]],[.0042,.0042,.0012],'glaze',lin('2d4a7a')/.62,8); k.mark('papers')
# his boots: a sole, a foot, a shaft that slumps, laces
def boot(x,z,yaw,side,lean):
    R=rot(0,yaw,0); a=np.linspace(0,2*np.pi,26,endpoint=False); LEA=1.7*lin('60483a')/.5; SOLE=lin('2c211b')/.5; at(x,0,z,R)
    def out(t): return np.interp(t,[0,.12,.35,.62,.85,1],[.028,.036,.033,.047,.040,.012])       # half its width, heel to toe
    zz=lambda t: -.085+t*.285; mid=lambda t: side*.012*np.sin(t*np.pi)
    def foot(g,y): t=(1-np.cos(np.linspace(0,np.pi,14)))/2; L=[(mid(q)+out(q)*g,y,zz(q)) for q in t]; Rr=[(mid(q)-out(q)*g,y,zz(q)) for q in t[::-1][1:-1]]; return np.array(L+Rr)
    loft(k,[foot(1.05,0),foot(1.10,.004),foot(1.10,.018),foot(1.02,.022)],'leather',SOLE,(3,.2)); k.box([-.034,0,-.088],[.034,.012,-.02],'leather',SOLE*.9,.05,.4)
    H=np.interp((foot(1,0)[:,2]+.085)/.285,[0,.15,.42,.60,.80,1.],[.095,.105,.092,.066,.052,.030]); rings=[]
    for f in (0,.25,.5,.72,.88,1.): b=foot(1.0*(1-.62*f**3.0),0); b[:,1]=.021+H*np.sin(f*np.pi/2)**.8; rings.append(b+np.c_[0*H,0*H,-.0*H])
    loft(k,rings,'leather',LEA,(2,1),(False,True)); q=[]
    for j,y in enumerate(np.linspace(.055,.195,9)): f=j/8; sq=1+.05*np.sin(j*2.1+x*20); q.append(np.c_[np.cos(a)*(.040+.006*f)*sq+lean*f**1.6*.03,np.full(26,y)+.007*np.sin(a*1+1.2)*f,np.sin(a)*(.056+.002*f)/sq-.024-.012*f])
    loft(k,q,'leather',LEA*.95,(2,1),(False,False)); inn=[p*[.90,1,.90]+[0,-.002,-.0024] for p in q[::-1]]; loft(k,inn,'leather',LEA*.35,(2,1),(False,True)); k.tube(np.r_[q[-1],q[-1][:1]],.0042,'leather',LEA*.8,7)
    tg=[(p,s) for p in np.linspace(0,1,6) for s in (1,-1)]; pt=lambda f,s: up(s*(.017+.004*f)+lean*f**2*.012,.088+f*.090,.040-f*.018)
    k.tube([pt(p,s)+up(0,0,.004) for i,(p,s) in enumerate(tg)],.0021,'cloth',lin('3a2a20')/.5,5); [k.tube([pt(p,-1),(pt(p,-1)+pt(p,1))/2+up(0,.002,.007),pt(p,1)],.0021,'cloth',lin('3a2a20')/.5,5) for p in np.linspace(0,1,6)]
    k.tube([pt(1,1),pt(1,1)+up(.03,-.02,.02),pt(1,1)+up(.045,-.085,.02),pt(1,1)+up(.05,-.165,.045)],.0019,'cloth',lin('3a2a20')/.5,5)
boot(.80,-2.33,1.05,1,1.); boot(.875,-2.205,.72,-1,-.6); k.mark('boots')
# the bag that is packed already, and what doesn't fit in it
CAN=1.5*lin('4a4a38')/.5; CX,CZ=1.37,-1.76; a=np.linspace(0,2*np.pi,44,endpoint=False); at(CX,0,CZ,rot(0,.12,0)); q=[]; ph=r.random(8)*6
for j,y in enumerate(np.linspace(0,1,15)):
    e=np.interp(y,[0,.06,.25,.55,.80,.94,1.],[.80,.93,1.02,1.,.88,.60,.30]); c,s=np.cos(a),np.sin(a); se=(np.abs(c)**3.2+np.abs(s)**3.2)**(-1/3.2); fold=1+.022*np.sin(a*7+ph[0]+y*4)+.018*np.sin(a*13+ph[1]-y*7)+.012*np.sin(a*23+ph[2]+y*11); q.append(np.c_[c*se*.275*e*fold,np.full(44,y*.262)+.010*np.sin(a*3+ph[3])*y+.006*np.sin(a*9+ph[4])*y,s*se*.265*e*fold])
loft(k,q,'canvas',CAN,(4,1.)); k.tube([[-.24,.06,.18],[-.30,.10,.10],[-.315,.13,-.02],[-.29,.10,-.13],[-.23,.05,-.19]],.011,'canvas',CAN*.8,8); k.tube([[-.05,.255,-.21],[-.04,.29,-.10],[-.03,.292,.08],[-.04,.255,.20]],.010,'canvas',CAN*.85,8);
for (w,h,d,sp,tn,x,z,y) in ((.030,.24,.18,4,.5,1.27,-1.62,.262),(.032,.25,.185,2,.12,1.28,-1.60,.293),(.020,.21,.15,3,.9,1.20,-1.60,.326)): lying(x,z,y,w,h,d,sp,{2:'cover2',3:'cover3'}.get(sp),tn)
k.mark('bag')
# pillows and the sheet drawn over the mattress
a=np.linspace(0,2*np.pi,72,endpoint=False); c,s_=np.cos(a),np.sin(a); se=(np.abs(c)**9+np.abs(s_)**9)**(-1/9); q=[]; k.place(P0)
for x in np.linspace(-2.005,-1.36,16): f=1+.004*np.sin(a*17+x*9)+.003*np.sin(a*31-x*14); q.append(np.c_[np.full(72,x),.462+s_*se*.121*f,-3.051+c*se*.468*f])
loft(k,q,'cloth',LIN*.86,(5,1)); q=[]                          # and its hem, thrown back over the covers and hanging down at both sides
for i,u in enumerate(np.linspace(-1,1,64)):
    z=-3.055+np.sign(u)*min(abs(u)*.62,.515); y=.652-max(0,abs(u)*.62-.50)**1.*1.9+.007*np.sin(u*9)+.004*np.sin(u*23+1); cx=-1.415+.030*np.sin(u*2.2+.4)+.012*np.sin(u*11); w=.150+.022*np.sin(u*5+1); b=np.linspace(0,2*np.pi,40,endpoint=False); th=.017+.006*np.sin(u*7+2); n_=np.array([0,np.cos(min(1.45,max(0,abs(u)*.62-.44)*13)),np.sign(u)*np.sin(min(1.45,max(0,abs(u)*.62-.44)*13))])
    q.append(np.array([[cx+np.cos(t)*w,y,z]+n_*(np.sin(t)*th+.008*np.sin(t*0+np.cos(t)*7+u*6)+.005*np.sin(np.cos(t)*15-u*17)) for t in b]))
loft(k,q,'cloth',LIN*.92,(1,4)); k.place(P0); at(-1.70,.665,-2.88,rot(-np.pi/2,0,0)@rot(0,0,np.pi/2+.06)); k.pillow(.60,.42,.17,'cloth',LIN*1.05); at(-1.86,.70,-3.27,rot(-np.pi/2,0,0)@rot(.0,.25,0)@rot(0,0,np.pi/2-.05)); k.pillow(.56,.40,.16,'cloth',LIN); at(-1.775,.795,-3.13,rot(-np.pi/2,0,0)@rot(.05,.27,0)@rot(0,0,np.pi/2+.16)); k.pillow(.46,.40,.20,'cloth',1.5*lin('3c4a66')/.5,n=30,pw=.5,rough=.010); k.mark('pillows')
k.save('diego.solid.npz')
