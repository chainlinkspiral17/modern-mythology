"""trk.py DIR ACT SHOT WHO BONE T: a joint's place and pace around a moment"""
from where import *
import json,sys,glob,numpy as np
d,act,sh,who,b,t=sys.argv[1:]; j=["hips","chest","head","arm_l","arm_r","fore_l","fore_r","hand_l","hand_r"].index(b); R=[]
for f in sorted(glob.glob('%s/moves_%s_*.jsonl'%(d,act))):
    for l in open(f):
        r=json.loads(l)
        if r[0]==int(sh):
            for p in r[2:]:
                if p[0]==who: R.append([r[1]]+p[2+3*j:5+3*j])
R=np.array(R); v=np.linalg.norm(np.diff(R[:,1:],axis=0),axis=1)*30
for i in range(len(v)):
    if abs(R[i,0]-float(t))<.3: print(R[i].round(3),'%.2f'%v[i])
