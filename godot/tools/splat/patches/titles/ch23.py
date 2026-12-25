from touch import *
p=Pic(load('chapter_v6_ch23.jpg')); im=p.o; L=lum(im); H,W=L.shape; Y,X=np.mgrid[0:H,0:W]
T=lambda s:(lambda q:(grey(q[0]),q[1]))(fulloak(seed=s))
# ---- left sash ----
pane=poly(im,[(431,0),(622,0),(622,164),(544,169),(538,161),(503,161),(500,172),(431,175)])
A=pane&poly(im,[(530,0),(618,0),(618,30),(606,46),(598,60),(584,60),(580,96),(558,96),(554,60),(546,67),(533,64),(534,50),(530,42),(519,40),(520,30),(528,22),(527,10)])
skyok=pane&(L>62)&~dil(A,2); tg=smooth(im,skyok,16)[0]
p.keep=~pane
p.fill([(A,460,4)],block=dil(A,3)&(L<55),hp=14,tgt=tg,lam=.004)
c,a=T(3); p.tree(c,a,470,-8,204,206,col=(29,23,11),contrast=.75,blur=.5,fadebot=62)
# ---- main window ----
fl=dil((im[...,2]>im[...,1]*1.25+4)&(im[...,2]>38)&(X>1252)&(Y<225)&((X>1286)|(Y>30)),2)
p.keep=(X<900)|fl|((X>1286)&(L<60))|((Y>293)&(X<1000))
P2=ell(im,966,114,35,40)|poly(im,[(956,130),(978,130),(976,156),(958,156)]); t2=rect(im,959,146,974,293)
P3=poly(im,[(978,158),(986,142),(994,132),(1008,128),(1024,134),(1036,160),(1036,176),(984,178)])
P4=poly(im,[(1200,0),(1290,0),(1290,60),(1260,66),(1258,84),(1238,84),(1234,62),(1212,74),(1202,52)]); t4=rect(im,1242,78,1256,92)
bad=dil(P2|t2|P3|P4|t4,2)|fl
dk=(Y>140)&(L<40)
p.fill([(P2,66,-22),(rect(im,959,146,974,172),16,-22),(P3,70,-46)],bad=bad,block=dk&~P2&~P3,hp=16)
p.fill([(rect(im,959,168,974,236),13,0),(rect(im,959,236,974,293),12,0)])
p.fill([(P4|t4|rect(im,1252,0,1290,22),-190,2),(rect(im,1242,88,1257,140),-22,-6)],bad=bad,hp=16)
p.fill([(rect(im,1242,136,1258,236),-16,0),(rect(im,1243,232,1259,301)&(Y<299),-17,0)],bad=fl)
c,a=T(5); p.tree(c,a,906,130,112,92,col=(23,18,10),contrast=1.,blur=.9,keep=Y>204,fadebot=22)
c,a=T(6); p.tree(c,a,972,126,100,96,col=(19,16,9),contrast=1.,blur=.9,keep=Y>204,fadebot=22)
# a flower cluster from lower down closes the edge where the crown hung behind the myrtle
x0,y0,w,h=1258,80,28,28; blk=im[y0:y0+h,x0:x0+w]; aa=((lum(blk)<62)|(blk[...,2]>blk[...,1]*1.25+4)).astype(np.float32); aa=cv2.GaussianBlur(aa,(0,0),.7); aa[:,-3:]*=.5
q=p.keep; p.keep=np.zeros_like(q); p.place(blk.copy(),aa,1268,-4,w,h); p.place(blk.copy(),aa,1272,-14,w,h); p.place(blk.copy(),aa,1280,2,w-2,h-6,flip=True); p.keep=q
