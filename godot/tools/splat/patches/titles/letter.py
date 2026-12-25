from touch import *
p=Pic(load('../../cg/panel_vol6_diego_letter.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
# ---- window ----
paneL=poly(im,[(787,0),(1042,0),(1041,300),(905,306),(905,300),(872,296),(860,306),(830,275),(800,250),(787,246)])
paneR=poly(im,[(1109,0),(1386,0),(1382,100),(1378,205),(1374,296),(1106,306)])
glass=paneL|paneR
L1=poly(im,[(787,94),(818,96),(844,112),(848,140),(844,206),(787,212)]); L2=ell(im,851,178,29,32)|rect(im,842,196,858,216)
L3=poly(im,[(866,205),(868,176),(886,148),(906,134),(966,134),(984,160),(987,206),(972,214),(880,220)])
L4=poly(im,[(912,60),(940,42),(1004,42),(1026,66),(1028,130),(1000,142),(994,205),(968,205),(962,142),(916,142)]); L5=rect(im,1016,146,1050,204)
R1=poly(im,[(1104,132),(1130,134),(1150,152),(1150,205),(1142,216),(1104,216)])
R2=ell(im,1301,142,35,38)|rect(im,1290,165,1312,203); R3=poly(im,[(1310,150),(1322,96),(1348,84),(1392,84),(1392,212),(1310,203),(1310,180)])
allp=L1|L2|L3|L4|L5|R1|R2|R3
# the soft edge between glass and frame, copied from higher up the same frame
eL=rect(im,780,96,797,214); eM=rect(im,1034,148,1050,204); eR1=rect(im,1099,134,1114,218); eR2=rect(im,1366,86,1392,214)
p.fill([(eL&(Y<150),0,-92),(eL&(Y>=150),0,-142),(eM,0,-64)],block=allp&~(eL|eM))
def lean(dy,slope): return cv2.warpAffine(im,np.float32([[1,0,slope*dy],[0,1,-dy]]),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
p.fill([(eR1,0,0,lean(92,.02)),(eR2&(Y<148),0,0,lean(76,.052)),(eR2&(Y>=148),0,0,lean(134,.052))],block=((allp&(X<1366)&((X<1090)|(X>1113)))|((Y>=210)&(X<1381)&(X>1200))|((Y>=214)&(X>1106)&(X<1200)))&~(eR1|eR2))
edges=eL|eM|eR1|eR2; p.keep=~glass|edges
bad=dil(allp,3)|~glass|(Y>206)
k=dict(bad=bad,hp=14)
dark=(Y>198)&(L<30)
p.keep=~glass&~edges|edges
def sky(parts,blk): 
    q=p.keep; p.keep=np.zeros_like(q); parts=[(a[0]&glass&~edges,)+tuple(a[1:]) for a in parts]; p.fill(parts,block=blk&~edges|(~glass&~edges),**k); p.keep=q
sky([((L1|L2|L3|L4),20,-125),(L4&(Y<150),-110,-8),(L5,-120,-120)],dark&~allp)
sky([(R1,60,-60),(R2|R3,-120,-50)],dark&~allp)
# trunks over the lit houses and the dark bank
p.keep=~glass
p.fill([(poly(im,[(792,204),(812,204),(812,257),(792,246)]),20,0),(rect(im,841,206,861,262),18,0)],bad=~glass)
p.fill([(rect(im,920,206,946,306),-24,0)],bad=~glass)
p.fill([(rect(im,968,203,990,222),26,0),(rect(im,975,221,985,302),2000,0)],bad=~glass)
dk=(9,8,5); G=cv2.GaussianBlur(glass.astype(np.float32),(0,0),1.1)*np.clip(1,0,1)
p.keep=poly(im,[(780,236),(800,246),(836,272),(872,290),(872,320),(780,320)])
c,a=T(5); p.tree(c,a,758,116,140,136,col=dk,contrast=.35,blur=2.4,clip=G)
c,a=T(3); p.tree(c,a,862,140,136,122,col=dk,contrast=.35,blur=2.4,clip=G)
c,a=T(2); p.tree(c,a,1002,174,80,62,col=(11,9,7),contrast=.35,blur=2.2,clip=G)
c,a=T(4); p.tree(c,a,1052,146,108,104,col=dk,contrast=.35,blur=2.4,clip=G)
c,a=T(2); p.tree(c,a,1318,104,136,150,col=(8,7,5),contrast=.35,blur=2.4,clip=G)
c,a=T(6); p.tree(c,a,1250,142,118,106,col=dk,contrast=.35,blur=2.4,clip=G)
# ---- snapshot propped against the wall ----
Q=[(228.7,366.5),(411,357.8),(437,535),(330,547),(318,530),(258,520),(252,492),(245.7,490)]
ss=8; m=np.zeros((250*ss,260*ss),np.uint8); cv2.fillPoly(m,[np.int32([[(x-200)*ss,(y-330)*ss] for x,y in Q])],255)
pm=np.zeros((H,W),np.float32); pm[330:580,200:460]=cv2.resize(m,(260,250),interpolation=cv2.INTER_AREA)/255.; pm=cv2.GaussianBlur(pm,(0,0),.8); photo=pm>.97
before=p.im.copy()
A=poly(im,[(220,360),(272,360),(278,378),(296,376),(310,398),(310,432),(294,440),(280,440),(268,432),(256,430),(246,438),(232,438)])
tA=poly(im,[(244,416),(258,416),(276,496),(250,496),(250,470)]); tB=poly(im,[(279,430),(290,430),(296,498),(282,498)])
b2=~photo|dil(A|tA|tB,2); p.keep=np.zeros((H,W),bool)
p.fill([(A,97,-4)],bad=b2,block=~photo,hp=9,tgt=rowtone(im,311,330,photo,6),lam=.003)
p.fill([(tA&(Y<484),44,0),(tB&(Y<484),16,0),(tB&(Y>=484),20,0),(tA&(Y>=484),46,0)],bad=b2|(X>600))
c,a=T(3); p.tree(c,a,203,394,108,116,col=(9,12,19),contrast=.45,blur=.6)
rim=dil(A|tA,2)&(pm<.999); card,_=smooth(im,(pm<.01)&dil(photo,7)&(L>70),3)         # white card border behind the soft photo edge
near=(X<330)&(Y<480)&(pm<.999)
p.im=np.where(near[...,None],np.where((pm>.002)[...,None]&(card.sum(2)>30)[...,None],card*(1-pm[...,None])+p.im*pm[...,None],before),p.im); p.T|=near&(pm>.002)
