"""fine.py: what a fine room is made of (D'Ambrosio's, Dante's office), drawn at the size it lies there: mahogany, marble, red hide (draft 1, 2027-01-02).
  python3 fine.py [NAME …]     writes SET_WORK/bung/tex/NAME.png and its line in meta.json, as cloths.py does
The colours are the author's own, read off his ten paintings of the dining room."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
from cloths import noise,rough,put,lin,fbm
import numpy as np,cv2
pi=np.pi
def mahog():
    """a sheet of mahogany, grain upright, sawn on the quarter: the grain leans one way, then the other, in bands a finger wide, so the light takes them in turn. 1.2 m by 2.6"""
    R=np.random.default_rng(31); S=1200; w,h=1440,3120; y,x=np.mgrid[0:h,0:w].astype('f'); x/=S; y/=S
    u=x+.012*np.sin(y*1.1+.6)+.0035*np.sin(y*3.1+2.)+rough(R,h,w,((420,.010),(160,.003)),9.)
    b=u/.021+rough(R,h,w,((260,1.5),(90,.5)),7.); rib=np.sin(b*2*pi)*.5+.25*np.sin(b*3.3*pi+1.); rib*=.55+.9*np.clip(rough(R,h,w,((520,1.),(200,.6)),3.)+.5,0,1)
    line=rough(R,h,w,((2,.55),(5,.6),(11,.5)),70.); tone=rough(R,h,w,((480,.8),(200,.5)),4.); fid=rough(R,h,w,((46,1.),),.22)*np.clip(rough(R,h,w,((380,2.),),2.),0,1)
    p=(R.random((h//26,w//2)).astype('f')>.93).astype('f'); p=cv2.resize(p,(w,h),interpolation=cv2.INTER_LINEAR)
    k=.13*rib+.30*line+.34*tone+.10*fid-.34*p; a=lin((128,92,72))*np.exp(k)[...,None]; a*=np.exp(np.stack([tone*.05+rib*.01,-tone*.02-.05*line,-tone*.10-.16*line],2)); put('mahog',a,S=S,frac=False)
def marble():
    """cream marble, gold and grey veins. 1.6 m by 1.0"""
    R=np.random.default_rng(32); S=1000; w,h=1600,1000; a=fbm(R,h,w,420,6); b=fbm(R,h,w,300,6); c=fbm(R,h,w,500,5); a=a+.10*noise(R,h,w,60); v=np.exp(-(np.abs(a+.25*b)/.030)**.75); v2=np.exp(-(np.abs(b-.10+.3*c)/.022)**.9)*np.clip(c*3+.4,0,1); cl=np.clip(.5+c*1.6,0,1); n=rough(R,h,w,((3,.03),(9,.03)))
    q=lin((226,214,192))*(1-.16*cl)[...,None]; q=q*(1-.55*v[...,None])+lin((150,112,70))*.55*v[...,None]; q=q*(1-.45*v2[...,None])+lin((120,112,104))*.45*v2[...,None]; put('marble',q*(1+n)[...,None],S=S,frac=False)
def hide():
    """oxblood leather, sat in: darker where it creases, rubbed where it is touched. .8 m by .8"""
    R=np.random.default_rng(33); S=1200; n=960; c=np.zeros((n,n),'f')
    for _ in range(70):
        p=R.uniform(0,n,2); t=R.uniform(0,pi); P=[p]
        for _ in range(R.integers(5,26)): t+=R.normal(0,.35); p=p+12*np.array([np.cos(t),np.sin(t)]); P.append(p)
        cv2.polylines(c,[np.array(P).astype(np.int32)],False,float(R.uniform(.25,1.)),1,cv2.LINE_AA)
    c=cv2.GaussianBlur(c,(0,0),1.5); t=rough(R,n,n,((330,.5),(120,.3),(40,.12),(6,.06))); a=lin((128,42,44))*np.exp(t-.5*c+.22*np.roll(c,3,0))[...,None]; put('hide',a,S=S,frac=False)
def pile():
    """velvet: its nap brushed this way and that. 1 m by 1"""
    R=np.random.default_rng(34); S=900; n=900; t=rough(R,n,n,((200,.5),(80,.45),(30,.25)),1.6)+rough(R,n,n,((2,.16),(4,.12))); put('pile',lin((120,34,42))*np.exp(t*.9)[...,None],S=S,frac=False)
def deskhide():
    """the top of a desk: dark hide, waxed for forty years, scuffed brown where the arms go. 1 m by .6"""
    R=np.random.default_rng(35); S=1300; w,h=1300,780; t=rough(R,h,w,((420,.5),(150,.35),(50,.16),(14,.10),(3,.10))); s=np.zeros((h,w),'f')
    for _ in range(260): p=R.uniform(0,1,2)*[w,h]; a=R.normal(.2,.7); l=R.exponential(40)+8; q=p+l*np.array([np.cos(a),np.sin(a)]); cv2.line(s,tuple(map(int,p)),tuple(map(int,q)),float(R.uniform(.2,1)),1,cv2.LINE_AA)
    s=cv2.GaussianBlur(s,(0,0),.8); b=np.clip(rough(R,h,w,((300,1.),(90,.8)))+.1,0,1)[...,None]; a=lin((62,54,46))*(1-b)+lin((96,66,44))*b; put('deskhide',a*np.exp(t*.8+.45*s)[...,None],S=S,frac=False)
def ledger():
    """the front page of the river town's own paper, folded once: set in type, its words made up for this room. .42 m by .32"""
    from PIL import Image,ImageDraw,ImageFont
    R=np.random.default_rng(36); k=4200; w,h=int(.42*k),int(.322*k); im=Image.new('L',(w,h),236); d=ImageDraw.Draw(im); F=lambda b,s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf'%('Bold' if b else 'Regular'),s)
    def mid(y,t,f): d.text(((w-d.textlength(t,font=f))/2,y),t,font=f,fill=26)
    mid(20,'THE RIVER LEDGER',F(1,150)); d.line((50,196,w-50,196),fill=40,width=3); f=F(0,27); d.text((56,204),'EVENING EDITION',font=f,fill=40); mid(204,'RAIN BEFORE MIDNIGHT. RIVER STAGE 11.2 FEET AND RISING',f); t='TWO BITS'; d.text((w-56-d.textlength(t,font=f),204),t,font=f,fill=40); d.line((50,242,w-50,242),fill=40,width=3)
    mid(256,'HARBOR BOARD VOTES ON THE EAST WHARF',F(1,70)); mid(340,'Old families want the landing kept. Boat owners ask for one more season.',F(0,38))
    say=('The board met behind closed doors for the third night. A clerk who keeps the minutes said the motion was read twice and that nobody at the table would second it. The landing has stood since the levee was raised, and the men who work it say the pilings will see them out. '
         'A surveyor walked the wharf on Tuesday with a lantern and a length of chain. He wrote down the numbers of eleven pilings and would not say which ones. Water stood over the lower step by supper time. The ferry ran late and then did not run. '
         'At the market the talk was of the lights seen on the far bank. No lamp has burned there since the cannery shut. The constable rowed over and found a table laid for four, the candles still soft. He ate nothing, he said, and rowed home. '
         'Owners of the excursion boats met at the hotel. Supper guests are up by a third since spring, and a kitchen on the water pays tax to nobody until the board decides which side of the river it floats on. The question has been put off until the new year. ').split()
    n=6; g=26; cw=(w-100-g*(n-1))/n; f=F(0,25); i=0; pic=(1,3)                          # six columns, a picture over two of them
    for c in range(n):
        x=50+c*(cw+g); y=404
        if c: d.line((x-g/2,y,x-g/2,h-20),fill=120,width=1)
        if c in (pic[0],pic[0]+1): y+=352
        if c in (0,3,5): t={0:'CLERK SAYS MINUTES|ARE MISSING',3:'TABLE LAID FOR FOUR|ON EMPTY BANK',5:'FERRY HELD|BY FOG'}[c]; [d.text((x,y+j*34),q,font=F(1,25),fill=26) for j,q in enumerate(t.split('|'))]; y+=80
        while y<h-30:
            L=[]
            while True:
                q=say[i%len(say)]
                if d.textlength(' '.join(L+[q]),font=f)>cw: break
                L.append(q); i+=1
            sp=(cw-sum(d.textlength(q,font=f) for q in L))/max(len(L)-1,1); u=x
            for q in L: d.text((u,y),q,font=f,fill=34); u+=d.textlength(q,font=f)+sp
            y+=27.5
    a=np.asarray(im).astype('f'); x0=int(50+cw+g); pw=int(2*cw+g); ph=330; yy,xx=np.mgrid[0:ph,0:pw].astype('f'); sky=190-.18*yy+18*np.sin(xx*.013+1); wat=92+46*np.sin(yy*.5+3*np.sin(xx*.02))*(yy>210); P=np.where(yy<205,sky,wat)          # the landing, in dots: piles, a shed, a boat with two stacks
    Q=np.zeros((ph,pw),np.uint8); cv2.rectangle(Q,(0,188),(260,206),255,-1); [cv2.rectangle(Q,(u,200),(u+9,262),255,-1) for u in range(8,260,34)]; cv2.rectangle(Q,(40,120),(150,190),255,-1); cv2.fillPoly(Q,[np.array([[30,122],[95,86],[160,122]])],255); cv2.fillPoly(Q,[np.array([[300,206],[520,206],[505,232],[318,232]])],255); cv2.rectangle(Q,(325,160),(492,206),255,-1); [cv2.rectangle(Q,(u,96),(u+12,162),255,-1) for u in (352,392)]; P=np.where(Q>0,48+26*(np.sin(xx*.35)>.6),P)
    c=np.cos(.785); dot=(np.sin((xx*c+yy*c)*.95)*np.sin((xx*c-yy*c)*.95)+1)/2*255; a[404:404+ph,x0:x0+pw]=np.where(P>dot*.86+8,226,52); a=cv2.GaussianBlur(a,(0,0),.7); g=rough(R,h,w,((500,.05),(160,.03),(3,.02))); fold=1-.10*np.exp(-((np.arange(h)[:,None]-h*.985)/14)**2); e=np.minimum(np.minimum(np.arange(w)[None],w-1-np.arange(w)[None]),np.minimum(np.arange(h)[:,None],h-1-np.arange(h)[:,None]))
    col=lin((232,216,182))*(a/236.)[...,None]**2.1*np.exp(g-.16*np.exp(-e/40.))[...,None]*fold[...,None]; put('ledger',col/np.percentile(col,97),S=0,frac=True)
ALL=dict(deskhide=deskhide,ledger=ledger,mahog=mahog,marble=marble,hide=hide,pile=pile)
if __name__=='__main__':
    for n in (sys.argv[1:] or ALL): ALL[n]()
