"""sh.py OUT COLS FILES..: the middle of each close picture, named, on one sheet"""
from where import *
import sys,cv2,numpy as np,glob
out,c=sys.argv[1],int(sys.argv[2]); F=[f for g in sys.argv[3:] for f in sorted(glob.glob(g))]; I=[]; w=int(2000/c)
for f in F:
    a=cv2.imread(f); H,W=a.shape[:2]; h=int(H*.72); a=a[int(H*.14):int(H*.86),W//2-int(h*.7):W//2+int(h*.7)]; a=cv2.resize(a,(w,int(w/1.4)),interpolation=cv2.INTER_AREA); cv2.putText(a,f.split('/')[-1][:-4].replace('_empty',''),(4,14),0,.42,(0,255,255),1,cv2.LINE_AA); I.append(a)
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)])); print(len(F))
