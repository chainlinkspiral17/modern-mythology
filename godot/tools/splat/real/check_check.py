"""check_check.py: does check_plan.py catch a house that is off? Each fault is made in a copy of the finished set; the check has to name it."""
import numpy as np,subprocess,build as B,plan as PL
S=dict(np.load('solid.npz')); I,K,P0=S['I'],S['K'],S['P'].copy(); ix=B.N.index
def put(n,sel,mv): P=P0.copy(); q=PL.inn(n,P0.astype(float)); m=sel(q); q[m]+=mv; P[m]=PL.out(n,q[m]); return P,m.sum()
h=lambda n: (I==ix(n))
n='Lot1408'; H=PL.HOMES[n]; g,d=H['drive'],H['door']
tests={'garage door 15 cm to the side':put(n,lambda q: h(n)&(np.abs(q[:,0]-g)<1.62)&(q[:,2]>-.12)&(q[:,2]<.13)&(q[:,1]<2.4)&(q[:,1]>.12)&(K==2),(.15,0,0)),
'drive half a meter to the side':put(n,lambda q: h('Front_Drive_'+n),(.5,0,0)),'no walk to the door':put(n,lambda q: h('Front_Walk_'+n),(0,-1,0)),
'roof 40 cm to the side':put(n,lambda q: h(n)&(np.abs(q[:,0]-d)<1.1)&(q[:,1]>2.52)&(q[:,1]<2.9)&(q[:,2]>-.06)&(q[:,2]<2.2),(.4,0,0)),
'a post before the door':put(n,lambda q: h(n)&(np.abs(q[:,0]-d-.72)<.14)&(np.abs(q[:,2]-1.4)<.14)&(q[:,1]>.2)&(q[:,1]<2.6),(-.6,0,0)),
'car off its garage':put(n,lambda q: h('Home_1408_Car_Body'),(.4,0,0)),'mailbox on the walk':put(n,lambda q: h(n+'_Mailbox'),(-4.65,0,-1.)),'a strip of grass between walk and drive':put(n,lambda q: h('Front_Pour_'+n),(0,-1,0)),'sprinkler head on the walk':put(n,lambda q: h('Sprinkler_Head_1_1_a65_180'),(.8,0,0))}
bad=0
for k,(P,c) in tests.items():
    S['P']=P; np.savez('look/solid.npz',**S); r=subprocess.run(['python3',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'check_plan.py'),'look/solid.npz','look/measured.json'],capture_output=True,text=True); l=[x for x in r.stdout.splitlines() if 'OFF' in x]; ok=r.returncode==1 and len(l)==1 and l[0].startswith(n); bad+=not ok; print('caught' if ok else 'MISSED',k,'(%d corners)'%c,'->',l[0].split('|')[0][12:].strip() if l else r.stderr[-300:])
print('bad' if bad else 'good'); raise SystemExit(bad>0)
