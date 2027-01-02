"""guests.py [--write]: more people at the tables of D'Ambrosio's in chapters 3 and 4, in every shot where the room is full"""
from where import *
import json,sys,numpy as np
R=GODOT+'/resources/stages/'
E=dict(at=[.15,.8,.36],fingers=[-.45,-.05,1],palm=[0,-1,0],pose='easy',curl=.22)
L=lambda **k:{**E,**k}; Rr=lambda **k:{**E,'at':[-.15,.8,.36],'fingers':[.45,-.05,1],**k}
# who, where, way, seat, what there is to look at (each in turn)
G=dict(
 violet=dict(at=[-13.88,0,4.22],yaw=1.5708,seat=.48,looks=[[-12.47,1.2,4.22],[-13.2,.8,4.2],[-12.47,1.22,4.22],[-11.6,1.2,1.8]]),
 tan=dict(at=[-12.47,0,4.22],yaw=-1.5708,seat=.48,looks=[[-13.88,1.17,4.22],[-13.88,1.2,4.22],[-13.2,.8,4.2],[-14.6,1.3,2.6]]),
 wine=dict(at=[-13.44,0,5.28],yaw=-1.5708,seat=.48,looks=[[-14.1,.8,5.3],[-14.9,1.4,4.2],[-14.1,.8,5.3],[-13.2,1.3,3.0]]),
 rose=dict(at=[-10.66,0,5.34],yaw=1.5708,seat=.48,looks=[[-9.95,.8,5.34],[-11.3,1.2,4.0],[-9.9,.8,5.3],[-9.2,1.4,4.6]]))
def near(s,at):
    """does somebody at `at` stand in the camera's way"""
    h=np.array([at[0],1.05,at[2]]); bad=9.
    for c,l in((s.get('from'),s.get('look')),(s.get('to') or s.get('from'),s.get('look_to') or s.get('look'))):
        if not c or not isinstance(l,list): continue
        c,l=np.array(c,float),np.array(l,float); v=l-c; n=np.linalg.norm(v); u=v/max(n,1e-6); t=np.clip((h-c)@u,0,n*.8)
        for y in(.7,1.,1.25):
            p=np.array([at[0],y,at[2]]); t=np.clip((p-c)@u,0,n*.8); bad=min(bad,np.linalg.norm(p-c-u*t))
    return bad
if __name__=='__main__':
    for f in('vol5_ch3_empress','vol5_ch4_emperor'):
        d=json.load(open(R+f+'.json')); n=0; out={w:[] for w in G}; shots=[('open',s) for s in d['open'].get('shots',[])]+[(k,s) for k,v in d['beats'].items() for s in(v if isinstance(v,list) else v.get('shots',[v]))]
        for b,(k,s) in enumerate(shots):
            C=s.get('cues',[]); j=[i for i,c in enumerate(C) if c.get('who')=='karras' and c.get('do')=='sit' and c.get('at',[0])[0]==-11.96]
            if not j: continue
            busy={tuple(np.round(c['at'],1)) for c in C if c.get('at') and c.get('who') not in G}
            C=[c for c in C if c.get('who') not in G]; new=[]; n+=1
            for w,g in G.items():
                q=near(s,g['at']); ok=q>.34
                if not ok: out[w].append((k,round(float(q),2))); new.append(dict(who=w,here=False,at_s=0)); continue
                o=(b*7+len(w)*3)%4; lk=g['looks']; base=dict(who=w,do='sit',at=g['at'],yaw=g['yaw'],seat=g['seat'],here=True,now=True,at_s=0,look=lk[o],l=L(),r=Rr()); new.append(base)
                for t,i in((2.1+.37*((b*5+len(w))%7),1),(5.6+.41*((b*3+len(w))%7),2),(9.2+.3*((b+len(w))%5),3)): new.append(dict(who=w,look=lk[(o+i)%4],at_s=round(t,2)))
            i=[i for i,c in enumerate(C) if c.get('who')=='karras'][0]; s['cues']=C[:i]+new+C[i:]
        print(f,n,'shots;',{w:(len(v),v[:12]) for w,v in out.items()})
        if '--write' in sys.argv: open(R+f+'.json','w').write(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
