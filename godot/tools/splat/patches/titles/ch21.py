from touch import *
p=Pic(load('chapter_v6_ch21.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
def shade(seed,x,y,w,h,ratio,blur=1.8,clip=None,contrast=.25,fadebot=0,flip=False):
    """tree in back light, laid on by multiplying: whatever is darker in front (hair, frames) keeps showing"""
    c,a=fulloak(seed=seed); c=grey(c); m=a>.6; c=c/np.median(lum(c)[m])
    col=1+(c-1)*contrast
    z=np.zeros((H,W,3),np.float32); full,A=place(z,col.astype(np.float32)*100,a,x,y,w,h,blur=blur,flip=flip,fadebot=fadebot)
    t=full/np.maximum(A[...,None],1e-3)/100*np.array(ratio,np.float32)
    front=np.clip((lum(p.im)-55)/70,0,1); front=np.minimum(front,cv2.GaussianBlur(front,(0,0),.6))
    A=A*front
    if clip is not None: A=A*clip
    p.im=p.im*(1-A[...,None]*(1-np.clip(t,0,1))); p.T|=A>0
def soft(m,s=.8): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
tx=np.clip(tile(im,1148,140,1172,152,4),-3,3)
# ---- glass door ----
door=poly(im,[(1048,140),(1213,136),(1213,205),(1048,300)])
people=dil(L<105,2)&(Y>180)
front=people&(((X>1110)&~((X<1119)&(Y<214)))|(Y>236))
P1=door&poly(im,[(1066,137),(1150,137),(1150,176),(1138,190),(1122,190),(1118,204),(1094,204),(1090,188),(1070,188)])
t1=poly(im,[(1096,196),(1117,196),(1114,250),(1109,262),(1112,276),(1104,288),(1097,293)])
P2=door&poly(im,[(1146,152),(1202,150),(1202,184),(1190,183),(1174,181),(1160,186),(1146,184)])
P3=door&poly(im,[(1048,182),(1076,182),(1080,232),(1062,236),(1048,240)])
kp=front|~door
p.keep=kp&~t1
p.fill([(P1|P2|P3,0,0,tx),(t1&door&(Y<264),0,0,tx),(t1&(Y>=264),-13,0)],block=(L<120)|dil(~door&(Y<262),1),bad=(L<135)&(Y>240)&(X>1040))
p.keep=np.zeros((H,W),bool); p.fill([(rect(im,1080,133,1137,141),62,-1)]); p.keep=kp
cl=soft(door)*np.clip((276-Y)/14.,0,1)
R=(.62,.60,.50)
shade(3,1030,160,150,128,R,clip=cl); shade(6,1128,146,112,96,(.68,.66,.57),clip=cl)
# ---- shop window ----
win=rect(im,766,159,1007,232)&~rect(im,902,150,916,240)
roof=poly(im,[(905,210),(916,212),(945,219),(1004,234),(1004,260),(905,260)])|poly(im,[(766,213),(840,212),(840,240),(766,240)])
p.keep=~win
P4=win&poly(im,[(932,158),(980,158),(980,200),(1003,188),(1003,216),(976,224),(958,220),(934,212)])
P5=win&poly(im,[(770,160),(800,160),(808,206),(770,210)])
p.fill([(rect(im,951,214,964,246),-30,-7)],block=(Y<214))
p.fill([(P4&~roof,0,0,tx),(P5,0,0,tx)],block=(L<110)|roof|(Y<160))
cw=soft(win&~np.roll(roof,2,0))
shade(5,924,170,96,92,(.60,.58,.49),clip=cw*(X>917)); shade(2,762,172,62,62,(.72,.70,.62),clip=cw,blur=2)
# ---- far left window: pointed fronds out, rounded crown in ----
pl=poly(im,[(481,91),(582,89),(582,120),(560,124),(505,170),(481,196)])
c,a=fulloak(seed=4); z=np.zeros((H,W,3),np.float32); q,A=place(z,grey(c)*0+1,a,462,60,132,150,blur=2.2)
nz=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32),(0,0),3); nz/=nz.std()
teal=np.array([186,184,137],np.float32)*(1+.035*nz[...,None]); A=A*soft(pl)
p.im=p.im*(1-A[...,None])+np.minimum(p.im,teal)*A[...,None]; p.T|=A>0       # only sky gaps darken: hair and leaves in front stay as they are
