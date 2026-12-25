from touch import *
p=Pic(load('chapter_v6_ch07.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
pane=poly(im,[(3,22),(165,37),(168,110),(170,204),(150,208),(120,222),(100,240),(12,250),(8,140)])
A=pane&poly(im,[(0,60),(24,62),(42,78),(44,100),(38,128),(16,124),(0,128)]); tA=pane&rect(im,0,116,17,212)
B=ell(im,122,86,36,33)|poly(im,[(90,86),(154,86),(152,108),(140,120),(106,122),(90,110)])|rect(im,110,112,136,130); tB=rect(im,119,122,136,214)
bad=~pane|dil(A|tA|B|tB,2)|(Y>138)
p.keep=~pane
tg=rowtone(im,44,88,pane&(Y<140),8); dk=(Y>98)&(L<105)&(X>132)
p.fill([(A,42,-14),(tA&(Y<136),42,-14),(B&(X<121),-48,-8),(B&(X>=121),-78,-8)],bad=bad,block=dk&~B,hp=12,tgt=tg,lam=.004)
p.fill([(tA&(Y>=134),14,0),(tB&(Y>=126),-16,0)],bad=~pane|tA|tB,block=dk&(Y<140))
G=cv2.GaussianBlur(pane.astype(np.float32),(0,0),.6)
hz=im[150:175,142:160].reshape(-1,3).mean(0)
c,a=T(4); p.tree(c,a,92,82,124,122,col=hz,contrast=.8,blur=.5,clip=G,fadebot=34)
c,a=T(6); p.tree(c,a,-46,96,96,100,col=hz*1.06,contrast=.8,blur=.5,clip=G,fadebot=30)
# ---- print on the fridge ----
card=poly(im,[(533,82),(619,86),(619,214),(534,214)]); p.keep=~card
Q=card&(poly(im,[(541,126),(560,126),(562,156),(543,156),(536,152),(536,138)])|rect(im,542,150,558,178))
p.fill([(Q&(Y<154),26,-14),(Q&(Y>=154),18,2)],bad=~card|dil(Q,1))
c,a=T(3); p.tree(c,a,528,128,42,54,col=(26,20,13),contrast=.5,blur=.5)
