"""trial_st.py SCENE NODE EDIT OUT: st.py's hands view of one line with its cues changed by EDIT"""
from where import *
import sys,json,runpy,os,subprocess; R=GODOT+''; sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
sc,node,ed,out=sys.argv[1:5]; go=runpy.run_path(ed)['go']; os.makedirs(out,exist_ok=True)
for act,spec,sh in sp.acts(R,sc):
    L=[s for n,s in sh if n==node]
    if not L: continue
    for s in L: [go(s,c) for c in list(s['cues'])]
    p='_st_vol_ts%d'%os.getpid(); json.dump(sp.bare(spec,[(node,s) for s in L]),open(R+'/resources/stages/%s.json'%p,'w'))
    try: r=subprocess.run(['xvfb-run','-a',os.environ.get('GODOT_BIN','godot'),'--path',R,'--rendering-driver','opengl3','--audio-driver','Dummy','--resolution','1290x540','res://tools/HandFilm.tscn','--','--film','resources/stages/%s.json'%p,'--stills',out],capture_output=True,text=True,timeout=90); print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if 'SCRIPT ERROR' in l)[:300])
    finally: os.remove(R+'/resources/stages/%s.json'%p)
