from touch import *
p=Pic(load('chapter_v6_ch20.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
# upper sash: the same blind slats and cord, copied from further left where only sky is behind them
up=poly(im,[(646,109),(720,105),(720,154),(700,155),(680,156),(646,158)])
tg=.5*rowtone(im,630,645,None,1.2)+.5*rowtone(im,722,740,None,1.2)
p.fill([(up,-96,5)],bad=rect(im,535,95,557,175),block=rect(im,640,158,730,166)|(Y>=155)&(Y<162),tgt=tg,lam=.02)
sp=dil((lum(p.im)<31)&rect(im,655,153,718,160),1)&rect(im,655,152,718,160); p.fill([(sp,400,0)],bad=(X>1000))
# lower sash: hanging tips, trunk
lo=(poly(im,[(664,180),(712,178.5),(712,194),(664,194)])|rect(im,676,180,699,266))&~poly(im,[(640,150),(760,150),(760,177),(712,177.6),(690,178.6),(664,180),(640,182)])
p.fill([(lo&(Y<200),-34,2),(lo&(Y>=200),-24,2)],bad=lo|ell(im,706,238,8,8)|(Y>262))
c,a=T(5); p.tree(c,a,652,188,76,60,col=(29,23,15),contrast=.5,blur=1.3,fadebot=20,keep=Y<181)
# the pale flared trunk further left (crown hidden by the rail), taken out as well
sk=poly(im,[(507,190),(520,189),(519,290),(528,341),(507,342)]); lights=(L>92)&rect(im,490,225,545,262)
p.fill([(sk&~dil(lights,2),22,0)],bad=dil(lights,2)|rect(im,542,180,556,345)|(Y>341),block=dil(lights,2)|(Y<190)|(Y>342))
