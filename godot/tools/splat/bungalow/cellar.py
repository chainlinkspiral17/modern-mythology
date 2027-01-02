"""cellar.py: bottles that differ, with labels one can read (draft 1, 2027-01-02). For a bar's shelf: D'Ambrosio's, Dante's office. Every house on a label is made up."""
import numpy as np,cv2
from kit import S,V
from joinery import arc,cut,CRYSTAL
from lived import write
pi=np.pi
SHAPE=dict(bordeaux=[(.0135,.300),(.0150,.298),(.0150,.290),(.0135,.286),(.0135,.222),(.018,.205),(.032,.190),(.0375,.176),(.0375,.006),(.034,0)],burgundy=[(.0135,.295),(.0150,.292),(.0150,.284),(.0135,.280),(.0140,.230),(.020,.185),(.034,.140),(.0405,.110),(.0410,.006),(.037,0)],
 rye=[(.0130,.265),(.0160,.262),(.0160,.246),(.0135,.243),(.0135,.205),(.022,.192),(.037,.182),(.0410,.168),(.0410,.006),(.038,0)],cognac=[(.0130,.250),(.0155,.247),(.0155,.232),(.0130,.229),(.0130,.155),(.020,.135),(.044,.108),(.054,.078),(.055,.030),(.050,.004),(.045,0)],
 gin=[(.0150,.235),(.0180,.232),(.0180,.212),(.0150,.209),(.0160,.192),(.036,.180),(.0430,.168),(.0400,.006),(.037,0)],amaro=[(.0125,.290),(.0145,.287),(.0145,.276),(.0125,.273),(.0130,.215),(.019,.180),(.030,.150),(.0330,.132),(.0330,.006),(.030,0)],
 champagne=[(.0150,.310),(.0165,.306),(.0175,.290),(.0155,.282),(.0145,.262),(.019,.215),(.034,.165),(.0430,.135),(.0440,.006),(.040,0)],square=[(.0140,.245),(.0165,.242),(.0165,.222),(.0140,.219),(.0140,.190),(.030,.178),(.0400,.166),(.0400,.006),(.037,0)])
GLASS_=dict(green=(.55,1.15,.42),brown=(1.5,.62,.20),clear=(1.35,1.2,1.0),amber=(1.9,.80,.18),red=(1.7,.20,.16),dark=(.6,.7,.5),gold=(1.9,1.15,.40))
LABELS=[('bordeaux','green','CHATEAU MERIDEN','1961','paper'),('burgundy','green','CLOS DES ORMES','1964','paper'),('rye','amber','OLD LEVEE','STRAIGHT RYE','cream'),('cognac','amber','DELACROIX-VEY','V.S.O.P.','gold'),('gin','clear','HARROW & PELL','LONDON DRY','blue'),('amaro','dark','AMARO SANTORO','DAL 1888','red'),('champagne','dark','VEUVE LACOMBE','BRUT','gold'),('square','amber','KINGFISHER','KENTUCKY BOURBON','black'),('bordeaux','green','CASA BELMONTE','RISERVA','paper'),
 ('rye','brown','TIDEWATER','DARK RUM','red'),('gin','clear','ST. ALDATE','DRY GIN','green'),('square','gold','GLEN MORRACH','SINGLE MALT','cream'),('amaro','red','ROSSO VESPER','APERITIVO','paper'),('cognac','gold','MAISON D ARC','CALVADOS','paper'),('burgundy','dark','VIGNA DEL FIUME','1959','cream'),('rye','clear','POLARIS','VODKA','blue')]
TONE=dict(paper=(.60,.54,.42),cream=(.62,.53,.36),gold=(.42,.27,.08),blue=(.10,.16,.30),red=(.34,.045,.035),black=(.028,.026,.024),green=(.07,.18,.10))
def label(top,low,c):
    dark=sum(TONE[c])<.75; ink=(.62,.48,.22) if dark else (.05,.030,.020)
    def fn(a,u,v,r):
        W,H=u[-1],v[-1]; a=a*0+np.array(TONE[c],'f'); n=cv2.resize(r.random((6,8)).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)[...,None]; a=a*(.90+.2*n); k=a.shape[1]/W; a=np.ascontiguousarray(a.astype('f')); cv2.rectangle(a,(int(.0035*k),int(.0035*k)),(int(a.shape[1]-.0035*k),int(a.shape[0]-.0035*k)),tuple(map(float,ink)),max(1,int(.0005*k)))
        h=min(.0115,W*1.55/max(len(top),1)); a=write(a,u,v,top,(W/2,H*.40),h,f='Cinzel-Regular.ttf',ink=ink,worn=0); a=write(a,u,v,low,(W/2,H*.68),h*.68,f='IMFellEnglish-Regular.ttf',ink=ink,worn=0); cv2.ellipse(a,(a.shape[1]//2,int(a.shape[0]*.17)),(int(.006*k),int(.0045*k)),0,0,360,tuple(map(float,ink)),max(1,int(.0006*k)),cv2.LINE_AA); return a
    return fn
def bottle(R,at,i,turn=0.,full=None,back=0.,k=1.,res=700):
    """the i-th of LABELS, its label turned to +z and by turn from there; back: how much light comes through it from behind"""
    sh,g,top,low,c=LABELS[i%len(LABELS)]; p=np.array(SHAPE[sh])*k; t=np.array(GLASS_[g]); x,y,z=at; h=p[0,1]; f=.70 if full is None else full; L=f*h
    def depth(a,u,v,r):
        """where the liquid stands it glows, above it the glass is thin"""
        yy=np.interp(v,np.linspace(0,v[-1],len(p)),p[:,1])[:,None]; s=np.abs(np.sin(u/u[-1]*2*pi))[None]; return a*((.45+.8*(yy<L))*(1+.5*s*back))[...,None]
    R.lathe(arc(*p[:-1]) if 0 else p,at,S('plain',.035+.10*back,t,res=260,gloss=6.,dull=.06,fn=depth),n=22)
    cap=TONE['gold'] if sh in ('champagne','cognac') else [(.20,.03,.03),(.03,.03,.03),(.25,.16,.05)][i%3]; n=.072*k if sh in ('bordeaux','burgundy','champagne') else .022*k; rr=np.interp(h-n,p[::-1,1],p[::-1,0]); R.lathe([(0,h+.0012),(p[0,0]+.0008,h+.001),(p[1,0]+.0008,p[1,1]),(p[2,0]+.0008,p[2,1]),(p[3,0]+.0008,p[3,1]),(rr+.0008,h-n)],at,S('plain',1.,np.array(cap),res=260,gloss=3.,dull=.25),n=18)
    lo,hi=(.030*k,.105*k) if sh not in ('cognac','gin','square') else (.030*k,.088*k); q=[]
    for yy in np.linspace(hi,lo,5): q.append((np.interp(yy,p[::-1,1],p[::-1,0])+.0006,yy))
    R.lathe(q,at,S('plain',1.,res=res,fn=label(top,low,c),gloss=.5,dull=.4),n=26,turn=turn-.29*2*pi,arc=(0,.58)); return p[:,0].max()
def shelf(R,x0,x1,y,z,seed=0,back=1.,gap=.012,res=700,deep=.0,glasses=.25):
    """a row of them from x0 to x1, standing at z, some glasses between; looked at from +z"""
    r=np.random.default_rng(seed); x=x0; last=-1
    while x<x1-.05:
        if r.random()<glasses:
            for _ in range(int(r.integers(2,5))):
                if x>x1-.08: break
                from joinery import stem,tumbler
                (stem(R,(x+.036,y,z),.16,.032,n=24) if r.random()<.6 else tumbler(R,(x+.036,y,z),.09,.033)); x+=.078
            continue
        i=int(r.integers(len(LABELS))); i=i if i!=last else i+1; last=i
        for _ in range(int(r.choice([1,1,2]))):
            w=max(a for a,_ in SHAPE[LABELS[i%len(LABELS)][0]]); 
            if x+2*w>x1: break
            bottle(R,(x+w,y,z+r.uniform(-.008,.008)+deep*(w-.04)),i,turn=r.normal(0,.10),full=r.uniform(.35,.88),back=back,res=res); x+=2*w+gap+r.uniform(0,.012)
