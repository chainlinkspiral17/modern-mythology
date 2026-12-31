"""cracks.py OUT.webp OUT.json: how Elicia's mirror broke. One blow, not a honeycomb: cracks run out from where it was hit, fork, and are joined by
short ones across; hairs that die in the glass; crumbs gone at the middle. Red: which piece; green: how far to the next crack (0 to 1.6 mm);
blue: how strong it is there; alpha: which way it lies. (BungalowThings.gd, mirror_shard)"""
import sys,json,numpy as np,cv2
from scipy import ndimage as nd
RIM=np.array([[-0.010,0.118],[0.022,0.121],[0.052,0.112],[0.056,0.060],[0.060,0.018],[0.041,-0.048],[0.022,-0.092],[0.006,-0.112],[-0.020,-0.098],[-0.047,-0.030],[-0.044,0.022],[-0.036,0.062],[-0.020,0.092]])
X0,X1,Y0,Y1=-.055,.069,-.122,.126; H=2048; W=int(H*(X1-X0)/(Y1-Y0)); S=H/(Y1-Y0); r=np.random.default_rng(11); px=lambda p:np.stack([(np.asarray(p)[...,0]-X0)*S,(Y1-np.asarray(p)[...,1])*S],-1)
inside=np.zeros((H,W),np.uint8); cv2.fillPoly(inside,[np.round(px(RIM)).astype(np.int32)],1); HIT=np.array([.014,.034]); L=[]
def run(p,a,l,wob=.10,s0=1.,s1=.75,step=.0022):
    """from p along a, a little crooked, the way glass goes: long nearly straight stretches and a sudden small turn"""
    P=[np.array(p,float)]; t=0; aim=a
    while t<l:
        if r.random()<.13: a+=r.normal(0,.16)
        a+=(aim-a)*.10+r.normal(0,wob*.18); P.append(P[-1]+step*np.array([np.cos(a),np.sin(a)])); t+=step; q=px(P[-1])
        if not(0<=q[0]<W and 0<=q[1]<H) or not inside[int(q[1]),int(q[0])]: break
    P=np.array(P); L.append((P,np.linspace(s0,s1,len(P)))); return P
rays=[]; 
for a in np.radians([12,58,97,141,186,222,262,304,338]): rays.append(run(HIT+.0025*np.array([np.cos(a),np.sin(a)]),a+r.normal(0,.06),.3))
for i,f,d in ((1,.42,.46),(4,.55,-.40),(6,.33,-.36),(6,.62,.42),(3,.6,.5),(7,.5,.38)):      # forks
    P=rays[i]; k=int(len(P)*f); v=P[min(k+3,len(P)-1)]-P[k]; run(P[k],np.arctan2(v[1],v[0])+d,.3,s0=.8,s1=.55)
order=np.argsort([np.arctan2(*(P[-1]-HIT)[::-1]) for P in rays]); 
def across(i,j,fi,fj,bow,s=.75):
    A,B=rays[i],rays[j]; p,q=A[min(int(fi/.0022),len(A)-1)],B[min(int(fj/.0022),len(B)-1)]; t=np.linspace(0,1,26)[:,None]; m=(p+q)/2+((p+q)/2-HIT)*bow; C=(1-t)**2*p+2*t*(1-t)*m+t*t*q; C[1:-1]+=np.cumsum(r.normal(0,.00010,(24,2)),0)*np.sin(t[1:-1]*np.pi); L.append((C,np.full(26,s)))
n=len(rays)
for i,(fi,fj,b) in {0:(.017,.021,.10),1:(.024,.018,.16),2:(.020,.022,.08),4:(.021,.016,.12),5:(.018,.025,.10),6:(.027,.020,.14),7:(.019,.023,.06)}.items(): across(i,(i+1)%n,fi,fj,b)
for i,fi,fj,b in ((5,.052,.060,.03),(6,.070,.058,.05),(1,.055,.050,.04),(3,.036,.040,.07),(8,.034,.037,.05)): across(i,(i+1)%n,fi,fj,b,.6)
t=np.linspace(0,2*np.pi,30); L.append((HIT+(.0030+.0007*np.sin(3*t+1)+.0004*np.sin(7*t))[:,None]*np.stack([np.cos(t),np.sin(t)],1),np.ones(30)))      # and the middle is gone
main=len(L)
for _ in range(16):                                         # hairs that stop in the glass
    P,_s=L[r.integers(main-1)]; k=r.integers(2,len(P)-1); v=P[k]-P[k-1]; run(P[k],np.arctan2(v[1],v[0])+r.choice([-1,1])*r.uniform(.35,1.1),r.uniform(.004,.018),s0=.55,s1=.05,wob=.2)
cut=np.zeros((H,W),np.uint8); D=np.full((H,W),1e9,'f'); ST=np.zeros((H,W),'f'); AN=np.zeros((H,W),'f'); yy,xx=np.mgrid[:H,:W]
for m,(P,s) in enumerate(L):
    q=px(P)
    if m<main: cv2.polylines(cut,[np.round(q).astype(np.int32)],False,1,2)
    for a,b,s0,s1 in zip(q[:-1],q[1:],s[:-1],s[1:]):
        R_=.0017*S; x0,x1=int(max(min(a[0],b[0])-R_,0)),int(min(max(a[0],b[0])+R_,W-1))+1; y0,y1=int(max(min(a[1],b[1])-R_,0)),int(min(max(a[1],b[1])+R_,H-1))+1
        if x1<=x0 or y1<=y0: continue
        d=b-a; l2=d@d+1e-9; X=xx[y0:y1,x0:x1]-a[0]; Y=yy[y0:y1,x0:x1]-a[1]; t=np.clip((X*d[0]+Y*d[1])/l2,0,1); ex,ey=X-t*d[0],Y-t*d[1]; e=np.hypot(ex,ey); st=s0+(s1-s0)*t; k=e<D[y0:y1,x0:x1]; D[y0:y1,x0:x1][k]=e[k]; ST[y0:y1,x0:x1][k]=st[k]; AN[y0:y1,x0:x1][k]=(np.arctan2(-ey,ex)[k]/(2*np.pi))%1
lab,cnt=nd.label((inside>0)&(cut==0)); sz=nd.sum(np.ones_like(lab),lab,range(1,cnt+1))/S**2*1e6; big=[i+1 for i in range(cnt) if sz[i]>14]; print('pieces',len(big),'of',cnt,'mm2',np.round(sorted(sz),1))
near=nd.distance_transform_edt(~np.isin(lab,big),return_distances=False,return_indices=True); lab=lab[tuple(near)]; ids={b:i for i,b in enumerate(big)}; ID=np.vectorize(ids.get)(lab).astype(np.uint8); seeds=[]
for b in big: y,x=nd.center_of_mass(lab==b); seeds.append([round(X0+x/S,5),round(Y1-y/S,5),round(float((lab==b).sum())/S**2*1e6,1)])
im=np.stack([np.clip(ST*255,0,255),np.clip(D/(.0016*S)*255,0,255),ID*8.],2).astype(np.uint8); im=np.dstack([im,(1+AN*254).astype(np.uint8)]); cv2.imwrite(sys.argv[1],im,[cv2.IMWRITE_WEBP_QUALITY,101]); json.dump(dict(seeds=seeds,box=[X0,Y0,X1,Y1],hit=HIT.tolist()),open(sys.argv[2],'w'))
v=np.zeros((H,W,3),np.uint8); c=r.integers(60,200,(len(big),3)); v=c[ID].astype('f')*inside[...,None]; w=np.clip(1-(D/S*1000)/(.35*np.maximum(ST,.05)),0,1)[...,None]; cv2.imwrite('/tmp/a.jpg',cv2.resize(v*(1-w)+255*w,(W//2,H//2),interpolation=cv2.INTER_AREA))
