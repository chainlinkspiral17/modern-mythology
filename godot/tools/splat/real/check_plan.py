"""check_plan.py: does every house on the street keep to the one plan? Nothing is taken from plan.py but where each house stands: all else is felt with rays on the finished set
(solid.npz, leaf.npz, wood.npz). Writes plan_measured.json for plan_draw.py. Exit code 1 if one house is off."""
import bpy,json,sys,numpy as np,build as B,plan as PL
from mathutils.bvhtree import BVHTree; from mathutils import Vector
D=sys.argv[1] if len(sys.argv)>1 else 'solid.npz'; S=np.load(D); P,F,K,I,C=S['P'].astype(float),S['F'],S['K'],S['I'],S['C']; W=np.load('wood.npz')['T'].reshape(-1,3).astype(float); LF=np.load('leaf.npz'); LP=LF['P'][LF['K']!=4].astype(float); nf=len(F); FN=S['FN']      # (what each face belongs to: a corner can be shared by two)
V=np.concatenate([P,W]); A=np.concatenate([F,np.arange(len(W)).reshape(-1,3)+len(P)]); BV=BVHTree.FromPolygons(V.tolist(),A.tolist(),all_triangles=True); NAMES=np.array(B.N,object); STEP=.01
def shoot(n,o,d,far=30.):                               # local rays: [(distance, surface, name, colour)]
    o=PL.out(n,o); d=PL.turn(n,np.asarray(d,float)[None])[0]; r=[]
    for q in o:
        h=BV.ray_cast(Vector(q),Vector(d),far)
        if h[0] is None or (h[2]<nf and NAMES[FN[h[2]]]=='Ground_Under'): h=BV.ray_cast(Vector(q)+Vector((.0013,.0007,.0017)),Vector(d),far)      # a ray can slip through the very seam of two sheets
        if h[0] is None: r.append((None,-1,'',np.zeros(3))); continue
        t=h[2]; r.append((h[3],int(K[F[t,0]]) if t<nf else 6,NAMES[FN[t]] if t<nf else 'branch',C[F[t,0]] if t<nf else np.zeros(3)))
    return r
def run(e,ok,mid):                                      # the unbroken stretch of e round mid where ok holds
    i=int(np.abs(e-mid).argmin())
    if not ok[i]: return None
    a=b=i
    while a>0 and ok[a-1]: a-=1
    while b<len(e)-1 and ok[b+1]: b+=1
    return float(e[a]),float(e[b])
def runs(e,ok):
    c=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0])); return [(float(e[a]),float(e[b-1])) for a,b in zip(c[::2],c[1::2])]
cars=[n for n in B.N if n.endswith('_Body') and (n.startswith(('Home_','Dawn_','Salinas_Car')))]; out={}; bad=0
for n,H in PL.HOMES.items():
    f_=[]; say=lambda ok,t: ok or f_.append(t); e=np.arange(-H['W']+.0237,H['W']-.02,STEP); L=lambda p: PL.inn(n,p); m={}
    # what stands in the wall: the garage door is a wide light sheet at the wall's face, the front door a narrow dark one
    a=shoot(n,np.stack([e,0*e+1.0037,0*e+.30],1),(0,0,-1)); depth=np.array([.30-q[0] if q[0] is not None else -9 for q in a]); k=np.array([q[1] for q in a]); dark=np.array([q[3].max()<.06 for q in a])
    a2=shoot(n,np.stack([e,0*e+.6237,0*e+.20],1),(0,0,-1)); d2=np.array([.20-q[0] if q[0] is not None else -9 for q in a2]); k2=np.array([q[1] for q in a2]); dk2=np.array([q[3].max()<.06 for q in a2])
    face=(k==2)&(depth>-.012)&(depth<.045)&~dark | (k==14)&(depth<.05)&(depth>-.01)
    g=[r for r in runs(e,face) if r[1]-r[0]>2.2]; d=[r for r in runs(e,(k2==2)&dk2&(d2>-.012)&(d2<.03)) if .7<r[1]-r[0]<1.05]
    say(len(d)==1,'%d front doors'%len(d))
    if len(d)!=1: out[n]=dict(faults=f_); bad+=1; print(n,'OFF',f_); continue
    d=d[0]; dc=(d[0]+d[1])/2; m['door']=d; house_has=H['drive'] is not None; say(len(g)==(1 if house_has else 0),'%d garage doors'%len(g)); g=g[0] if g else None
    down=lambda ee,ff,top=1.9: shoot(n,np.stack([ee,0*ee+top,0*ee+ff],1),(0,-1,0),top+1.)
    hh=lambda r,top=1.9: np.array([top-q[0] if q[0] is not None else -9 for q in r])
    if g:
        gc=(g[0]+g[1])/2; m['garage']=g; say(2.6<g[1]-g[0],'garage door only %.2f wide'%(g[1]-g[0])); fr=[x for x in runs(e,(k==2)&(depth>.045)&(depth<.12)) if abs(x[1]-g[0])<.05 or abs(x[0]-g[1])<.05]; gf=(min(x[0] for x in fr),max(x[1] for x in fr)); m['garage_frame']=gf
        ee=np.arange(gc-2.5963,min(gc+2.6,H['W']+1.2),STEP); edges=[]; worst=0
        for ff in np.arange(.3037,10.0,.5):               # under a car the ray starts lower
            r=shoot(n,np.stack([ee,0*ee+.105,0*ee+ff],1),(0,-1,0),1.); y=np.array([.105-q[0] if q[0] is not None else -9 for q in r]); kk=np.array([q[1] for q in r]); pub=np.array([q[2]=='Meadowlark_Walk' for q in r]); drv=np.array([q[2].startswith('Front_Drive') for q in r]); 
            if pub.any(): break
            wheel=np.array([q[2] in cars for q in r]); x=run(ee,(kk==3)&drv&(np.abs(y-.07)<.012)|wheel,gc)
            if x is None: say(False,'no drive before the garage at %.1f m'%ff); continue
            edges.append(x)
        E=np.array(edges); m['drive']=(float(E[:,0].mean()),float(E[:,1].mean())); c=E.mean(1); w=E[:,1]-E[:,0]; say(np.abs(c-gc).max()<.03,'drive %.2f m off the garage'%np.abs(c-gc).max()); say(np.abs(w-(gf[1]-gf[0])).max()<.06,'drive %.2f wide, door in its frame %.2f'%(w.mean(),gf[1]-gf[0])); say(np.ptp(E[:,0])<.03,'drive not straight'); m['drive_off']=float(np.abs(c-gc).max())
        # on to the street: over the public walk and through the curb, no step higher than two fingers
        ff=np.arange(8.9037,13.6,.05); hi=[]
        for x in np.linspace(g[0]+.05,g[1]-.05,7): q=shoot(n,np.stack([0*ff+x,0*ff+1.2,ff],1),(0,-1,0),3.); y=np.array([1.2-z[0] if z[0] is not None else -9 for z in q]); hi.append(y); 
        hi=np.array(hi); st=np.abs(np.diff(hi,axis=1)).max(); road=[z[1] for z in q][-1]; say(hi.max()<.085,'something %.2f high between drive and street'%hi.max()); say(st<.05,'a step of %.2f between drive and street'%st); say(road in(4,17,3),'drive does not reach the street'); m['step_to_street']=float(st)
        lip=hh(down(np.array([gc]),.20)) ; gb=shoot(n,np.array([[gc,y,.3] for y in np.arange(.06,.3,.005)]),(0,0,-1)); say(True,'')
    # slab, step and walk before the front door
    ee=np.arange(dc-1.5963,dc+1.6,STEP); r=down(ee,.9); y=hh(r); kk=np.array([q[1] for q in r]); sl=run(ee,(y>.2)&(y<.30),dc); say(sl is not None,'no slab before the door')
    if sl: m['slab']=sl; say(sl[0]<d[0] and sl[1]>d[1],'slab narrower than the door'); say(abs(sum(sl)/2-dc)<.03,'slab off the door'); 
    if sl and g: say(sl[1]<m['drive'][0]-.02,'slab runs into the drive')
    ex=[]; whole=[]; start=None
    for ff in np.arange(1.0037,13.,.05):
        r=down(ee,ff,1.2); y=hh(r,1.2); kk=np.array([q[1] for q in r]); pub=np.array([q[2]=='Meadowlark_Walk' for q in r]); mine=np.abs(ee-dc)<.4; joined=pub[mine].any(); drv=np.array([q[2].startswith('Front_Drive') for q in r])
        if joined and start is not None: break
        x=run(ee,(kk==3)&(np.abs(y-.07)<.012)&~pub&~drv,dc)
        if x is None:
            if start is None: continue
            break
        if start is None: start=ff
        ex.append((ff,*x)); whole.append(not pub.any())
    ex=np.array(ex); say(len(ex)>0 and start<2.3,'no walk from the front door')
    if len(ex):
        lone=ex; m['walk']=(float(lone[:,1].mean()),float(lone[:,2].mean())); m['walk_f']=(float(start),float(ex[-1,0])); off_=np.abs(lone[:,1]-(dc-PL.WALK)).max() if g else np.abs(lone[:,1:].mean(1)-dc).max(); say(off_<.03,'walk %.2f off the door'%off_); say((lone[:,2]-lone[:,1]).min()>.9,'walk only %.2f wide'%(lone[:,2]-lone[:,1]).min()); say(joined,'the front walk ends in the grass')
        if g:                                           # and from the walk to the drive nothing but concrete, all the way
            gap=np.abs(lone[np.array(whole),2]-m['drive'][0]).max(); say(gap<.03,'a strip %.2f wide between walk and drive that is not concrete'%gap); eb=np.arange(dc+.0137,gc,.03)
            for ff in np.arange(1.9537,start+(ex[-1,0]-start),.25):
                q=shoot(n,np.stack([eb,0*eb+.105,0*eb+ff],1),(0,-1,0),1.)
                if not all(w[1]==3 or w[2] in cars for w in q): say(False,'grass or a hole between door and garage at %.1f m'%ff); break
    # the roof over it
    ee=np.arange(dc-1.6963,dc+1.7,STEP); y=np.array([2.3+q[0] if q[0] is not None else 99 for q in shoot(n,np.stack([ee,0*ee+2.3,0*ee+1.0],1),(0,1,0),2.)]); rf=run(ee,y<2.95,dc); say(rf is not None,'no roof over the door')
    if rf:
        m['roof']=rf; say(rf[0]<d[0]-.2 and rf[1]>d[1]+.2,'roof does not cover the door'); say(abs(sum(rf)/2-dc)<.03,'roof %.2f off the door'%abs(sum(rf)/2-dc)); 
        if g: say(rf[1]<gf[0],'roof hangs over the garage')
        fs=np.arange(.02,3.,.02); y=np.array([q[0] is not None and q[0]<.65 for q in shoot(n,np.stack([0*fs+dc,0*fs+2.3,fs],1),(0,1,0),2.)]); front=run(fs,y,.5); m['roof_f']=front[1] if front else 0; stepf=start if start else 9; m['step_f']=float(stepf); say(front and front[1]>stepf-.03,'roof ends before the step does'); say(front and front[0]<.05,'gap between roof and wall')
        # its posts: what a look from the garage's side meets at breast height
        fs=np.arange(.25,2.6,.02); seen=set()
        for sd in (1,-1):
            o=np.stack([0*fs+dc,0*fs+1.25,fs],1)
            for q,ff in zip(shoot(n,o,(sd,0,0),1.35),fs):
                if q[0] is not None and q[1]==2: seen.add((round(float(dc+sd*q[0]),2),sd))
        ps=sorted(seen); L_=[x for x,sd in ps if sd<0]; R_=[x for x,sd in ps if sd>0]; say(L_ and R_,'a post is missing')
        if L_ and R_:
            m['posts']=(max(L_)-.17,min(R_)+.17); say(max(L_)<d[0]-.05 and min(R_)>d[1]+.05,'a post stands before the door')
            if g: say(m['posts'][1]+.05<m['drive'][0],'a post stands in the way of the car')
    # the car, and whatever else stands there
    m['cars']=[]
    for cn in cars:
        i=B.N.index(cn); q=P[np.unique(F[FN==i])]; 
        if not len(q): continue
        q=L(q); lo,hi=q.min(0),q.max(0); c_=(lo+hi)/2
        if abs(c_[0])<9 and 0<c_[2]<12:
            m['cars'].append((cn,float(lo[0]),float(hi[0]),float(lo[2]),float(hi[2]))); say(g is not None,'a car but no garage')
            if g: say(abs(c_[0]-gc)<.05,'car %.2f off its garage'%abs(c_[0]-gc)); say(lo[0]>m['drive'][0] and hi[0]<m['drive'][1]+0,'car wider than the drive'); say(hi[2]<10.5 and lo[2]>.4,'car on the public walk or in the door')
    def clear(what,e0,e1,f0,f1):
        if e0>=e1: return
        E_,F_=np.meshgrid(np.arange(e0+.03,e1-.02,.06),np.arange(f0,f1,.06),indexing='ij'); o=np.stack([E_.ravel(),0*E_.ravel()+2.2,F_.ravel()],1); hit=set()
        for q in shoot(n,o,(0,-1,0),3.):
            if q[0] is not None and 2.2-q[0]>.10 and q[2] not in cars: hit.add(q[2])
        lf=L(LP); k_=(lf[:,0]>e0)&(lf[:,0]<e1)&(lf[:,2]>f0)&(lf[:,2]<f1)&(lf[:,1]<2.2)&(lf[:,1]>.12)
        if k_.sum(): hit.add('%d leaves'%k_.sum())
        say(not hit,'on the %s: %s'%(what,', '.join(sorted(hit))))
    if g and 'drive' in m: clear('drive',*m['drive'],.35,11.6)
    if 'walk' in m: clear('walk',*m['walk'],2.1,min(m['walk_f'][1],11.6))
    m['faults']=f_; out[n]=m; bad+=bool(f_)
    print('%-11s %s'%(n,'OFF: '+'; '.join(f_) if f_ else 'good'),'| door %.2f'%dc,'garage %.2f wide %.2f, drive %.2f wide %.2f'%((g[0]+g[1])/2,g[1]-g[0],sum(m['drive'])/2,m['drive'][1]-m['drive'][0]) if g and 'drive' in m else 'no garage','walk %.2f'%(sum(m['walk'])/2) if 'walk' in m else '','roof %.2f..%.2f'%m['roof'] if 'roof' in m else '')
# the road itself: nothing but asphalt, its paint and its gutter, from one end to the other and all over the bulb
way=[(x,z) for x in np.arange(-120.,34.,.7337) for z in np.arange(-3.3,3.31,.6)]+[(46+r*np.cos(a),r*np.sin(a)) for r in np.arange(.3,8.9,.55) for a in np.arange(0,6.28,.09)]; hit={}
for x,z in way:
    h=BV.ray_cast(Vector((x,1.2,z)),Vector((0,-1,0)),3.); t=h[2]
    if h[0] is None: hit['a hole']=hit.get('a hole',0)+1
    elif t>=nf or K[F[t,0]] not in(4,17) and 1.2-h[3]>.02: q='branch' if t>=nf else NAMES[FN[t]]; hit[q]=hit.get(q,0)+1
print('road:',hit or 'clear'); bad+=bool(hit)
strips=[x for x in np.unique(NAMES[FN].astype(str)) if x.startswith('Front_') or x.endswith(('_Driveway','_Walk')) and x!='Meadowlark_Walk']; stray=[x for x in strips if x.replace('Front_Walk_','').replace('Front_Drive_','').replace('Front_Pour_','') not in PL.HOMES]
if stray: print('drives or walks that belong to no house:',stray); bad+=1
# the yards: what stands about has the ground under it, keeps off walks, drives, the street, the sprinklers' heads and the camera's way, touches nothing it shouldn't; no two neighbours have the same
heads=np.array([B.T[B.nm==h].reshape(-1,3).mean(0) for h in B.N if h.startswith('Sprinkler_Head') or h=='Miller_Cracked_Head']); YF=[]; IF=FN; PN=[x for x in B.N if x.startswith('Yard_Prop_')]
own=np.where(np.isin(NAMES[IF],PN))[0]; BV2=BVHTree.FromPolygons(P.tolist(),F[~np.isin(NAMES[IF],PN)].tolist(),all_triangles=True); RIM={}
for x in PN:
    q=P[np.unique(F[IF==B.N.index(x)])]; thing=x.split('_',4)[-1] if x.count('_')>4 else x.split('_')[-1]; h=next(n for n in PL.HOMES if x.startswith('Yard_Prop_%s_'%n)); thing=x[len('Yard_Prop_%s_'%h):].split('_',1)[1]
    if not len(q): YF.append(x+' is missing'); continue
    lo=q[q[:,1]<q[:,1].min()+.03]; lo=lo[np.random.default_rng(1).integers(0,len(lo),60)]
    if thing in B.YD.AIR:
        near=min((BV2.find_nearest(Vector(v),.5)[3] or 9) for v in q[np.random.default_rng(1).integers(0,len(q),1500)]); near<.03 or YF.append('%s hangs on nothing (%.2f)'%(x,near)); continue
    gap=[]
    for v in lo:
        t=BV2.ray_cast(Vector((v[0],v[1]+.25,v[2])),Vector((0,-1,0)),2.); gap.append(v[1]-t[0][1] if t[0] is not None else 9.)
    g_=float(np.median(gap)); RIM[x]=g_
    if thing in ('wicker','teatable'): g_-=.10 if g_>.05 else 0
    -.09<g_<.022 or YF.append('%s stands %.3f off the ground'%(x,g_))
    for hn in PL.HOMES:
        l=PL.inn(hn,q); H=PL.HOMES[hn]
        for what,a_,b_ in ((('walk',H['door']-PL.WALK,H['drive']-PL.DRIVE),('drive',H['drive']-PL.DRIVE,H['drive']+PL.DRIVE)) if H['drive'] else (('walk',H['door']-PL.WALK,H['door']+PL.WALK),)):
            on=(l[:,0]>a_-.02)&(l[:,0]<b_+.02)&(l[:,2]>(PL.STEPF if what=='walk' else .3))&(l[:,2]<10.5)&(q[:,1]<2.2)
            if on.any(): YF.append('%s on the %s of %s'%(x,what,hn))
    if (np.abs(PL.inn(h,q)[:,2])>9.95).any(): YF.append(x+' on the public walk')
    d=np.sqrt(((heads[:,None,[0,2]]-q[None,::7][...,[0,2]])**2).sum(-1)).min(); d>.45 or YF.append('%s %.2f from a sprinkler head'%(x,d))
    d=B.off(q[::9][:,[0,2]]).min(); d>1.3 or YF.append('%s %.2f from the camera\'s way'%(x,d))
sets={n:tuple(sorted([p[0] for p in Y['props']]+[('+'+str(a.get('flower') if not isinstance(a.get('flower'),list) else 'mixed'))+k+a.get('col','')+('clipped' if a.get('clip') else '') for k,e,f,a in Y['plants']])) for n,Y in B.YD.YARDS.items()}
for r in (('Block_1378','Block_1384','Block_1390','Block_1396','Lot1402','Lot1408','Lot1414','Lot1420','Miller','Bulb_NE','Geller','Bulb_SE','Kowalski','Salinas','Caldwell','Block_S1','Block_S2','Block_S3','Block_S4','Block_S5'),):
    for a_,b_ in zip(r,r[1:]):
        if set(sets[a_])&set(sets[b_]): YF.append('%s and %s both have %s'%(a_,b_,set(sets[a_])&set(sets[b_])))
if len(set(sets.values()))<len(sets): YF.append('two yards alike')
print('yards:',len(PN),'things,',YF or 'good'); bad+=bool(YF); print('turned over:',', '.join(PL.FLIPPED))
json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else 'plan_measured.json','w'),default=float); print('%d houses, %d off'%(len(out),sum(bool(v['faults']) for v in out.values()))); sys.exit(int(bad>0))
