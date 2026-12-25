from touch import *
p=Pic(load('chapter_v6_ch01.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
win=poly(im,[(386,50),(506,62),(506,212),(497,218),(495,330),(470,330),(386,280)])
A=poly(im,[(416,136),(428,114),(442,98),(470,92),(500,94),(510,94),(510,212),(494,212),(478,204),(462,196),(440,204),(420,176)]); t=rect(im,467,190,482,310)
p.keep=~win; bad=~win|dil(A|t,2)|(Y>205)
p.fill([(A&(X<466),-28,-32),(A&(X>=466),-72,-24)],bad=bad,hp=10,tgt=rowtone(im,392,415,win,12),lam=.002)
p.fill([(t,-13,0)],bad=~win|dil(A,1))
# the thin far pole that ran behind the crown
p.wire([(494.5,94),(494.5,150),(495,214)],(170,170,168),2.,.45,blur=.6)
# soft, sun-bleached oak behind the parking lot
G=cv2.GaussianBlur(win.astype(np.float32),(0,0),.8)
c,a=T(3); p.tree(c,a,404,166,130,124,col=(144,152,152),contrast=1.0,blur=1.3,fadebot=48,alpha=.85,clip=G,keep=Y>262)
