"""day_river.py: the author's own river from D'Ambrosio's windows, late on a Sunday morning: his sky's clouds, his far bank and bridge with their lamps out, and muddy water (river.png, made by dmats.py, is his night)"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2
a=cv2.imread(BUNG+'/tex/river.png').astype('f'); H,W=a.shape[:2]; h=int(H*.53659); r=np.random.default_rng(4); g=lambda i,s,t=None: cv2.GaussianBlur(i,(0,0),sigmaX=s,sigmaY=t or s); ease=lambda x,p,q: (lambda t:t*t*(3-2*t))(np.clip((x-p)/(q-p),0,1))
lum=a@np.array([.1,.6,.3],'f'); y=np.arange(H,dtype='f')[:,None]
# the sky: what his clouds do about their mean, on a hazy white morning
c=np.log(g(np.minimum(lum,60),2.5)+3); c=c-g(c,110); c=np.clip(c/c[:int(h*.75)].std(),-2.5,2.5); c=c*ease(y,h*.95,h*.7)
t=(y/h)[...,None]; sky=(np.array([214,196,172.])*(1-t)+np.array([222,222,218.])*t)*(1+.042*c[...,None])+np.array([2,5,9.])*c[...,None]
# the far bank: everything that stands out from the sky, its lamps out, in the haze
# where the sky ends: seen down each column, the darkest thing beside its own sky; lamps are small and bright
m=a.max(-1); night=g(cv2.erode(m,np.ones((7,7))),1.2); lamp=cv2.dilate((m>night*1.9+22).astype(np.uint8),np.ones((3,3)))>0; clean=cv2.inpaint(np.clip(a,0,255).astype(np.uint8),lamp.astype(np.uint8)*255,4,cv2.INPAINT_TELEA).astype('f'); cl=g(clean@np.array([.1,.6,.3],'f'),.8); back=cv2.medianBlur(np.clip(cl,0,255).astype(np.uint8),151).astype('f'); ref=np.median(cl[int(h*.60):int(h*.68)],0)[None]; ref=g(np.repeat(ref,H,0),60)
dark=ease(ref-cl,1.5,7.)*ease(y,h*.70,h*.76)*(y<h); low=ease(y,h*.945,h*.965)*(y<h); bank=np.clip(np.maximum(dark,low),0,1)
tx=np.log(cl+4); tx=np.clip((tx-g(tx,14))*1.1,-1,1)[...,None]; near=ease(y,h*.80,h*.99)[...,None]; tone=np.array([168,166,158.])*(1-near)+np.array([92,108,104.])*near; land=tone*(1+.38*tx)
# the bridge's cables, where its lamps hung from them
x=np.arange(W)/W; span=((x>.225)&(x<.465))|((x>.535)&(x<.775)); cab=cv2.morphologyEx((lamp&span[None]&(y>h*.80)&(y<h*.965)).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,9))).astype('f'); cab=cv2.erode(cab,np.ones((5,1))); bank=np.maximum(g(bank,.8),g(cab,1.)*.62)
o=sky*(1-bank[...,None])+land*bank[...,None]
# the water: brown with silt, the sky lying on it in long small waves
v=(y-h)/(H-h); n=np.zeros((H,W),'f')
for s,t_,k in ((5,.8,.5),(16,1.8,.8),(50,5,.9)): q=g(r.normal(0,1,(H,W)).astype('f'),s,t_); n+=q/q.std()*k
n*=.35+.65*np.clip(v*2.2,0,1); sheen=np.clip(.80-.55*v+.10*n,.10,.95)[...,None]; mud=np.array([78,112,138.]); wat=mud*(1+.06*n[...,None])*(1-sheen)+np.array([196,198,190.])*sheen
rf=o[:h][::-1]; rf=cv2.resize(rf,(W,H-h)); rf=g(rf,5,26); wat[h:]=wat[h:]*(.55+.45*(rf/235.))*np.array([1,1,1.]); hz=ease(y,h+1,h+14)[...,None]*.25+.75
o=np.where((y>=h)[...,None],wat*hz,o); o=np.clip(o+r.normal(0,1.2,o.shape),0,255).astype(np.uint8); cv2.imwrite(BUNG+'/tex/river_day.png',o); cv2.imwrite('/tmp/rd.jpg',np.vstack([cv2.resize(np.clip((a/255)**.6*300,0,255).astype(np.uint8),(1400,613)),cv2.resize(o,(1400,613))]))
