import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import cv2,numpy as np,json
R=RB+'/'; D=R+'plates/'
b=cv2.imread(R+'orig/v001.png')
q=np.float32([[14,262],[130,262],[214,1140],[72,1140]]); W,H=134,920; M=cv2.getPerspectiveTransform(q,np.float32([[0,0],[W,0],[W,H],[0,H]])); w=cv2.warpPerspective(b,M,(W,H),flags=cv2.INTER_CUBIC)
w=cv2.resize(w,None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(D+'post.png',w)
P=json.load(open(R+'plates.json')); 
for p in P:
    if p['name']=='post': p['box']=[1.20,1.38,.25,.25+.18*H/W]
json.dump(P,open(R+'plates.json','w'),indent=1)
v=cv2.imread(R+'orig/v008.png').astype('f'); c=v[40:420,10:440]; 
def flat(c,s):
    return c/cv2.GaussianBlur(c,(0,0),s)
c=flat(c,60); c=1+(c[30:-30,30:-30]-1)*.6; t=np.block([[[c],[c[:,::-1]]],[[c[::-1]],[c[::-1,::-1]]]]) if 0 else np.concatenate([np.concatenate([c,c[:,::-1]],1),np.concatenate([c[::-1],c[::-1,::-1]],1)],0)
cv2.imwrite(RB+'/plaster.exr' if 0 else RB+'/plaster.npy.png',(t*120).clip(0,255)); np.save(RB+'/plaster.npy',t)
def plaster(h,w,col): n=np.tile(t,(h//t.shape[0]+1,w//t.shape[1]+1,1))[:h,:w]; return n*col
for n,cut in (('foyerW',None),('kitS',None)):
    im=cv2.imread(D+n+'.png').astype('f'); h,w=im.shape[:2]; L=cv2.imread(D+n+'.look.jpg'); k=L.shape[0]/h; pw=int(round(w*k)); seen=cv2.resize(L[:,pw:2*pw],(w,h)).max(-1)>24; seen[:40*1,:]|=False
    hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV); lum=cv2.GaussianBlur(im@np.array([.11,.59,.3],'f'),(0,0),3); med=np.median(im[seen&(lum>90)],0); good=seen&(lum>.62*(med@np.array([.11,.59,.3])))
    if n=='kitS': good[:,int(w*.37):]=False
    good=cv2.erode(good.astype(np.uint8),np.ones((13,13)))
    if n=='foyerW': good[int(h*.25):int(h*.62),int(w*.18):int(w*.5)]=0; good[int(h*.55):]=0
    a=cv2.GaussianBlur(good.astype('f'),(0,0),14)[...,None]; a=np.clip(a*2-1,0,1)
    a=a*0 if n=='foyerW' else a
    o=im*a+plaster(h,w,med)*(1-a)
    if n=='foyerW':
        k_=cv2.imread(D+'kitS_first.png').astype('f'); k_=k_[:,int(k_.shape[1]*.13):int(k_.shape[1]*.35)]; g=np.maximum(cv2.GaussianBlur(k_,(0,0),2)/np.percentile(k_.reshape(-1,3),20,0),1); e=np.minimum(np.arange(g.shape[1]),np.arange(g.shape[1])[::-1])/12.; g=1+(g-1)*np.clip(e,0,1)[None,:,None]; x_=int(w*.56); hh=min(h,g.shape[0]); o[:hh,x_:x_+g.shape[1]]*=g[:hh]**.8
    cv2.imwrite(D+n+'.png',o.clip(0,255).astype(np.uint8)); cv2.imwrite('/tmp/_'+n+'.png',o.clip(0,255))
