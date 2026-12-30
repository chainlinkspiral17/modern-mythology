"""pit.py: what is close to the camera on Ben's desk, as things (draft 1, 2026-12-30): his keyboard, key by key."""
import numpy as np; from sheet_pit import keys
from kit import Kit,lin,rot
from sheet import CELL
k=Kit(2); r=k.r; K=lin('3a3836')/.5; x0,x1,z0,z1=-.2285,.2035,-.0725,.0725; k.place([-.004,0,-4.2545],rot(0,.058,0)); k.box([x0-.004,.925,z0-.004],[x1+.004,.9515,z1+.004],'cloth',K*.8,.03,.4)
u=(x1-x0)/15; v=(z1-z0)/6; X0,Y0,X1,Y1=CELL['keys']; G=lin('8a8680')/.075
for n,x,j,w in keys():
    a,b=x0+x*u+.0011,x0+(x+w)*u-.0011; c,d=z0+j*v+.0011,z0+(j+1)*v-.0011; e=.0030; t=.9515+.0062+r.uniform(-.0003,.0003); top=np.array([[a+e,t,d-e],[b-e,t,d-e],[b-e,t,c+e*.6],[a+e,t,c+e*.6]]); bot=np.array([[a,.9515,d],[b,.9515,d],[b,.9515,c],[a,.9515,c]]); ux=lambda q: X0+(X1-X0)*(q-x0)/(x1-x0); uz=lambda q: Y0+(Y1-Y0)*(q-z0)/(z1-z0)
    m=5; s=np.linspace(0,1,m); P=np.array([top[3]*(1-p)*(1-q)+top[2]*p*(1-q)+top[1]*p*q+top[0]*(1-p)*q-[0,.0011*(1-(2*p-1)**2)*.8,0] for q in s for p in s]); Nn=np.array([[-(2*p-1)*-.18,1,0] for q in s for p in s]); i=np.arange(m*m).reshape(m,m); A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); k.add(P,Nn,[[ux(q[0]),uz(q[2])] for q in P],np.r_[np.c_[A,B,C],np.c_[A,C,D]],(.8,.8,.8))
    for f in range(4): g=(f+1)%4; Q=np.array([bot[f],bot[g],top[g],top[f]]); nn=np.cross(Q[1]-Q[0],Q[3]-Q[0]); nn/=np.linalg.norm(nn); nn*=np.sign(nn@(Q.mean(0)-[(a+b)/2,Q[:,1].mean(),(c+d)/2])); xa,ya,xb,yb=CELL['cloth']; k.add(Q,np.array([nn,nn,nn+[0,.7,0],nn+[0,.7,0]]),[[xa+.02,ya+.02],[xa+.03,ya+.02],[xa+.03,ya+.024],[xa+.02,ya+.024]],[[0,1,2],[0,2,3]],K*1.0)
k.mark('keyboard'); k.save('pit.solid.npz')
