"""inroom.py STAGE OUT [i/n] [WxH]: two stills of every shot of a staged scene in its own room, and contact sheets of them"""
from where import *
import sys,os,subprocess,glob,json,math; R=GODOT+''; sc,out=sys.argv[1:3]; i,n=map(int,(sys.argv[3] if len(sys.argv)>3 else '0/1').split('/')); S=sys.argv[4] if len(sys.argv)>4 else '860x360'; os.makedirs(out,exist_ok=True)
sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
for act,spec,sh in sp.acts(R,sc):
    L=[(a,b) for a,b in sh]; L=L[len(L)*i//n:len(L)*(i+1)//n]
    if os.environ.get('ONLY'): L=[z for z in L if z[1].get('id') in os.environ['ONLY'].split(',')]
    if os.environ.get('SKIP'): L=[(a,{k:v for k,v in b.items() if k!='wing'}) for a,b in L if b.get('wing','in') not in os.environ['SKIP'].split(',')]      # a wing that is not on this machine stops the film
    if not L: continue
    o='%s/%s_%d'%(out,act,i); os.makedirs(o,exist_ok=True); p='_st_room%d'%os.getpid(); d=dict(spec); d['shots']=[dict(q,t=q.get('t',5.)) for _,q in L]; json.dump(d,open(R+'/resources/stages/%s.json'%p,'w')); open(o+'/index.txt','w').write('\n'.join('%d %s %s'%(k,a,q.get('id')) for k,(a,q) in enumerate(L)))
    try: r=subprocess.run(['xvfb-run','-a',os.environ.get('GODOT_BIN','godot'),'--path',R,'--rendering-driver','opengl3','--audio-driver','Dummy','--resolution',S,'res://tools/StageFilm.tscn','--','--film','resources/stages/%s.json'%p,'--stills',o],capture_output=True,text=True,timeout=1500); print('\n'.join((r.stdout+r.stderr).splitlines()[-6:])) if not glob.glob(o+'/*.jpg') else None; print(act,len(glob.glob(o+'/*.jpg')),[l for l in (r.stdout+r.stderr).splitlines() if 'SCRIPT ERROR' in l][:3])
    finally: os.remove(R+'/resources/stages/%s.json'%p)
