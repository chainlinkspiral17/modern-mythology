"""sheet_graciela.py: Graciela's sheet: sheet.py's stuffs and the roses she stitched on her pillowcases, off Andy's painting v006.  python3 sheet_graciela.py GRACIELA_PAINTINGS MAYA_PAINTINGS OUT.png"""
import numpy as np, sheet
from sheet import N,CELL
CELL['roses']=CELL['quilt']; CELL['percale']=CELL['knit']
if __name__=='__main__':
    import sys,cv2
    paint,maya,out=sys.argv[1:4]; S,put,noise=sheet.make(maya,None,[('pic%d'%i,12,[[1710,257],[1890,270],[1848,444],[1682,417]]) for i in range(4)])
    p=cv2.imread(paint+'/v006.png')[...,::-1].astype(np.float32); W=cv2.warpPerspective(p,cv2.getPerspectiveTransform(np.float32([[262,642],[672,536],[798,680],[392,828]]),np.float32([[0,0],[511,0],[511,511],[0,511]])),(512,512),flags=cv2.INTER_CUBIC)
    s=W.max(2)-W.min(2); l=W.mean(2); base=cv2.GaussianBlur(cv2.medianBlur(W.clip(0,255).astype(np.uint8),101).astype(np.float32),(0,0),40); r=(W/base); m=cv2.GaussianBlur(((r.mean(2)<.80)&(np.hypot(*(np.mgrid[0:512,0:512]-256))<150)).astype(np.float32),(0,0),2.0)[...,None]; lin=np.float32([206,198,182])*(1+.03*noise(512,512,5,5)+.02*noise(512,512,.7,.7))[...,None]
    put('roses',lin*(1-m)+np.clip(r,.1,1.1)*np.float32([206,198,182])*m); y,x=np.mgrid[0:256,0:256]; put('percale',np.float32([206,198,182])*(1+.05*noise(256,256,14,5)+.02*noise(256,256,.7,.7))[...,None]); cv2.imwrite(out,S[...,::-1])
