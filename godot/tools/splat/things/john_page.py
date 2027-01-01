"""john_page.py: what John writes on the bench in chapter 5, in his hand, for StagePage.gd: assets/art/hero/john_page.png (r the ink, g ten times the row) and resources/stages/john_page.json (where every row runs)"""
import os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
G=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..'); W,H=1200,1590; RULE=.0327044; TOP=.0955975; r=np.random.default_rng(5)
ROWS=[(1,'Hierophant.',1),(2,'Tradition. Institution.',2),(3,'Interpretation of',3),(4,'Sacred Knowledge.',4),(5,'But the rigidity...',6),(6,'borders on tyranny?',7),(10,"Don't approach him.",10),(11,'Write around him. Witness',12),(12,'from the periphery.',13),(13,'Build the case in',15),(14,'negative space.',16)]
ink=np.zeros((H,W),'f'); row=np.zeros((H,W),np.uint8); out={}
def put(n,im,x0,x1,v,letters):
    global ink,row; a=np.asarray(im,'f')/255; near=np.asarray(im.filter(__import__('PIL.ImageFilter',fromlist=['x']).MaxFilter(9)),'f')>20; row[near]=n*10; ink=np.maximum(ink,a); out[str(n)]=dict(x0=x0/W,x1=x1/W,v=[round(float(q)/H,4) for q in v],letters=letters)
def line_y(k): return (TOP+RULE*k)*H
at={}
for n,t,k in ROWS:
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); x=168.+r.uniform(-4,6); f=ImageFont.truetype(G+'/resources/fonts/ReenieBeanie-Regular.ttf',92); y=line_y(k); x0=x; v=[]
    for w in t.split(' '):
        at[(n,w)]=(x,x+d.textlength(w,font=f)); z=Image.new('L',(W,H)); ImageDraw.Draw(z).text((x,y-6+r.uniform(-2,2)),w,font=f,fill=255,anchor='ls',stroke_width=1); im=Image.fromarray(np.maximum(np.asarray(im),np.asarray(z))); x+=d.textlength(w+' ',font=f)+r.uniform(-3,6)
    a=np.asarray(im)>90; xs=np.nonzero(a.any(0))[0]; c=np.linspace(xs[0],xs[-1],60).astype(int)
    for q in c: s=np.nonzero(a[:,max(q-4,0):q+5].any(1))[0]; v.append(s.mean() if len(s) else y-18)
    put(n,im,xs[0],xs[-1],v,len(t.replace(' ','')))
a,b=at[(6,'tyranny?')]; b-=18
for i,n in enumerate((7,8,9)):
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); xs=np.linspace(a-6+5*i,b+8-4*i,60); ys=line_y(7)+10+i*9+4*np.sin(np.linspace(0,2.6,60)+i)+np.linspace(3,-4,60); d.line(list(zip(xs,ys)),fill=255,width=5,joint='curve'); put(n,im,xs[0],xs[-1],ys,1)
o=np.zeros((H,W,3),np.uint8); o[...,0]=np.clip(ink*255,0,255); o[...,1]=row; os.makedirs(G+'/assets/art/hero',exist_ok=True); Image.fromarray(o).save(G+'/assets/art/hero/john_page.png'); json.dump(dict(bound=True,size=[W,H],rule=RULE,top=TOP,rows=out),open(G+'/resources/stages/john_page.json','w'))
p=np.full((H,W,3),205,np.uint8); p[ink>.4]=(30,30,70); Image.fromarray(p).resize((600,795)).save('/tmp/jp.jpg')
# the leaf on the left: full already, in a small quick hand nobody can read (john_left.png, ink in the alpha)
im=Image.new('L',(W*2,H*2)); d=ImageDraw.Draw(im)
for i in range(21):
    if i in (6,13): continue
    x=190.+r.uniform(-14,14)+(90 if i in (0,7,14) else 0); y=2*(TOP+RULE*i*1.22)*H-10; end=2*W*(.90-.22*(i in (5,12,20))*1.6-.06*abs(np.sin(i*1.7)))
    while x<end:
        n=int(r.integers(2,10)); p=[]; pen=r.uniform(-4,4)
        for k in range(n):
            w=r.uniform(20,32); up=(r.random()<.24)*r.uniform(26,44); dn=(r.random()<.13)*r.uniform(22,36); h=r.uniform(13,20)
            t=np.linspace(0,2*np.pi,14); p+=[(x+w*q/(2*np.pi)+5*np.sin(q*1.9),y+pen-(h+up)*max(0,np.sin(q))**1.3+dn*max(0,-np.sin(q))-2*np.sin(q*2)) for q in t]; x+=w
        d.line(p,fill=235,width=5,joint='curve'); x+=r.uniform(26,42)
        if r.random()<.08: d.line([(p[0][0]-4,y-12),(p[-1][0]+6,y-9)],fill=235,width=5)
a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype('f')[...,None]/255; g=r.normal(0,2.2,(H,W,1)); Image.fromarray((np.array([201.,178.,137.])*(1-a)+np.array([44.,38.,58.])*a+g).clip(0,255).astype('u1')).save(G+'/assets/art/hero/john_left.png')
