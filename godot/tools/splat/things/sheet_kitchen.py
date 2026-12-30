"""sheet_kitchen.py: the Millers' kitchen's own sheet: sheet.py's stuffs with the second row of spines given over to green paint, marble, pine, steel, wicker and what is stuck to the fridge.
  python3 sheet_kitchen.py KITCHEN_PAINTINGS MAYA_PAINTINGS OUT.png"""
import numpy as np, sheet
from sheet import N,CELL
for i,n in enumerate(('green','steel','marble','pine','weave','towel','plateA','plateB')): CELL[n]=((i*256+3)/N,(384+3)/N,((i+1)*256-3)/N,((768 if i<6 else 384+256)-3)/N)
for i,n in enumerate(('sam','chief','dog','note1')): CELL[n]=((1024+i*256+3)/N,(1536+3)/N,(1024+(i+1)*256-3)/N,(1792-3)/N)
for i,n in enumerate(('plateC','kid1','kid2','land')): CELL[n]=((i*256+3)/N,(1792+3)/N,((i+1)*256-3)/N,(2048-3)/N)
CELL['note2']=((1536+3)/N,(384+256+3)/N,(1536+256-3)/N,(768-3)/N); CELL['cal']=((1792+3)/N,(384+256+3)/N,(2048-3)/N,(768-3)/N)
if __name__=='__main__':
    import sys,cv2; from PIL import Image,ImageDraw,ImageFont; import os
    paint,maya,out=sys.argv[1:4]; S,put,noise=sheet.make(maya,None,[('pic%d'%i,12,[[1710,257],[1890,270],[1848,444],[1682,417]]) for i in range(4)]); r=np.random.default_rng(8)
    ph=lambda k: cv2.imread('%s/v%03d.png'%(paint,k))[...,::-1].astype(np.float32); W=lambda k,q,w=256,h=256: cv2.warpPerspective(ph(k),cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    def flat(a,s): g=cv2.GaussianBlur(a.mean(2),(0,0),s,borderType=cv2.BORDER_REFLECT); return a/g[...,None]
    def tile(a,h,w):
        while a.shape[0]<h: a=np.concatenate([a,a[::-1]],0)
        while a.shape[1]<w: a=np.concatenate([a,a[:,::-1]],1)
        return a[:h,:w]
    g=flat(W(2,[[805,128],[1185,128],[1185,172],[805,172]],384,48),14); g=np.rot90(tile(g/g.mean((0,1)),256,384),1); put('green',150*g**1.3)
    p=flat(W(10,[[207,674],[254,677],[254,774],[207,780]],100,384),26); p=tile(p/p.mean((0,1)),384,256); put('pine',150*(p.mean(2,keepdims=True)*.6+p*.4)**.55*(1+.055*noise(384,256,1.6,40)+.03*noise(384,256,.7,9)+.03*noise(384,256,9,70))[...,None])
    m=flat(W(2,[[1390,800],[1660,790],[1690,1040],[1390,1020]],300,300),30); m=tile(m/np.percentile(m,70,axis=(0,1)),384,256); put('marble',208*np.clip(m,0,1.15)**1.25)
    put('steel',(178*(1+.030*noise(384,256,.6,60)+.025*noise(384,256,8,90)))[...,None]*np.array([1,.985,.96]))
    y,x=np.mgrid[0:384,0:256]; c=16; o=((x//c+y//(c//2))%2); a=.62+.38*np.where(o,np.sin((x%c)/c*np.pi),np.sin((y%(c//2))/(c/2)*np.pi)); put('weave',(185*a*(1+.10*noise(384,256,3,2)))[...,None]*np.ones(3))
    t=np.full((384,256,3),(206.,198,180))*(1+.05*np.sin(x*1.6)*np.sin(y*1.6)+.03*noise(384,256,4,4))[...,None]
    for y0,h,cc in ((250,14,(74,100,128)),(276,30,(74,100,128)),(318,8,(74,100,128)),(60,8,(74,100,128))): t[y0:y0+h]=t[y0:y0+h]*.25+np.array(cc)*.75*(1+.08*noise(h,256,2,1))[...,None]
    put('towel',t)
    yy,xx=np.mgrid[0:512,0:512]; q=np.arctan2(yy-256,xx-256); rr=np.hypot(yy-256,xx-256)/250.
    for n,base,ink,k in (('plateA',(222,216,202),(70,98,140),12),('plateB',(96,122,158),(216,214,206),9),('plateC',(226,214,188),(188,170,136),0)):    # plates seen from above: a rim with sprigs, a ring, something in the middle
        a=np.array(base,float)*(1+.03*noise(512,512,6,6))[...,None]; b=np.zeros((512,512),bool)
        if k: w_=noise(512,512,2.2,2.2)*.10; b|=(np.abs(rr-.83-.055*np.sin(q*k*2)+w_*.3)<.022)|((np.hypot((q*k/np.pi/2%1-.5)*1.6,(rr-.83)*6)+w_)<.26)|(np.abs(rr-.64)<.010)|(np.abs(rr-.97)<.012)|((rr<.5)&(np.sin(q*7+rr*9+w_*8)*np.cos(rr*19+w_*6)>.52))
        else: b|=(np.abs(rr-.70)<.008)|(np.abs(rr-.95)<.010)
        b=cv2.GaussianBlur(b.astype(np.float32),(0,0),1.4)[...,None]; put(n,a*(1-b*.85)+np.array(ink)*b*.85)
    put('sam',W(5,[[1605,362],[1831,324],[1833,647],[1605,625]])*1.25); put('chief',W(5,[[1286,419],[1393,399],[1393,606],[1287,606]])*1.25); put('dog',W(2,[[12,50],[106,49],[122,211],[3,190]])*1.2); put('note1',W(2,[[20,392],[158,392],[175,540],[22,560]])*1.2); put('note2',W(2,[[42,545],[189,541],[181,745],[34,688]])*1.2); put('land',W(2,[[90,822],[269,905],[266,1118],[112,1008]])*1.25)
    F=lambda f,s: ImageFont.truetype(os.path.join(os.environ['FONTS'],f),s)
    def kid(n,how):                                       # a small child's drawing in wax crayon
        im=Image.new('RGB',(512,512),(232,226,210)); d=ImageDraw.Draw(im); w=lambda pts,c,k=9: [d.line([tuple(np.array(a)+r.normal(0,2,2)) for a in np.linspace(p,q,9)],fill=c,width=k) for p,q in zip(pts[:-1],pts[1:])]
        if how==0:
            t_=np.linspace(0,2*np.pi,60); hx=256+150*np.sin(t_)**3; hy=230-(118*np.cos(t_)-46*np.cos(2*t_)-20*np.cos(3*t_)-8*np.cos(4*t_)); w(list(zip(hx,hy)),(190,52,48),12); [w([(256-120+i*26,190+abs(i-4.5)*14),(256-110+i*26,330-abs(i-4.5)*26)],(206,86,78),9) for i in range(10)]; d.text((196,400),'DAD',font=F('ReenieBeanie-Regular.ttf',96),fill=(52,70,130))
        else:
            w([(60,440),(450,436)],(74,128,66),16); w([(140,436),(140,280),(330,280),(330,436)],(150,82,48),10); w([(120,284),(235,180),(350,284)],(176,48,44),12); w([(215,436),(215,350),(262,350),(262,436)],(60,84,140),9); w([(160,310),(200,310),(200,345),(160,345),(160,310)],(60,84,140),7); t_=np.linspace(0,6.3,30); w(list(zip(430+36*np.cos(t_),80+36*np.sin(t_))),(222,170,50),14); [w([(430+48*np.cos(q),80+48*np.sin(q)),(430+72*np.cos(q),80+72*np.sin(q))],(222,170,50),8) for q in np.linspace(0,5.5,8)]
            for x0,h,c in ((380,90,(60,84,140)),(420,60,(190,90,120))): w([(x0,436-h),(x0,436-h*.35),(x0-14,436)],c,8); w([(x0,436-h*.35),(x0+14,436)],c,8); w([(x0-22,436-h*.7),(x0+22,436-h*.75)],c,7); d.ellipse([x0-14,436-h-28,x0+14,436-h],outline=c,width=6)
        put(n,np.asarray(im).astype(float))
    kid('kid1',0); kid('kid2',1)
    im=Image.new('RGB',(512,512),(226,220,206)); d=ImageDraw.Draw(im); d.rectangle([0,0,512,96],fill=(60,84,110)); d.text((160,18),'JUNE',font=F('BebasNeue-Regular.ttf',76),fill=(230,224,208))
    for i in range(35): x0,y0=20+(i%7)*68,112+(i//7)*78; d.rectangle([x0,y0,x0+66,y0+76],outline=(150,140,124),width=2); (0<=i-1<30) and d.text((x0+6,y0+4),str(i),font=F('Inter-Variable.ttf',22),fill=(70,60,54))
    c5=lambda a,k,ox,oy,x0=0,y0=0: [[(px-x0)/k+ox,(py-y0)/k+oy] for px,py in a]; box=lambda a,b,c,d: [(a,b),(c,b),(c,d),(a,d)]                       # his own pictures from the hall, the stairs and the sitting room, each squared up
    for n,v,q,gain in (('cover0',9,c5([(1122,198),(1327,322),(1350,798),(1171,860)],1.6327,512,20,1010),1.3),('cover1',12,c5([(1567,186),(1663,247),(1667,746),(1573,801)],2.1053,1044,450,1430),1.15),('cover2',5,c5([(359,246),(480,223),(484,509),(359,496)],2.1231,962,348),1.25),('cover3',4,c5(box(107,1249,340,1396),1.3672,798,389,0,1160),1.2),
        ('pic0',14,c5(box(30,982,165,1077),1.7452,20,307,0,900),1.3),('pic1',14,c5(box(295,981,427,1076),1.7452,20,307,0,900),1.3),('pic2',14,c5(box(569,979,701,1074),1.7452,20,307,0,900),1.3),('pic3',14,c5(box(837,979,970,1073),1.7452,20,307,0,900),1.3),('quilt',4,c5(box(545,1269,606,1313),1.3672,798,389,0,1160),1.3),('knit',3,c5(box(1216,1229,1326,1290),1.0671,1146,348,720,1160),1.4),
        ('tote',3,c5(box(968,1272,1004,1324),1.0671,1146,348,720,1160),1.4),('chief',5,c5([(688,171),(906,139),(910,554),(689,532)],2.1231,962,348),1.25)): put(n,W(v,q)*gain)
    put('cal',np.asarray(im).astype(float)); cv2.imwrite(out,S[...,::-1])
