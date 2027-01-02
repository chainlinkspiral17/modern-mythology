"""rect.py PX K…: the floor as each painting has it, laid flat (x right, z down); dark where something else stands"""
import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import sys,os,json,numpy as np,cv2; sys.path.insert(0,ROOT+'/tools/splat'); import paint_set as ps
V=ROOT+'/assets/concept/scenes/angles/v5_roberts_kitchen'; R=RB; S=int(sys.argv[1]); z=np.load(R+'/things.npz',allow_pickle=True); names=list(z['names']); t=names.index('Clay'); J=json.load(open(V+'/views.json')); J=J['views'] if isinstance(J,dict) else J
x0,x1,z0,z1=-5.5,5.5,-7.12,-.08; w,h=int((x1-x0)*S),int((z1-z0)*S); U,Z=np.meshgrid(x0+(np.arange(w)+.5)/S,z0+(np.arange(h)+.5)/S); Q=np.zeros((h*w,3)); Q[:,0]=U.ravel(); Q[:,2]=Z.ravel()
def one(k,r=14,useH=True):
    v=ps.View(V,next(v for v in J if v['k']==k)); x,y,d=v.look(Q); H=z['H'][z['ks'].tolist().index(k),t] if useH else np.eye(3); e=H[2,0]*x+H[2,1]*y+H[2,2]; X=(H[0,0]*x+H[0,1]*y+H[0,2])/e; Y=(H[1,0]*x+H[1,1]*y+H[1,2])/e; pic=cv2.imread(R+'/orig/v%03d.png'%k); sc=pic.shape[1]/v.w; ok=(d>.12)&(X>4)&(Y>4)&(X<v.w-5)&(Y<v.h-5); o=z['own'][z['ks'].tolist().index(k)]; bad=cv2.dilate((o!=t).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r+1,r+1)))
    X=np.where(ok,X,-99).reshape(h,w).astype('f'); Y=np.where(ok,Y,-99).reshape(h,w).astype('f'); mk=cv2.remap(1-bad.astype('f'),X/2-.25,Y/2-.25,cv2.INTER_LINEAR,borderValue=0)>.98; c=np.abs(v.pos[1])/np.maximum(np.linalg.norm(v.pos-Q,axis=1),.1); fine=(v.w/2/v.tx/np.maximum(d,.2)*c).reshape(h,w)*sc; got=cv2.remap(pic,X*sc,Y*sc,cv2.INTER_CUBIC,borderValue=0); return got,mk,fine
if __name__=='__main__':
    O=[]
    for k in map(int,sys.argv[2:]):
        g,m,f=one(k); g=np.where(m[...,None],g,g//4); 
        for i in range(23): cv2.line(g,(int(i*.5*S),0),(int(i*.5*S),h),(90,255,90) if i%2==0 else (60,130,60),1)
        for i in range(15): yy=int((-7+i*.5-z0)*S); cv2.line(g,(0,yy),(w,yy),(90,255,90) if i%2==0 else (60,130,60),1)
        cv2.putText(g,'%d'%k,(8,24),0,.8,(0,255,255),2); O.append(g); print(k,[int(np.percentile(f[m],q)) for q in (10,50,90)] if m.any() else 0)
    O+=[O[0]*0]*(-len(O)%3); cv2.imwrite('/tmp/f.jpg',np.vstack([np.hstack(O[i:i+3]) for i in range(0,len(O),3)]),[1,90])
