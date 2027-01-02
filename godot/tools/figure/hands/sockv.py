from where import *
import cv2,glob,numpy as np,os,sys
"""sockv.py DIR OUT [NAMES]: how much bright background shows inside each face, and the pictures"""
F=sorted(glob.glob(sys.argv[1]+'/*.png')); N=sys.argv[3].split(',') if len(sys.argv)>3 else None; I=[]
for f in F:
    n=os.path.basename(f)[:-9]
    if N and n not in N: continue
    i=cv2.imread(f); S=560; m=(i[...,0]>150)&(i[...,2]>150)&(i[...,1]<.45*np.minimum(i[...,0],i[...,2])); tot=[]; 
    for k in range(9):
        a=m[:,k*S:(k+1)*S].astype('u1'); c,l,st,ce=cv2.connectedComponentsWithStats(a); edge=set(np.r_[l[0],l[-1],l[:,0],l[:,-1]]); tot.append(int(sum(st[j,4] for j in range(1,c) if j not in edge and abs(ce[j][1]-S/2)<70 and st[j,4]>2)))
    print(n,tot); i=i[S//2-90:S//2+90]; i=np.hstack([i[:,k*S+110:(k+1)*S-110] for k in range(9)]); i=cv2.resize(i,None,fx=.65,fy=.65,interpolation=cv2.INTER_AREA); cv2.putText(i,n,(5,16),0,.5,(0,0,0),2); I.append(i)
cv2.imwrite(sys.argv[2],np.vstack(I))
