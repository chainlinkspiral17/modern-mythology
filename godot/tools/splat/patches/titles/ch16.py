from touch import *
p=Pic(load('chapter_v6_ch16.jpg')); im=p.o; H,W=im.shape[:2]; Y,X=np.mgrid[0:H,0:W]
p.keep=title(im,300,305,440,400)
roof=poly(im,[(0,352),(40,357),(98,369),(98,420),(0,420)])      # container roof in front of the trunk
A=ell(im,83,112,55,58)|poly(im,[(58,150),(108,150),(104,184),(94,202),(68,202)])
tA=poly(im,[(74,190),(89,190),(86,300),(83,367),(68,367),(72,280)])&~roof
B=ell(im,301,159,42,43)|poly(im,[(280,170),(320,170),(314,224),(286,224)]); tB=rect(im,292,215,307,400)
bad=dil(A|tA|B|tB,2)|p.keep|rect(im,345,110,440,420)
p.fill([(A,112,-4),(tA,17,0)],bad=bad,block=roof)
p.fill([(B,-66,-22),(tB,13,0)],bad=bad)
