"""skymend.py: the last brush marks in the sky, filled with his own clouds from beside them"""
import cv2,numpy as np
s=cv2.imread('street.sky.png'); S=1.868
def mend(X0,Y0,X1,Y1,dx,dy=0):
    x0,x1=int(2503+X0/S),int(2503+X1/S); y0,y1=int(637+Y0/S),int(637+Y1/S); src=s[y0+dy:y1+dy,x0+dx:x1+dx].copy(); m=np.zeros(src.shape[:2],np.uint8); m[3:-3,3:-3]=255
    global s_; s[:]=cv2.seamlessClone(src,s,m,((x0+x1)//2,(y0+y1)//2),cv2.NORMAL_CLONE)
mend(505,318,790,425,160); mend(300,425,480,640,190); mend(-30,500,150,640,330); mend(1480,520,1760,620,-170)
def ease(X0,Y0,X1,Y1,dx,f):                              # and laid over softly, where two of his skies meet
    H,W=s.shape[:2]; m=np.zeros((H,W),np.float32); m[int(637+Y0/1.77):int(637+Y1/1.77),int(2480+X0/1.77):int(2480+X1/1.77)]=1; m=cv2.GaussianBlur(m,(0,0),f)[...,None]; s[:]=(s*(1-m)+np.roll(s,-dx,1)*m).round().astype(np.uint8)
ease(270,395,420,560,150,16); ease(-10,470,200,560,320,14)
def sky_at(a0,a1,e0,e1,turn,f):                          # by compass and height, from so many degrees along
    H,W=s.shape[:2]; m=np.zeros((H,W),np.float32); m[int((90-e1)/180*H):int((90-e0)/180*H),int((a0/360+.5)*W):int((a1/360+.5)*W)]=1; m=cv2.GaussianBlur(m,(0,0),f)[...,None]; s[:]=(s*(1-m)+np.roll(s,-int(turn/360*W),1)*m).round().astype(np.uint8)
sky_at(128,150,3.5,20,-26,16); sky_at(118,130,10,14,-14,8)
c=s[637:1024,3300:4090]; cv2.imwrite('look/z2.jpg',cv2.resize(cv2.convertScaleAbs(c,alpha=1.2),None,fx=2,fy=2))
cv2.imwrite('street.sky.png',s); c=s[660:1024,1900:3440]; cv2.imwrite('look/z.jpg',cv2.resize(cv2.convertScaleAbs(c,alpha=1.2),None,fx=1.1,fy=1.1))
