from touch import *
p=Pic(load('chapter_v6_ch12.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
tx=np.clip(tile(im,190,186,222,222,4),-5,5)
A=ell(im,173,147,40,38)|rect(im,137,128,213,180)|poly(im,[(146,150),(202,150),(202,186),(192,184),(186,202),(162,202),(156,182),(146,184)]); A&=(X>=136); tA=rect(im,168,196,184,277)
B=ell(im,222,246,20,23)|rect(im,212,250,234,269)
p.fill([(A|tA,0,0,tx)],block=rect(im,130,0,137,440))
# trunk in front of the shops
p.fill([(rect(im,169,276,184,306),14,2),(rect(im,168,340,187,456),-19,0)])
p.fill([(rect(im,170,306,185,340),0,0,tx)],block=(Y<306)|(Y>=340))
# small palm: sky, then building behind its trunk
bld=poly(im,[(136,279),(166,280),(195,268),(212,269),(236,272),(262,278),(262,440),(136,440)])
p.fill([(B&~bld,0,0,tx)],block=bld)
p.fill([(B&bld|rect(im,217,268,228,362),11,1)],block=(Y<271))
wc=(150,128,112)
p.wire([(168,239),(185,241),(204,245.5),(222,250),(238,253)],wc,1.3,.75,blur=.4)
bl2=np.roll(bld,2,0)&bld
# hazy oaks behind the roofs
g=np.array([128,122,112],np.float32)
pole=poly(im,[(136,228),(154,230),(154,280),(136,280)])
hair=(X>229)&(L<150)&(Y<275)
c,a=T(3); p.tree(c,a,152,206,76,98,col=g,contrast=1.1,blur=.6,keep=bl2|pole|hair)
c,a=T(6); p.tree(c,a,188,238,42,52,col=g*1.08,contrast=1.1,blur=.6,keep=bl2|pole|hair|(X>231),alpha=.95)
# ---- pane beside the poster ----
C=ell(im,661,188,28,30)|poly(im,[(646,190),(678,190),(674,228),(650,228)])|rect(im,655,224,668,251)
pl=rect(im,632,150,638,226)&~ell(im,661,188,26,30)
p.fill([(C,0,0,tx)],block=Y>=250)
p.fill([(rect(im,656,248,668,276),12,0)],block=(L<45))
c,a=T(4); p.tree(c,a,641,212,50,52,col=g,contrast=1.1,blur=.6,keep=(Y>250)|rect(im,630,222,643,260)|(X>684)&(L<150))
# the ragged little tree on the far hill, rounded off
c,a=T(5); p.tree(c,a,846,274,34,32,col=(128,112,104),contrast=.9,blur=.7,keep=(X>872)|(Y>303),fadebot=6)
