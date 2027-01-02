"""python holdfix.py STAGE WHO SIDE THING [--write]: in every cue where somebody has a cup or can in a hand (held in this shot, or still from an earlier one) and the cue says something else of that hand, the hand goes on holding it as it last did"""
from where import *
import sys,json
f,who,side,thing=sys.argv[1:5]; raw=open(f).read(); d=json.loads(raw)
how=next(k for k in [dict(indent=i,ensure_ascii=e,separators=q) for i in(None,0,1,2,'\t') for e in(True,False) for q in(None,(',',':'),(', ',': '))] if json.dumps(d,**k).strip()==raw.strip()); n=0
def shots(L,tag):
    global has,last,n
    for s in L:
        for c in sorted(s.get('cues',[]),key=lambda c:c.get('at_s',0)):
            if c.get('prop')==thing:
                h=c.get('held'); 
                if h: has=h['by']==who and h.get('side','r')==side
                elif 'at' in c or c.get('gone'): has=False
            if c.get('who')==who and isinstance(c.get(side),dict) and has:
                if c[side].get('pose')=='glass': last=c[side] if not c[side].get('world') else last
                elif last and 'keeps' not in c[side] and 'puts' not in c[side]: print(tag,s['id'],c['at_s'],json.dumps(c[side])[:160]); c[side]={k:v for k,v in last.items() if k!='takes'}; n+=1
has=False; last=None
for a in d.get('acts',[d]):
    if 'open' in a: shots(a['open'].get('shots',[]),'open')
    for b in sorted(a.get('beats',{}),key=lambda x:int(''.join(q for q in x if q.isdigit()) or 0)): shots(a['beats'][b],b)
print(n,'mended',last)
if '--write' in sys.argv: open(f,'w').write(json.dumps(d,**how)+('\n' if raw.endswith('\n') else ''))
