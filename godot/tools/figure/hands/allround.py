"""round.py STAGE SHOT_ID WHO OUT.jpg [T] [HEIGHT] [DIST]: somebody in the pose of a shot, from six sides, no room (is the cloth whole when they sit and hold something?)"""
from where import *
import sys,json,os,subprocess,math,glob,cv2,numpy as np; R=GODOT+''; sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp
sc,sid,who,out=sys.argv[1:5]; T=float(sys.argv[5]) if len(sys.argv)>5 else 1.; H=float(sys.argv[6]) if len(sys.argv)>6 else 1.1; D=float(sys.argv[7]) if len(sys.argv)>7 else 1.3
for act,spec,sh in sp.acts(R,sc):
    at=None; yaw=0
    for n,x in sh:
        for q in x.get('cues',[]):
            if q.get('who')==who: at=q.get('at',at); yaw=q.get('yaw',yaw)
        if x['id']==sid: break
    else: continue
    L=[]
    for i in range(6):
        a=yaw+math.radians(60*i+20); y=dict(x); [y.pop(k,None) for k in('to','look_to','along','shift','push','near')]; y.update(**{'from':[at[0]+D*math.sin(a),H+.25,at[2]+D*math.cos(a)],'look':[at[0],H,at[2]],'t':T+.2,'fov':[40,40],'id':'r%d'%i}); y['cues']=[q for q in x['cues'] if q.get('who')==who or (q.get('held') or {}).get('by')==who]; L.append((n,y))
    spec=dict(spec); p='_st_round%d'%os.getpid(); s=sp.bare(spec,L); o='/tmp/%s'%p; os.makedirs(o); json.dump(s,open(R+'/resources/stages/%s.json'%p,'w'))
    try: r=subprocess.run(['xvfb-run','-a',os.environ.get('GODOT_BIN','godot'),'--path',R,'--rendering-driver','opengl3','--audio-driver','Dummy','--resolution','1290x900','res://tools/StageFilm.tscn','--','--film','resources/stages/%s.json'%p,'--stills',o],capture_output=True,text=True,timeout=110); print([l for l in (r.stdout+r.stderr).splitlines() if 'SCRIPT ERROR' in l][:3])
    finally: os.remove(R+'/resources/stages/%s.json'%p)
    I=[cv2.imread(sorted(glob.glob(o+'/n%02d_*.jpg'%i))[-1]) for i in range(6)]; I=[i[:,i.shape[1]//2-330:i.shape[1]//2+330] for i in I]; cv2.imwrite(out,np.vstack([np.hstack(I[:3]),np.hstack(I[3:])])); break
