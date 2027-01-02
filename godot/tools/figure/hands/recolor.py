"""recolor.py NAME...: another person out of one we have: other clothes, other hair. The colours move in the picture, folds and shade stay.
Each rule: (from height, to height (of 1.9 m), the colour there is (L,a,b), how far from it still counts, the colour it gets[, how much lighter and darker parts stay apart])"""
from where import *
import sys,json,struct,os; from fit import *; import tidy
W=WORK+'/'
WHO=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/recolor.json')) if __name__=='__main__' else {}
def write(g,out):
    """only what is still used goes along"""
    J=g.J; used={}; B=bytearray()
    for i,v in enumerate(J['bufferViews']):
        on=any(a.get('bufferView')==i for a in J['accessors']) or any(m.get('bufferView')==i for m in J.get('images',[]))
        if on: B.extend(b'\0'*(-len(B)%4)); o=v.get('byteOffset',0); used[i]=len(used); d=bytes(g.B[o:o+v['byteLength']]); v['byteOffset']=len(B); B.extend(d)
    J['bufferViews']=[v for i,v in enumerate(J['bufferViews']) if i in used]
    for a in J['accessors']+J.get('images',[]):
        if 'bufferView' in a: a['bufferView']=used[a['bufferView']]
    B.extend(b'\0'*(-len(B)%4)); J['buffers']=[dict(byteLength=len(B))]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    open(out,'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(B),len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+B)
def go(name):
    s=WHO[name]; g=sb.Glb(W+'out/%s_live.glb'%s['from']); J=g.J; pics={}; tall=max(g.get(q['attributes']['POSITION'])[:,1].max() for m in J['meshes'] for q in m['primitives'])
    k=s.get('tall',tall)/1.9
    for m in J['meshes']:
        for q in m['primitives']:
            t=J['materials'][q['material']].get('pbrMetallicRoughness',{}).get('baseColorTexture')
            if not t or J['materials'][q['material']].get('name') in('hand','arm','eyes','mouth','tongue','teeth0','teeth1'): continue
            im,I=tidy.picture(g,t['index']); h,w=I.shape[:2]
            if im not in pics: pics[im]=(I,np.full((h,w),-1.,'f'))
            P=g.get(q['attributes']['POSITION']); U=np.mod(g.get(q['attributes']['TEXCOORD_0']).astype(float),1.00001)*[w,h]; F=g.get(q['indices']).reshape(-1,3).astype(int); Y=P[F][:,:,1].mean(1)/k; M=pics[im][1]; X=(U[F]*16).round().astype(np.int32)
            big=(np.ptp(U[F],axis=1)>[w*.5,h*.5]).any(1)
            for lo in np.unique(np.floor(Y/.02)): cv2.fillPoly(M,list(X[(np.floor(Y/.02)==lo)&~big]),float(lo*.02+.01),shift=4) if False else [cv2.fillConvexPoly(M,x,float(lo*.02+.01),shift=4) for x in X[(np.floor(Y/.02)==lo)&~big]]
    for im,(I,M) in pics.items():
        # what no surface uses takes its neighbour's height, so edges do not show
        d,l=cv2.distanceTransformWithLabels((M<0).astype('u1'),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.where(M>=0); lut=np.zeros(l.max()+1,'f'); lut[l[ys,xs]]=M[ys,xs]; H=lut[l] if len(ys) else np.full(M.shape,1.,'f')
        L=cv2.cvtColor(I.astype('f')/255,cv2.COLOR_BGR2LAB); N=L.copy(); B_=cv2.bilateralFilter(L,7,12,5) if max(I.shape)<5000 else L
        for r in s['rules']:
            lo,hi,a,rad,b=r[:5]; keep=r[5] if len(r)>5 else 1.; a,b=np.array(a,'f'),np.array(b,'f'); D=np.sqrt(((B_[...,0]-a[0])*.45)**2+(B_[...,1]-a[1])**2+(B_[...,2]-a[2])**2); m=np.clip((rad-D)/(rad*.25),0,1)*((H>=lo)&(H<hi)); m=cv2.GaussianBlur(m.astype('f'),(0,0),1.)[...,None]
            T=L.copy(); T[...,0]=b[0]+(L[...,0]-a[0])*keep; T[...,1:]=b[1:]+(L[...,1:]-a[1:])*.6; N=N*(1-m)+T*m
        N[...,0]=np.clip(N[...,0],0,100); I2=np.clip(cv2.cvtColor(N.astype('f'),cv2.COLOR_LAB2BGR)*255,0,255).astype('u1'); tidy.put_back(g,im,I2,93)
    write(g,W+'out/%s_live.glb'%name); print(name,'done')
if __name__=='__main__': [go(n) for n in sys.argv[1:]]
