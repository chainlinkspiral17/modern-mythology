"""one.py NAME: one grip solved alone, into WORK/g/one_NAME.json"""
from where import *
import sys,json,grips
n=sys.argv[1]; o={}
p,X,pl=grips.solve(n,grips.GRIPS[n]); b={'pose':p}
if pl: R,c=pl; b['pos']=[round(float(v),4) for v in c]; b['axes']=[[round(float(v),4) for v in R[:,i]] for i in range(3)]; b['thing']=grips.GRIPS[n]['thing']
print(p); json.dump({n:b},open('g/one_%s.json'%n,'w'))
