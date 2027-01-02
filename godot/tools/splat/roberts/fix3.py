import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import cv2,numpy as np
D=RB+'/plates/'
im=cv2.imread('/tmp/base.png'); k=im.shape[1]/1400; S=im.shape[1]/4.54; X=lambda x:int(round((x+2.9)*S)); H=im.shape[0]
u=im[:int(228*k),int(1203*k):int(1386*k)]; u=cv2.copyMakeBorder(u,0,0,0,0,0); kick=im[int(205*k):int(226*k),int(1230*k):int(1360*k)]; kick=(cv2.resize(kick,(u.shape[1],H-u.shape[0]))*.6).astype(np.uint8); u=np.vstack([u,kick]); pair=np.hstack([u[:,::-1],u])
for a,b,q in ((-2.9,-2.42,u),(-2.42,-1.58,pair),(-1.58,-.38,pair),(.42,1.64,pair)): w=X(b)-X(a); im[:,X(a):X(b)]=cv2.resize(q,(w,H),interpolation=cv2.INTER_AREA)
cv2.imwrite(D+'base.png',im); cv2.imwrite('/tmp/base2.png',im)
w=cv2.imread(D+'westwall.png'); k=w.shape[1]/900; m=np.zeros(w.shape[:2],np.uint8)
for a,b,c,d in ((524,745,550,800),(272,45,385,68),(530,345,615,395),(20,630,330,680),(20,400,45,425),(0,0,60,50)): m[int(b*k):int(d*k),int(a*k):int(c*k)]=255
big=cv2.GaussianBlur(w,(0,0),25).astype('f'); t=np.load('plaster.npy').astype('f'); T=np.tile(t,(3,3,1))[:w.shape[0],:w.shape[1]]; 
mm=(m>0); keep=(~mm).astype('f'); keep[:, :]*=(w.max(-1)>70); g=cv2.GaussianBlur(w.astype('f')*keep[...,None],(0,0),30)/np.maximum(cv2.GaussianBlur(keep,(0,0),30),1e-3)[...,None]; a=cv2.GaussianBlur(m.astype('f')/255,(0,0),5)[...,None]; w=w*(1-a)+g*T*a; cv2.imwrite(D+'westwall.png',w.clip(0,255).astype(np.uint8)); cv2.imwrite('/tmp/ww.png',w.clip(0,255))
