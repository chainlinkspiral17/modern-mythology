"""comp.py OUT.set.bin [LIGHT.npy]: paint x light, as the game reads it (MMP1)"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import sys,json,struct,gzip,numpy as np,cv2,time; out=sys.argv[1]; sys.argv=['x']; t0=time.time()
exec(__import__('re').split(r"exec\(open\((HERE|BUNG)\+'/tail\.py'\)",open('build.py').read())[0])      # each room's build.py ends by calling tail.py; here only its shapes are wanted
sys.path.insert(0,G+'tools/splat'); import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from paint_set import bc1
for q in R.L: q['spec']=V(q['spec'],res=q['spec']['res']*RES.get(q['tag'],1.))
H=int(np.ceil(R.pack(8192,RS)/512)*512); W=8192; Lt=np.load('out/light_d.npy').astype('f'); EXP=globals().get('EXPO',2.1); TOE=globals().get('TOE',0.); GR=np.array(globals().get('GRADE',[1.10,.97,.80]),'f')
def tone(x):
    """darks stay deep, the sun rolls off before it burns"""
    x=x*EXP*GR; m=x.max(-1,keepdims=True); x=x*np.clip(m/.45,.02,1)**TOE; m=x.max(-1,keepdims=True); k=np.where(m>.55,.55+(1-np.exp(-(m-.55)/.45))*.45,m); y=x*k/np.maximum(m,1e-5); g=y@np.array([.3,.6,.1],'f'); y=g[...,None]+(y-g[...,None])*1.06; return np.clip(y+(np.maximum(m-1,0)*.05)*np.array([.5,.4,.2],'f'),0,1)
def one(i):
    q=R.L[i]; w,h=q['tw'],q['th']; a=R.skin(q,w,h)
    if q['spec']['kind']=='glass': return i,np.zeros((h,w,3),np.uint8)
    if q['spec']['kind']=='glow': c=np.clip(a*.9,0,None); c=c/(1+np.maximum(c-.6,0)*.6)
    else:
        x,y=q['x']//4,q['y']//4; l=np.pad(Lt[y:y+h//4,x:x+w//4],((1,1),(1,1),(0,0)),mode='edge'); X,Y=np.meshgrid((np.arange(w)+.5)/4+.5,(np.arange(h)+.5)/4+.5); l=cv2.remap(l,X.astype('f'),Y.astype('f'),cv2.INTER_LINEAR); c=tone(a*np.maximum(l,0))
    c=np.clip(c,0,1)**(1/4.4)*255; n=np.random.default_rng(i).random(c.shape[:2],'f')[...,None]-.5; return i,np.clip(c+n+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    from multiprocessing import Pool
    img=np.zeros((H,W,3),np.uint8)
    with Pool(4) as p:
        for i,k in p.imap_unordered(one,range(len(R.L)),chunksize=24): q=R.L[i]; x,y,w,t=q['x'],q['y'],q['tw'],q['th']; g=8; img[y-g:y+t+g,x-g:x+w+g]=np.pad(k,((g,g),(g,g),(0,0)),mode='edge')
    print('painted',round(time.time()-t0),H,flush=True); cv2.imwrite('out/set_small.jpg',cv2.resize(img[...,::-1],(2048,H//4),interpolation=cv2.INTER_AREA))
    P,U,F,K=R.mesh(W,H); isg=np.array([q['spec']['kind']=='glass' for q in R.L])[K]; lf=getattr(R,'leaf',None); isl=(K>=lf[0])&(K<lf[1]) if lf else np.zeros(len(K),bool)      # a leaf that turns on its hinge is a piece by itself: R.leaf=(first, last, hinge)
    F=np.concatenate([F[~isg&~isl],F[isl],F[isg]]); LO=[dict(name='door',top=list(map(float,lf[2])),start=int((~isg&~isl).sum()),tris=int(isl.sum()))] if lf else []; FE=R.feel(); F=F[:,::-1]     # the game turns a front the other way round
    lo,hi=P.min(0),P.max(0); v=np.concatenate([np.round((P-lo)/(hi-lo)*65535),np.round(np.clip(U,0,1)*65535)],1).astype('<u2'); m=[]; w,h,im=W,H,img
    while True:
        m.append(bc1(np.pad(im,((0,-h%4),(0,-w%4),(0,0)),'edge')) if (h%4 or w%4) else bc1(im)); 
        if w==1 and h==1: break
        w,h=max(w//2,1),max(h//2,1); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).reshape(h,w,3)
    m=[x if isinstance(x,bytes) else x.tobytes() for x in m]; body=v.tobytes()+F.astype('<u4').tobytes()+b''.join(m)+FE.tobytes(); j=json.dumps(dict(points=len(P),tris=len(F),still=len(F)-int(isl.sum()),glass=int(isg.sum()),feel=len(body)-len(FE)*4,loose=LO,low=lo.tolist(),span=(hi-lo).tolist(),wide=W,tall=H,mips=len(m),raw=len(body),whole=True)).encode()
    open(out,'wb').write(b'MMP1'+struct.pack('<I',len(j))+j+gzip.compress(body,6)); print(out,round(os.path.getsize(out)/1e6,1),'MB',round(time.time()-t0))
