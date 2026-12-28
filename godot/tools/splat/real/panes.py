"""panes.py: his two clearest lit rooms, without the bars painted across them (the set has real ones), and each once mirrored"""
import cv2,numpy as np
a=cv2.imread('panes_old.png'); out=[]
for i,(vx,hy) in enumerate((((258,294),(250,282)),((238,288),(272,302)))):
    p=a[i*512:i*512+512]; m=np.zeros((512,512),np.uint8); m[:,vx[0]:vx[1]]=255; m[hy[0]:hy[1]]=255; m[:12]=255; m[:,:12]=255; m[:,-10:]=255; out.append(cv2.inpaint(p,m,9,cv2.INPAINT_TELEA))
cv2.imwrite('real_panes.png',cv2.vconcat([out[0],out[1],out[0][:,::-1],out[1][:,::-1]])); cv2.imwrite('look/pan.jpg',cv2.hconcat(out))
