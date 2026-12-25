from touch import *
p=Pic(load('chapter_v6_ch13.jpg')); im=p.o; L=lum(im)
p.keep=title(im,560,285,1110,520)
bad=ell(im,638,160,37,46)|ell(im,701,226,30,38)|ell(im,929,250,24,31)|rect(im,630,196,646,300)|rect(im,694,250,709,300)|rect(im,922,270,937,316)|rect(im,725,120,770,330)|p.keep
trees=(L<85)&rect(im,540,215,1000,330)       # treeline, must not bleed up into the sky
dome,da=grab(im,[(768,288),(768,262),(784,250),(808,246),(836,250),(850,262),(858,272),(866,288)])
# far right palm: crown and trunk, then a small rounded tree on the treeline
p.fill([(ell(im,929,249,24,31)|rect(im,912,262,940,284),20,-62)],bad=bad,block=trees)
p.fill([(rect(im,923,284,936,316),-22,0)],bad=bad)
p.place(dome,da,900,269,52,27,flip=True,recol=(66,50,42),blur=.9,fadebot=9)
# low palm on the treeline -> a copy of the rounded tree further right
p.fill([(poly(im,[(858,288),(858,250),(868,240),(894,240),(904,250),(906,290),(900,298),(864,298)]),162,2)],bad=bad)
# second palm
p.fill([(ell(im,701,226,30,38)|rect(im,692,250,710,268),100,-30)],bad=bad,block=trees)
p.fill([(rect(im,693,266,709,290),14,2)],bad=bad)
p.place(dome,da,668,246,66,36,recol=(60,46,38),blur=.9,fadebot=12)
# tall palm
p.fill([(ell(im,638,160,37,44),4,-84),(rect(im,630,196,646,238),-17,0),(rect(im,630,232,646,290),-14,2)],bad=bad)
