from touch import *
p=Pic(load('chapter_v6_ch14.jpg')); im=p.o; L=lum(im); H,W=L.shape
p.keep=title(im,600,270,960,390)|title(im,405,374,1140,480)
Y,X=np.mgrid[0:H,0:W]
car=poly(im,[(0,335),(30,337),(60,341),(83,345),(100,348),(112,351),(140,355),(170,361),(230,376),(300,400),(0,400)])
big=poly(im,[(0,0),(205,0),(228,70),(232,130),(218,190),(185,232),(135,245),(112,262),(112,352),(80,352),(80,262),(40,250),(0,225)])
p1=ell(im,507,203,39,46)|rect(im,501,235,520,300); p2=ell(im,585,243,39,47)|rect(im,578,280,594,300)
bad=big|p1|p2|p.keep|rect(im,640,155,682,300)|rect(im,325,0,400,420)
trees=(L<27)&(Y>245)&(Y<310)
# sky behind the big palm (left), then treeline and shop fronts behind its trunk
p.fill([(big&(Y<150),590,0),(big&(Y>=150)&(Y<262),440,-95)],bad=bad,block=trees&~big,hp=28,tgt=rowtone(im,234,322,~trees),lam=.004)
p.fill([(rect(im,78,256,116,298)&(Y>261),36,2)],bad=bad|(Y<262))
p.fill([(rect(im,79,296,114,356)&~car,28,1)],bad=bad,block=car)
# two palms in the middle distance: sky, treeline, then the shop front behind the trunks
p.fill([(p1&(Y<286),100,-75)],bad=bad,block=trees&~p1)
p.fill([(rect(im,501,284,520,305),-22,2),(rect(im,501,304,520,398),17,0)],bad=bad)
p.fill([(p2&(Y<286),32,-108)],bad=bad,block=trees&~p2)
p.fill([(rect(im,576,276,596,384),-20,1)],bad=bad,block=rect(im,570,266,600,276))
# rounded tree from further right in this picture stands where the lower palm was
c,a=grab(im,[(688,284),(686,250),(696,240),(712,236),(730,240),(737,252),(740,268),(748,284)],skyc=None,sig=30,treesig=3)
p.place(c,a,546,240,86,52,blur=.5,fadebot=8)
c2,a2=oak23(); w,h=int(272*1.15),int(316*1.15)
c2=cv2.resize(c2,(w,h),interpolation=cv2.INTER_CUBIC); a2=cv2.resize(a2,(w,h),interpolation=cv2.INTER_CUBIC)
l2=lum(c2)[...,None]; c2=.45*c2+.55*l2*np.array([1.12,.93,1.0],np.float32)
c2,a2=sharpen(c2*np.array([.86,.80,.92],np.float32),a2,1.6,1.3,1.9)
xx,yy=np.meshgrid(np.arange(w),np.arange(h))
c2=rimlight(c2,a2,(14,13,34),np.clip((xx-60)/190.,0,1)*np.clip((yy-10)/140.,.3,1))
n=np.random.default_rng(2).normal(0,1.6,(h,w)).astype(np.float32); c2=np.clip(c2+n[...,None],0,255)
p.place(c2,a2,-8,-14,w,h,keep=car)
