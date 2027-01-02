"""cues.py SCENE ACT SHOT WHO: what somebody is told in a shot"""
from where import *
import json,sys; sys.path.insert(0,GODOT+'/tools/figure'); import scene_poses as sp
sc,ac,i,who=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
for act,spec,shots in sp.acts(GODOT+'',sc):
    if act!=ac: continue
    n,s=shots[i]; print(i,n,s.get('id'),'t',s.get('t'),'over',s.get('over'))
    for c in s.get('cues',[]):
        if c.get('who')==who or 'prop' in c and (who in json.dumps(c)): print('   ',json.dumps(c)[:600])
