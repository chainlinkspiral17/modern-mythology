"""graciela.py: her bed made up, as things (draft 1, 2026-12-30), from Andy's paintings v003, v006: two pillows with her roses on them, the sheet drawn over the mattress."""
import numpy as np; import sheet_graciela
from kit import Kit,lin,rot,loft
k=Kit(9); up=lambda *a: np.array(a,float); L=lin('ddd2c2')/.55; X=np.pi/2
k.place(np.zeros(3)); a=np.linspace(0,2*np.pi,72,endpoint=False); c,s_=np.cos(a),np.sin(a); se=(np.abs(c)**9+np.abs(s_)**9)**(-1/9); q=[]
for z in np.linspace(-4.262,-3.66,16): f=1+.004*np.sin(a*17+z*9)+.003*np.sin(a*31-z*14); q.append(np.c_[.035+c*se*.803*f,.467+s_*se*.2175*f,np.full(72,z)])
loft(k,q,'percale',L*.62,(6,1)); k.mark('sheet')
for x,z,y,tn,tl in ((-.37,-3.985,.785,.05,.30),(.345,-3.975,.79,-.07,.34)): k.place([x,y,z],rot(-X,0,0)@rot(0,0,tn)@rot(tl,0,0)); k.pillow(.70,.47,.20,'roses',L*1.05,n=30)
k.mark('pillows'); k.save('graciela.solid.npz')
