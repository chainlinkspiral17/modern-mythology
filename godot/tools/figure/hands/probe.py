"""probe.py NAME: an arm's colours (Lab) and thickness every 2 cm from the elbow (t, in m), for a new line in WHO"""
from where import *
import sys; from fit import *
b=Body(WORK+'/src/%s_live.glb'%sys.argv[1]); L=lab(b.col); print('tall',round(b.tall,3)); g=b.g
for s in('_l','_r'):
    m=measure(b,s); t=m['t']; A=basis(m['d'],s); rel=b.P-m['e']; r=np.hypot(rel@A[:,0],rel@A[:,2]); print(s,'forearm',round(m['L'],3),'shoulder',(g.at[g.id['arm'+s]]/b.tall*1.9).round(3),'elbow',(m['e']/b.tall*1.9).round(3))
    for a in np.arange(-.22,.34,.03):
        k=m['on']&(t>a)&(t<a+.03)
        if k.sum()>9: q=np.percentile(r[k],90); o=k&(r>.6*q); print('  %.2f'%a,int(k.sum()),'r %.3f'%q,np.median(L[o],0).round(0),'spread',L[o].std(0).round(0))
