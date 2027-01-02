"""wmats.py: what Frasier's warehouse is made of, out of Andy's ten painted angles: the walls' flaking paint, the wet floor, the bench's worn top, grey and green steel, rust, and the pictures that hang there; the painted light taken out, so many pixels a metre"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json,mats
from wn import *
from mats import even as even_,quilt,tame,whole
def even(x,r,*a,**k): y=even_(x,r,*a,**k); m=max(3,int(min(y.shape[:2])*.07)); return y[m:-m,m:-m]      # (its rim is not to be trusted)
save=mats.save; rng=np.random.default_rng(9)
def both(L): return [(x,whole(x)) for q in L for x in (q,q[:,::-1].copy())]
def flips(L): return [(x,whole(x)) for q in L for x in (q,q[:,::-1].copy(),q[::-1].copy())]
def fine(h,w,ax,a): n=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=ax[0],sigmaY=ax[1]); return (1+a*n/n.std())[...,None]
def mm(a,S,h,w): return a*fine(h,w,(S*.0030,S*.0026),.07)*fine(h,w,(S*.0011,S*.0011),.05)
def go(which):
    if 'wall' in which:
        S=150; q=[plane(5,0,11.9,-5.9,-4.95,4.55,6.3,S)[0],plane(5,0,11.9,-2.4,-.9,4.9,6.05,S)[0],plane(5,0,11.9,.1,1.25,4.9,6.05,S)[0],plane(5,0,11.9,-5.6,-4.9,2.75,3.95,S)[0],plane(3,0,11.9,-2.4,-1.6,4.9,6.3,S)[0]]
        q=[tame(even(x,60,1.,wb=.95),.95,(.74,.98,1.30),.8,1.8) for x in q]; a=quilt(both(q),1100,900,150,50,120,3); a=cv2.resize(a,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC); save('w_wall',mm(a,S*1.6,*a.shape[:2]),S*1.6)
    if 'floor' in which:
        S=190; q=[plane(8,1,0,-2.25,1.6,-6.9,-5.4,S)[0],plane(8,1,0,-.2,1.2,-5.2,-3.9,S)[0],plane(8,1,0,-1.9,-.4,-5.3,-4.2,S)[0]]
        q=[tame(even(x,26,1.,wb=.95),.75,(.80,.98,1.20),.85,1.5) for x in q]; a=quilt(both(q),1100,1100,210,80,160,5); L_=a.mean(-1,keepdims=True); L_=L_/cv2.GaussianBlur(L_[...,0],(0,0),60)[...,None]; a=np.clip(L_,.45,1.6)**.8*(.82+.18*a/np.maximum(a.mean(-1,keepdims=True),.05))*np.array([.96,1.,1.05],'f'); a=cv2.resize(a,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC); save('w_floor',mm(a,S*1.5,*a.shape[:2]),S*1.5)
    if 'top' in which:
        S=620; q=[quad(4,[(1414,984),(1515,1018),(1522,1046),(1402,1046)],560,300)]
        q=[tame(even(x,40,1.,wb=.9),.9,(.62,.98,1.42),.6,1.7) for x in q]; a=quilt(flips(q),1300,900,130,46,160,7); save('w_top',mm(a,S,*a.shape[:2]),S)
    if 'steel' in which:
        S=420; q=[quad(7,[(466,402),(618,408),(612,596),(458,604)],300,370),quad(7,[(464,640),(612,640),(606,830),(456,836)],300,380),quad(7,[(470,290),(620,300),(618,388),(468,372)],300,170),quad(7,[(450,860),(604,860),(600,1040),(446,1060)],300,380)]
        q=[tame(even(x,45,1.,wb=.8),.55,(.96,1.0,1.04),.9,1.35) for x in q]; a=quilt(both(q),1100,900,120,40,160,9); save('w_steel',mm(a,S,*a.shape[:2]),S)
    if 'rust' in which:
        S=420; q=[quad(0,[(365,1000),(905,994),(905,1046),(365,1056)],1120,130),quad(0,[(365,992),(905,975),(905,990),(365,1000)],1100,40),quad(7,[(1340,60),(1410,60),(1410,330),(1340,330)],110,360)]
        q=[tame(even(x,60,1.,wb=.9),.9,(.70,.96,1.34),.5,1.8) for x in q]; a=quilt(both(q[:1]),1100,900,90,32,200,13); save('w_rust',mm(a,S,*a.shape[:2]),S)
    if 'roof' in which:          # the little town's tin roofs
        S=900; q=[quad(5,[(1306,946),(1350,946),(1348,974),(1303,974)],210,140)]
        q=[tame(even(x,30,1.,wb=.9),.8,(.92,1.02,1.06),.6,1.6) for x in q]; a=quilt(flips(q),900,700,90,30,160,15); save('w_roof',mm(a,S,*a.shape[:2]),S)
    if 'green' in which:         # the grey-green enamel of his cabinets: scuffed along its length, chipped here and there
        a=cv2.imread(mats.OUT+'w_roof.png').astype('f')/128; a=np.tile(a,(2,2,1))[:900,:1100]; n=sum(cv2.GaussianBlur(rng.normal(0,1,a.shape[:2]).astype('f'),(0,0),sigmaX=x,sigmaY=y)*(x*y)**.5*w for x,y,w in ((40,26,1.),(9,7,.8),(3,2.4,.5))); n/=n.std(); c=np.clip((n-2.15)*3,0,1)[...,None]; l=cv2.GaussianBlur(rng.normal(0,1,a.shape[:2]).astype('f'),(0,0),sigmaX=26,sigmaY=.8); l/=l.std(); a=a/a.mean((0,1))*np.array([.84,1.12,.98],'f')*(1+.16*np.clip(l-1.2,0,2))[...,None]; save('w_green',a*(1-c)+np.array([.55,.66,.82],'f')*.8*c,420)
    def pic(n,a,g=1.,t=None): a=np.clip(a*g,2,255); b=cv2.GaussianBlur(a,(0,0),2.5); save(n,np.clip(a+.6*(a-b),2,255)/255.*(np.array(t,'f') if t is not None else 1.),0,k=250,frac=True)
    if 'pics' in which:
        a=quad(2,[(1652,120),(1876,92),(1876,318),(1652,330)],820,800); a=even(a,200,.55,wb=.3); pic('w_heron',a*88,1.)
        a=quad(7,[(852,505),(1040,486),(1040,790),(852,790)],700,900); pic('w_photos',a,2.1)
        a=quad(0,[(1210,978),(1368,978),(1402,1012),(1220,1012)],560,380); pic('w_plan',even(a,90,.7,wb=.6)*150,1.)
        a=quad(2,[(1088,336),(1228,330),(1226,452),(1090,450)],560,480); pic('w_notes',a,2.6)
        a=quad(1,[(1404,106),(1510,106),(1512,202),(1404,200)],620,560); pic('w_cards',a,2.) if 0 else None
        a=quad(4,[(430,180),(524,180),(524,262),(430,258)],480,420); pic('w_cards',a,2.2)
        a=quad(1,[(884,104),(946,104),(946,138),(884,138)],420,230); pic('w_amp',a,2.0); a=quad(1,[(1222,18),(1252,16),(1252,54),(1222,54)],240,300); pic('w_meter',a,1.6)
        a=quad(1,[(350,142),(474,150),(480,324),(382,322)],620,880); pic('w_drawers',a,1.6)
    M=json.load(open(mats.OUT+'meta.json')) if os.path.exists(mats.OUT+'meta.json') else {}; M.update(mats.META); json.dump(M,open(mats.OUT+'meta.json','w'),indent=1)
if __name__=='__main__': go(sys.argv[1:] or ['wall','floor','top','steel','rust','roof','green','pics'])
