from where import *
import numpy as np, hm
from hm import ALL,LONG,jid,B
ROLL={'index':-5.,'middle':0.,'ring':7.,'pinky':15.,'thumb':0.}      # how a finger's own palm side is turned about its length, toward the thumb side (+)
BONES=['arm','hand','me_ring','me_pinky']+[f'fi_{f}{i}' for f in ALL for i in(1,2,3)]+[f'kn_{f}{i}' for f in ALL for i in(1,2,3)]
I={b:i for i,b in enumerate(BONES)}
def rx(a):
    c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ax(v,a):
    v=np.asarray(v,float)/np.linalg.norm(v); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def weights(S=None):
    W=hm.R['W'].astype(float); 
    if S is not None: W=S@W
    n=len(W); w=np.zeros((n,len(BONES))); g=lambda b:W[:,B.index(b)]
    w[:,I['arm']]=g('lowerarm01.R')+g('lowerarm02.R')+g('upperarm02.R')
    w[:,I['hand']]=g('wrist.R')+g('metacarpal1.R')+g('metacarpal2.R'); w[:,I['me_ring']]=g('metacarpal3.R'); w[:,I['me_pinky']]=g('metacarpal4.R')
    for f in ALL:
        for i in(1,2,3): w[:,I[f'fi_{f}{i}']]=g('finger%d-%d.R'%(hm.MHF[f],i))
    return w/w.sum(1,keepdims=True)
def halves(w):
    """between two bones that meet at a joint a third one that turns half as far: the bend stays round"""
    w=w.copy()
    for f in ALL:
        for i in(3,2,1):
            c=w[:,I[f'fi_{f}{i}']].copy(); ups=[I[f'fi_{f}{i-1}']] if i>1 else [I['hand'],I['me_ring'],I['me_pinky']]; p=w[:,ups].sum(1); t=p+c; r=np.divide(c,t,out=np.zeros_like(c),where=t>1e-9)
            h=np.where(r<.5,2*r,2-2*r); cn=np.where(r<.5,0,2*r-1); pn=np.where(r<.5,1-2*r,0); k=np.divide(pn*t,p,out=np.zeros_like(p),where=p>1e-9)
            for u in ups: w[:,u]*=k
            w[:,I[f'fi_{f}{i}']]=cn*t; w[:,I[f'kn_{f}{i}']]+=h*t
    return w
def normal(f,y):
    a=np.radians(ROLL[f]); n=np.array([np.sin(a),0,np.cos(a)]); n-=y*(n@y); return n/np.linalg.norm(n)
class Rig:
    def __init__(s,G): s.G=G; s.P={f:np.array([G[jid(f,i)] for i in range(4)]) for f in ALL}; s.me={'ring':G[B.index('metacarpal3.R')],'pinky':G[B.index('metacarpal4.R')]}
    def pose(s,p):
        """{bone:(R,t)} about the wrist. p: finger: [knuckle, middle, end, spread] degrees from straight; thumb: [abduct (out of the palm), across, turn, middle, end]; cup: ring and little metacarpal, degrees"""
        out={'arm':(np.eye(3),np.zeros(3)),'hand':(np.eye(3),np.zeros(3))}; cup=p.get('cup',0.)
        for m,k in(('ring',.45),('pinky',1.)):
            R=ax([1,0,.25],np.radians(cup*k)); o=s.me[m]; out['me_'+m]=(R,o-R@o)
        for f in LONG:
            a=p[f]; P=s.P[f]; Rb,tb=out.get('me_'+f,out['hand']); tip=P[3]; r=np.diff(P,axis=0); r/=np.linalg.norm(r,axis=1)[:,None]
            ys=r[0].copy(); n=normal(f,ys); ys-=0; b=np.radians(a[3]); x=np.cross(ys,n); y0=np.array([0,1,0.]); y1=y0*np.cos(b)+np.array([1,0,0])*np.sin(b); n1=normal(f,y1); x1=np.cross(y1,n1); at=Rb@P[0]+tb; su=0.
            for k in range(3):
                su+=np.radians(a[k]); d=y1*np.cos(su)+n1*np.sin(su); d=Rb@d; xx=Rb@x1; rr=r[k]; xr=x-rr*(x@rr); xr/=np.linalg.norm(xr)
                A=np.stack([xx,d,np.cross(xx,d)],1); C=np.stack([xr,rr,np.cross(xr,rr)],1); R=A@C.T; out[f'fi_{f}{k+1}']=(R,at-R@P[k]); at=R@P[k+1]+(at-R@P[k])
        a=p['thumb']; P=s.P['thumb']; r=np.diff(P,axis=0); r/=np.linalg.norm(r,axis=1)[:,None]
        # the saddle: first across the palm (about z), then out of it (about its own side), turning about itself as it goes
        nn=np.cross(r[1],r[2]); nn/=np.linalg.norm(nn); s.hinge=nn
        R=ax([0,0,1],np.radians(a[1]))@ax(s.side(),np.radians(a[0]))@ax(r[0],np.radians(a[2])); o=P[0]; M=[(R,o-R@o)]
        for k,(j,lim) in enumerate(((1,a[3]),(2,a[4]))):
            R0,t0=M[-1]; q=ax(nn,np.radians(lim)); R1=R0@q; o=P[j]; M.append((R1,R0@o+t0-R1@o))
        for k in range(3): out[f'fi_thumb{k+1}']=M[k]
        for f in ALL:
            for i in(1,2,3):
                up=out[f'fi_{f}{i-1}'] if i>1 else out.get('me_'+f,out['hand']); R0,R1=up[0],out[f'fi_{f}{i}'][0]; q=R0.T@R1; ang=np.arccos(np.clip((np.trace(q)-1)/2,-1,1)); v=np.array([q[2,1]-q[1,2],q[0,2]-q[2,0],q[1,0]-q[0,1]])
                H=R0@ax(v,ang/2) if np.linalg.norm(v)>1e-8 else R0; o=s.P[f][i-1]; at=up[0]@o+up[1]; out[f'kn_{f}{i}']=(H,at-H@o)
        return out
    def side(s):
        r=s.P['thumb'][1]-s.P['thumb'][0]; r/=np.linalg.norm(r); z=np.array([0,0,1.]); v=np.cross(r,z); return v/np.linalg.norm(v)      # about this (+): toward +z
def skin(V,w,M):
    X=np.zeros_like(V)
    for b,i in I.items():
        k=w[:,i]>1e-6
        if k.any(): R,t=M[b]; X[k]+=w[k,i][:,None]*(V[k]@R.T+t)
    return X
POSES={
 'rest0':{f:[8,10,6,s] for f,s in zip(LONG,(3,0,-4,-10))}|{'thumb':[0,0,0,0,0]},
 'flat':{f:[0,2,2,s] for f,s in zip(LONG,(4,0,-4,-10))}|{'thumb':[-15,-8,0,-5,-5]},
 'easy':{'index':[22,24,12,2],'middle':[28,30,16,0],'ring':[32,34,18,-3],'pinky':[34,36,20,-7],'thumb':[8,8,10,8,12],'cup':4},
 'fist':{'index':[78,98,58,-1],'middle':[84,100,60,0],'ring':[86,98,60,1],'pinky':[84,92,58,2],'thumb':[22,38,35,38,48],'cup':12},
 'pinch':{'index':[48,46,20,1],'middle':[44,40,20,0],'ring':[38,36,18,-3],'pinky':[34,32,18,-7],'thumb':[34,26,40,12,14],'cup':5},
}
if __name__=='__main__':
    import sys,look,cv2
    L,G=hm.hand(hm.person(1,.55,.55,.5),.2); r=Rig(G); S=hm.S1; w=halves(weights(S)); V=S@L; ims=[]
    for n in sys.argv[1].split(','):
        X=skin(V,w,r.pose(POSES[n])); row=[]
        for v in([0,0,-1],[0,0,1],[1,.1,.1],[.7,.5,.6]):
            v=np.array(v,float); v/=np.linalg.norm(v); c=np.array([0,.075,.015]); look.scene(); look.add(X,hm.F1,(.55,.28,.2)); look.sun(-v+np.array([.5,-.6,.2]),3); look.cam(c+v*.8,c,(0,1,0) ,fov=20,size=(480,480)); look.shoot(WORK+'/_t%s.png'%n); row.append(cv2.imread(WORK+'/_t%s.png'%n))
        ims.append(np.hstack(row))
    cv2.imwrite(WORK+'/poses_%s.jpg'%sys.argv[1].split(',')[0],np.vstack(ims))
