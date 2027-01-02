"""python put_on.py NAME [--spec JSON] --out FILE"""
from where import *
import sys,json,argparse,tidy; from fit import *
MORE={'sex':1.,'age':.5,'muscle':.55,'weight':.5,'thick':.25,'long':0.,'length':.1055,'shirt':False,'watch':None}
WHO={'quentin_paul':dict(joint=.068,neck=(.115,1.47,1.69),sleeve=dict(pit=(.174,1.386)),sex=1,age=.55,muscle=.55,weight=.55,thick=.3,shirt=True,watch='l')}
def ring(ph,r,n=48):
    """a smooth outline from scattered points: the outermost in each direction, then only its slow part"""
    a=np.linspace(-np.pi,np.pi,n,endpoint=False); o=np.array([np.percentile(r[np.abs(np.angle(np.exp(1j*(ph-x))))<.35],85) if (np.abs(np.angle(np.exp(1j*(ph-x))))<.35).sum()>3 else np.nan for x in a]); o[np.isnan(o)]=np.nanmedian(o); f=np.fft.rfft(o); f[4:]=0; o=np.fft.irfft(f,n); return lambda p:np.interp(np.mod(p+np.pi,2*np.pi)-np.pi,np.r_[a,np.pi],np.r_[o,o[0]])
def tube(rows,uv,wt,flip):
    """rings of points to a surface"""
    n=len(rows[0]); V=np.concatenate(rows); F=[]
    for i in range(len(rows)-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n; c,d=a+n,b+n; F+=[[a,b,d],[a,d,c]]
    F=np.array(F); return V,F[:,::-1] if flip else F
def smooth_normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def go(path,spec,out,say=print):
    b=Body(path); g=b.g; nb=[]; parts=[]; rep={}
    sides=spec.get('sides',['_l','_r']); skins=[]
    # ── where the arm turns: a real shoulder joint is some 5 cm under the bone on top, 7 with a coat's padding. Lower than that, an arm that goes out to the side hangs from the armpit ──
    if spec.get('joint'):
        N_=g.J['nodes']; par={N_[c]['name']:n_['name'] for n_ in N_ for c in n_.get('children',[])}
        for side in sides:
            S_=g.at[g.id['arm'+side]].copy(); q_=(np.abs(b.P[:,0]-S_[0])<.008)&(np.abs(b.P[:,2]-S_[2])<.03)&(b.P[:,1]>S_[1]); up_=b.P[q_][:,1].max()-S_[1]-spec['joint']*b.tall/1.9; at_=S_+[0,up_,0]; mv=[n_+side for n_ in('arm','delt','deltb','arma','armb') if n_+side in g.id]
            old={k_:g.at[g.id[k_]].copy() for k_ in par if par[k_] in mv and k_ not in mv}; g.bones({**{k_:(par[k_],at_) for k_ in mv},**{k_:(par[k_],v_) for k_,v_ in old.items()}}); say(side,'shoulder joint %.0f mm higher'%(up_*1e3))
    joints={}
    # ── the top of the shoulder gives evenly from the neck to the sleeve, the same left and right: a pad that hinges at one line makes a ledge ──
    if spec.get('joint'):
        k_=b.tall/1.9; sm_=lambda a_,b_,x_:(lambda t_:t_*t_*(3-2*t_))(np.clip((x_-a_)/(b_-a_),0,1))
        for side in sides:
            x_=b.P[:,0]*(1 if side=='_l' else -1)/k_; y_=b.P[:,1]/k_; I=[g.id['chest'],g.id['clav'+side],g.id['delt'+side],g.id['deltb'+side]]; has=b.W[:,I].sum(1); by=sm_(1.44,1.53,y_)*sm_(.07,.10,x_)*(has>.5)
            dl=.80*sm_(.135,.222,x_); db=.22*dl; c=np.maximum(sm_(.075,.20,x_)-dl,0); T=np.c_[1-c-dl,c,dl-db,db]*has[:,None]; b.W[:,I]=b.W[:,I]*(1-by[:,None])+T*by[:,None]
            # and the pad's end is rounded off: what is a square corner on a hanging arm is a hard step on a raised one
            t_=np.clip((x_-.145)/.085,0,1.15); on_=sm_(1.47,1.565,y_)*(has>.3); b.P[:,1]-=.021*k_*t_**2*on_; b.N[:,0]+=(1 if side=='_l' else -1)*(.021/.085*2*t_*on_)*b.N[:,1]; b.N/=np.maximum(np.linalg.norm(b.N,axis=1,keepdims=True),1e-9)
    if spec.get('neck'): import crisp; crisp.neck(b,spec['neck'],say)
    L_=lab(b.col)
    for side in sides:
        m=measure(b,side); s=rep[side]=dict(m=m); t=m['t']; A=basis(m['d'],side); rel=b.P-m['e']; x,z=rel@A[:,0],rel@A[:,2]; r=np.hypot(x,z); ph=np.arctan2(z,x); s.update(A=A,r=r,ph=ph)
        far=m['on']&(t>m['L']+.05)&(r<.1); ref=np.median(L_[far],0); s['skinlab']=ref; k=far&(np.linalg.norm(L_-ref,axis=1)<22); skins.append(b.col[k])
        cl=np.median(L_[m['on']&(t>.5*m['L'])&(t<.72*m['L'])],0); s['cloth']=cl
        like=np.linalg.norm(L_-cl,axis=1)<20; out_=m['on']&like&(t>.6*m['L'])&(t<1.3*m['L']); R0=np.percentile(r[out_],80); hemk=out_&(r>.7*R0)
        te=np.array([np.percentile(t[hemk&(np.abs(np.angle(np.exp(1j*(ph-a))))<.4)],97) for a in np.linspace(-np.pi,np.pi,12,endpoint=False) if (hemk&(np.abs(np.angle(np.exp(1j*(ph-a))))<.4)).sum()>3]); s['hem']=float(np.percentile(te,30)); say(side,'sleeve ends at %.3f'%s['hem'],te.round(3),'skin',ref.round(0),'cloth',cl.round(0))
    tone=np.percentile(np.concatenate(skins),62,axis=0); say('skin',tone[::-1].round(0))
    hl=spec['length']*b.tall; names=list(g.names)
    # ── what the old hands left on the clothes ──
    bad=np.zeros(len(b.P),bool); armall=np.zeros(len(b.P),bool); ax_=np.zeros((len(b.P),3)); ax_[:]=(0,-1,0)
    for side in sides:
        s=rep[side]; m=s['m']; t=m['t']; armall|=m['on']; near=m['on']&(t>s['hem']-.09)&(t<s['hem']+.01); bad|=near&(np.linalg.norm(L_-s['cloth'],axis=1)>14); ax_[m['on']]=m['d']
        o=m['e']+m['d']*(s['hem']+.07); close=~m['on']&(np.linalg.norm(b.P-o,axis=1)<.20)&(b.P[:,1]<1.25); bad|=close&(np.linalg.norm(L_-s['skinlab'],axis=1)<np.linalg.norm(L_-s['cloth'],axis=1)+6)&(np.linalg.norm(L_-s['cloth'],axis=1)>16)
    nb_=bad[b.F].any(1); g1=np.zeros(len(b.P),bool); g1[b.F[nb_]]=True; bt=g1[b.F].sum(1)>=2; clo=np.zeros(len(b.P),bool)
    for side in sides: clo|=np.linalg.norm(L_-rep[side]['cloth'],axis=1)<16
    sr=clo[b.F].all(1)&~bt&(b.P[b.F[:,0],1]>.45)&(b.P[b.F[:,0],1]<1.4); say('spots of old hand on the clothes:',int(bad.sum()))
    if bt.any():
        arm_c=b.P[armall]; from scipy.spatial import cKDTree; ta=cKDTree(b.P); tidy.over(b,bt,sr,lambda Q:Q-ax_[ta.query(Q)[1]]*.05,say)
    if spec.get('sleeve'):
        c_=b.P[b.F].mean(1)/(b.tall/1.9); dark=np.median(b.col[(np.abs(b.P[:,0])>.13)&(b.P[:,1]>1.05)&(b.P[:,1]<1.35)],0); tidy.specks(b,(np.abs(c_[:,0])>np.where(c_[:,1]>1.29,.142,.11))&(c_[:,1]>.88)&(c_[:,1]<1.50),dark,say)
    # ── where the wrists are: both arms as long as each other ──
    hem=np.array([rep[s_]['hem'] for s_ in sides]); w=hem.max()+(.022 if spec['shirt'] else .004); w=max(w,spec.get('fore',0)*b.tall)
    for side in sides: rep[side]['wrist']=w
    say('forearm %.3f, hand %.3f'%(w,hl))
    mix=hm.person(*[spec[k] for k in('sex','age','muscle','weight','thick','long')]); H0,G0=hm.hand(mix,hl); S=hm.S1; HV=S@H0; HW=rig.halves(rig.weights(S)); HN=paint.normals(HV,hm.F1); T=(hm.ST1@paint.TX)/[1280,1024]; T=np.c_[T[:,0],1-T[:,1]]
    new={}; 
    for side in sides:
        s=rep[side]; A=s['A']; m=s['m']; o=m['e']+m['d']*s['wrist']; s['o']=o; W_=lambda p:o+np.asarray(p)@A.T; r_=rig.Rig(G0); J=r_.P; fo='fore'+side
        new['hand'+side]=('fore'+side,o); new['twist'+side]=('fore'+side,m['e']+m['d']*.5*w)
        for n_,u in(('forea',.25),('twista',.78)): 
            if n_+side in g.id: new[n_+side]=('fore'+side,m['e']+m['d']*u*w)
        new['wri'+side]=('hand'+side,o)
        mid=J['middle']; new['fing1'+side]=('hand'+side,W_([0,mid[0][1],0])); new['fing2'+side]=('fing1'+side,W_([0,mid[1][1]*1.02,0])); new['thumb'+side]=('hand'+side,W_(J['thumb'][0]))
        for k_,p in r_.me.items(): new['me_'+k_+side]=('hand'+side,W_(p))
        for f in ALL:
            up=('me_'+f if f in r_.me else 'hand')+side
            for i in range(4): new['fi_%s%d%s'%(f,i+1,side)]=(up,W_(J[f][i])); up='fi_%s%d%s'%(f,i+1,side)
            for i in range(3): new['kn_%s%d%s'%(f,i+1,side)]=(('fi_%s%d'%(f,i) if i else ('me_'+f if f in r_.me else 'hand'))+side,W_(J[f][i]))
    N_=g.J['nodes']; par={N_[c]['name']:n_['name'] for n_ in N_ for c in n_.get('children',[])}
    if spec.get('sleeve'):
        for side in sides: new['elbp'+side]=('arm'+side,g.at[g.id['fore'+side]].copy())
    order=[]; todo={k:(par.get(k,v[0]),v[1]) for k,v in new.items()}
    while todo:
        k=next(k for k,v in todo.items() if v[0] not in todo); order.append((k,todo.pop(k)))
    for k,v in order: g.bones({k:v})
    n_bones=len(g.names); W=np.zeros((len(b.P),n_bones)); W[:,:b.W.shape[1]]=b.W; V=np.hstack([b.P,b.N,b.U,W]); F=b.F; nv0=len(V)
    dead=np.zeros(len(V),bool); pad=lambda a,n,v=0:np.r_[a,np.full(n-len(a),v,a.dtype)]
    hb=[g.id[n+sd] for sd in sides for n in('hand','fing1','fing2','thumb')]; stray=0
    for side in ([] if spec.get('sleeve') else sides):
        s=rep[side]; m=s['m']; e,d,A=m['e'],m['d'],s['A']; rel=V[:,:3]-e; t=rel@d; x,z=rel@A[:,0],rel@A[:,2]; r=np.hypot(x,z); ph=np.arctan2(z,x); on=V[:,8:][:,m['own']].sum(1)>.5; cut=s['hem']-.0025; nearhem=on&(t>s['hem']-.03)&(t<s['hem'])&(np.linalg.norm(pad(np.linalg.norm(L_-s['cloth'],axis=1),len(V),0.)[:,None],axis=1)<25); R=ring(ph[nearhem],r[nearhem]); s['R']=R
        arm=on[F].any(1); V,F,_=cut_plane(V,F,arm,t-cut)
        rel=V[:,:3]-e; t=rel@d; x,z=rel@A[:,0],rel@A[:,2]; r=np.hypot(x,z); ph=np.arctan2(z,x); on=V[:,8:][:,m['own']].sum(1)>.5
        inner=on&(t>s['hem']-.085)&(r<.70*R(ph)); F=F[~inner[F].any(1)]
        # what is still tied to this hand and is no sleeve: it never was this hand's
        far=on&(t>cut+.002); F=F[~far[F].any(1)]
    # the sleeve turns with the forearm, never with the hand; nothing else knows the hand at all
    WW=V[:,8:]; h=WW[:,hb]; used=np.zeros(len(V),bool); used[F.ravel()]=True; stray=int((used&(h.sum(1)>1e-3)).sum())
    for side in sides:
        s=rep[side]; m=s['m']; t=(V[:,:3]-m['e'])@m['d']/s['wrist']; own=[g.id[n+side] for n in('hand','fing1','fing2','thumb')]; mine=WW[:,own].sum(1); armw=WW[:,m['own']].sum(1); sl=armw>.5; to=g.id['twista'+side] if 'twista'+side in g.id else g.id['twist'+side]
        WW[sl,to]+=mine[sl]; lone=~sl&(mine>0); rest=WW[lone].sum(1)-mine[lone]; WW[:,own]=0; z=np.where(lone)[0]; WW[z[rest<.2],g.id['hips']]+=1.
    import scipy.sparse as sp,scipy.sparse.csgraph as cg
    ky=np.unique(np.round(V[:,:3]/2e-4).astype(int),axis=0,return_inverse=True)[1].ravel(); G_=ky[F]; nk=ky.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G_.size),(G_.ravel(),G_[:,[1,2,0]].ravel())),shape=(nk,nk)),False)[1][G_[:,0]]; big=np.bincount(lb); F=F[big[lb]>60]; say('loose crumbs taken away:',int(((big>0)&(big<=60)).sum()))
    fl=[]
    if spec.get('flank',True):
        import flank
        for side in sides:
            V,F,x_=flank.go(b,V,F,side,rep[side]['m']['own'],say,**(dict(pit=(spec['sleeve']['pit'][0]*(1 if side=='_l' else -1),spec['sleeve']['pit'][1])) if spec.get('sleeve') else {}))
            if x_: fl.append(x_)
    sleeves=[]
    if spec.get('sleeve'):
        import sleeve; b0=b.W; b.W=np.pad(b.W,((0,0),(0,n_bones-b.W.shape[1]))); hemt=min(s_['hem'] for s_ in rep.values()); ya=np.abs(HV[:,1]+.012)<.007; wr_=ring(np.arctan2(HV[ya,2],HV[ya,0]),np.hypot(HV[ya,0],HV[ya,2]))
        for side in sides:
            s=rep[side]; m=s['m']; m.update(A=s['A'],w=w); x_=1 if side=='_l' else -1; s['hem']=hemt; z=sleeve.go(b,side,m,hemt,wr_,(spec['sleeve']['pit'][0]*x_,spec['sleeve']['pit'][1]),say); sleeves.append(z)
            a_=V[:,8:][:,m['own']].sum(1); P_=V[:,:3]; py=spec['sleeve']['pit'][1]; low_=(a_>.5)&(P_[:,1]<py+.03*b.tall/1.9); F=F[~low_[F].any(1)]; d_=(V[:,:3]-z['o0'])@z['n0']; cap=(V[:,0]*x_>.10)&(V[:,1]>py-.005); V,F,_=cut_plane(V,F,cap[F].all(1),d_)
            d_=(V[:,:3]-z['o0'])@z['n0']; a_=V[:,8:][:,m['own']].sum(1); left=(d_>.0005)&(V[:,0]*x_>.10)&(a_>.05)&(V[:,1]>.9); F=F[~left[F].all(1)]; V,F=flank.skirt(V,F,(np.abs(d_)<3e-4)&(V[:,0]*x_>.10)&(V[:,1]>py-.005),.006); rl=z['hemring']-m['e']; rl-=np.outer(rl@m['d'],m['d']); s['R']=ring(np.arctan2(rl@s['A'][:,2],rl@s['A'][:,0]),np.linalg.norm(rl,axis=1))
        b.W=b0; WW=V[:,8:]
        ky=np.unique(np.round(V[:,:3]/2e-4).astype(int),axis=0,return_inverse=True)[1].ravel(); G_=ky[F]; nk=ky.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G_.size),(G_.ravel(),G_[:,[1,2,0]].ravel())),shape=(nk,nk)),False)[1][G_[:,0]]; big=np.bincount(lb); F=F[big[lb]>60]
    WW/=np.maximum(WW.sum(1,keepdims=True),1e-9); say('points that were tied to a hand:',stray)
    # ── the open end of each sleeve: its own edge, turned in ──
    add=[]; n=len(V)
    for side in ([] if spec.get('sleeve') else sides):
        s=rep[side]; m=s['m']; e,d,A=m['e'],m['d'],s['A']; rel=V[:,:3]-e; t=rel@d; E={}
        for f in F:
            for a in range(3):
                i,j=f[a],f[(a+1)%3]; E[(i,j)]=E.get((i,j),0)+1
        bd={}
        for (i,j) in E:
            if (j,i) not in E and abs(t[i]-(s['hem']-.0025))<2e-4 and abs(t[j]-(s['hem']-.0025))<2e-4: bd[i]=j
        loops=[]; seen=set()
        # points that lie on one another are one here
        rep_={}; ids=np.array(sorted(set(bd)|set(bd.values()))); from scipy.spatial import cKDTree; tt=cKDTree(V[ids,:3])
        for a_,i in enumerate(ids):
            if i in rep_: continue
            for z_ in tt.query_ball_point(V[i,:3],2.5e-4): rep_.setdefault(ids[z_],i)
        nx={rep_[i]:rep_[j] for i,j in bd.items() if rep_[i]!=rep_[j]}
        for st in nx:
            if st in seen: continue
            lp=[st]; seen.add(st); c=nx[st]
            while c!=st and c in nx and c not in seen: lp.append(c); seen.add(c); c=nx[c]
            loops.append((lp,c==st))
        # an edge in several lengths is tied end to end, in the order they lie round the wrist
        if loops and not max(loops,key=lambda l:len(l[0]))[1]:
            q_=[l[0] for l in loops if not l[1]]; lp=q_.pop(int(np.argmax([len(x_) for x_ in q_])))
            while q_:
                dd=[np.linalg.norm(V[x_[0],:3]-V[lp[-1],:3]) for x_ in q_]; z_=int(np.argmin(dd))
                if dd[z_]>.03: break
                lp=lp+q_.pop(z_)
            gap=np.linalg.norm(V[lp[0],:3]-V[lp[-1],:3]); say('tied into one of',len(lp),'gap %.4f'%gap); loops=[(lp,gap<.03)]
        loops.sort(key=lambda l:-len(l[0])); say(side,'sleeve edge: loops',[(len(l),c) for l,c in loops][:6]); s['loops']=loops
        for lp,closed in loops:
            if len(lp)<8: continue
            P=V[lp,:3]; rl=P-e; rad=rl-np.outer(rl@d,d); R_=np.linalg.norm(rad,axis=1,keepdims=True); u=rad/R_; rows=[P]; 
            for dr,dt in((-.0010,.0012),(-.0026,.0010),(-.0036,-.001),(-.0048,-.018),(-.0060,-.040)): rows.append(P+u*dr+d*dt)
            mid_=P.mean(0); rows[-1]=rows[-1]; rows.append(mid_+(P-mid_)*.02+d*(-.046))      # and shut behind, so nobody looks through a sleeve
            nn=len(lp); pts=np.concatenate(rows[1:]); idx=[np.array(lp)]+[n+i*nn+np.arange(nn) for i in range(6)]; fs=[]
            for i in range(6):
                a,c=idx[i],idx[i+1]; rng=range(nn if closed else nn-1)
                for j in rng: jj=(j+1)%nn; fs+=[[a[jj],a[j],c[j]],[a[jj],c[j],c[jj]]]
            fs=np.array(fs); att=np.tile(V[lp],(6,1)); att[:,:3]=pts; lay=np.vstack([V,att]) ; nr=smooth_normals(lay[:,:3],fs); att[:,3:6]=nr[n:]; V=np.vstack([V,att]); F=np.vstack([F,fs]); n=len(V)
    # ── shirt cuffs ──
    ex=dict(P=[],N=[],U=[],W=[],F=[],o=0)      # cuffs and watch: a picture of their own
    def extra(P_,F_,U_,W_):
        ex['P'].append(P_); ex['N'].append(smooth_normals(P_,F_)); ex['U'].append(U_); ex['W'].append(W_); ex['F'].append(F_+ex['o']); ex['o']+=len(P_)
    am=np.linspace(-np.pi,np.pi,64,endpoint=False)
    def wristring(y):
        """the new wrist's own outline at a height of its own space"""
        k=np.abs(HV[:,1]-y)<.007; q=HV[k]; return ring(np.arctan2(q[:,2],q[:,0]),np.hypot(q[:,0],q[:,2]))
    if spec['shirt']:
        for side in sides:
            s=rep[side]; A=s['A']; e,d=s['m']['e'],s['m']['d']; R=s['R'](am); w_=s['wrist']; end=min(s['hem']+.0135,w_-.006); wr=wristring(-.012)(am)*1.0; out_=np.minimum(R-.0035,wr+.0075); P_=lambda rr,t_: e+d*t_+np.outer(rr*np.cos(am),A[:,0])+np.outer(rr*np.sin(am),A[:,2]); inn=np.maximum(R-.0055,out_)
            h_=s['hem']; rows=[P_(out_-.0005,h_-.024),P_(out_+.0004,h_-.016),P_(out_+.0002,h_+.004),P_(out_,end-.0012),P_(out_-.0006,end),P_(out_-.0016,end),P_(out_-.0022,end-.0014),P_(out_-.0026,h_-.016),P_(out_-.0045,h_-.024)]
            X,f_=tube(rows,None,None,side=='_l'); n_=smooth_normals(X,f_); rr=X-e; rr-=np.outer(rr@d,d); 
            if (n_[:192]*rr[:192]).sum()<0: f_=f_[:,::-1]
            ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=1; extra(X,f_,np.tile([[.05,.05]],(len(X),1))+np.c_[.1*(np.tile(am,9)/np.pi*.5+.5),.1*np.repeat(np.linspace(0,1,9),64)],ww); s['cuff_end']=end
    for side,z in zip(sides,sleeves):            # three buttons at the back of each sleeve's end
        Y=z['rings']; s=rep[side]; d=s['m']['d']; j_=int(round(.80*sleeve.NP))
        for up_ in (.016,.032,.048):
            tt_=(Y[:,j_]-Y[-1,j_])@d; i_=int(np.abs(tt_+up_).argmin()); c=Y[i_,j_]; nz=np.cross(Y[i_,j_+1]-Y[i_,j_-1],Y[i_+1,j_]-Y[i_-1,j_]); nz/=np.linalg.norm(nz); nz=nz if nz@(c-Y[i_].mean(0))>0 else -nz; ax_u=d-nz*(nz@d); ax_u/=np.linalg.norm(ax_u); ax_v=np.cross(nz,ax_u); q=np.linspace(0,2*np.pi,20,endpoint=False); ci=lambda rr,up:c+nz*up+rr*(np.outer(np.cos(q),ax_u)+np.outer(np.sin(q),ax_v))
            X,f_=tube([ci(.0062,-.0006),ci(.0066,.0012),ci(.0062,.0024),ci(.0052,.0026),ci(.0045,.0019),ci(.0001,.0018)],None,None,False); n_=smooth_normals(X,f_)
            if (n_[20:40]*(X[20:40]-c)).sum()<0: f_=f_[:,::-1]
            ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=1; extra(X,f_,np.tile([[.75,.523]],(len(X),1)),ww)
    if spec.get('watch'):
        side='_'+spec['watch']; s=rep[side]; A=s['A']; e,d=s['m']['e'],s['m']['d']; y=s.get('cuff_end',s['hem'])-s['wrist']+.0075; y=max(y,-.021); wr=wristring(y)(am); pos=lambda rr,yy: s['o']+d*yy+np.outer(rr*np.cos(am),A[:,0])+np.outer(rr*np.sin(am),A[:,2]); rows=[pos(wr+.0004,y-.0085),pos(wr+.0024,y-.0085),pos(wr+.0028,y),pos(wr+.0024,y+.0085),pos(wr+.0004,y+.0085)]
        X,f_=tube(rows,None,None,False); n_=smooth_normals(X,f_); rr=X-s['o']; rr-=np.outer(rr@d,d)
        if (n_[64:128]*rr[64:128]).sum()<0: f_=f_[:,::-1]
        ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=.55; ww[:,g.id['wri'+side]]=.45; extra(X,f_,np.c_[np.tile(.55+.4*(am/np.pi*.5+.5),5),np.repeat([.06,.1,.25,.4,.44],64)],ww)
        # the case lies on the back of the wrist
        hi=float(wristring(y)(np.array([-np.pi/2]))[0]); c=s['o']+d*y-A[:,2]*(hi+.0015); nz=-A[:,2]; q=np.linspace(0,2*np.pi,40,endpoint=False); ci=lambda rr,up: c+nz*up+rr*(np.outer(np.cos(q),A[:,0])+np.outer(np.sin(q),d)); rows=[ci(.0165,-.001),ci(.0188,.0005),ci(.0190,.0045),ci(.0180,.0066),ci(.0160,.0070),ci(.0157,.0062),ci(.0001,.0062)]
        X,f_=tube(rows,None,None,False); n_=smooth_normals(X,f_)
        if (n_[80:120]*(X[80:120]-c)).sum()<0: f_=f_[:,::-1]
        uv=np.vstack([np.tile([[.62,.8]],(200,1)),np.c_[.25+.235*np.cos(-q),.72-.235*np.sin(q)],np.tile([[.25,.72]],(40,1))]); ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=.55; ww[:,g.id['wri'+side]]=.45; extra(X,f_,uv,ww)
    # ── the hands ──
    hp=dict(P=[],N=[],U=[],W=[],F=[]); o_=0; lo=-.032 if spec['shirt'] else -.085; tri=lambda q:np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
    for side in sides:
        s=rep[side]; A=s['A']; keep=HV[:,1]>lo; fq=keep[hm.F1].all(1); Fq,Ft=hm.F1[fq],hm.FT1[fq]; pairs=np.stack([Fq.ravel(),Ft.ravel()],1); u_,inv=np.unique(pairs,axis=0,return_inverse=True); fi=inv.reshape(-1,4); X=HV[u_[:,0]]; w_=HW[u_[:,0]]; P_=s['o']+X@A.T; N_=HN[u_[:,0]]@A.T; f_=tri(fi)
        if np.linalg.det(A)<0: f_=f_[:,::-1]
        if (np.cross(P_[f_[:,1]]-P_[f_[:,0]],P_[f_[:,2]]-P_[f_[:,0]])*N_[f_[:,0]]).sum()<0: f_=f_[:,::-1]
        ww=np.zeros((len(X),n_bones)); y=X[:,1]; a=w_[:,rig.I['arm']]; hnd=w_[:,rig.I['hand']]; tot=a+hnd+w_[:,rig.I['me_ring']]+w_[:,rig.I['me_pinky']]
        # the wrist: over four centimetres from forearm to hand, half of it through a bone that turns half as far
        u=np.clip((y+.024)/.040,0,1); u=u*u*(3-2*u); am_=np.where(u<.5,1-2*u,0); wm=np.where(u<.5,2*u,2-2*u); hm_=np.where(u<.5,0,2*u-1); near=y<.03; other=1-tot
        L1=np.clip((-.024-y)/(.28*w),0,1)      # further up the turn is shared with the twist bones
        for n_,v in((('twista'),am_*(1-L1)),(('twist'),am_*L1)): ww[:,g.id[n_+side]]+=v*tot*near
        ww[:,g.id['wri'+side]]+=wm*tot*near; sc=np.where(near,hm_,1.)
        t_=np.maximum(hnd+w_[:,rig.I['me_ring']]+w_[:,rig.I['me_pinky']],1e-9); 
        for n_ in('hand','me_ring','me_pinky'): ww[:,g.id[n_+side]]+=sc*(tot*w_[:,rig.I[n_]]/t_)
        for bn in rig.BONES[4:]: ww[:,g.id[bn+side]]+=w_[:,rig.I[bn]]
        hp['P'].append(P_); hp['N'].append(N_); hp['U'].append(T[u_[:,1]]); hp['W'].append(ww); hp['F'].append(f_+o_); o_+=len(X)
    save(b,V,F,hp,ex if ex['P'] else None,tone,spec,out,say,fl,sleeves); return rep
def four(W):
    j=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,j,1); lost=1-w.sum(1)/np.maximum(W.sum(1),1e-9); w/=w.sum(1,keepdims=True); j[w<1e-4]=0; return j.astype('B' if W.shape[1]<256 else 'H'),w.astype('f'),lost
def save(b,V,F,hp,ex,tone,spec,out,say,fl=(),sleeves=()):
    g=b.g; J=g.J; q=b.q; use,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3); V=V[use]
    def prim(P,N,U,W,F,mat):
        j,w,lost=four(W); say('points',len(P),'triangles',len(F),'lost to four bones: most %.3f'%lost.max()); a=dict(POSITION=g.put(P.astype('f'),'VEC3',34962),NORMAL=g.put((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)).astype('f'),'VEC3',34962),TEXCOORD_0=g.put(U.astype('f'),'VEC2',34962),JOINTS_0=g.put(j,'VEC4',34962),WEIGHTS_0=g.put(w,'VEC4',34962)); J['accessors'][a['POSITION']].update(min=P.min(0).tolist(),max=P.max(0).tolist())
        return dict(attributes=a,indices=g.put(F.ravel().astype('I').reshape(-1,1),'SCALAR',34963),material=mat)
    def picture(name,data,mime='image/jpeg'):
        g.B.extend(b'\0'*(-len(g.B)%4)); J['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(data))); g.B.extend(data); J['images'].append(dict(name=name,mimeType=mime,bufferView=len(J['bufferViews'])-1)); J['textures'].append(dict(source=len(J['images'])-1,**({'sampler':0} if J.get('samplers') else {}))); return len(J['textures'])-1
    jpg=lambda im,q=93:cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,q])[1].tobytes()
    M=np.load(WORK+'/M.npz')['M'].astype(float)[::-1]; g_=M.mean(2,keepdims=True); M=(g_+(M-g_)*.45)*np.array([.985,1.02,.99]); M=1+(M-1)*1.25 if False else M; im=np.clip(M[:,:,::-1]*tone,0,255).astype('u1')
    mesh=[m for m in J['meshes'] if m.get('name')=='Body'][0]; old=dict(q); body=prim(V[:,:3],V[:,3:6],V[:,6:8],V[:,8:],F,q['material']); q.clear(); q.update({k:v for k,v in old.items() if k not in('attributes','indices')}); q.update(body)
    J['materials'].append(dict(name='hand',pbrMetallicRoughness=dict(baseColorTexture=dict(index=picture('hand',jpg(im))),metallicFactor=0,roughnessFactor=.8),normalTexture=dict(index=picture('hand_normal',open(WORK+'/hand_normal.jpg','rb').read()))))
    mesh['primitives'].append(prim(*[np.concatenate(hp[k]) for k in('P','N','U','W','F')],len(J['materials'])-1))
    if ex:
        im=small(spec); J['materials'].append(dict(name='cuff',pbrMetallicRoughness=dict(baseColorTexture=dict(index=picture('cuff',jpg(im))),metallicFactor=0,roughnessFactor=.8))); mesh['primitives'].append(prim(*[np.concatenate(ex[k]) for k in('P','N','U','W','F')],len(J['materials'])-1))
    if sleeves:
        px=sleeves[0]['px']; H_,W_=sleeves[0]['im'].shape[:2]
        for x in fl: sleeves=sleeves+[dict(P=x['P'],N=x['N'],W=x['W'],F=x['F'],uv=np.c_[x['P'][:,2]/(W_*px),-x['P'][:,1]/(H_*px)])]
        fl=[]; m=json.loads(json.dumps(J['materials'][old['material']])); m['name']='sleeve'; m.pop('normalTexture',None); m['pbrMetallicRoughness']['baseColorTexture']=dict(index=picture('sleeve',jpg(sleeves[0]['im'],95))); m.pop('doubleSided',None); J['materials'].append(m); o=0; Fs=[]
        for z in sleeves: Fs.append(z['F']+o); o+=len(z['P'])
        mesh['primitives'].append(prim(*[np.concatenate([z[k] for z in sleeves]) for k in('P','N','uv','W')],np.concatenate(Fs),len(J['materials'])-1))
    if fl:                                     # the coat's new sides, on one picture
        H=max(x['im'].shape[0] for x in fl); wd=sum(x['im'].shape[1] for x in fl); im=np.zeros((H,wd,3),'u1'); o=0; q_=dict(P=[],N=[],U=[],W=[],F=[]); n=0
        for x in fl: h_,w_=x['im'].shape[:2]; im[:h_,o:o+w_]=x['im']; im[h_:,o:o+w_]=x['im'][-1]; q_['P'].append(x['P']); q_['N'].append(x['N']); q_['U'].append(np.c_[(x['uv'][:,1]+.5+o)/wd,(x['uv'][:,0]+.5)/H]); q_['W'].append(x['W']); q_['F'].append(x['F']+n); n+=len(x['P']); o+=w_
        m=json.loads(json.dumps(J['materials'][old['material']])); m['name']='coat'; m.pop('normalTexture',None); m['pbrMetallicRoughness']['baseColorTexture']=dict(index=picture('coat',jpg(im,95))); J['materials'].append(m); mesh['primitives'].append(prim(*[np.concatenate(q_[k]) for k in('P','N','U','W','F')],len(J['materials'])-1))
    J['materials'][old['material']]['doubleSided']=True      # whoever looks in past an edge sees cloth, not the room behind him
    g.write(out); say('written',out)
def small(spec):
    """the little picture for cuffs and a watch: linen, strap, metal, dial"""
    r=np.random.default_rng(2); im=np.zeros((256,256,3),'f'); im[:]=spec.get('linen',(226,230,232)); im+=cv2.GaussianBlur(r.normal(0,14,(256,256,1)).astype('f'),(0,0),2)[...,None]*1.; im[0:128,136:]=(28,40,62); im[:128,136:]+=cv2.GaussianBlur(r.normal(0,30,(128,120)).astype('f'),(0,0),1.5)[...,None]; im[128:140,136:]=(38,34,34); im[140:,136:]=(92,150,196); c=(64,int(.72*256)); cv2.circle(im,c,64,(92,150,196),-1); cv2.circle(im,c,58,(196,214,224),-1,cv2.LINE_AA)
    for i in range(12): a=i*np.pi/6; cv2.line(im,(int(c[0]+50*np.cos(a)),int(c[1]+50*np.sin(a))),(int(c[0]+56*np.cos(a)),int(c[1]+56*np.sin(a))),(40,50,60),2,cv2.LINE_AA)
    cv2.line(im,c,(c[0]-24,c[1]-18),(30,34,40),4,cv2.LINE_AA); cv2.line(im,c,(c[0]+8,c[1]-46),(30,34,40),3,cv2.LINE_AA); return np.clip(im,0,255).astype('u1')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('--out'); a=ap.parse_args(); sp={**MORE,**WHO.get(a.name,{})}; go(WORK+'/src/%s_live.glb'%a.name,sp,a.out or WORK+'/out/%s_live.glb'%a.name)
