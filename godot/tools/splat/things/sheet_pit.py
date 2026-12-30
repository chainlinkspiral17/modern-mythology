"""sheet_pit.py: the back office's sheet: the lettering on Ben's keyboard.  python3 sheet_pit.py OUT.png"""
import numpy as np, sheet
from sheet import N,CELL
CELL['keys']=((1027+0)/N,(1539+3)/N,(2045)/N,(1789)/N)       # the wide cell, 4 to 1
ROWS=[[('ESC',1),(None,.5)]+[('F%d'%i,1) for i in range(1,13)]+[(None,.5),('DEL',1)],[(c,1) for c in '`1234567890-=']+[('BACK',2)],[('TAB',1.5)]+[(c,1) for c in 'QWERTYUIOP[]']+[('\\',1.5)],[('CAPS',1.75)]+[(c,1) for c in "ASDFGHJKL;'"]+[('ENTER',2.25)],[('SHIFT',2.25)]+[(c,1) for c in 'ZXCVBNM,./']+[('SHIFT',2.75)],[('CTRL',1.25),('ALT',1.25),('WIN',1.25),('',6.25),('ALT',1.25),('FN',1.25),('CTRL',1.25),('',1.25)]]
def keys():                                                 # (name, x, row, width) in keys, the whole 15 wide
    for j,R in enumerate(ROWS):
        x=0.
        for n,w in R:
            if n is not None: yield n,x,j,w
            x+=w
if __name__=='__main__':
    import sys,cv2,os; from PIL import Image,ImageDraw,ImageFont
    S=np.full((N,N,3),128,np.uint8); r=np.random.default_rng(3); from scipy.ndimage import gaussian_filter; F=lambda s: ImageFont.truetype(os.path.join(os.environ['FONTS'],'Inter-Variable.ttf'),s); W,H=2400,960; im=Image.new('RGB',(W,H),(58,56,54)); d=ImageDraw.Draw(im); u=W/15; v=H/6
    for n,x,j,w in keys(): one=len(n)==1; f=F(66 if one else 34); d.text(((x*u+34),(j*v+30)),n,font=f,fill=(196,188,172))
    a=np.asarray(im).astype(np.float32); g=gaussian_filter(r.standard_normal((H,W)),(9,9)); a*=(1+.04*g/g.std())[...,None]; sh=gaussian_filter(r.standard_normal((H,W)),(40,60)); a*=(1+.05*np.clip(sh/sh.std(),-2,2))[...,None]; q=[int(round(t*N)) for t in CELL['keys']]; S[q[1]:q[3],q[0]:q[2]]=cv2.resize(a.clip(0,255).astype(np.uint8),(q[2]-q[0],q[3]-q[1]),interpolation=cv2.INTER_AREA)
    n1=gaussian_filter(r.standard_normal((N,N)),3); 
    for c in ('cloth','plain','metal'): q=[int(round(t*N)) for t in CELL[c]]; S[q[1]:q[3],q[0]:q[2]]=np.clip(150*(1+.06*(n1/n1.std())[q[1]:q[3],q[0]:q[2]]),0,255)[...,None]
    cv2.imwrite(sys.argv[1],S[...,::-1])
