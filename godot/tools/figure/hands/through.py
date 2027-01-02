"""through.py DIR..: who stands in, or walks through, whom (from StageMoves' tracks: hips chest head arm_l arm_r fore_l fore_r hand_l hand_r). Trunks are upright ovals: shoulder line with 11 cm round it, hips with 15"""
from where import *
import json,sys,glob,collections,numpy as np
def seg(a,b,c,d):      # shortest way between two lines on the floor
    best=9
    for p,q,r in((a,c,d),(b,c,d),(c,a,b),(d,a,b)):
        v=r-q; t=np.clip(np.dot(p-q,v)/max(np.dot(v,v),1e-9),0,1); best=min(best,np.linalg.norm(p-q-t*v))
    cr=lambda u,w:u[0]*w[1]-u[1]*w[0]
    if cr(b-a,c-a)*cr(b-a,d-a)<0 and cr(d-c,a-c)*cr(d-c,b-c)<0: best=0
    return best
for D in sys.argv[1:]:
    for idx in sorted(glob.glob(D+'/index_*.txt')):
        act=idx.split('index_')[1][:-4]; name={int(l.split()[0]):' '.join(l.split()[1:3]) for l in open(idx)}; W=collections.defaultdict(list)
        for f in glob.glob('%s/moves_%s_*.jsonl'%(D,act)):
            for l in open(f):
                r=json.loads(l); P=[(p[0],np.array(p[2:29]).reshape(9,3)) for p in r[2:] if p[0]!='#']
                for i in range(len(P)):
                    for j in range(i):
                        A,B=P[i][1],P[j][1]
                        if np.linalg.norm(A[0,[0,2]]-B[0,[0,2]])>1.1: continue
                        deep=0
                        if abs(A[1,1]-B[1,1])<.5: deep=max(deep,.32-seg(A[3,[0,2]],A[4,[0,2]],B[3,[0,2]],B[4,[0,2]]))
                        if abs(A[0,1]-B[0,1])<.3: deep=max(deep,.40-np.linalg.norm(A[0,[0,2]]-B[0,[0,2]]))
                        if abs(A[2,1]-B[2,1])<.25: deep=max(deep,.28-np.linalg.norm(A[2]-B[2]))
                        for U,V,n in((A,B,P[i][0]),(B,A,P[j][0])):
                            for q in (5,6,7,8):
                                a_,b_=V[0],V[1]; d_=b_-a_; t_=np.clip(np.dot(U[q]-a_,d_)/max(np.dot(d_,d_),1e-9),0,1); g_=np.linalg.norm(U[q]-a_-t_*d_)
                                if g_<.11: W[(r[0],P[j][0],P[i][0]+' ARM of '+n+' %d'%q)].append((.11-g_,r[1]))
                        if deep>.02: W[(r[0],P[j][0],P[i][0])].append((deep,r[1]))
        for (s,a,b),v in sorted(W.items(),key=lambda x:-max(x[1])[0]): m=max(v); print('%s act %s shot %d (%s) %s / %s %.0f cm at %.1f s, %.1f s long'%(D.split('mv_')[-1],act,s,name.get(s,''),a,b,m[0]*100,m[1],len(v)/30))
