"""jolt.py DUMPS: where a hand or an elbow changes pace too suddenly to be a person's (m/s2, at the dump's pace)"""
import json,sys,numpy as np
for fn in sys.argv[1:]:
    R={}
    for l in open(fn):
        d=json.loads(l)
        if 'mesh' in d: continue
        r=R.setdefault(d['move'],[]); b=d['bones']; r.append([d['t']]+[b[k][i] for k in('hand_l','hand_r','fore_l','fore_r','fi_index2_r','fi_index2_l','head') for i in(3,7,11)])
    for m,r in sorted(R.items()):
        r=np.array(r); t=r[:,0]; P=r[:,1:].reshape(len(r),-1,3); dt=np.diff(t)[:,None,None]; v=np.diff(P,axis=0)/dt; a=np.linalg.norm(np.diff(v,axis=0)/(.5*(dt[1:]+dt[:-1])),axis=2); sp=np.linalg.norm(v,axis=2)
        for j,n in enumerate(('hand_l','hand_r','elbow_l','elbow_r','index_r','index_l','head')):
            i=a[:,j].argmax(); out=[]; aa=a[:,j].copy()
            for _ in range(3):
                i=aa.argmax(); out.append('%.0f@%.2f'%(aa[i],t[i+1])); aa[max(0,i-5):i+6]=0
            print('move %d %-8s top speed %.2f m/s@%.2f  hardest %s'%(m,n,sp[:,j].max(),t[sp[:,j].argmax()],' '.join(out)))
