"""day.py: D'Ambrosio's by daylight (Sunday brunch, chapter 5): the same room, build.py's own words, its lamps low and the morning in at the windows; what lies outside them is a place of its own (../real/river_city). Writes ../day/build.py (see ../bungalow/set.sh: day)"""
import os,sys,re; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
s=open(DIN+'/build.py').read(); n=0
def put(a,b,many=False):
    global s,n; assert a in s,a; s=s.replace(a,b) if many else s.replace(a,b,1); n+=1
put("EXPO=2.1; GRADE=[1.06,.97,.86]","EXPO=1.9; GRADE=[1.02,1.,.97]")
put("R.suns=[]; R.sky=[dict(at=(-15.02,1.95,3.69),size=(4.5,2.0),face=(1,0,0),e=.035,c=(.55,.68,1.))]","""R.suns=[]; R.sky=[dict(at=(-15.02,1.95,3.69),size=(4.5,2.0),face=(1,0,0),e=3.2,c=(.95,.98,1.)),dict(at=(-10.15,1.69,-.20),size=(.9,1.4),face=(-1,0,0),e=1.8,c=(.95,.98,1.))]
for l in R.lights: l['w']*=.42""")
put("dtable(-13.55,3.04,'14',[(-14.14,3.02)]","dtable(-13.55,3.04,'17',[(-14.14,3.02),(-12.95,3.06)]")      # Quentin Paul's table, with a chair for whoever he talks at
os.makedirs(WORK+'/day/out',exist_ok=True); open(WORK+'/day/build.py','w').write(s)
for f in ('g2.py','cams.json','dmats.py'): open(WORK+'/day/'+f,'w').write(open(DIN+'/'+f).read())
print('changed',n)
