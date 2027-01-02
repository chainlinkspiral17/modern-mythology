import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import cv2,numpy as np
D=RB+'/plates/'
w=cv2.imread(D+'westwall.png'); k=w.shape[1]/900; m=np.zeros(w.shape[:2],np.uint8)
for a,b,c,d in ((522,466,552,528),(268,40,388,72),(528,345,616,378),(18,630,330,676)): m[int(b*k):int(d*k),int(a*k):int(c*k)]=255
t=np.load('plaster.npy').astype('f'); T=np.tile(t,(3,3,1))[:w.shape[0],:w.shape[1]]; keep=(m==0).astype('f')*(w.max(-1)>70); g=cv2.GaussianBlur(w.astype('f')*keep[...,None],(0,0),22)/np.maximum(cv2.GaussianBlur(keep,(0,0),22),1e-3)[...,None]; a=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))).astype('f')/255,(0,0),5)[...,None]; w=w*(1-a)+g*T*a; cv2.imwrite(D+'westwall.png',w.clip(0,255).astype(np.uint8)); cv2.imwrite('/tmp/ww.png',w.clip(0,255))
