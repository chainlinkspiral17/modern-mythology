"""pink.py DIR OUT [N]: of a --holes run, the pictures with the most inside showing, each cut out where it is, twice as large"""
import sys,glob,cv2,numpy as np
L=[]
for f in glob.glob(sys.argv[1]+'/**/*.jpg',recursive=True):
    a=cv2.imread(f).astype(int); m=((a[...,0]>170)&(a[...,2]>170)&(a[...,1]<90)).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),'u1')); n,l,s,c=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((9,9),'u1')))
    for i in range(1,n):
        k=int(m[l==i].sum()); 
        if k>12: L.append((k,f,c[i]))
L.sort(key=lambda x:-x[0]); print(len(L),'spots'); R=[]
for k,f,(x,y) in L[:int(sys.argv[3]) if len(sys.argv)>3 else 24]:
    a=cv2.imread(f); h,w=a.shape[:2]; x0=int(np.clip(x-110,0,w-220)); y0=int(np.clip(y-90,0,h-180)); c=cv2.resize(a[y0:y0+180,x0:x0+220],None,fx=1.5,fy=1.5,interpolation=cv2.INTER_NEAREST); cv2.putText(c,'%d %s'%(k,'/'.join(f.split('/')[-2:])[:-4]),(4,14),0,.45,(0,255,255),1); R.append(c)
R+=[R[0]*0]*(-len(R)%6); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+6]) for i in range(0,len(R),6)]))
