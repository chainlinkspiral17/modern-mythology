"""hands.py POSES.jl OUT.md: every hand that does something in chapter 6, when, and what of the house or which thing is nearest to its palm then"""
import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import json,sys,numpy as np,collections
G=ROOT; D=json.load(open(G+'/resources/stages/vol5_ch6_lovers.json')); S=G+'/assets/concept/scenes/angles/v5_roberts_kitchen/shape'; J=json.load(open(S+'.json')); P=np.fromfile(S+'.bin','<f4').reshape(-1,3,3); nm=np.repeat([j['name'].split('/')[-1] for j in J],[j['tris'] for j in J]); lo,hi=P.min(1),P.max(1)
R=collections.defaultdict(list)
for l in open(sys.argv[1]): r=json.loads(l); R[r['node'],r['shot']].append(r)
def dist(p):
    q=np.where(((lo<p+.25)&(hi>p-.25)).all(1))[0]
    if not len(q): return ('nothing',9)
    a,b,c=P[q,0],P[q,1],P[q,2]; u=np.linspace(0,1,9); best=np.full(len(q),9.)
    for i in u:
        for j in u[u<=1-i+1e-9]: best=np.minimum(best,np.linalg.norm(a+i*(b-a)+j*(c-a)-p,axis=1))
    k=best.argmin(); return (nm[q[k]],best[k])
rows=[]
for n,L in [('open',D['open']['shots'])]+sorted(D['beats'].items(),key=lambda kv:int(kv[0])):
    for s in L:
        w=R.get((n,s['id']),[]); ev=collections.OrderedDict()
        for c in s['cues']:
            if 'who' not in c: continue
            for h in 'lr':
                a=c.get(h)
                if isinstance(a,dict) and a.get('pose','easy')!='easy': ev[(c['who'],h,a['pose'],c.get('at_s',0))]=a
        for (who,h,pose,t),a in ev.items():
            t1=t+a.get('takes',.6)+.15; x=[r for r in w if who in r['who'] and r['t']>=t1] or [r for r in w if who in r['who']][-1:]
            if not x: rows.append((n,s['id'],who,h,pose,t,'?','?')); continue
            b=x[0]['who'][who]; M=np.array(b['_at'][:9]).reshape(3,3); o=np.array(b['_at'][9:]); f=[np.array(b[k+h][:3]) for k in ('hand_','fi_index1_','fi_pinky1_') if k+h in b]; p=np.mean(f,0)@M+o
            pr=[(k,min(np.linalg.norm(np.array(v[:3])-p) for v in z)) for k,z in x[0]['props'].items() if z]; pr=sorted([q for q in pr if q[1]<.22],key=lambda q:q[1])[:2]; d=dist(p)
            rows.append((n,s['id'],who,h,pose,t,', '.join('%s %.0f cm'%(k,v*100) for k,v in pr),'%s %.0f cm'%(d[0],d[1]*100) if d[1]<.15 else ''))
json.dump(rows,open('/tmp/hands.json','w')); print(len(rows)); last=None
for r in rows:
    k=r[2:5]+r[6:]
    if k!=last: print(*r,sep=' | ')
    last=k
