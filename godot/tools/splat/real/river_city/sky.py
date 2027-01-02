"""sky.py night|day|rain|moon OUT.png: the sky over the river, all round: dusk just gone, as in Andy's paintings of D'Ambrosio's windows, or a white Sunday morning"""
import sys,numpy as np,cv2
R=np.random.default_rng(5); w,h=2048,1024; kind=sys.argv[1]
def noise(g,k=3.): a=R.random((max(2,int(h/g)),int(w/(g*k))+1)).astype('f'); a[:,-1]=a[:,0]; return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)-.5
y=np.linspace(0,1,h)[:,None]; e=np.clip((.5-y)*2,0,1)                       # how high over the horizon, 0 to 1
c=sum(noise(150*.55**i,4.)*.62**i for i in range(6)); c/=c.std(); band=np.exp(-((e-.16)/.20)**2); x=np.linspace(0,1,w)[None]
if kind=='night':
    lo,mi,hi=[np.array(v,'f')/255 for v in ((66,52,50),(38,36,44),(19,20,28))]; t=np.clip(e/.5,0,1)[...,None]; a=(lo*(1-np.clip(e/.13,0,1)[...,None])+mi*np.clip(e/.13,0,1)[...,None])*(1-t)+hi*t; cl=np.clip(c*.55+.25,0,1)*band; a=a*(1-.34*cl[...,None])+np.array([.155,.118,.108])*(.5*np.clip(c-.3,0,1)*np.exp(-(e/.16)**2))[...,None]; a=a+np.array([.055,.030,.012])*np.exp(-(e/.055))[...,None]*(1+.6*np.cos((x-.25)*2*np.pi))[...,None]
elif kind=='rain':                                                          # over the wharf: low cloud, some of the town's light on it
    lo,mi,hi=[np.array(v,'f')/255 for v in ((46,40,40),(32,34,42),(17,19,26))]; t=np.clip(e/.6,0,1)[...,None]; k=np.clip(e/.14,0,1)[...,None]; a=(lo*(1-k)+mi*k)*(1-t)+hi*t; cl=np.clip(c*.5+.5,0,1)[...,None]; a=a*(.62+.62*cl)
elif kind=='moon':                                                          # over the riverboat: a deep blue night, torn cloud, and the moon behind it, off her stern (yaw -1.23, 20 degrees up)
    lo,mi,hi=[np.array(v,'f')/255 for v in ((38,27,23),(20,20,26),(12,14,21))]; t=np.clip(e/.6,0,1)[...,None]; k=np.clip(e/.16,0,1)[...,None]; a=(lo*(1-k)+mi*k)*(1-t)+hi*t
    az=(x-.5)*2*np.pi; el=(.5-y)*np.pi; m=np.array([np.sin(1.23)*np.cos(.35),np.sin(.35),-np.cos(1.23)*np.cos(.35)]); d=np.arccos(np.clip(np.sin(az)*np.cos(el)*m[0]+np.sin(el)*m[1]-np.cos(az)*np.cos(el)*m[2]*-1*-1,-1,1))
    f=sum(noise(60*.55**i,3.2)*.64**i for i in range(6)); f/=f.std(); cl=np.clip(c*.42+f*.34+.42,0,1); cl=cl*cl*(3-2*cl); rim=np.exp(-((cl-.42)/.17)**2); near=np.exp(-(d/.16)**2)+.42*np.exp(-d/.34)
    a=a*(1.16-.62*cl[...,None]); a=a+np.array([.030,.029,.034])*(rim*.55)[...,None]+np.array([.40,.33,.27])*(near*rim*.85+near*.16*(1-cl))[...,None]; disc=1/(1+np.exp((d-.0105)/.0007)); a=a*(1-disc*(1-cl*.75))[...,None]+np.array([1.,.93,.80])*(disc*(1-cl*.75))[...,None]
    a=a+np.array([.050,.026,.011])*np.exp(-(e/.045))[...,None]*(1+.5*np.cos((x-.25)*2*np.pi))[...,None]
else:
    lo,mi,hi=[np.array(v,'f')/255 for v in ((226,224,216),(206,214,220),(150,178,206))]; t=np.clip(e/.75,0,1)[...,None]; k=np.clip(e/.2,0,1)[...,None]; a=(lo*(1-k)+mi*k)*(1-t)+hi*t; cl=np.clip(c*.42+.45,0,1)[...,None]*np.clip(1.25-e*1.1,0,1)[...,None]; a=a*(1-.72*cl)+np.array([.93,.925,.91])*(.72*cl)*(1-.10*np.clip(-np.roll(c,14,0)+c,0,1))[...,None]
a=np.broadcast_to(a,(h,w,3)); a=np.clip(a*255+R.random((h,w,1))-.5,0,255).astype(np.uint8); cv2.imwrite(sys.argv[2],a[...,::-1])
