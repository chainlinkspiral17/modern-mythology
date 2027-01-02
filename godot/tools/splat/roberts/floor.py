"""floor.py: the tiled floor whole: his own tiles (each a clean one out of a painting), on the set's half-metre grid, in the light his paintings lay across them. Out: rob/plates/floor.png at 300 a metre"""
import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import sys; sys.argv=['rect.py','300']; from rect import *
R_=np.random.default_rng(4); G={}; F={}
for k in (4,13,12,3,15,14,11,1,10,5,6):
    g,m,f=one(k,10); b=cv2.GaussianBlur(g.astype('f'),(0,0),4); sat=(b.max(2)-b.min(2))/np.maximum(b.max(2),1); warm=(b[...,2]>b[...,1]*1.18)&(sat>.50); m=m&warm
    for xa,xb,za,zb in ((2.1,3.5,-4.1,-3.3),(-3.0,-2.3,-5.6,-4.9),(.9,1.9,-2.8,-2.0),(3.9,4.6,-1.,-.2),(3.6,4.1,-4.6,-3.9)): m[int((za-z0)*S):int((zb-z0)*S),int((xa-x0)*S):int((xb-x0)*S)]=False
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((41,41),np.uint8)); G[k]=(g.astype('f'),m.astype('f'),f); print(k,m.mean().round(3))
px=lambda a,b: (int((a-x0)*S),int((b-z0)*S))
src=[(13,3+110/293.75,-6.6+95/293.75),(13,3+250/293.75,-6.6+95/293.75),(13,3+112/293.75,-6.6+240/293.75),(13,3+265/293.75,-6.6+240/293.75),(13,3+280/293.75,-6.6+390/293.75),(13,3+435/293.75,-6.6+395/293.75),(13,3+395/293.75,-6.6+92/293.75)]
src+=[(4,.5+(x-646)/261,-6.0+y/261) for x,y in ((815,65),(940,65),(818,192),(945,192),(828,325),(947,328))]+[(1,-2.8+x/361.5,-4.9+(y-470)/361.5) for x,y in ((220,555),(378,545),(380,692),(545,682))]+[(15,-1+(x-650)/335.7,-3.6+(y-470)/335.7) for x,y in ((738,578),(905,572),(1072,582),(1240,590),(1235,716))]
slow=lambda a,s: cv2.GaussianBlur(a,(0,0),s*S); T=[]; SC=[]; C=int(.5*S)
for k,x,y in src:
    i,j=px(x-.205,y-.205); n=int(.41*S); g=G[k][0]; big=g[j-60:j+n+60,i-60:i+n+60]; 
    if big.shape[0]!=n+120 or big.shape[1]!=n+120: print('off',k,x,y); continue
    lo=cv2.GaussianBlur(big,(0,0),.028*S); q=(big/np.maximum(lo,4))[60:60+n,60:60+n]; 
    if not .3<q.min()+1: continue
    mid_=cv2.GaussianBlur(q,(0,0),.008*S)@np.array([.114,.587,.299],'f'); sc_=float(mid_[6:-6,6:-6].std()+.5*np.abs(np.percentile(mid_,[1,99])-1).max()); SC.append(sc_)
    T.append(cv2.resize(np.clip(q,.62,1.45),(C,C),interpolation=cv2.INTER_CUBIC))
TE=[max(float(np.abs(np.diff(np.rot90(t,r)[2:9].mean((0,2)))).mean()) for r in range(4)) for t in T]; print(np.round(TE,3)); SC=np.array(SC)+np.where(np.array(TE)>np.percentile(TE,80),9,0); o_=np.argsort(SC)[:10]; print(np.round(np.array(SC)[o_],3)); T=[T[i] for i in o_]; print(len(T),'tiles')
# the light and tone: each painting's own slow colour, the nearest painting first, evened to one
ref=np.array([62,98,172.]) ; order=[4,13,15,1,12,3,11,14,10,6,5]; L=np.zeros((h,w,3),'f'); W=np.zeros((h,w),'f')
for k in order:
    g,m,f=G[k]
    if m.sum()<2000: continue
    b=slow(g*m[...,None],.011)/np.maximum(slow(m,.011),1e-3)[...,None]; med=np.percentile(b[m>0],38,axis=0); b=b*(ref/med)**.85; d=np.minimum(cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)/(.16*S),1); wk=d*np.clip(f/60,0,1)**2; take=wk*(1-np.minimum(W,1)); L+=b*take[...,None]; W+=take; print(k,med.round())
seen=np.clip(W,0,1); base=L/np.maximum(W,1e-3)[...,None]
# where nobody looks: dapple out of painting 13 and 4, turned about, fainter
fill=np.tile(ref.astype('f'),(h,w,1)); gl=slow(R_.normal(size=(h,w)).astype('f'),.35); gl/=gl.std(); fill*=(1+.05*gl)[...,None]; full=np.where(seen[...,None]>.02,base*seen[...,None]+ref*(1-seen[...,None]),ref).astype('f')
for n in range(34):                                     # the same leaves throw their light here too: stretches of it as he painted them, laid down again
    u0_,w0_,a_,b_=[(4.45,-6.05,.42,.85),(3.55,-5.55,.45,.40),(2.05,-5.45,.40,.60),(-2.05,-4.55,.55,.35),(-1.75,-3.75,.50,.32),(3.0,-6.35,.45,.35)][n%6]; cx,cy=px(u0_,w0_); tx,ty=px(-5.3+(n%9)*1.33+R_.uniform(-.5,.5),-6.8+(n//9)*1.9+R_.uniform(-.6,.6)); ang=R_.uniform(-14,14); M=cv2.getRotationMatrix2D((cx,cy),ang,1.); M[:,2]+=[tx-cx,ty-cy]; E_=np.exp(-(((np.arange(w)-cx)/(a_*S*.62))**2)[None]**1.6-(((np.arange(h)-cy)/(b_*S*.62))**2)[:,None]**1.6).astype('f'); d_=np.maximum(full-ref,-12)*E_[...,None]; fill+=cv2.warpAffine(d_.astype('f'),M,(w,h))*.80
L=base*seen[...,None]+fill*(1-seen[...,None]); 
D=np.ones((h,w,3),'f'); pick=-1
for i in range(-1,24):
    for j in range(-1,16):
        X,Y=int(round((-5.5+i*.5-x0)*S)),int(round((-7.5+j*.5-z0)*S)); t=T[R_.integers(len(T))]; 
        for _ in range(R_.integers(4)): t=np.rot90(t)
        t=t[::-1] if R_.random()<.5 else t; tone=1+R_.normal(0,.055)
        ya,yb,xa,xb=max(Y,0),min(Y+C,h),max(X,0),min(X+C,w)
        if ya<yb and xa<xb: D[ya:yb,xa:xb]=(t*tone)[ya-Y:yb-Y,xa-X:xb-X]
out=L*D
u=np.abs(np.mod(U+.25,.5)-.25); v_=np.abs(np.mod(Z+.25,.5)-.25); e=np.minimum(u,v_)+.0009*cv2.GaussianBlur(R_.normal(size=(h,w)).astype('f'),(0,0),3)*3; gr=np.clip((.0062-e)/.0022,0,1)[...,None]; sh=np.clip((.012-e)/.006,0,1)[...,None]
lum=(L@np.array([.114,.587,.299],'f'))[...,None]/104.; out=out*(1-.18*sh); out=out*(1-gr)+np.array([100,130,160.])*np.clip(lum,.5,1.9)**.9*gr
cv2.imwrite(RB+'/plates/floor.png',np.clip(out,0,255).astype(np.uint8)); cv2.imwrite('/tmp/f.jpg',cv2.resize(np.clip(out,0,255).astype(np.uint8),None,fx=.55,fy=.55,interpolation=3),[1,90]); cv2.imwrite('/tmp/f2.jpg',out[px(0,-4.2)[1]:px(0,-2.6)[1],px(-1,0)[0]:px(1.5,0)[0]])
