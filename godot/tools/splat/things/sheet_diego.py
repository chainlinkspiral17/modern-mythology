"""sheet_diego.py: Diego's own sheet: sheet.py's stuffs, his schoolbooks' spines and covers, boot leather, canvas, worn oak off his desk.  python3 sheet_diego.py DIEGO_PAINTINGS MAYA_PAINTINGS OUT.png"""
import numpy as np, sheet
from sheet import N,CELL
BOOKS=[('2b5450','e0d2a8','CHEMISTRY','THE CENTRAL SCIENCE'),('2e4656','d8d0b8','ORGANIC CHEMISTRY','SECOND EDITION'),('5e3430','dcc79a','PHYSICS','PRINCIPLES & PROBLEMS'),('cbbd9d','4a2a22','FIELD NOTES','JUNE'),('3b4a52','d3c6a4','CALCULUS','EARLY FUNCTIONS'),('6c3f37','e2cfa2','WORLD HISTORY','VOLUME TWO')]
CELL['leather']=CELL['quilt']; CELL['canvas']=CELL['knit']; CELL['oak']=CELL['tote']; CELL['screen']=CELL['delft']
if __name__=='__main__':
    import sys,cv2,os; from PIL import Image,ImageDraw,ImageFont
    paint,maya,out=sys.argv[1:4]; S,put,noise=sheet.make(maya,None,[('pic%d'%i,12,[[1710,257],[1890,270],[1848,444],[1682,417]]) for i in range(4)]); hx=lambda s: np.array([int(s[i:i+2],16) for i in (0,2,4)],float); F=lambda n,s: ImageFont.truetype(os.path.join(os.environ['FONTS'],n),s)
    ph=lambda k: cv2.imread('%s/v%03d.png'%(paint,k))[...,::-1].astype(np.float32); W=lambda k,q,w=256,h=256: cv2.warpPerspective(ph(k),cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    for i,(c,ink,t,sub) in enumerate(BOOKS):
        im=Image.new('RGB',(384*3,64*3),tuple(int(v) for v in hx(c))); d=ImageDraw.Draw(im); I=tuple(int(v) for v in hx(ink)); f=F('BebasNeue-Regular.ttf',128); z=min(1,840/f.getlength(t)); f=F('BebasNeue-Regular.ttf',int(128*z)); d.text((110,96),t,font=f,fill=I,anchor='lm'); d.rectangle([60,0,72,192],fill=I); d.rectangle([1068,0,1080,192],fill=I); d.ellipse([990,66,1050,126],outline=I,width=8)
        a=np.asarray(im.rotate(-90,expand=True)).astype(np.float32); h,w=a.shape[:2]; a=a*(1+.05*noise(h,w,3,10))[...,None]; wear=noise(h,w,2.5,6)>2.1; a[wear]=a[wear]*.6+hx('b9ad98')*.35; put('spine%d'%i,a)
        if i<4:
            im=Image.new('RGB',(512,512),tuple(int(v) for v in hx(c))); d=ImageDraw.Draw(im); f=F('BebasNeue-Regular.ttf',96); z=min(1,440/f.getlength(t)); d.text((256,70),t,font=F('BebasNeue-Regular.ttf',int(96*z)),fill=I,anchor='mm'); d.text((256,470),sub,font=F('Inter-Variable.ttf',22),fill=I,anchor='mm'); r=np.random.default_rng(i)
            for j in range(16):                              # a lattice of atoms, drawn thin
                x,y=110+(j%4)*96,150+(j//4)*82; d.ellipse([x-13,y-13,x+13,y+13],outline=I,width=5); (j%4<3) and d.line([x+13,y,x+83,y],fill=I,width=4); (j<12) and d.line([x,y+13,x,y+69],fill=I,width=4)
            a=np.asarray(im).astype(np.float32)*(1+.05*noise(512,512,9,9))[...,None]; wear=noise(512,512,2,5)>2.2; a[wear]=a[wear]*.65+hx('b9ad98')*.3; put('cover%d'%i,a)
    put('leather',(150*(1+.10*noise(256,256,5,3)+.07*noise(256,256,1.5,1.5)+.10*(noise(256,256,14,1.5)>1.6)))[...,None]*np.ones(3)); yy,xx=np.mgrid[0:256,0:256]; put('canvas',(150*(1+.06*np.sin(xx*1.57)*np.sin(yy*1.57)+.09*noise(256,256,7,4)+.05*noise(256,256,2,2)))[...,None]*np.ones(3))
    o=W(6,[[720,790],[800,800],[800,860],[715,850]]).mean(2); g=cv2.GaussianBlur(o,(0,0),40); put('oak',(150*np.clip(o/g,.5,1.6)**1.1*(1+.10*noise(256,256,1.2,46)+.06*noise(256,256,.6,18)))[...,None]*np.ones(3))
    im=Image.new('RGB',(512,512),(20,24,30)); d=ImageDraw.Draw(im); [d.rectangle([40,60+i*44,40+int(np.random.default_rng(i+3).uniform(220,430)),72+i*44],fill=(168,160,132)) for i in range(9)]; put('screen',np.asarray(im).astype(float)); cv2.imwrite(out,S[...,::-1])
