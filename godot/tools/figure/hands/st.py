"""st.py SCENE OUT NODE,NODE.. [--near HAND_OF] [--size WxH]: stills of lines of a staged scene with its people and things but no room round them"""
from where import *
import sys,json,os,subprocess,argparse; R=GODOT+''; sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
a=argparse.ArgumentParser(); a.add_argument('scene'); a.add_argument('out'); a.add_argument('nodes'); a.add_argument('--size',default='1290x540'); a.add_argument('--cam'); a.add_argument('--time',type=int,default=110); a.add_argument('--holes',action='store_true'); a.add_argument('--dry',action='store_true'); a.add_argument('--hands',action='store_true'); a.add_argument('--moves',action='store_true'); a=a.parse_args(); want=set(a.nodes.split(',')); os.makedirs(a.out,exist_ok=True)
for act,spec,shots in sp.acts(R,a.scene):
    sh=[(n,s) for n,s in shots if n in want or a.nodes=='all']
    if not sh: continue
    n='_st_%s_%s_%d'%(a.scene,act,os.getpid()); p=R+'/resources/stages/%s.json'%n; d=sp.bare(spec,sh)
    json.dump(d,open(p,'w')); open(a.out+'/index_%s.txt'%act,'w').write('\n'.join('%d %s %s'%(i,x[0],x[1].get('id','')) for i,x in enumerate(sh)))
    o=a.out+'/'+act
    if a.moves:                 # no pictures: where everybody was, thirty times a second
        PP=[subprocess.Popen([os.environ.get('GODOT_BIN','godot'),'--headless','--path',R,'res://tools/StageMoves.tscn','--','--film','resources/stages/%s.json'%n,'--out',a.out+'/moves_%s_%d.jsonl'%(act,q),'--part','%d/4'%q],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for q in range(4)]
        for q in PP: r=q.communicate(timeout=a.time)[0]; print(act,'\n'.join(l for l in r.splitlines() if 'SCRIPT ERROR' in l or 'written' in l)[:600])
        os.remove(p); continue
    os.makedirs(o,exist_ok=True)
    try: r=subprocess.run(['xvfb-run','-a',os.environ.get('GODOT_BIN','godot'),'--path',R,'--rendering-driver','opengl3','--audio-driver','Dummy','--resolution',a.size,'res://tools/%s.tscn'%('HoleFilm' if a.holes else 'HandFilm' if a.hands else 'StageFilm'),'--','--film','resources/stages/%s.json'%n,'--stills',o]+(['--dry','1'] if a.dry else []),capture_output=True,text=True,timeout=a.time); out_=(r.stdout+r.stderr).splitlines(); print('\n'.join([l for l in out_ if 'ERROR' in l][:6])); os.environ.get('GRIPLOG') and open(WORK+'/g/grips_%s_%s.txt'%(a.scene,act),'w').write('\n'.join(l for l in out_ if l.startswith('GRIP')))
    except subprocess.TimeoutExpired: print('ran out of time')
    finally: os.remove(p)
    print("\n".join([l for l in out_ if l.startswith("EAR")][-1:]) if "out_" in dir() else ""); print(act,len(os.listdir(o)))
