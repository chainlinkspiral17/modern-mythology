"""python spat.py STAGE..: Ben's spatula at the grill: its blade goes where the patty is, flat, its handle back toward him; turned over when he flips"""
from where import *
import sys,json,math,numpy as np
G=GODOT+'/resources/'; Ao=np.array(json.load(open(G+'figures/hands.json'))['holds']['spatula']['axes'],float).T; unit=lambda v:np.array(v,float)/np.linalg.norm(v)
H=[(1.0,1.0),(1.07,1.022),(1.085,1.03),(1.12,1.075),(1.17,1.125),(1.22,1.175),(1.4,1.35)]
def turn(v,y): c,s=math.cos(y),math.sin(y); return np.array([c*v[0]+s*v[2],v[1],-s*v[0]+c*v[2]])
def cue(r,yaw):
    a=r['at']; flip=r['palm'][1]>.5; z=unit([-.10,-.34,-.93]); y=np.array([0,1.,0]); y=unit(y-z*(y@z))
    if flip: t=math.radians(-118); y=y*math.cos(t)+np.cross(z,y)*math.sin(t)
    B=np.stack([np.cross(y,z),y,z],1); R=B@Ao.T; r.update(at=[round(a[0]-.06,3),round(float(np.interp(a[1],*zip(*H))),3),round(-10.42+(a[2]+10.1)*.8,3)],fingers=[round(float(v),3) for v in turn(R[:,1],-yaw)],palm=[round(float(v),3) for v in turn(R[:,2],-yaw)],elbow=[-.8,-.7,-.3],puts=['spatula',[0,-.024,.290]])
for s in sys.argv[1:]:
    f=G+'stages/%s.json'%s; raw=open(f).read(); d=json.loads(raw); n=0
    how=next(k for k in [dict(indent=i,ensure_ascii=e,separators=q) for i in(None,0,1,2,'\t') for e in(True,False) for q in(None,(',',':'),(', ',': '))] if json.dumps(d,**k).strip()==raw.strip())
    def go(o):
        global n
        if isinstance(o,dict):
            if o.get('who')=='ben' and isinstance(o.get('r'),dict) and o['r'].get('pose')=='fist' and o['r'].get('world') and 'puts' not in o['r'] and o['r']['at'][2]<-9.9: cue(o['r'],o['yaw']); n+=1
            for v in o.values(): go(v)
        elif isinstance(o,list): [go(v) for v in o]
    go(d); print(s,n); open(f,'w').write(json.dumps(d,**how)+('\n' if raw.endswith('\n') else ''))
