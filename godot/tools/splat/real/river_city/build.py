"""build.py (river_city): the river and the city over it, outside D'Ambrosio's and Dante's windows, built: quays with their lamps, streets of houses, warehouses, a few towers, trees, and the long
bridge of Andy's paintings with cars on it (draft 1, 2027-01-02). Far things only: 110 m and more from the boat. What stands nearer is for the place that is filmed out of doors.
Measures: D'Ambrosio's own (tools/splat/dambrosios): x east, z south, floor 0, the river LEVEL under it; his windows look to -x.
  python3 build.py OUT.real.bin"""
import sys,os
LEVEL=-6.4; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'far.py')).read())
# ---- the shores: his windows look west over the river; the hall's look east, to the other bank
west=[(-130,-700),(-196,-470),(-256,-250),(-282,-90),(-286,70),(-272,240),(-230,420),(-170,640)]; at,inn,top=bank(west,1,1.,5,gaps=((740,776),)); LW=np.linalg.norm(np.diff(np.array(west),axis=0),axis=1).sum(); drive(at,inn,top,LW,7.,2,1); drive(at,inn,top,LW,11.,2,-1)
east=[(300,-520),(190,-330),(140,-170),(128,-40),(134,110),(160,260),(230,460)]; at2,in2,top2=bank(east,-1,1.05,4); LE=np.linalg.norm(np.diff(np.array(east),axis=0),axis=1).sum(); drive(at2,in2,top2,LE,7.,2,1); drive(at2,in2,top2,LE,11.,2,-1)
bridge((-304,64),(150,-500))
for x,z,w,h,d,li,sp in ((lambda x,z,*r:(x*1.28 if x<-240 else x,z*1.2,*r))(*q) for q in ((-300,-12,17,44,17,True,True),(-345,96,15,37,14,True,False),(-330,-120,20,52,18,True,False),(-370,-60,14,41,14,False,False),(-395,30,22,60,20,True,False),(-310,170,16,33,15,False,False),(-420,140,18,50,17,True,False),(-300,-230,18,40,16,True,False),(-360,-210,15,58,15,False,True),(-250,-330,20,46,18,True,False),(-440,-20,16,48,16,True,False),(-350,250,20,44,18,True,False),
 (230,-60,18,42,17,True,True),(260,40,15,36,15,False,False),(300,-130,20,56,18,True,False),(250,140,17,40,16,True,False),(330,10,16,50,16,True,False),(290,-260,18,46,18,True,False),(-40,-640,24,62,22,True,False),(60,-620,18,48,18,True,True),(-90,-600,20,42,18,True,False),(130,-580,20,54,18,True,False))): tower(x,LEVEL+4,z,R.uniform(-.4,.4),w,h,d,li,sp)
for x,z in ((-366,40),(-340,-170),(240,-190)): stack_(x,LEVEL+4,z,R.uniform(40,50))
far=[(-420,-700),(-180,-690),(40,-680),(260,-690),(520,-700)]; bank(far,-1,1.2,3,trees=.4)
if __name__=='__main__': save('v5_river_city',sys.argv[1],[.02,.16],dict(night=1.,haze=[.026,.023,.030,.0016],exposure=.85))
