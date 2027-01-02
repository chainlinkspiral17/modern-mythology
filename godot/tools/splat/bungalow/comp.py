"""comp.py OUT.set.bin [LIGHT.npy]: paint x light, as the game reads it (MMP1). With a light of another hour (LIGHT.npy, as den.py leaves it, or what relight.py makes of it) only the picture is written, to OUT: NAME.eve.bin lies beside NAME.set.bin"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import sys,json,struct,gzip,numpy as np,cv2,time; out=OUT_=sys.argv[1]; EVE=sys.argv[2] if len(sys.argv)>2 else ''; sys.argv=['x']; began_=time.time()
exec(__import__('re').split(r"exec\(open\((HERE|BUNG)\+'/tail\.py'\)",open('build.py').read())[0])      # each room's build.py ends by calling tail.py; here only its shapes are wanted
sys.path.insert(0,os.environ.get('GODOT_DIR',G if isinstance(G,str) else '').rstrip('/')+'/tools/splat'); import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from paint_set import bc1; out=OUT_      # (a room may have used the name)
for q in R.L: q['spec']=V(q['spec'],res=q['spec']['res']*RES.get(q['tag'],1.))
W=globals().get('WIDE',8192); H=int(np.ceil(R.pack(W,RS)/512)*512); Lt=np.load(EVE or 'out/light_d.npy').astype('f'); EXP=globals().get('EXPO_EVE',2.1) if EVE else globals().get('EXPO',2.1); TOE=globals().get('TOE',0.); GR=np.array(globals().get('GRADE_EVE' if EVE else 'GRADE',[1.10,.97,.80]),'f')
def tone(x):
    """darks stay deep, the sun rolls off before it burns"""
    x=x*EXP*GR; m=x.max(-1,keepdims=True); x=x*np.clip(m/.45,.02,1)**TOE; m=x.max(-1,keepdims=True); k=np.where(m>.55,.55+(1-np.exp(-(m-.55)/.45))*.45,m); y=x*k/np.maximum(m,1e-5); g=y@np.array([.3,.6,.1],'f'); y=g[...,None]+(y-g[...,None])*1.06; return np.clip(y+(np.maximum(m-1,0)*.05)*np.array([.5,.4,.2],'f'),0,1)
def strip(y): return bc1(img[y:y+256])
def one(i):
    q=R.L[i]; w,h=q['tw'],q['th']; a=R.skin(q,w,h)
    if q['spec']['kind']=='glass': return i,np.zeros((h,w,3),np.uint8)
    if q['spec']['kind'] in ('glow','stain'): c=np.clip(a*np.array(globals().get('GLOW',.9),'f'),0,None); c=c/(1+np.maximum(c-.6,0)*.6)
    else:
        x,y=q['x']//4,q['y']//4; l=np.pad(Lt[y:y+h//4,x:x+w//4],((1,1),(1,1),(0,0)),mode='edge'); X,Y=np.meshgrid((np.arange(w)+.5)/4+.5,(np.arange(h)+.5)/4+.5); l=cv2.remap(l,X.astype('f'),Y.astype('f'),cv2.INTER_LINEAR); l=np.maximum(l,globals().get('FLOOR',0.)); u=globals().get('LIFT',(0.,1.)); l=l*(1+u[0]*np.exp(-l.max(-1,keepdims=True)/u[1])) if u[0] else l; c=tone(a*l)
    c=np.clip(c,0,1)**(1/4.4)*255; n=np.random.default_rng(i).random(c.shape[:2],'f')[...,None]-.5; return i,np.clip(c+n+.5,0,255).astype(np.uint8)
def weave(sp):
    """what a thing is like close up (weave.py): which of the seven, one more than its place, 0 for none; and whether its grain lies across"""
    if sp.get('weave') is not None: k=sp['weave']
    elif sp['kind'] in ('leaf','glow','glass','stain'): k=0
    else: k={'wood':1,'mahog':1,'n_oak':1,'n_desk':1,'n_board':1,'n_plaster':4,'n_brick':4,'n_rug':6,'n_cream':1,'n_green':1,'floor':1,'chest':1,'card':3,'plaster':4,'tape':5,'brocade':2,'kilim':2,'throw':2,'lace':2,'seat':2,'rug1':6,'rug2':6,'rug3':6,'shag':6,'carpet':6}.get(sp['m'],0)
    if k==0 and sp.get('weave') is None and sp['m']=='plain': k=5 if sp['kind']=='paper' else 2 if sp['kind']=='cloth' else 7 if sp['fn'] is not None and sp['fn'].__name__ in ('cloth','gilt') else 0
    if sp['m'] in ('plain','f_top') and sp['gloss']>=14 and sp['kind']=='solid': t=np.asarray(sp['tint']); k=9 if t[2]>.8 else 8 if sp['base']>.25 and sp['dull']<.3 else 10      # brass, silver, gilt
    return k,int(bool(sp['rot'])!=(sp['m'] in ('floor','p_white','p_green','p_slat')))
if __name__=='__main__':
    from multiprocessing import Pool
    img=np.zeros((H,W,3),np.uint8)
    with Pool(int(os.environ.get('HANDS',4))) as p:
        for i,k in p.imap_unordered(one,range(len(R.L)),chunksize=24): q=R.L[i]; x,y,w,t=q['x'],q['y'],q['tw'],q['th']; g=q.get('g',8); img[y-g:y+t+g,x-g:x+w+g]=np.pad(k,((g,g),(g,g),(0,0)),mode='edge')
    print('painted',round(time.time()-began_),H,flush=True); cv2.imwrite('out/set_small.jpg',cv2.resize(img[...,::-1],(2048,H//4),interpolation=cv2.INTER_AREA))
    P,U,F,K=R.mesh(W,H); isg=np.array([q['spec']['kind']=='glass' for q in R.L])[K]; lf=[('door',*R.leaf)] if getattr(R,'leaf',None) else getattr(R,'leaves',[]); own=[(K>=f[1])&(K<f[2])&~isg for f in lf]; isl=np.any(own,0) if own else np.zeros(len(K),bool)      # a leaf that turns on its hinge, a lamp that swings on its wire, is a piece by itself: R.leaf=(first, last, hinge), or R.leaves=[(name, first, last, where it hangs)]
    LO=[]; F_=[F[~isg&~isl]]
    for f,o in zip(lf,own): LO.append(dict(name=f[0],top=list(map(float,f[3])),start=int(sum(map(len,F_))),tris=int(o.sum()))); F_.append(F[o])
    F=np.concatenate(F_+[F[isg]]); FE=R.feel(); F=F[:,::-1]     # the game turns a front the other way round
    lo,hi=P.min(0),P.max(0); v=P.astype('<f4').tobytes()+np.clip(U,0,1).astype('<f4').tobytes(); m=[]; w,h,im=W,H,img
    with Pool(4) as p: m.append(b''.join(p.map(strip,range(0,H,256),chunksize=1)))      # the big one on four cores (H is a multiple of 512)
    w,h=W//2,H//2; im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).reshape(h,w,3)
    while True:
        m.append(bc1(np.pad(im,((0,-h%4),(0,-w%4),(0,0)),'edge')) if (h%4 or w%4) else bc1(im)); 
        if w==1 and h==1: break
        w,h=max(w//2,1),max(h//2,1); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).reshape(h,w,3)
    m=[x if isinstance(x,bytes) else x.tobytes() for x in m]
    if EVE: body=b''.join(m); j=json.dumps(dict(wide=W,tall=H,mips=len(m),raw=len(body))).encode(); open(out,'wb').write(b'MMPE'+struct.pack('<I',len(j))+j+gzip.compress(body,6)); print(out,round(os.path.getsize(out)/1e6,1),'MB'); sys.exit()
    WE=np.concatenate([np.tile(np.array([[*weave(q['spec']),0,0]],'u1'),(q['P'].shape[0]*q['P'].shape[1],1)) for q in R.L]); pm=np.concatenate([np.full(q['P'].shape[0]*q['P'].shape[1],min(65535,q['tw']/q['w']*8)) for q in R.L]).astype('<u2'); WE[:,2]=pm&255; WE[:,3]=pm>>8; body=v+F.astype('<u4').tobytes()+b''.join(m)+FE.tobytes()+WE.tobytes(); AR={}
    if globals().get('AROUND') and os.path.exists('out/around.png'): q=open('out/around.png','rb').read(); AR=dict(around={'from':len(body),'bytes':len(q),'at':list(AROUND[0]),'low':list(AROUND[1]),'high':list(AROUND[2]),'much':(EXP*GR).tolist()}); ends=len(body); body+=q
    else: ends=len(body)
    j=json.dumps(dict(points=len(P),tris=len(F),still=len(F)-int(isl.sum()),glass=int(isg.sum()),feel=ends-len(FE)*8,weave=ends-len(WE)*4,**AR,exact=True,loose=LO,low=lo.tolist(),span=(hi-lo).tolist(),wide=W,tall=H,mips=len(m),raw=len(body),whole=True)).encode()
    open(out,"wb").write(b"MMP1"+struct.pack('<I',len(j))+j+gzip.compress(body,6)); print(out,round(os.path.getsize(out)/1e6,1),'MB',round(time.time()-began_))
