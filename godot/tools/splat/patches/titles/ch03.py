from touch import *
p=Pic(load('chapter_v6_ch03.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
ti=title(im,625,230,935,340,val=105,grow=3)|title(im,425,338,1150,420,val=105,grow=3)
# ---- back window ----
up=rect(im,478,77,744,210); lo=rect(im,476,225,747,345); bar=rect(im,512,70,516,346); latch=rect(im,597,203,624,212)
glass=(up|lo)&~bar&~latch&~ti
WL=up&poly(im,[(470,128),(500,128),(524,140),(530,160),(548,158),(566,176),(572,196),(572,212),(470,212)])
WM=up&(ell(im,702,146,42,36)|poly(im,[(690,160),(720,160),(714,212),(700,212)])); WR=up&poly(im,[(708,180),(724,164),(745,160),(745,212),(700,212)]); WB=up&poly(im,[(658,212),(660,198),(674,190),(694,192),(702,212)])
low=lo&poly(im,[(518,224),(578,224),(578,250),(568,262),(556,300),(520,300)])
bad=dil(WL|WM|WR|WB,2)|~up|bar|latch; p.keep=~glass
okk=up&~bad; tg=smooth(im,okk,14)[0]
p.fill([(WL,90,-22),(WM,-92,-28),(WR|WB,-70,-8)],bad=bad,hp=12,tgt=tg,lam=.003)
p.fill([(low,58,0)],bad=~lo|ti)
# ---- window over the sink ----
sg=poly(im,[(1470,67),(1536,44),(1536,300),(1470,300)])
SP=sg&poly(im,[(1468,184),(1468,160),(1484,144),(1506,142),(1512,112),(1536,104),(1536,196),(1500,200)])
p.keep=~sg; bs=dil(SP,2)|~sg|(Y>150)
p.fill([(SP&(Y<150),-14,-38),(SP&(Y>=150),0,-92)],bad=bs,block=(Y>184)&(L<125)&~SP,hp=10,tgt=smooth(im,sg&~bs,14)[0],lam=.004)
hz=(116,105,94)
c,a=T(3); p.tree(c,a,1432,140,104,96,col=hz,contrast=.7,blur=.5,keep=Y>232,alpha=.95,fadebot=30)
c,a=T(4); p.tree(c,a,1492,110,120,130,col=(108,97,88),contrast=.7,blur=.5,keep=Y>232,alpha=.95,fadebot=40)
# ---- trees in the back window, behind bar and rail ----
p.keep=~glass
c,a=T(5); p.tree(c,a,424,136,150,166,col=(70,62,48),contrast=.8,blur=.4,keep=lo)
p.tree(c,a,424,136,150,166,col=(74,66,46),contrast=.8,blur=.7,keep=~lo,fadebot=60)
c,a=T(2); p.tree(c,a,682,160,112,108,col=(70,62,50),contrast=.8,blur=.4,keep=lo)
p.tree(c,a,682,160,112,108,col=(46,38,34),contrast=.8,blur=.8,keep=~lo,fadebot=34)
c,a=T(6); p.tree(c,a,646,184,66,60,col=(74,64,56),contrast=.8,blur=.4,keep=lo)
p.tree(c,a,646,184,66,60,col=(56,46,46),contrast=.8,blur=.8,keep=~lo,fadebot=22)
# ---- snapshots on the fridge ----
c1=poly(im,[(49,126),(111,124),(113,211),(51,213)])&~poly(im,[(48,120),(57,128),(57,146),(50,160),(44,160)])
bird=poly(im,[(68,164),(77,161),(83,160),(85,167),(85,178),(83,190),(78,188),(72,186),(67,180)])
A1=poly(im,[(71,140),(78,130),(86,126),(94,130),(99,144),(102,152),(98,162),(88,160),(80,160),(80,150),(72,151)])
p.keep=~c1|bird
p.fill([(A1&c1,-17,2)],bad=~c1|dil(A1,1)|bird|(X<58)|rect(im,60,141,74,148),hp=0)
c,a=T(3); p.tree(c,a,74,134,44,58,col=(9,8,6),contrast=.3,blur=.5,fadebot=14)
p.tree(c,a,96,152,22,40,col=(16,14,11),contrast=.3,blur=.5,fadebot=8)
c2=poly(im,[(38,256),(114,259),(112,313),(36,310)]); p.keep=~c2
A2=poly(im,[(41,258),(59,257),(60,272),(51,276),(50,284),(47,284),(47,275),(41,272)]); A3=poly(im,[(82,270),(94,268),(94,262),(103,263),(104,280),(98,282),(98,292),(95,292),(94,282),(91,282),(91,287),(88,287),(87,281),(82,278)])
p.fill([(A2,16,2),(A3,-20,-2)],bad=~c2|dil(A2|A3,1)|rect(im,77,259,87,266))
c,a=T(5); p.tree(c,a,39,261,26,28,col=(14,14,13),contrast=.3,blur=.5)
c,a=T(4); p.tree(c,a,82,268,24,25,col=(20,19,16),contrast=.3,blur=.5); c,a=T(2); p.tree(c,a,96,264,22,28,col=(17,16,14),contrast=.3,blur=.5)
# pale palm-like mark on the paper seen edge-on, on the side of the fridge
p.keep=np.zeros((H,W),bool); mk=poly(im,[(304,167),(309,167),(312,162),(319,162),(319,181),(315,186),(316,194),(309,194),(309,181),(304,181)])
p.fill([(mk,0,-22)],bad=mk,block=(L<70)&(Y>190))
