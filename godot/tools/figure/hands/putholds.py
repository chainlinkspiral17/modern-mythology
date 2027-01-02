"""the fitted holds into the game's book: real_hands.json, as NAME_held
   python3 putholds.py           all of them, and none but them
   python3 putholds.py A,B       these, the rest left as they are"""
from where import *
import json,sys
f=GODOT+'/resources/figures/real_hands.json'; R=json.load(open(f)); raw=open(f).read(); B=json.load(open(WORK+'/things/holds.json')); n=0
only=sys.argv[1].split(',') if len(sys.argv)>1 else None
if only: B={k:B[k] for k in only}
else: R['poses']={k:v for k,v in R['poses'].items() if not k.endswith('_held')}; R['holds']={k:v for k,v in R['holds'].items() if not k.endswith('_held')}
for k,h in sorted(B.items()):
    R['poses'][k+'_held']=h['pose']; R['holds'][k+'_held']=dict(pose=k+'_held',pos=h['pos'],axes=h['axes'],flip='z' if h['kind'] in('ear','hoop') else 'x'); n+=1
json.dump(R,open(f,'w'),indent=1 if raw.startswith('{\n "') else None); print(n,'holds')
