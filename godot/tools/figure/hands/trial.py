"""trial.py SCENE ID EDIT.py OUT TIMES [from3 look3 fov] [--write]: one shot of a staged scene with its cues changed by EDIT.py (def go(shot,cue): per cue), seen from a camera of one's own"""
import sys,json,os,subprocess,glob,copy; R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); sys.path.insert(0,R+'/tools/figure'); import scene_poses as sp, importlib.util, cv2, numpy as np
a=[x for x in sys.argv[1:] if x!='--write']; sc,ids,ed,out,times=a[:5]; cam=[float(x) for x in a[5].split(',')] if len(a)>5 else None; ids=ids.split(',')
sz=a[6] if len(a)>6 else '1032x432'
m=importlib.util.spec_from_file_location('e',ed); e=importlib.util.module_from_spec(m); m.loader.exec_module(e)
def apply(d):      # every shot with this id, wherever it stands in the file
    n=0
    if isinstance(d,dict):
        if d.get('id') in ids and 'cues' in d:
            for c in d['cues']: n+=bool(e.go(d,c))
            return n
        for v in d.values(): n+=apply(v)
    elif isinstance(d,list):
        for v in d: n+=apply(v)
    return n
if '--write' in sys.argv:      # only the cues of these shots are written anew; whatever else stands in the file stays as it is, letter for letter
    p=R+'/resources/stages/%s.json'%sc; s=open(p).read(); n=0
    for id_ in ids:
        at=0
        while (i:=min([j for j in(s.find('"id": "%s"'%id_,at),s.find('"id":"%s"'%id_,at)) if j>=0],default=-1))>=0:
            at=i+5; a=s.find('"cues":',i); b=s.find('[',a)
            if a<0 or '"id":' in s[i+5:a]: continue
            q,end=json.JSONDecoder().raw_decode(s[b:]); d={'id':id_,'cues':q}; m=apply(d); n+=m
            if m:
                line=s[s.rfind('\n',0,a)+1:a]; ind=' '*(len(line)-len(line.lstrip())); flat='\n' not in s[b:b+end]
                t=json.dumps(q,ensure_ascii=False,separators=(',',':') if s[i+4]==':' and s[i+5]=='"' else None) if flat else json.dumps(q,indent=1,ensure_ascii=False).replace('\n','\n'+ind); s=s[:b]+t+s[b+end:]
    json.loads(s); open(p,'w').write(s); print('changed',n); sys.exit()
for act,spec,shots in sp.acts(R,sc):
    sh=[copy.deepcopy(s) for n,s in shots if s.get('id') in ids]
    if not sh: continue
    print(act,'changed',apply(sh))
    for s in sh:
        s.setdefault('t',6.)
        if cam: s.update({'from':cam[:3],'to':cam[:3],'look':cam[3:6],'look_to':cam[3:6],'fov':[cam[6]]*2})
    q='_st_trial%d'%os.getpid(); p=R+'/resources/stages/%s.json'%q; json.dump({**spec,'shots':sh},open(p,'w')); os.makedirs(out,exist_ok=True); [os.remove(f) for f in glob.glob(out+'/*.jpg')]
    try: r=subprocess.run(['xvfb-run','-a',os.environ.get('GODOT','godot'),'--path',R,'--rendering-driver','opengl3','--audio-driver','Dummy','--resolution',sz,'res://tools/StageFilm.tscn','--','--film','resources/stages/%s.json'%q,'--stills',out,'--at',times],capture_output=True,text=True,timeout=110); print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if 'SCRIPT ERROR' in l)[:400])
    finally: os.remove(p)
    f=sorted(glob.glob(out+'/*.jpg')); i=[cv2.imread(x) for x in f]; i+=[i[0]*0]*(-len(i)%2); cv2.imwrite(out+'.jpg',np.vstack([np.hstack(i[j:j+2]) for j in range(0,len(i),2)]))
