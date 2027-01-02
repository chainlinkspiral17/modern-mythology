"""ab.py DIR1 DIR2 OUT [N]: two runs of the same shots; where they differ most, both cut out side by side"""
import sys,glob,cv2,numpy as np
L=[]
for f in sorted(glob.glob(sys.argv[1]+'/**/*.jpg',recursive=True)):
    g=f.replace(sys.argv[1],sys.argv[2]); b=cv2.imread(g); a=cv2.imread(f)
    if b is None: continue
    d=cv2.absdiff(a,b).max(2); m=(d>28).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),'u1')); n,l,s,c=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((11,11),'u1')))
    for i in range(1,n): k=int(m[l==i].sum()); L.append((k,f,c[i]))
L.sort(key=lambda x:-x[0]); print(len(L),'spots',[x[0] for x in L[:10]]); R=[]; seen={}
for k,f,(x,y) in L:
    if seen.get(f,0)>=1 or len(R)>=(int(sys.argv[4]) if len(sys.argv)>4 else 24): continue
    seen[f]=seen.get(f,0)+1; a=cv2.imread(f); b=cv2.imread(f.replace(sys.argv[1],sys.argv[2])); h,w=a.shape[:2]; x0=int(np.clip(x-100,0,w-200)); y0=int(np.clip(y-90,0,h-180)); c=cv2.resize(np.hstack([q[y0:y0+180,x0:x0+200] for q in(a,b)]),None,fx=1.25,fy=1.25); cv2.putText(c,'%d %s'%(k,'/'.join(f.split('/')[-2:])[:-4]),(4,14),0,.45,(0,255,255),1); R.append(c)
R+=[R[0]*0]*(-len(R)%4); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(R[i:i+4]) for i in range(0,len(R),4)]))
