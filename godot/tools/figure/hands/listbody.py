"""listbody.py NAME VERSION ..: puts out/NAME_live.glb into the game's list of bodies, after its parts are in the Drive"""
from where import *
import json,sys,hashlib,os
f=GODOT+'/tools/splat/files/hands_room.json'; raw=open(f).read(); d=json.loads(raw); t=d.get('files',d)
for n,v in zip(sys.argv[1::2],sys.argv[2::2]):
    b=open(WORK+'/out/%s_live.glb'%n,'rb').read(); e=dict(size=len(b),md5=hashlib.md5(b).hexdigest(),parts=-(-len(b)//6900000)); e.update({'v':int(v)} if int(v)>1 else {}); t['assets/3d/characters/heroes/hands/%s_live.glb'%n]=e
ind=len(raw.split('\n')[1])-len(raw.split('\n')[1].lstrip()) if '\n' in raw.strip() else None
open(f,'w').write(json.dumps(d,indent=ind,ensure_ascii=False)+('\n' if raw.endswith('\n') else ''))
