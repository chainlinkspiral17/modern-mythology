"""arms.py SCENE ACT SHOT WHO T0 T1: what somebody's hands are at, frame by frame"""
from where import *
import sys,json,os,subprocess; R=GODOT+''; sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
sc,ac,i,who,a,b=sys.argv[1:]; i=int(i)
F=set()
for act,spec,shots in sp.acts(R,sc):
    if act!=ac: continue
    p=R+'/resources/stages/_st_arms_%d.json'%os.getpid(); json.dump(sp.bare(spec,shots[i:i+1]),open(p,'w')); r=subprocess.run([os.environ.get('GODOT_BIN','godot'),'--headless','--path',R,'res://tools/StageMoves.tscn','--','--film',p[len(R)+1:],'--out','/tmp/one.jsonl','--arms',who],capture_output=True,text=True); os.remove(p)
    for l in (r.stdout+r.stderr).splitlines():
        if 'SCRIPT' in l: print(l)
        if l.startswith('FOOT'): F.add(l)
        if l.startswith('ARMS') and float(a)<=float(l.split()[2])<=float(b): print(l[5:])

print('\n'.join(sorted(F)[:12]))
