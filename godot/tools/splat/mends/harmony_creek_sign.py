"""harmony_creek_sign.py: the tower's own sign, HARMONY CREEK over its creek, on the tank wherever a Meadowlark painting has a tree there"""
import os
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../resources/fonts/BebasNeue-Regular.ttf')
def art(w=2400,h=640):
    """flat: 140 degrees round, the wall's whole height; the colours are the water tower painting's own"""
    im=Image.new('RGB',(w,h),(255,255,255)); d=ImageDraw.Draw(im); sea=(66,140,178); deep=(48,112,158)
    def hills(x): return 1
    d.polygon([(0,h)]+[(x,h*(.62+.10*abs(x/w-.5)**1.2*2)) for x in range(0,w+1,40)]+[(w,h)],fill=sea)
    d.polygon([(w*.28,h*.60)]+[(x,h*(.545+.9*(x/w-.5)**2)) for x in range(int(w*.28),int(w*.72),20)]+[(w*.72,h*.64),(w*.28,h*.64)],fill=deep)
    rng=np.random.default_rng(4); G=[(58,98,72),(74,116,74),(46,84,66)]
    for a,b in ((.02,.42),(.60,.98)):
        d.polygon([(w*a,h*.80),(w*(a+.08),h*.70),(w*(a+b)/2,h*.655),(w*(b-.04),h*.70),(w*b,h*.76),(w*(b-.03),h*.79),(w*a,h*.83)],fill=(84,130,78))
        for x in np.linspace(a+.02,b-.09 if a<.3 else b-.02,15):
            t=h*(.13+.13*rng.random())*(1.15-1.2*abs(x-(a+b)/2)/(b-a)); y=h*.745; s=t*.30; d.polygon([(w*x-s,y),(w*x,y-t),(w*x+s,y)],fill=G[rng.integers(3)])
    p=[(.60,.585),(.52,.565),(.455,.59),(.44,.63),(.50,.68),(.575,.73),(.56,.79),(.46,.86),(.36,.95),(.30,1.0)]; q=np.array(p); wd=np.array([.004,.010,.016,.02,.026,.032,.04,.055,.075,.095]); t=np.linspace(0,9,200)
    X=np.interp(t,range(10),q[:,0]); Y=np.interp(t,range(10),q[:,1]); S=np.interp(t,range(10),wd); k=np.ones(15)/15; pad=lambda v:np.convolve(np.pad(v,7,mode='edge'),k,'valid'); X,Y,S=pad(X),pad(Y),pad(S)
    d.polygon([(w*a,h*b) for a,b in zip(X-S,Y)]+[(w*a,h*b) for a,b in zip(X[::-1]+S[::-1],Y[::-1])],fill=(238,242,244))
    f=ImageFont.truetype(FONT,300); T='HARMONY CREEK'; bb=d.textbbox((0,0),T,font=f); L=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]),0); ImageDraw.Draw(L).text((-bb[0],-bb[1]),T,font=f,fill=255); L=L.resize((int(w*.88),int(h*.33)),Image.LANCZOS); im.paste((36,66,122),(int(w*.06),int(h*.14)),L)
    return np.asarray(im)[...,::-1].astype(np.float32)/255
# on the picture as it is: the wall's two edges, where the sign's middle is, the line under the rim and the line of the walkway
SPOT={
 15:dict(crop=(280,0,2.25,0,0),x=(110,778),mid=650,top=[(110,152),(150,105),(220,72),(300,66),(400,78),(500,108),(600,150),(700,206),(778,268)],foot=[(110,296),(180,286),(260,284),(330,290),(400,299),(480,314),(550,334),(630,363),(700,395),(778,440)]),
 17:dict(crop=(1620,0,900/428.,900,0),x=(1012,1768),mid=1592,top=[(1012,246),(1060,190),(1120,146),(1250,88),(1400,48),(1550,24),(1650,20),(1720,34),(1768,64)],foot=[(1012,362),(1100,328),(1200,298),(1300,275),(1400,257),(1500,242),(1600,231),(1700,223),(1768,220)]),
 18:dict(crop=(1480,190,4.5,0,630),x=(200,738),mid=462,top=[(200,890),(240,866),(300,844),(370,830),(460,822),(560,824),(660,840),(738,868)],foot=[(200,1066),(260,1050),(330,1038),(460,1030),(600,1032),(680,1040),(738,1052)]),
 20:dict(crop=(1000,140,4.5,900,630),x=(1066,1552),mid=1310,top=[(1066,840),(1110,816),(1180,800),(1300,790),(1420,796),(1500,812),(1552,838)],foot=[(1066,1022),(1130,1004),(1200,996),(1310,992),(1420,995),(1490,1002),(1552,1016)])}
def smooth(p,x,deg): p=np.array(p,float); c=p[:,0].mean(); s=np.ptp(p[:,0])/2; return np.polyval(np.polyfit((p[:,0]-c)/s,p[:,1],deg),(x-c)/s)
def sign(pic,k,half=70.,only=None):
    s=SPOT[k]; ox,oy,sc,vx,vy=s['crop']; fr=lambda p:[((x-vx)/sc+ox,(y-vy)/sc+oy) for x,y in p]; H,W=pic.shape[:2]; P=pic.astype(np.float32)
    x0,x1=[(v-vx)/sc+ox for v in s['x']]; cx,R=(x0+x1)/2,(x1-x0)/2; mid=np.degrees(np.arcsin(((s['mid']-vx)/sc+ox-cx)/R)); yy,xx=np.mgrid[:H,:W].astype(np.float32); xs=np.clip(np.arange(W),x0,x1)
    T=smooth(fr(s['top']),xs,5).astype(np.float32); F=smooth(fr(s['foot']),xs,4).astype(np.float32); v=(yy-T[None])/(F-T)[None]; th=np.degrees(np.arcsin(np.clip((xx-cx)/R,-1,1))); inside=(v>0)&(v<1)&(xx>x0+.5)&(xx<x1-.5)
    # the tree goes: the wall and its rail from beside it, at the same height round the tank
    b=P[...,0]-P[...,2]; base=np.median(b[inside&(abs(th-mid)>25)]); e=(b>base+26)&inside&(abs(th-mid)<24); e=cv2.dilate(e.astype(np.uint8),np.ones((5,5) if sc<3 else (3,3),np.uint8))>0; e&=inside
    def at(t,q): X=cx+R*np.sin(np.radians(t)); i=np.clip(X,x0,x1); a=np.interp(i,np.arange(W),T); f=np.interp(i,np.arange(W),F); return cv2.remap(P,X.astype(np.float32),(a+q*(f-a)).astype(np.float32),cv2.INTER_CUBIC)
    ex=th[e]; w=max(14.,ex.max()-ex.min()+4) if e.any() else 20; A=at(th-w,v); B=at(np.minimum(th+w,88),v); kk=np.clip((th-(mid-w/2))/w,0,1)[...,None]; kk=kk*(mid<20)
    lit=cv2.GaussianBlur(P*(inside&~e)[...,None],(0,0),14)/np.maximum(cv2.GaussianBlur((inside&~e).astype(np.float32),(0,0),14),1e-3)[...,None]
    def fit(C): return C*lit/np.maximum(cv2.GaussianBlur(C*inside[...,None],(0,0),14)/np.maximum(cv2.GaussianBlur(inside.astype(np.float32),(0,0),14),1e-3)[...,None],1)
    C=fit(A)*(1-kk)+fit(B)*kk; m=cv2.GaussianBlur(e.astype(np.float32),(0,0),.8)[...,None]; m=np.maximum(m,e[...,None]); P=P*(1-m)+C*m
    # the sign, in the light that is on the wall; what is thinner than the wall (the rail) stays before it
    S=art(); h_,w_=S.shape[:2]; pxs=2*R/ (w_*180/(2*half)/np.pi*2); S=cv2.GaussianBlur(S,(0,0),max(.6,.45/pxs)); u=((th-mid)/(2*half)+.5)*w_; q=cv2.remap(S,u.astype(np.float32),(v*h_).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(1,1,1))
    n=7 if sc<3 else 5; md=cv2.medianBlur(np.clip(P,0,255).astype(np.uint8),n).astype(np.float32); D=P-md; g=md.mean(2,keepdims=True); body=md*(q*.94+.06); a=np.clip(np.minimum(np.minimum(v,1-v)*(F-T)[None]*1.2,np.minimum(xx-x0,x1-xx)*1.2),0,1)[...,None]
    fold=np.clip((v-.55)/.1,0,1)[...,None]; O=body+D*(fold+(1-fold)*(q*.94+.06)); return np.clip(np.where(inside[...,None],P*(1-a)+O*a,P),0,255).astype(np.uint8)
MOVED={15:(0,-1),17:(0,-1),18:(-1,-1),20:(0,-1)}      # the paintings the street is laid with stand that far beside the ones this was measured on
for k_,(dx_,dy_) in MOVED.items(): c_=SPOT[k_]['crop']; SPOT[k_]['crop']=(c_[0]+dx_,c_[1]+dy_,*c_[2:])


def onto(P):
    """the paintings (n, h, w, rgb) with the sign on the tank"""
    for k in SPOT:
        if k<len(P): P[k]=sign(P[k][...,::-1].copy(),k)[...,::-1]
    return P
