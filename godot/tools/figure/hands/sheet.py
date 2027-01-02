"""sheet.py OUT FILES: a contact sheet of hand pictures, three views each, six a row"""
from where import *
import cv2,sys,numpy as np
T=[]
for f in sys.argv[2:]:
    i=cv2.imread(f); h=250; i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h)); cv2.putText(i,f.split('/')[-1][:44],(4,14),0,.42,(0,255,255),1); T.append(i)
n=2; w=max(t.shape[1] for t in T); T=[np.pad(t,((0,4),(0,w-t.shape[1]+4),(0,0))) for t in T]
while len(T)%n: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]))
