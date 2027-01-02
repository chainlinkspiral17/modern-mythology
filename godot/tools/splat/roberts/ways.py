"""ways.py: who walks through whom, or through what (chapter 6). Plain discs of .21 m against each other and against the floor plan of what stands in the house"""
import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import json,sys,numpy as np
G=ROOT; D=json.load(open(G+'/resources/stages/vol5_ch6_lovers.json'))
S=G+'/assets/concept/scenes/angles/v5_roberts_kitchen/shape'; J=json.load(open(S+'.json')); P=np.fromfile(S+'.bin','<f4').reshape(-1,3,3); R=.02; X0,Z0=-6,-12.5; grid=np.zeros((int(13.5/R),int(12/R)),bool); i=0; import cv2
NO=('Out_','Chunk','Garden','Floor','Runner','Rug','Carpet','Mat','Ceiling','Gravel','Porch','StationWagon','Mailbox','Clothes','Cedar','Philips','Toolbox','__','Casserole','Mug_','Front_Door','Spare_Door','Back_Hall_Door','ScreenDoor','Door_Glass','Dishtowel','Hung')
m=np.zeros(grid.shape,np.uint8)
for j in J:
    n=j['tris']; T=P[i:i+n]; i+=n; nm=j['name'].split('/')[-1]
    if nm.startswith(NO) or any(k in nm for k in NO): continue
    T=T[(T[:,:,1].max(1)>.06)&(T[:,:,1].min(1)<1.55)]
    for t in T: cv2.fillConvexPoly(m,np.round(np.stack([(t[:,0]-X0)/R,(t[:,2]-Z0)/R],1)).astype(np.int32),255); cv2.polylines(m,[np.round(np.stack([(t[:,0]-X0)/R,(t[:,2]-Z0)/R],1)).astype(np.int32)],True,255)
far=cv2.distanceTransform(255-m,cv2.DIST_L2,5)*R
def clear(p):
    if p[2]>-.1 : return 9
    a,b=int((p[2]-Z0)/R),int((p[0]-X0)/R); return far[a,b] if 0<=a<far.shape[0] and 0<=b<far.shape[1] else 9
bad=0
for key,L in [('open',D['open']['shots'])]+sorted(D['beats'].items(),key=lambda kv:int(kv[0])):
    for q in L:
        W={}; T=q.get('t',q.get('over',6)); C=sorted([c for c in q['cues'] if 'who' in c],key=lambda c:c.get('at_s',0)); st={}
        for t in np.arange(0,T+.001,.1):
            while C and C[0].get('at_s',0)<=t+1e-6:
                c=C.pop(0); w=c['who']
                if c.get('here') is False: st.pop(w,None); continue
                s=st.setdefault(w,dict(p=np.array([0,0,30.]),go=None,sit=False))
                if 'at' in c: s['p']=np.array(c['at'],float); s['go']=None
                if 'do' in c: s['sit']=c['do']=='sit'; s['go']=c if c['do']=='walk' else None
            for w,s in st.items():
                g=s['go']
                if g and 'to' in g:
                    to=np.array(g['to'],float); d=to-s['p']; d[1]=0; n=np.linalg.norm(d); v=g.get('speed',1.)*.1
                    if n<=v: s['p']=np.array([to[0],to[1],to[2]]); s['go']=dict(g['then']) if g.get('then') else None
                    else: s['p']=s['p']+d/n*v; s['p'][1]=to[1]
            K=[w for w in st if st[w]['p'][2]<25]
            for a in range(len(K)):
                A=st[K[a]]
                if not A['sit']:
                    c=clear(A['p'])
                    if c<.155: W.setdefault((K[a],'things'),[round(float(t),1),9,None]); e=W[(K[a],'things')]; e[1],e[2]=min((e[1],e[2] or [0]),(round(float(c),2),A['p'].round(2).tolist()),key=lambda u:u[0])
                for b in range(a+1,len(K)):
                    B=st[K[b]]
                    if A['sit'] or B['sit']: continue
                    d=np.linalg.norm((A['p']-B['p'])[[0,2]])
                    if d<.42: W.setdefault((K[a],K[b]),[round(float(t),1),9,None]); e=W[(K[a],K[b])]; e[1]=min(e[1],round(float(d),2))
        for k,v in W.items(): bad+=1; print(key,q['id'],k,v)
print('ways:',bad,'to look at')
