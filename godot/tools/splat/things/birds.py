"""birds.py CROW.glb OUTDIR: the crow (Andy's model, as it is) and a town pigeon drawn from the same bones of a bird (draft 1, 2027-01-01), for Major Arcana 5. Each corner keeps its colour and which part of
the bird it belongs to, so that HierophantThings.gd can turn the head, bob it, and step. Out: crow.bird.bin, pigeon.bird.bin: front to +z, its feet on 0, metres."""
import sys,json,struct,gzip,numpy as np,bpy
src,out=sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o=[q for q in bpy.context.scene.objects if q.type=='MESH'][0]; m=o.data; m.calc_loop_triangles()
im=next(n.image for n in m.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and n.outputs[0].links and n.outputs[0].links[0].to_socket.name=='Base Color'); w,h=im.size; px=np.empty(w*h*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(h,w,4)[...,:3]
M=np.array(o.matrix_world); V=np.array([v.co[:] for v in m.vertices]); V=V@M[:3,:3].T+M[:3,3]; F=np.array([t.vertices[:] for t in m.loop_triangles]); L=np.array([t.loops[:] for t in m.loop_triangles]); uv=np.array([l.uv[:] for l in m.uv_layers.active.data]); Nn=np.array([v.normal[:] for v in m.vertices])@M[:3,:3].T; Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)
T,U,N=V[F],uv[L],Nn[F]
for _ in range(1):                                      # four for one, so that the colours of the feathers find corners to stand in
    f=lambda A:(lambda a,b,c:(lambda ab,bc,ca:np.concatenate([np.stack([a,ab,ca],1),np.stack([ab,b,bc],1),np.stack([ca,bc,c],1),np.stack([ab,bc,ca],1)]))((a+b)/2,(b+c)/2,(c+a)/2))(A[:,0],A[:,1],A[:,2]); T,U,N=f(T),f(U),f(N)
P=T.reshape(-1,3); U=U.reshape(-1,2)%1; C=px[np.clip((U[:,1]*h).astype(int),0,h-1),np.clip((U[:,0]*w).astype(int),0,w-1)]**2.2; N=N.reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True)
P=np.stack([P[:,0],P[:,2],-P[:,1]],1); N=np.stack([N[:,0],N[:,2],-N[:,1]],1)      # y up
P[:,1]-=P[:,1].min()+.0; lo,hi=P.min(0),P.max(0); print('box',lo.round(2),hi.round(2))
step=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); R=np.random.default_rng(2)
lum=C.mean(1); lum=(lum/np.median(lum))[:,None]
leg=(P[:,1]<.66)&(P[:,2]>(.66-P[:,1])*-.1+.0); part=np.where(leg,np.where(P[:,0]<0,.5,.6),0.); D=np.array([0,-.78,-.62]); D/=np.linalg.norm(D)
neck=lambda P: step(1.30,1.58,P[:,1]+.35*(P[:,2]-.35))*(P[:,1]>1.1)
TIP=P[(P[:,1]>1.45)][:,[0,1,2]]; TIP=TIP[TIP[:,2]>TIP[:,2].max()-.06].mean(0); HC=P[(P[:,1]>1.60)&(P[:,2]<.55)].mean(0); FW=np.array([TIP[0]-HC[0],0,TIP[2]-HC[2]]); FW/=np.linalg.norm(FW); SD=np.array([FW[2],0,-FW[0]])      # the model looks a little to one side: its eyes go with its head
def eyes(H,ahead,up):                                   # where the eyes sit: on the skin, to either side
    got=[]
    for sg in (-1,1): r=H-HC; m=(np.abs(r@FW-ahead)<.045)&(np.abs(H[:,1]-HC[1]-up)<.045); got.append(HC+FW*ahead+[0,up,0]+SD*sg*((r@SD*sg)[m].max()-.016))
    return got
def eye(P,N,C,part,at,r,col):                           # two small round ones, wet
    a=np.linspace(0,2*np.pi,17); b=np.linspace(0,np.pi,9); G=np.array([[[np.sin(q)*np.cos(p_),np.cos(q),np.sin(q)*np.sin(p_)] for p_ in a] for q in b]); q=np.concatenate([np.stack([G[:-1,:-1],G[1:,:-1],G[1:,1:]],2).reshape(-1,3,3),np.stack([G[:-1,:-1],G[1:,1:],G[:-1,1:]],2).reshape(-1,3,3)]).reshape(-1,3)
    for sg,c in zip((-1,1),at): out_=q@SD*sg; C=np.r_[C,np.where((out_>.74)[:,None],np.array([.004]*3),np.array(col))]; P=np.r_[P,c+q*r]; N=np.r_[N,q]; part=np.r_[part,np.full(len(q),.4)]
    return P,N,C,part
def write(n,P,N,C,part,scale,wing=None):
    if wing is not None: P,N,C,part=np.r_[P,wing[0]],np.r_[N,wing[1]],np.r_[C,wing[2]],np.r_[part,wing[3]]
    P=P*scale; full=np.column_stack([np.round(P/.00005),np.round(N*60),np.round(np.sqrt(np.clip(C,0,1))*120),np.round(part*400)]).astype(np.int64); _,i,j=np.unique(full,axis=0,return_index=True,return_inverse=True); F=j.reshape(-1,3); g=np.cross(P[i][F[:,1]]-P[i][F[:,0]],P[i][F[:,2]]-P[i][F[:,0]]); f=(g*N[i][F].sum(1)).sum(1)>0; F[f]=F[f][:,::-1]
    raw=P[i].astype('<f4').tobytes()+N[i].astype('<f4').tobytes()+np.column_stack([np.sqrt(np.clip(C[i],0,1)),part[i]]).astype('<f4').tobytes()+F.astype('<i4').tobytes(); z=gzip.compress(raw,6); h=json.dumps(dict(points=len(i),tris=len(F),raw=len(raw),neck=(NK*scale).tolist(),hips=(HIP*scale).tolist())).encode(); open('%s/%s.bird.bin'%(out,n),'wb').write(b'MMD1'+struct.pack('<I',len(h))+h+z); print(n,len(i),'corners',len(F),'triangles %.1f MB'%(len(z)/1e6))
hd=P[:,1]>1.55; HX=float((P[hd&(P[:,2]<.5)][:,0].max()+P[hd&(P[:,2]<.5)][:,0].min())/2); foot=P[leg][:,1].min()
# the crow, as Andy made it
EY=eyes(P,.10,.02); w_=neck(P); NK=np.array([HX,1.42-foot,.30]); HIP=np.array([0,.66-foot,.12]); Q=P-[0,foot,0]; A=eye(Q,N,C,np.where(leg,part,w_*.4),[e-[0,foot,0] for e in EY],.027,(.02,.015,.012)); write('crow',*A,.205)
# the pigeon: rounder, its back nearer level, a short tail, a small bill, short pink legs, two dark bars on a grey wing
c0=np.array([0,1.05,.05]); q=P.copy(); t=(q-c0)@D; q+=np.where((t>.30)&~leg,(.52-1)*(t-.30),0)[:,None]*D; bill=(q[:,1]>1.48)&(q[:,2]>.60); q[bill,2]=.60+(q[bill,2]-.60)*.42; q[bill,1]=1.66+(q[bill,1]-1.66)*.55; q[bill,0]=HX+(q[bill,0]-HX)*.7
w_=neck(P); q[:,0]=q[:,0]*(1.16-.30*w_); th=.40; hip=np.array([0,.72,.10]); co,si=np.cos(th),np.sin(th)
r=q-hip; rot=np.stack([r[:,0],r[:,1]*co-r[:,2]*si,r[:,1]*si+r[:,2]*co],1)+hip; nr=np.stack([N[:,0],N[:,1]*co-N[:,2]*si,N[:,1]*si+N[:,2]*co],1); nk=np.array([0,1.34,.26])-hip; nk=np.array([0,nk[1]*co-nk[2]*si,nk[1]*si+nk[2]*co])+hip
back=q-np.array([0,1.34,.26]); hp=back*np.array([.84,.90,.80])+nk                        # the head stays upright on its neck
B_=rot*(1-w_)[:,None]+hp*w_[:,None]; Nq=nr*(1-w_)[:,None]+N*w_[:,None]; lg=np.where(leg)[0]; B_[lg]=P[lg]*[1.,1.,1.]; B_[lg,1]=.72-(.72-P[lg,1])*.72; Nq[lg]=N[lg]; foot2=B_[lg][:,1].min(); B_[:,1]-=foot2; B_[:,1]=np.maximum(B_[:,1],0.0)
S=lambda c: np.array([(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]); grey,breast,slate,green,plum,dark,pale_,pink=[S(c) for c in ((.60,.62,.66),(.47,.48,.54),(.33,.36,.42),(.24,.42,.36),(.40,.29,.42),(.15,.15,.18),(.70,.71,.74),(.74,.38,.36))]
wingy=step(-.05,.12,(P[:,2]-.10)*-.62+(P[:,1]-1.05)*.30+.18)*(np.abs(P[:,0])>.16)*(1-w_); col=breast*(1-wingy)[:,None]+grey*wingy[:,None]; tt=(P-c0)@D; bar=(np.exp(-((tt-.16)/.045)**2)+np.exp(-((tt-.36)/.05)**2))*wingy*(np.abs(P[:,0])>.20); col=col*(1-np.clip(bar,0,1)[:,None])+dark*np.clip(bar,0,1)[:,None]
tip=step(.62,.80,tt)*(1-w_); col=col*(1-tip[:,None])+dark*tip[:,None]; sh=.5+.5*np.sin(P[:,0]*9+P[:,1]*14+P[:,2]*6); nkc=green*sh[:,None]+plum*(1-sh)[:,None]; wn=step(.05,.45,w_)*(1-step(.80,1.,w_)); col=col*(1-wn[:,None])+nkc*wn[:,None]; top=step(.80,1.,w_); col=col*(1-top[:,None])+slate*top[:,None]; col[bill]=S((.24,.22,.22)); cere=bill&(P[:,2]<.645)&(P[:,1]>1.67)&(P[:,1]<1.735); col[cere]=S((.85,.83,.80)); col[leg&(P[:,1]<.56)]=pink; col=col*np.clip(lum,.3,3)**.30
def wings():                                            # spread, for the second it takes to come down: ten long feathers and the arm before them
    PP=[];NN=[];CC=[];WW=[]
    for sg,code in ((-1,.8),(1,.9)):
        root=np.array([sg*.24,1.02-foot2,.28])
        for k in range(11):
            a=-.12+k*.155; L_=(.62+.62*np.sin(min(k/7.,1)*1.3)) if k<8 else 1.28-(k-7)*.06; base=root+np.array([sg*(.10+.085*k),.01*k,.05-.012*k*(k>6)]); d=np.array([sg*np.sin(a),0,-np.cos(a)]); sd=np.array([sg*np.cos(a),0,np.sin(a)]); n=6; s=np.linspace(0,1,n); wd=.085*np.sqrt(np.clip(1-(s*.97)**4,0,1)); l=base+d*(s*L_)[:,None]-sd*wd[:,None]+[0,.004*k,0]; r_=base+d*(s*L_)[:,None]+sd*wd[:,None]+[0,.004*k+.012,0]; l[:,1]-=.10*s**2; r_[:,1]-=.10*s**2
            tri=np.concatenate([np.stack([l[:-1],r_[:-1],r_[1:]],1),np.stack([l[:-1],r_[1:],l[1:]],1)]).reshape(-1,3); sc=np.concatenate([np.stack([s[:-1],s[:-1],s[1:]],1),np.stack([s[:-1],s[1:],s[1:]],1)]).ravel()
            for f_ in (1,-1): PP.append(tri+[0,f_*.003,0]); NN.append(np.tile([0,f_*1.,0],(len(tri),1))); CC.append(np.where((sc>.72)[:,None],dark,np.where((np.abs(sc-.42)<.07)[:,None]&(k<7),dark*1.4,pale_ if f_<0 else grey))); WW.append(np.full(len(tri),code))
    return np.concatenate(PP),np.concatenate(NN),np.concatenate(CC),np.concatenate(WW)
NK=nk-[0,foot2,0]; HIP=np.array([0,.72-foot2,.10]); wk=1.16-.30; EP=[(np.array([e[0]*wk,e[1],e[2]])-[0,1.34,.26])*[.84,.90,.80]+nk-[0,foot2,0] for e in EY]; A=eye(B_,Nq/np.maximum(np.linalg.norm(Nq,axis=1,keepdims=True),1e-9),col,np.where(leg,part,w_*.4),EP,.026,S((.86,.42,.12))); write('pigeon',*A,.165,wings())
