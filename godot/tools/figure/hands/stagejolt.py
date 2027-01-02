"""stagejolt.py DIR..: hands and elbows that change pace more suddenly than a person's do, or go faster, in a staged scene (from st.py --moves). m/s and m/s2"""
from where import *
import json,sys,glob,numpy as np
def rows(f):
    R={}
    for l in open(f):
        r=json.loads(l)
        for p in r[2:]:
          if p[0]!='#': R.setdefault((r[0],p[0]),[]).append([r[1]]+p[2:])
    return R
def smooth(v,n=3): return v
def main(d,show=12):
    for act in sorted({f.split('_')[-2] for f in glob.glob(d+'/moves_*.jsonl')}):
        f='act '+act; idx=dict((int(l.split()[0]),l.split(' ',1)[1].strip()) for l in open(d+'/index_%s.txt'%act)); out=[]; A=[];S=[]; R={}
        for g in sorted(glob.glob(d+'/moves_%s_*.jsonl'%act)): R.update(rows(g))
        for (i,who),r in R.items():
            r=np.array(r)
            if len(r)<12: continue
            P=r[:,1:].reshape(len(r),-1,3); dt=np.median(np.diff(r[:,0])); v=np.diff(P,axis=0)/dt; a=np.linalg.norm(np.diff(v,axis=0)/dt,axis=2); sp=np.linalg.norm(v,axis=2); k=6       # the first moments are somebody being put there
            for j,n in((7,'hand_l'),(8,'hand_r'),(5,'elbow_l'),(6,'elbow_r'),(2,'head'),(0,'hips')):
                t=a[k:,j].argmax()+k; A.append(a[k:,j].max()); S.append(sp[k:,j].max()); out.append((a[t,j],i,who,n,r[t+1,0],sp[k:,j].max()))
        A=np.array(A);S=np.array(S); print('%s: %d tracks, over 15 m/s2: %d, over 1.5 m/s: %d, middle %.1f'%(f.split('/')[-1],len(A),(A>15).sum(),(S>1.5).sum(),np.median(A)))
        for x in sorted(out,reverse=True)[:show]: print('   %.0f m/s2 shot %d (%s) %s %s at %.2f s, top %.2f m/s'%(x[0],x[1],idx.get(x[1],''),x[2],x[3],x[4],x[5]))
if __name__=='__main__':
    for d in sys.argv[1:]: main(d)
