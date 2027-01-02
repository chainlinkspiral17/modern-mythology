"""python turnhands.py STAGE [--write]: hands with "world" whose directions were written the room's way, turned into their owner's (a hand that would point forward in the room's reading and doesn't in the body's)"""
from where import *
import json,sys,math
R=GODOT+'/resources/stages/'; s=sys.argv[1]; f=R+s+'.json'; raw=open(f).read(); d=json.loads(raw)
fmt=[dict(indent=i,ensure_ascii=e,separators=sp) for i in(None,0,1,2,'\t') for e in(True,False) for sp in(None,(',',':'),(', ',': '))]; how=next((k for k in fmt if json.dumps(d,**k).strip()==raw.strip()),None); print(s,'written like',how)
n=0; SKIP=tuple(a[7:] for a in sys.argv if a.startswith('--skip='))
def turn(v,y): x,z=v[0],v[2]; return [round(x*math.cos(y)-z*math.sin(y),4),v[1],round(x*math.sin(y)+z*math.cos(y),4)]
def fix(c,yaw,tag):
    global n
    if yaw is None: 
        for h in 'lr':
            if isinstance(c.get(h),dict) and c[h].get('world') and 'fingers' in c[h]: print('  yaw unknown',tag,c.get('who'),h,c[h]['fingers'])
        return
    for h in 'lr':
        o=c.get(h)
        if isinstance(o,dict) and o.get('world') and 'fingers' in o and 'puts' not in o:      # what is put somewhere by a spot of its own was staged for these hands
            if SKIP and tag.startswith(SKIP): continue
            v=o['fingers']; L=math.sqrt(sum(a*a for a in v)); room=(v[0]*math.sin(yaw)+v[2]*math.cos(yaw))/L; body=v[2]/L
            if room>body+.25 and body<.85:
                for k in('fingers','palm','elbow'):
                    if k in o: o[k]=turn(o[k],yaw)
                if o.get('pose')=='glass' and abs(o['palm'][0])>.5 and o['palm'][0]*(1 if h=='r' else -1)<0: o['palm']=[-o['palm'][0],o['palm'][1],-o['palm'][2]]      # a hand takes a glass from its own side, or the glass hangs upside down
                n+=1; print('  turned',tag,c.get('who'),h,'yaw %.2f'%yaw,v,'->',o['fingers'],o.get('palm'),o.get('elbow'))
def shots(L,tag):
    for i,s_ in enumerate(L):
        for c in s_.get('cues',[]):
            w=c.get('who')
            if w and isinstance(c.get('yaw'),(int,float)): yaw[w]=c['yaw']
            q=c
            while isinstance(q,dict): fix(q,yaw.get(w) if not isinstance(q.get('yaw'),(int,float)) else q['yaw'],'%s.%d'%(tag,i)); q=q.get('then')
yaw={}
for a in d.get('acts',[d]):
    if 'open' in a: yaw={}; shots(a['open'].get('shots',[]),'open')
    for b in sorted(a.get('beats',{}),key=lambda x:int(''.join(q for q in x if q.isdigit()) or 0)): shots(a['beats'][b],b)
if 'shots' in d: shots(d['shots'],'shots')
print(n,'turned')
if '--write' in sys.argv and how: open(f,'w').write(json.dumps(d,**how)+('\n' if raw.endswith('\n') else ''))
