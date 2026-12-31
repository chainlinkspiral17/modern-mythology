import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import cv2,numpy as np,os; os.chdir(BUNG+'/tex')
def f(n,w,h,c=None):
    i=cv2.imread(n+'.png'); i=i[:min(h,i.shape[0]),:min(w,i.shape[1])]; o=np.zeros((h,w,3),np.uint8); o[:i.shape[0],:i.shape[1]]=i; cv2.putText(o,n,(4,14),0,.45,(0,255,255),1); return o
a=np.hstack([f('plaster',1000,600),f('floor',900,600)])
b=np.hstack([cv2.resize(f('rug1',1200,748),(500,500)),f('card',400,500),f('wood',300,500),f('brocade',400,500),f('tape',300,500)])
c=np.hstack([f('kilim',420,640),f('throw',440,640),f('rolled',150,640),f('shag',140,640),f('lace',180,640),f('boxred',280,640),f('boxgrey',290,640)])
cv2.imwrite('/tmp/t1.jpg',np.vstack([a,b,c]))
