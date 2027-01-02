"""fmats.py: what the diner is made of, out of Andy's twelve painted angles: the counter's scoured steel, the hood, the panelled front, the floor's two stones, the smoked ceiling, the plaster, and his pictures of river boats; the painted light taken out"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json,mats
from fn import *
from mats import even as even_,quilt,tame,whole
def even(x,r,*a,**k): y=even_(x,r,*a,**k); m=max(3,int(min(y.shape[:2])*.07)); return y[m:-m,m:-m]
save=mats.save; rng=np.random.default_rng(4)
def both(L): return [(x,whole(x)) for q in L for x in (q,q[:,::-1].copy())]
def flips(L): return [(x,whole(x)) for q in L for x in (q,q[:,::-1].copy(),q[::-1].copy())]
def fine(h,w,ax,a): n=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=ax[0],sigmaY=ax[1]); return (1+a*n/n.std())[...,None]
def mm(a,S,h,w,k=1.): return a*fine(h,w,(S*.0030,S*.0026),.06*k)*fine(h,w,(S*.0011,S*.0011),.04*k)
def up(a,k): return cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
def go(which):
    if 'top' in which:           # scoured in every direction by sixty years of cloths
        S=420; q=[quad(6,[(1400,560),(1520,560),(1520,690),(1390,690)],330,360),quad(6,[(1660,580),(1780,590),(1800,700),(1660,700)],330,310),quad(6,[(1010,595),(1180,595),(1195,645),(1015,645)],420,160)]
        q=[tame(even(x,9,1.,wb=.97),.35,(.98,1.0,1.04),.78,1.3) for x in q]; a=quilt(flips(q),1100,1000,110,40,160,9); h,w=a.shape[:2]; n=np.ones((h,w),'f')
        for _ in range(5200):
            x,y,t=rng.uniform(0,w),rng.uniform(0,h),rng.normal(0,.5)+(np.pi/2 if rng.random()<.25 else 0); l=rng.uniform(30,420); cv2.line(n,(int(x),int(y)),(int(x+l*np.cos(t)),int(y+l*np.sin(t))),float(1+rng.choice([-1,1])*rng.uniform(.03,.13)),1,cv2.LINE_AA)
        save('f_top',mm(a*n[...,None],S,h,w,.7),S)
    if 'hood' in which:
        S=260; q=[plane(0,2,5.05,.5,-.6,2.14,2.66,S)[0],plane(0,2,5.05,-1.45,-1.95,2.14,2.66,S)[0],plane(0,2,5.05,-2.1,-2.55,2.14,2.66,S)[0]]
        q=[tame(even(x,10,1.,wb=.97),.4,(.98,1.0,1.04),.78,1.3) for x in q]; a=up(quilt(both(q),900,760,110,40,160,11),1.6); save('f_hood',mm(a,S*1.6,*a.shape[:2],.6)*fine(*a.shape[:2],(.7,60),.035),S*1.6)
    if 'front' in which:
        S=460; q=[quad(6,[(120,800),(1000,800),(960,985),(220,985)],900,300),quad(6,[(1120,800),(1940,800),(1820,985),(1180,985)],860,300)]
        q=[tame(even(x,40,1.,wb=.9),.8,(.84,1.0,1.18),.6,1.7) for x in q]; a=up(quilt(both(q),900,900,130,46,160,13),1.6); save('f_front',mm(a,S*1.6,*a.shape[:2]),S*1.6)
    if 'stone' in which:
        S=620; li=[quad(5,[(600,985),(765,985),(738,1115),(590,1115)],330,300),quad(5,[(1085,890),(1260,885),(1300,945),(1100,950)],330,260)]; da=[quad(5,[(1125,1030),(1250,1020),(1290,1085),(1140,1100)],260,200),quad(5,[(150,1005),(385,1010),(300,1095),(60,1095)],330,260)]
        for n,q,t in (('f_light',li,(.92,1.,1.12)),('f_dark',da,(.95,1.,1.10))): q=[tame(even(x,12,1.,wb=.97),.5,t,.6,1.7) for x in q]; a=up(quilt(flips(q),800,800,90,30,160,17),1.5); save(n,mm(a,S*1.5,*a.shape[:2],1.3),S*1.5)
    if 'ceil' in which:
        S=130; q=[plane(11,1,3.38,1.3,-.1,.6,2.0,S)[0],plane(11,1,3.38,-.2,-1.0,.5,2.1,S)[0]]
        q=[tame(even(x,9,1.,wb=.95),.8,(.72,.98,1.32),.72,1.45) for x in q]; a=up(quilt(flips(q),900,900,90,34,160,19),2.2); save('f_ceil',mm(a,S*2.2,*a.shape[:2],1.2),S*2.2)
    if 'plaster' in which:
        S=190; q=[plane(9,0,4.94,-2.5,-.4,2.55,3.15,S)[0],plane(10,2,-5.97,-5.2,-2.7,2.35,3.1,S)[0],plane(10,2,-5.97,-3.0,-2.5,1.1,2.3,S)[0]]
        q=[tame(even(x,40,1.,wb=.95),.9,(.66,1.0,1.28),.7,1.6) for x in q]; a=up(quilt(both(q),1000,900,120,44,160,23),1.8); save('f_plaster',mm(a,S*1.8,*a.shape[:2]),S*1.8)
    if 'wains' in which:
        S=430; q=[quad(10,[(1300,628),(1475,655),(1475,700),(1300,700)],380,200),quad(9,[(70,575),(460,575),(460,665),(70,668)],760,200)]
        q=[tame(even(x,40,1.,wb=.9),.9,(.72,.98,1.28),.6,1.7) for x in q]; a=up(quilt(both(q),900,800,110,40,160,29),1.9); save('f_wains',mm(a,S*1.9,*a.shape[:2]),S*1.9)
    if 'seat' in which:
        q=[]; 
        for k,p in ((0,[(560,900),(700,896),(712,938),(556,948)]),(6,[(330,1040),(460,1020),(500,1120),(330,1140)]),(2,[(920,1020),(1080,1010),(1100,1070),(920,1080)])): q.append(quad(k,p,300,200))
        q=[tame(even(x,30,1.,wb=.9),.9,(.34,.62,2.0),.5,1.5) for x in q]; a=quilt(flips(q),900,900,110,40,160,31); save('f_seat',mm(a,900,*a.shape[:2],.8),900)
    def pic(n,a,t=None): a=np.clip(a,2,255); b=cv2.GaussianBlur(a,(0,0),2.5); save(n,np.clip(a+.6*(a-b),2,255)/255.*(np.array(t,'f') if t is not None else 1.),0,k=250,frac=True)
    if 'pics' in which:
        def shown(n,a,r,k): pic(n,even_(a,r,.7,wb=.35)*k)
        shown('f_boat1',quad(9,[(68,330),(322,336),(326,500),(74,502)],1000,650),260,92)
        shown('f_boat2',quad(0,[(176,142),(394,148),(398,350),(178,352)],900,840),260,92)
        shown('f_boat3',quad(10,[(1368,410),(1563,398),(1566,544),(1368,540)],1000,650),260,98)
        shown('f_boat5',quad(8,[(1302,288),(1404,284),(1404,358),(1302,360)],760,560),220,96)
        shown('f_boat4',quad(1,[(1563.8, 283.8), (1665.0, 275.6), (1661.9, 362.5), (1560.0, 366.2)],620,540),200,96); shown('f_boat7',quad(1,[(1742.5, 396.2), (1853.8, 396.2), (1852.5, 492.5), (1738.8, 497.5)],640,540),200,96)
        shown('f_boat9',quad(3,[(1358,382),(1538,378),(1540,456),(1360,458)],900,420),240,98); shown('f_boat10',quad(3,[(1690,376),(1842,374),(1844,450),(1690,452)],760,400),240,98)
        a=quad(9,[(604,232),(714,236),(714,344),(604,342)],760,760); pic('f_clock',even_(a,300,.5,wb=.5)*150)
        a=quad(6,[(434,164),(492,162),(508,244),(456,248)],420,620); pic('f_note',even_(a,200,.7,wb=.6)*150); a=quad(0,[(1733,484),(1762,482),(1762,540),(1733,542)],300,520); pic('f_note2',even_(a,200,.7,wb=.6)*150)
    M=json.load(open(mats.OUT+'meta.json')) if os.path.exists(mats.OUT+'meta.json') else {}; M.update(mats.META); json.dump(M,open(mats.OUT+'meta.json','w'),indent=1)
if __name__=='__main__': go(sys.argv[1:] or ['top','hood','front','stone','ceil','plaster','wains','seat','pics'])
