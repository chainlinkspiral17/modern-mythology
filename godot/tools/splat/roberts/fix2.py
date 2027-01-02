import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import cv2,numpy as np,json
R=RB+'/'; D=R+'plates/'; P=json.load(open(R+'plates.json')); B={p['name']:p for p in P}
b=B['base']; im=cv2.imread(D+'base.png'); S=im.shape[1]/(b['box'][1]-b['box'][0]); X=lambda x:int(round((x-b['box'][0])*S))
src=im[:,X(.44):X(1.60)][:,::-1]; w=X(-.40)-X(-1.56); im[:,X(-1.56):X(-1.56)+w]=cv2.resize(src,(w,im.shape[0])); cv2.imwrite(D+'base.png',im); cv2.imwrite('/tmp/base.png',im)
w_=B['westwall']; print(w_['box'],w_['axis'],w_['at'],w_.get('px'))
im=cv2.imread(D+'westwall.png').astype('f'); S=im.shape[1]/(w_['box'][1]-w_['box'][0]); print(im.shape)
if w_['box'][2]>.5:
    t=np.load(RB+'/plaster.npy').astype('f'); add=int(round((w_['box'][2]-.15)*S)); n=min(400,im.shape[0]//2); k=int(.10*S)
    tile=np.tile(t,(add//t.shape[0]+2,im.shape[1]//t.shape[1]+2,1))[:add+k,:im.shape[1]]; med=np.median(im[-n:].reshape(-1,3),0); lowb=cv2.GaussianBlur(np.vstack([im[-k:]]),(0,0),30).mean(0,keepdims=True); lowb=cv2.GaussianBlur(lowb,(0,0),60); tile=tile*(.5*med+.5*lowb)
    a=np.linspace(0,1,k)[:,None,None]; out=np.vstack([im[:-k],im[-k:]*(1-a)+tile[:k]*a,tile[k:]]); w_['box'][2]=.15; cv2.imwrite(D+'westwall.png',out.clip(0,255).astype(np.uint8)); cv2.imwrite('/tmp/ww.png',out)
json.dump(P,open(R+'plates.json','w'),indent=1)
