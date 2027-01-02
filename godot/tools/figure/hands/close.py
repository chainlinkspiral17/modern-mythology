"""close.py SCENE OUT NODES|all [--every] [--size WxH] [--part i/n]: every holding hand (or every hand) close up, the people and things alone, no room. Prints how far each thing is tipped."""
from where import *
import sys,json,os,subprocess,argparse; R=GODOT+''; sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
a=argparse.ArgumentParser(); a.add_argument('scene'); a.add_argument('out'); a.add_argument('nodes'); a.add_argument('--every',action='store_true'); a.add_argument('--size',default='1290x540'); a.add_argument('--part',default='0/1'); a=a.parse_args(); i_,n_=map(int,a.part.split('/')); os.makedirs(a.out,exist_ok=True)
for act,spec,sh in sp.acts(R,a.scene):
    L=[(n,s) for n,s in sh if a.nodes=='all' or n in a.nodes.split(',')]; L=L[len(L)*i_//n_:len(L)*(i_+1)//n_]
    if not L: continue
    o='%s/%s_%d'%(a.out,act,i_); os.makedirs(o,exist_ok=True); open(o+'/index.txt','w').write('\n'.join('%d %s %s'%(i,x[0],x[1].get('id','')) for i,x in enumerate(L)))
    p='_st_vol_cl%d'%os.getpid(); json.dump(sp.bare(spec,L),open(R+'/resources/stages/%s.json'%p,'w'))
    try: r=subprocess.run(['xvfb-run','-a',os.environ.get('GODOT_BIN','godot'),'--path',R,'--rendering-driver','opengl3','--audio-driver','Dummy','--resolution',a.size,'res://tools/CloseFilm.tscn','--','--film','resources/stages/%s.json'%p,'--stills',o]+(['--every','1'] if a.every else []),capture_output=True,text=True,timeout=1500); print(act,len(os.listdir(o))-1); print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if 'SCRIPT ERROR' in l or l.startswith('UP'))[:6000])
    finally: os.remove(R+'/resources/stages/%s.json'%p)
