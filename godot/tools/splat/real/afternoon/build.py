"""build.py (Meadowlark Circle, late on a dry afternoon): the street's own build.py runs as it is, under a high sun from the west. Where a room of its own stands in a
house's place, the set file says which part of the street is not there ("cut", RealPlace.gd). Bring leaf.npz, wood.npz, light_sky.npz, light_lamp.npz and covered.npy over
from the street's own folder (the corners are the same ones, in number and order); then bake.py sun, bake.py bounce with SUN and SUNLIGHT as below, and pack.py."""
import os,sys
STREET=True; _R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1,_R); _s=open(os.path.join(_R,'build.py')).read(); __file__=os.path.join(_R,'build.py')
exec(compile(_s[:_s.index("if __name__=='__main__'")],'street','exec'),globals())
LAWN=np.array([1.35,1.45,1.0])
SUN=dict(way=[-.62,.58,.53],light=[1.,.90,.74],strength=4.2)
AIR=dict(haze=[.52,.63,.78,.0011],wet=0.,bright=[0.,.45,.35],calmer=.38,dawn=2.3,lamps=0.,exposure=1.15)
def lawn_tones(n,R=np.random.default_rng(18)):          # blades of a mown summer lawn, round one tone: nothing of a painting is read for it
    q=np.array([.072,.118,.030])*np.exp(R.normal(0,.16,(n,1)))*np.exp(R.normal(0,.09,(n,3))); return q/np.median(q@np.array([.3,.6,.1]))
if __name__=='__main__': solids()
