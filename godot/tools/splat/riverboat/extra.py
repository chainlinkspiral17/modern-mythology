# extra.py: what was added once the boat was lit (2027-01-02): the red that the neon's own tube throws on the board behind it, along its whole length, where the lamps it was lit with stood as round spots
def halo(a,u,v,r_):
    P=SIGN['pts']; X=(np.asarray(u).ravel()-SIGN['l']/2)[None]; Y=(SIGN['top']-np.asarray(v).ravel()-SIGN['y'])[:,None]; k=6; X_,Y_=X[:,::k],Y[::k]; E=np.zeros((Y_.shape[0],X_.shape[1]),'f')
    for x,y in P[::2]: d=(X_-x)**2+(Y_-y)**2; E+=.0105/(d+.012)**1.15*.10+.0016/(d+.16)
    E=cv2.resize(E,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0); E=E/(1+.55*E); return np.stack([a[...,0]*E,a[...,1]*E**1.7,a[...,2]*E**1.7],2)
R.tag='neon'
for s,X in ((-1,-6.45),(1,6.45)): R.flat((X-s*.0325,SIGN['top'],SIGN['z']+s*SIGN['l']/2),(0,0,-s*SIGN['l']),(0,-SIGN['h'],0),S('plain',1.,np.array((1.,.075,.060))*.62,kind='glow',res=200,fn=halo))
