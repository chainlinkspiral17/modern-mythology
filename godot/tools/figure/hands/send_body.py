"""send_body.py NAME ..: a new body goes to the Drive. The Drive keeps two files of one name side by side and play.sh could bring the old one,
so a name that is there is never used again: this looks the body up in on_the_drive.txt (every name ever sent), takes the next free version, cuts the file
into pieces and prints what to upload under which name. `--sent NAME ..` after the upload writes the names down and puts the body into the game's list.
Before the upload, search the Drive for the printed names as well: if one is there, `--there NAME.vN ..` writes it down and the next free one is taken."""
import sys,os,json,hashlib,re
H=os.path.dirname(os.path.abspath(__file__)); W=os.environ.get('WORK','/home/claude/w'); BOOK=os.environ.get('BOOK',H+'/on_the_drive.txt'); LIST=os.environ.get('LIST') or next(p for p in(H+'/../../splat/files/hands_room.json','/home/claude/modern-mythology/godot/tools/splat/files/hands_room.json') if os.path.exists(p)); P=6900000; UP=os.environ.get('UP','/home/user/up')      # the app uploads only what lies under the folder it was started in
def book(): return [l.strip() for l in open(BOOK) if l.strip() and l[0]!='#'] if os.path.exists(BOOK) else []
def taken(n):
    v=[0]+[int(m.group(1) or 1) for l in book() for m in [re.fullmatch(re.escape(n)+r'_live\.glb(?:\.v(\d+))?(?:\.part\d+)?',l)] if m]
    w=json.load(open(LIST))['files'].get('assets/3d/characters/heroes/hands/%s_live.glb'%n); return max(v+([w.get('v',1)] if w else []))
def named(n,v,b): s='%s_live.glb'%n+('.v%d'%v if v>1 else ''); return ['%s.part%d'%(s,i+1) for i in range(-(-len(b)//P))]
def main(a):
    if a[0]=='--there': open(BOOK,'a').write(''.join(x+'\n' for x in a[1:])); return
    again='--again' in a; a=[x for x in a if x!='--again']      # the same body under a new name, because its old one is there twice
    sent=a[0]=='--sent'; names=a[1:] if sent else a; raw=open(LIST).read(); d=json.loads(raw)
    for n in names:
        b=open('%s/out/%s_live.glb'%(W,n),'rb').read(); m=hashlib.md5(b).hexdigest(); key='assets/3d/characters/heroes/hands/%s_live.glb'%n
        if d['files'].get(key,{}).get('md5')==m and not again: print(n,'is up as it is'); continue
        v=taken(n)+1; N=named(n,v,b); have=set(book()); assert not have&set(N),'in the Drive already: %s'%(have&set(N))
        if sent:
            e=dict(size=len(b),md5=m,parts=len(N)); e.update({'v':v} if v>1 else {}); d['files'][key]=e; open(BOOK,'a').write(''.join(x+'\n' for x in N)); print(n,'listed as version',v)
        else:
            os.makedirs(UP,exist_ok=True)
            for i,x in enumerate(N): q=b[i*P:(i+1)*P]; open(UP+'/'+x,'wb').write(q); print('sha256:%s:%s/%s'%(hashlib.sha256(q).hexdigest(),UP,x),x)
    if sent: ind=len(raw.split('\n')[1])-len(raw.split('\n')[1].lstrip()); open(LIST,'w').write(json.dumps(d,indent=ind,ensure_ascii=False)+('\n' if raw.endswith('\n') else ''))
if __name__=='__main__': main(sys.argv[1:])
