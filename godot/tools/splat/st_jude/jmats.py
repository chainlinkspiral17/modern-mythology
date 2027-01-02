"""jmats.py: what St. Jude's is made of, out of Andy's twelve painted angles: its stone, plaster, pews, boards, carpet and coloured glass, the painted light taken out, each so many pixels a metre"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json,mats
from jn import *
from mats import even,quilt,tame,whole
save=mats.save; rng=np.random.default_rng(5); LAB=[]
def piece(p,r,mix=.95,g=.8,hue=None,hm=.5,hi=1.8,wb=.7): LAB.append(p); return tame(even(p,r,mix,wb=wb),g,hue,hm,hi)
def both(L): return [(x,whole(x)) for q in L for x in (q,q[:,::-1].copy())]
STO=(.52,.95,1.53); WD=(.40,.82,1.78)
def up(a,k): return cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
def fine(h,w,S):
    """what is smaller than his brush at that distance: the grain and pits of the near column (angle 4), once as large as it is and once at a third, and worm-holes along the bed"""
    q=[even(src(4)[y0:y1,x0:x1],14,1.,wb=.6).mean(-1) for y0,y1,x0,x1 in ((465,640,62,222),(700,945,40,285),(985,1130,90,300))]; q=[np.repeat(np.clip(x,.3,1.9)[...,None],3,2) for x in q]
    a=quilt(both(q),w,h,96,30,90,11)[...,0]; b=quilt(both([cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for x in q]),w,h,72,24,60,12)[...,0]
    n=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=S*.0034,sigmaY=S*.0022); n/=n.std(); m=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype('f'),(0,0),S*.05); m/=m.std(); pit=np.clip((n-1.75-.35*m)*1.6,0,1)
    return np.clip(1+(a/a.mean()-1)*.55+(b/b.mean()-1)*.45,.45,1.6)*(1-.28*pit)
def go(which):
    if 'stone' in which:
        S=160; q=[]; r=dict(r=34,mix=1.,g=.95,hue=STO,hm=.35,hi=1.7)
        for u0,u1,v0,v1 in ((-6.72,-7.22,2.58,3.15),(-7.30,-7.95,2.58,2.95),(-6.66,-7.18,1.92,2.48),(-7.34,-7.80,1.92,2.46),(-6.70,-7.56,1.18,1.74),(-7.66,-8.05,1.18,1.74),(-6.58,-7.18,.28,.88),(-7.28,-7.9,.30,.88),(-6.82,-7.50,3.30,3.9),(-7.14,-7.62,3.28,3.90) if 0 else (-6.58,-7.02,3.28,3.88)): q.append(piece(plane(10,0,2.5,u0,u1,v0,v1,S)[0],**r))
        for u0,u1,v0,v1 in ((5.15,7.05,4.50,5.10),(5.15,7.05,3.82,4.38),(5.15,7.05,3.14,3.72),(5.15,6.4,1.74,2.28),(5.6,7.05,1.34,1.64)): q.append(piece(plane(2,2,-10.,u0,u1,v0,v1,S)[0],**r))
        a=quilt(both(q),900,900,64,22,300,3); a=up(a,3.2)[:2880,:2880]; h,w=a.shape[:2]; save('j_stone',np.clip(a*fine(h,w,512)[...,None],0,3),512)
    if 'trim' in which:
        q=[]; r=dict(r=40,mix=1.,g=.85,hue=STO,hm=.5,hi=1.5)
        for k,p,w,h in ((2,[(585,330),(640,330),(625,790),(560,790)],130,960),(2,[(1325,320),(1385,320),(1405,800),(1345,800)],120,980),(4,[(60,440),(200,420),(300,820),(60,930)],230,420),(4,[(60,960),(250,900),(300,1110),(70,1110)],230,220)): q.append(piece(quad(k,p,w,h),**r))
        a=quilt(both(q),1500,1500,88,28,300,4); a=up(a,1.5); h,w=a.shape[:2]; save('j_trim',np.clip(a*(fine(h,w,512)[...,None]*.7+.3),0,3),460)
    if 'plaster' in which:
        q=[]; S=200; r=dict(r=60,mix=1.,g=.95,hue=(.56,.96,1.48),hm=.4,hi=1.5)
        for u0,u1,v0,v1 in ((-19.3,-20.2,2.3,6.3),(-18.95,-19.35,3.1,6.0),(-16.55,-17.3,6.4,7.0) if 0 else (-21.2,-22.5,2.6,6.6)): q.append(piece(plane(11,0,-7.,u0,u1,v0,v1,S)[0],**r))
        a=quilt(both(q),1100,1100,72,24,240,5); a=up(a,2); h,w=a.shape[:2]; save('j_plaster',np.clip(a*(fine(h,w,420)[...,None]*.45+.55),0,3),400)
    if 'pew' in which:
        q=[piece(quad(11,p,w,h),26,1.,.80,WD,.35,2.1) for p,w,h in (([(40,842),(625,836),(625,945),(40,950)],640,120),([(40,972),(625,962),(625,1030),(40,1040)],640,76),([(1380,838),(1960,842),(1960,950),(1380,945)],640,120),([(1380,965),(1960,972),(1960,1040),(1380,1030)],640,76))]
        q=[np.concatenate([x,x[::-1]],0) if x.shape[0]<90 else x for x in q]; o=quilt(both(q),1500,620,72,26,260,6); g=cv2.GaussianBlur(rng.normal(0,1,(620*2,3000)).astype('f'),(0,0),sigmaX=30,sigmaY=.8); g/=g.std(); o=np.clip(up(o,2)[:1240,:3000]*(1+.10*g)[...,None],0,3); save('j_pew',o.transpose(1,0,2),620)
    if 'boards' in which:
        q=[piece(quad(k,p,w,h),22,1.,.80,WD,.45,1.9) for k,p,w,h in ((2,[(700,225),(940,218),(940,320),(720,330)],300,150),(2,[(1010,218),(1260,215),(1250,330),(1010,325)],300,150),(11,[(620,110),(980,40),(980,88),(620,90)] if 0 else [(1040,40),(1440,20),(1440,85),(1050,88)],300,90))]
        q=[np.concatenate([x,x[::-1]],0) for x in q]; q=[cv2.GaussianBlur(x,(0,0),sigmaX=.01,sigmaY=2.)*.5+x*.5 for x in q]; o=quilt(both(q),620,1100,72,26,220,8); g=cv2.GaussianBlur(rng.normal(0,1,(2200,1240)).astype('f'),(0,0),sigmaX=.9,sigmaY=32); g/=g.std(); save('j_board',np.clip(up(o,2)[:2200,:1240]*(1+.10*g)[...,None],0,3),560)
    if 'flag' in which:
        q=[]; r=dict(r=18,mix=1.,g=.80,hue=(.50,.90,1.60),hm=.5,hi=1.5)
        for k,p,w,h in ((2,[(700,812),(940,806),(930,868),(690,872)],330,150),(2,[(1000,806),(1290,812),(1300,872),(1005,868)],330,150),(2,[(960,1005),(1340,1012),(1390,1100),(940,1100)],420,180),(2,[(600,1005),(930,1005),(900,1100),(500,1095)],420,180),(7,[(900,1010),(1090,1005),(1170,1060),(890,1065)],300,130)): q.append(piece(quad(k,p,w,h),**r))
        a=quilt(both(q),900,900,64,22,260,9); a=up(a,2.5); h,w=a.shape[:2]; save('j_flag',np.clip(a*(fine(h,w,420)[...,None]*.5+.5),0,3),420)
    if 'rug' in which:
        S=420; a,_=plane(11,1,.5,-.735,.735,-14.90,-13.17,S); e=even(a,46,1.,wb=.35); g=e@np.array([.1,.45,.45]); e=e/np.maximum(e.mean(),.01); w=e.shape[1]//2; L=e[:,:w]; R_=e[:,w:][:,::-1]; n=min(L.shape[1],R_.shape[1]); h_=(L[:,:n]*.5+R_[:,:n]*.5) if 0 else L[:,:n]
        u=np.concatenate([h_,h_[:,::-1]],1); u=np.concatenate([u,u[::-1]],0); save('j_rug',tame(u,.95,None,hi=2.4),0,k=90,frac=True)
    if 'glass' in which:
        def clean(a,w,h,n): a=cv2.resize(a,(w,h),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),3.); a=np.clip(a+.9*(a-b),2,255); save(n,(a/255.)**1.,0,k=250,frac=True); LAB.append(a)
        clean(plane(11,0,7.0,-18.305,-17.66,3.10,7.52,420)[0],560,2240,'j_win'); clean(plane(7,2,-6.4,-.925,.925,8.675,10.525,420)[0],1024,1024,'j_rose')
        # the great window: the quarter that no lamp hides, laid out again on both sides
        a=plane(11,2,-37.5,-1.42,1.42,3.35,8.9,260)[0]; clean(a,1100,2150,'j_altar')
        f_=quad(2,[(905,360),(985,360),(985,478),(905,478)],400,560)[228:548,66:226]; f_=np.concatenate([f_,f_[:,::-1]],1); f_=np.concatenate([f_[::-1],f_],0); clean(f_,400,560,'j_fan')      # (the part of it that the lantern does not hide, laid out on both sides)
    if 'station' in which:
        a=plane(11,0,-7.0,-15.74,-16.34,3.30,4.75,520)[0]; save('j_station',even(a,120,.6,wb=.6),0,k=100,frac=True); LAB.append(a)
    M=json.load(open(mats.OUT+'meta.json')) if os.path.exists(mats.OUT+'meta.json') else {}; M.update(mats.META); json.dump(M,open(mats.OUT+'meta.json','w'),indent=1)
if __name__=='__main__':
    go(sys.argv[1:] or ['stone','trim','plaster','pew','rug','glass','station'])
