"""python table.py: knife-and-fork manners for the Millers' kitchen (vol6_ch2_gas_go_lot): a fork and a wooden spoon are held like a pen, their tips where the food is; a full plate is carried level"""
from where import *
import sys,json,math,numpy as np
G=GODOT+'/resources/'; O=json.load(open(G+'figures/hands.json'))['holds']; unit=lambda v:np.array(v,float)/np.linalg.norm(v)
f=WORK+'/things/holds.json'; B_=json.load(open(f)); R=json.load(open(G+'figures/real_hands.json')); H=B_['pen']; A=np.array(H['axes']); z=-A[1]; y=np.array([0,.7,-.7]); y=unit(y-z*(y@z)); x=np.cross(y,z); P=np.array(H['pos'])-A[1]*.035
B_['fork']=dict(H,pos=[round(float(v),4) for v in P-z*.03],axes=[[round(float(v),4) for v in a] for a in(x,y,z)]); json.dump(B_,open(f,'w'),indent=0); An=np.stack([x,y,z],1); print(B_['fork']['pos'])
def turn(v,y): c,s=math.cos(y),math.sin(y); return np.array([c*v[0]+s*v[2],v[1],-s*v[0]+c*v[2]])
def frame(dz,up=(0,1,0)): z=unit(dz); y=np.array(up,float); y=unit(y-z*(y@z)); return np.stack([np.cross(y,z),y,z],1)
def rolled(dz,want,most=70):
    def R_(t): a=math.radians(t); B=frame(dz); return np.stack([B[:,0]*math.cos(a)+B[:,1]*math.sin(a),B[:,1]*math.cos(a)-B[:,0]*math.sin(a),B[:,2]],1)
    return max((R_(t) for t in range(-most,most+1,2)),key=lambda B:(B@An.T)[:,1]@unit(want))
PLATE=rolled((.30,-.74,.60),(.5,-.05,.85)); PAN=rolled((.15,-.85,.5),(.45,-.15,.85)); MOUTH=rolled((.75,.12,-.62),(.35,.85,.1),40); LIES=rolled((.10,-.16,.98),(.3,-.1,.95),60); READY=rolled((.45,.45,.75),(.3,.3,.9),60)
def dirs(thing,B):
    Q=B@np.array(O[thing]['axes'],float); return [round(float(v),3) for v in Q[:,1]],[round(float(v),3) for v in Q[:,2]]
for n,d in(('plate',PLATE),('mouth',MOUTH),('pan',PAN),('lies',LIES),('ready',READY)): Rn=d@An.T; print(n,'hand: fingers',Rn[:,1].round(2),'palm',Rn[:,2].round(2))
if '--write' not in sys.argv: sys.exit()
p=G+'stages/vol6_ch2_gas_go_lot.json'; raw=open(p).read(); d=json.loads(raw); how=next(k for k in [dict(indent=i,ensure_ascii=e,separators=q) for i in(None,0,1,2,'\t') for e in(True,False) for q in(None,(',',':'),(', ',': '))] if json.dumps(d,**k).strip()==raw.strip()); n=0
def go(o):
    global n
    if isinstance(o,dict):
        r=o.get('r'); w=o.get('who')
        if isinstance(r,dict) and r.get('pose')=='pen' and 'puts' not in r and w in('mom','sam','chief'):
            n+=1; e=r.pop('elbow',None); tip=[0,.005,.135]
            if 'lips' in r: fi,pa=dirs('fork',MOUTH); r.update(lips=[-.004,-.004,.008],fingers=fi,palm=pa,puts=['fork',tip],elbow=[-.8,-.9,.3])
            elif w=='mom':
                if r.get('world'): fi,pa=dirs('fork',PAN); a=r['at']; r.update(at=[round(-2.1+(a[0]+2.078)*1.3,3),1.02,round(-6.43+(a[2]+6.26)*1.3,3)],fingers=fi,palm=pa,puts=['fork',[0,0,.20]],elbow=[-.8,-.7,-.3])
                else: fi,pa=dirs('fork',READY); r.update(fingers=fi,palm=pa)
            else:
                lies=w=='chief' and o.get('at_s')==1.7; fi,pa=dirs('fork',LIES if lies else PLATE); t=(2.5,.778,-3.185) if lies else (2.055,.797,-3.40) if w=='sam' else (2.635,.797,-3.06); r.update(at=list(t),world=True,fingers=fi,palm=pa,puts=['fork',tip],elbow=[-.8,-.8,-.2])
        if o.get('prop')=='dinner_plate' and (o.get('held') or {}).get('along'): o['held']={'by':'sam','side':'r','as':'plate'}; n+=100
        for v in o.values(): go(v)
    elif isinstance(o,list): [go(v) for v in o]
go(d); print(n)
fi,pa=dirs('plate',np.eye(3))
for a in d.get('acts',[d]):
    for b,L in a['beats'].items():
        for s in L:
            if s['id']=='she_gets_the_plate':
                for c in s['cues']:
                    if c.get('who')=='sam' and c['at_s']>=1.1: c['r']={'at':[-.02,1.02,.40],'fingers':fi,'palm':pa,'pose':'plate','puts':['plate',[0,0,0]]}; c['l']={'at':[.15,1.0,.37],'fingers':[-.5,-.05,.86],'palm':[-.2,.96,.1],'pose':'palm'}; print(c['at_s'])
open(p,'w').write(json.dumps(d,**how)+('\n' if raw.endswith('\n') else ''))
