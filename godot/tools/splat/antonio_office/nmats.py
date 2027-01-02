"""nmats.py: what Antonio's office over Ember & Ash is made of, out of Andy's fourteen painted angles of it: the painted light taken out, each so many pixels a metre"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json,mats
from gn import *
from mats import even,quilt,tame,whole
save=mats.save; rng=np.random.default_rng(4); LAB=[]
def piece(p,r,mix=.95,g=.8,hue=None,hm=.5,hi=1.8,wb=.7): LAB.append(p); return tame(even(p,r,mix,wb=wb),g,hue,hm,hi)
def both(L): return [(x,whole(x)) for q in L for x in (q,q[:,::-1].copy())]
OCH=(.50,.94,1.56); WD=(.42,.84,1.74); GRN=(.86,1.16,.98)
def go(which):
    if 'plaster' in which:
        S=420; q=[]
        for k,ax,at,u0,u1,v0,v1 in ((9,2,-.14,-1.47,-1.69,1.0,1.50),(11,0,1.69,-1.86,-1.42,1.10,1.36),(12,2,-2.905,.56,1.12,.96,1.24),(3,2,-2.905,.70,1.16,1.0,1.28),(1,2,-2.905,-.70,.70,2.2,2.60),(1,2,-2.905,.48,.80,1.30,1.95),(1,0,1.69,-1.22,-.92,1.55,2.12),(2,0,1.69,-1.24,-.97,1.5,2.1),(0,0,-1.69,-.46,-1.22,2.3,2.58),(4,0,-1.69,-1.80,-2.70,1.34,1.82)):
            a,m=plane(k,ax,at,u0,u1,v0,v1,S); (m.all() or print("out of the picture",k,u0,m.mean())); e=piece(a,38,1.,.86,None,hi=1.55,wb=.8); e=e/e.mean((0,1))*(.35*e.mean((0,1))+.65*np.array(OCH)); q.append(e)
        save('n_plaster',quilt(both(q),2400,1260,104,34,240,3),S)
    if 'brick' in which:
        Q=[[(1303,58),(1467,82),(1448,134),(1290,107)],[(1402,6),(1538,23),(1534,74),(1396,53)],[(1212,104),(1354,129),(1342,177),(1204,146)],[(1364,134),(1503,158),(1498,207),(1348,178)],[(1267,170),(1409,202),(1394,243),(1256,211)],[(1190,206),(1313,236),(1301,271),(1183,242)],[(1322,237),(1451,268),(1438,302),(1309,274)],[(1118,236),(1231,262),(1223,294),(1113,266)],[(1238,264),(1365,295),(1354,328),(1230,295)],[(1170,288),(1280,317),(1273,346),(1163,315)],[(1284,319),(1410,351),(1398,381),(1277,350)],[(1212,338),(1324,369),(1316,394),(1207,363)],[(1154,353),(1254,385),(1246,408),(1149,380)],[(1331,370),(1434,402),(1428,426),(1322,395)],[(1262,386),(1370,418),(1363,443),(1252,408)],[(1268,170),(1408,202),(1393,242),(1257,210)]]
        w,h=480,150; I=np.zeros((h*4,w*4,3),'f')
        for i,q in enumerate(Q):
            a=quad(12,q,w+16,h+12)[6:-6,8:-8]; e=piece(a,70,.9,.9,(.42,.66,1.92),.35,wb=.55); e=e[:,::-1] if i==15 else e; I[i//4*h:(i//4+1)*h,i%4*w:(i%4+1)*w]=e*rng.uniform(.82,1.18)
        save('n_brick',I,0,k=100,frac=True)
    if 'wood' in which:
        q=[]
        for k,p,w,h in ((7,[(900,965),(1480,835),(1590,935),(900,1095)],130,620),(6,[(430,20),(585,60),(620,830),(482,915)],150,900),(11,[(330,60),(430,45),(545,1100),(440,1120)],110,1000),(8,[(20,10),(70,10),(130,1100),(60,1100)],60,1000),(10,[(1690,20),(1770,20),(1640,1100),(1560,1100)],90,1000)):
            a=quad(k,p,w,h) if k!=7 else quad(k,[p[3],p[0],p[1],p[2]],130,620); q.append(piece(a,16,1.,.70,WD,.6,1.55))
        big=[np.concatenate([x,x[:,::-1]]*(2 if x.shape[1]<80 else 1),1) for x in q]; o=quilt([(x,whole(x)) for x in big],620,2400,112,36,240,9); g=cv2.GaussianBlur(rng.normal(0,1,(2400,620)).astype('f'),(0,0),sigmaX=.6,sigmaY=24); g/=g.std(); save('n_oak',o*(1+.07*g)[...,None],900)
    if 'green' in which:
        q=[piece(quad(k,p,w,h),40,1.,.9,(.92,1.10,.98),.45,2.6) for k,p,w,h in ((11,[(1066,245),(1160,224),(1160,1030),(1066,1045)],110,860),(10,[(425,70),(585,70),(632,860),(525,860)],130,860))]; save('n_green',quilt(both(q),620,1500,104,34,240,5),620)
    if 'floor' in which:
        q=[]; S=520
        for k,u0,u1,v0,v1 in ((12,.80,1.55,-2.42,-1.95),(13,-1.55,-.85,-2.60,-1.55),(12,.25,.80,-1.62,-1.30) if 0 else (12,.86,1.5,-1.96,-1.80)):
            a,m=plane(k,1,0.,u0,u1,v0,v1,S); a=a[:,np.r_[:a.shape[1]]]; q.append(piece(a,14,1.,.62,WD,.55,1.5))
        q=[cv2.GaussianBlur(x,(0,0),sigmaX=3.5,sigmaY=.01)*.55+x*.45 for x in q]; o=quilt(both(q),2400,620,96,34,260,7); g=cv2.GaussianBlur(rng.normal(0,1,(620,2400)).astype('f'),(0,0),sigmaX=26,sigmaY=.6); g/=g.std(); save('n_board',(o*(1+.10*g)[...,None]).transpose(1,0,2),620)
    if 'ceil' in which:
        q=[]; S=420
        for k,u0,u1,v0,v1 in ((5,.45,1.5,-1.9,-.6),(5,-.5,.5,-2.5,-2.05),(4,-.9,.9,-.75,-.35)): a,m=plane(k,1,2.74,u0,u1,v0,v1,S); LAB.append(a); q.append((a,m))
        a=plane(5,1,2.74,.55,1.48,-1.50,-.72,S)[0]; a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((15,1),np.uint8)); a=cv2.GaussianBlur(a,(0,0),sigmaX=.01,sigmaY=2.2)*.6+a*.4; CE=[piece(a,14,1.,.8,(.62,.98,1.40),.5,1.5)]; LAB.append(CE[0]*120)
        save('n_cream',quilt(both(CE),1500,620,96,34,200,8).transpose(1,0,2),620)
    if 'rug' in which:
        S=640; a,m=plane(13,1,0.,-1.48,1.06,-1.10,-.50,S); e=tame(even(a,46,.9,wb=.5),.92,None,hi=2.2); e=e/e[:,1040:1585].mean((0,1))*np.array([.52,.82,1.66]); q=e[6:378,1046:1586]; i=q[:,:250]
        def join(A,o=26):
            o_=A[0]
            for b in A[1:]: t=np.linspace(0,1,o)[None,:,None]; o_=np.concatenate([o_[:,:-o],o_[:,-o:]*(1-t)+b[:,:o]*t,b[:,o:]],1)
            return o_
        save('n_rug',join([q[:,::-1],i,i[:,::-1],q]),0,k=100,frac=True)
    if 'steel' in which:
        q=[piece(quad(k,p,w,h),50,1.,.95,(.80,1.10,1.10),.35,2.6) for k,p,w,h in ((0,[(258,668),(498,660),(504,760),(264,792)],290,130),(0,[(265,835),(510,790),(515,1060),(285,1115)],280,300),(13,[(1060,140),(1115,160),(1110,400),(1060,330)],90,280))]; save('n_steel',quilt(both(q),900,900,88,30,240,6),700)
    if 'desk' in which:
        q=[]; S=560
        for k,u0,u1,v0,v1 in ((13,-.47,-.03,-2.30,-2.14),(13,-.62,-.36,-2.05,-1.62),(12,.50,.72,-2.45,-2.10) if 0 else (12,-.60,.18,-2.42,-2.32)): a,m=plane(k,1,.785,u0,u1,v0,v1,S); LAB.append(a)
        for k,p,w,h in ((1,[(905,752),(1035,742),(1035,876),(905,912)],240,300),(1,[(657,855),(752,870),(760,1012),(667,965)],220,330),(3,[(1048,876),(1112,904),(1112,1050),(1048,992)],130,330)): q.append(piece(quad(k,p,w,h),20,1.,.80,WD,.5,1.7))
        save('n_desk',quilt(both(q),900,1200,100,34,260,7),640)
    if 'hide' in which:
        q=[piece(quad(k,p,w,h),15,1.,.85,(.52,.72,1.76),.6,2.2) for k,p,w,h in ((12,[(762,432),(850,436),(856,497),(767,484)],220,200),(1,[(602,652),(688,640),(690,712),(612,724)],300,250),(13,[(737,626),(820,602),(838,652),(750,676)],280,240))]; save('n_hide',quilt(both(q),800,800,100,34,260,6),760)
    if 'enamel' in which:
        q=[piece(quad(k,p,w,h),7,1.,.9,(.72,1.0,1.28),.8,1.25,wb=.5) for k,p,w,h in ((9,[(790,500),(1220,545),(1190,685),(655,590)],460,260),(0,[(985,505),(1060,500),(1040,590),(985,590)] if 0 else [(1000,495),(1100,490),(1100,505),(1000,510)],160,40))][:1]; save('n_enamel',quilt(both(q),700,700,110,36,240,6),640)
    if 'things' in which:
        for n,k,p,w,h,mix in (('n_calendar',11,[(1727,281),(1975,290),(1915,738),(1663,764)],520,900,.5),('n_ship',5,[(1716,532),(1788,562),(1753,652),(1686,612)],300,400,.4),('n_leaf',5,[(1822,586),(1904,621),(1843,736),(1766,694)],300,400,.4),('n_ph1',7,[(402,102),(828,112),(848,516),(422,538)],360,340,.4),('n_ph2',7,[(982,64),(1286,64),(1246,486),(988,500)],300,430,.4),('n_ph3',6,[(1476,116),(1996,96),(1996,496),(1486,496)],440,340,.4),('n_ph4',6,[(888,190),(1238,178),(1226,478),(894,476)],400,340,.4),('n_ph5',9,[(742,62),(1318,62),(1308,204),(752,204)],520,240,.4),('n_ph6',8,[(892,344),(1102,344),(1102,578),(892,578)],330,370,.4),('n_house',8,[(896,612),(1102,612),(1102,828),(896,828)],330,350,.5)):
            a=quad(k,p,w,h); e=even(a,w*.45,mix,wb=.5); LAB.append(a); save(n,e/np.percentile(e,97)*1.25,0,k=150,frac=True)
    M=json.load(open(mats.OUT+'meta.json')) if os.path.exists(mats.OUT+'meta.json') else {}; M.update(mats.META); json.dump(M,open(mats.OUT+'meta.json','w'),indent=1)
if __name__=='__main__':
    go(sys.argv[1:] or ['plaster','brick','wood','green','floor','ceil','rug','steel','desk','hide','enamel','things'])
    x=y=row=0; I=np.zeros((3000,2400,3),'u1')
    for a in LAB:
        k=min(1,500/max(a.shape[:2])); a=np.clip(cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),0,255).astype('u1'); h,w=a.shape[:2]
        if x+w>2400: x=0; y+=row+4; row=0
        if y+h<3000: I[y:y+h,x:x+w]=a
        x+=w+4; row=max(row,h)
    cv2.imwrite('/tmp/lab.jpg',I[:y+row])
