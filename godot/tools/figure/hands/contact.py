"""python contact.py OUT COLS W FILES..: pictures side by side, numbered"""
from where import *
import sys,cv2,numpy as np
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
for f in sys.argv[4:]:
    i=cv2.imread(f); i=cv2.resize(i,(w,int(w*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA); t=f.split('/')[-1][:-4]; cv2.putText(i,t,(6,18),0,.5,(0,0,0),3); cv2.putText(i,t,(6,18),0,.5,(255,255,255),1); L.append(i)
h=max(i.shape[0] for i in L); L=[cv2.copyMakeBorder(i,0,h-i.shape[0],0,0,cv2.BORDER_CONSTANT) for i in L]
while len(L)%c: L.append(np.zeros_like(L[0]))
cv2.imwrite(o,np.vstack([np.hstack(L[k:k+c]) for k in range(0,len(L),c)]))
