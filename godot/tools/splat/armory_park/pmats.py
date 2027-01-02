"""pmats.py: what the bandstand, the bench and the oaks of the Armory Park are made of, out of Andy's painted angles of it (1 the bench, 2 the bandstand, 3 up under its roof, 9 the oak): the painted light taken out, so many pixels a metre"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import numpy as np,cv2,json,mats
from mats import even,quilt,tame,whole
save=mats.save; rng=np.random.default_rng(5); IN=WORK+'/ap/in/'; W=2048
def quad(k,pts,w,h):
    """four corners in the 2000-wide view, clockwise from upper left"""
    M=cv2.getPerspectiveTransform((np.array(pts,'f')*W/2000).astype('f'),np.array([[0,0],[w,0],[w,h],[0,h]],'f')); return cv2.warpPerspective(cv2.imread(IN+'v%03d.png'%k),M,(w,h),flags=cv2.INTER_LANCZOS4)
def flips(q): return [(x,whole(x)) for a in q for x in (a,a[:,::-1].copy(),a[::-1].copy())]
def fine(h,w,ax,a): n=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=ax[0],sigmaY=ax[1]); return (1+a*n/n.std())[...,None]
def go(which):
    if 'green' in which:          # boards painted green, lying along x
        S=420; q=[quad(3,[(84,90),(545,185),(505,322),(98,322)],450,290),quad(3,[(66,6),(610,70),(570,160),(74,72)],560,100)]+[quad(3,[(1775,205),(1870,175),(1868,322),(1775,325)],200,230)]
        q=[tame(even(x,60,.95,wb=.6),.9,(.72,1.05,.78),.25,1.9) for x in q]; a=quilt(flips([cv2.resize(x,None,fx=1.25,fy=1.,interpolation=cv2.INTER_CUBIC) for x in q]),1400,700,128,40,200,3); save('p_green',a*fine(*a.shape[:2],(14,.8),.07),S)
    if 'white' in which:          # old white paint coming off in long scales, along x
        S=420; q=[quad(3,[(130,398),(530,671),(518,695),(112,428)],930,60),quad(3,[(1490,682),(1880,395),(1896,426),(1500,698)],930,60),quad(3,[(1573,4),(1624,335),(1598,337),(1526,4)],60,520).transpose(1,0,2)[:,::-1],quad(3,[(1750,4),(1753,330),(1725,330),(1708,4)],60,520).transpose(1,0,2)[:,::-1],quad(3,[(40,10),(80,335),(50,360),(10,160)],90,420).transpose(1,0,2)[:,::-1],quad(3,[(120,340),(500,343),(500,358),(120,365)],560,40)]
        q=[tame(even(x,40,.95,wb=.7),1.,None,.4,1.7) for x in q]; a=quilt(flips(q),1500,620,38,12,240,5); save('p_white',a*fine(*a.shape[:2],(10,.8),.045),S)
    if 'roof' in which:           # sheet copper, green, rust coming through; its fall along y. Only what lies between two seams
        S=240; q=[quad(2,p,w,h) for p,w,h in (([(993,176),(1003,176),(1040,223),(993,225)],220,230),([(972,194),(987,190),(987,224),(954,228)],190,200),([(938,210),(966,196),(950,226),(916,232)],200,170),([(1006,236),(1030,233),(1052,246),(1010,249)],220,120))]+[quad(1,p,w,h) for p,w,h in (([(1003,405),(1021,402),(1025,450),(990,450)],160,230),([(1008,415),(1022,415),(1026,455),(1004,455)],150,230))]
        q=[tame(even(x,40,.95,wb=.6),.85,(.84,1.05,.82),.35,1.8) for x in q]; a=quilt([(y,whole(y)) for x in q for y in (x,x[:,::-1].copy())],820,820,84,30,240,7); save('p_roof',np.clip(cv2.resize(a,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC),.1,None)*fine(1230,1230,(1.2,7),.07),1.5*S)
    if 'slat' in which:           # the bench: the same green, duller, rubbed to the wood along its middle
        g=cv2.imread(mats.OUT+'p_green.png').astype('f')/128; g=tame(g[:520,:1300],.95,(.86,1.02,.86),.5,1.7); n=sum(cv2.GaussianBlur(rng.normal(0,1,g.shape[:2]).astype('f'),(0,0),sigmaX=a,sigmaY=b)*a**.5*b**.5*k for a,b,k in ((60,5,1.),(18,2,.8),(5,1,.5))); n/=n.std(); w=np.clip((n-1.05)*2.2,0,1)[...,None]; wood=np.array([.62,.90,1.22],'f')*(.80+.35*np.clip(g.mean(-1,keepdims=True),.3,1.6)); save('p_slat',(g*(1-w)+wood*w)*fine(*g.shape[:2],(16,.7),.07),420)
    if 'bark' in which:           # the oak's trunk, its ridges up and down
        S=230; q=[quad(9,p,w,h) for p,w,h in (([(1086,745),(1128,745),(1130,900),(1066,900)],230,560),([(1068,840),(1128,840),(1134,985),(1060,985)],230,520))]
        q=[tame(even(x,50,1.,wb=.95),.85,(.80,.97,1.16),.85,1.5) for x in q]; a=quilt([(y,whole(y)) for x in q for y in (x,x[:,::-1].copy())],700,900,170,60,240,11); save('p_bark',a*fine(*a.shape[:2],(1.,9),.09),S)
if __name__=='__main__':
    go(sys.argv[1:] or ['green','white','roof','slat','bark'])
    M=json.load(open(mats.OUT+'meta.json')) if os.path.exists(mats.OUT+'meta.json') else {}; M.update(mats.META); json.dump(M,open(mats.OUT+'meta.json','w'),indent=1)
