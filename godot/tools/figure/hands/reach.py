"""reach.py [STAGE..]: hands sent farther from their shoulder than an arm is long: the whole person leans after them"""
from where import *
import sys,json,glob,os,math; R=os.environ.get('GAME',GODOT+''); sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
for f in sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(R+'/resources/stages/vol*.json')):
    for act,spec,sh in sp.acts(R,f):
        at={}; last=None
        for i,(n,x) in enumerate(sh):
            for q in x.get('cues',[]):
                w=q.get('who')
                if not w: continue
                s=at.setdefault(w,{'at':[0,0,0],'yaw':0,'seat':None})
                for k in('at','yaw'):
                    if isinstance(q.get(k),(list,int,float)): s[k]=q[k]
                if 'do' in q: s['seat']=q.get('seat') if 'sit' in str(q['do']) else None
                if q.get('to'): continue
                for h in 'lr':
                    o=q.get(h)
                    if not isinstance(o,dict) or not isinstance(o.get('at'),list) or o.get('puts'): continue
                    v=list(o['at'])
                    if o.get('world'):
                        d=[v[0]-s['at'][0],v[1]-s['at'][1],v[2]-s['at'][2]]; c,si=math.cos(s['yaw']),math.sin(s['yaw']); v=[c*d[0]-si*d[2],d[1],si*d[0]+c*d[2]]
                    sy=1.43 if s['seat'] is None else s['seat']+.52; sx=.17*(1 if h=='l' else -1); r=math.dist(v,[sx,sy,0])
                    key=(w,h,tuple(o['at']))
                    if r>.78 and key!=last: last=key; print('%-26s %s %-4s %-22s %-9s %s %.2f m'%(f,act,n,x['id'],w,h,r))
