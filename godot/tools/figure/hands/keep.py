"""upd.py NAMES: a grip that one.py solved goes into grips.json, brought to a hand 19 cm long"""
from where import *
import json,sys,os
b=json.load(open(HERE+'/grips.json'))
for n in sys.argv[1:]:
    g=json.load(open(WORK+f'/g/one_{n}.json'))[n]
    if 'pos' in g: g['pos']=[round(v*.19/.2005,4) for v in g['pos']]; g['at19']=1
    b[n]=g
json.dump(b,open(HERE+'/grips.json','w'),indent=0)
