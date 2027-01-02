"""stage files changed without touching how they are written: with edit(NAME) as d: ..."""
from where import *
import json,contextlib; D=GODOT+'/resources/stages/'
@contextlib.contextmanager
def edit(n):
    p=D+n+'.json'; raw=open(p).read(); d=json.loads(raw)
    how=next(k for k in [dict(indent=i,ensure_ascii=e,separators=s) for i in(None,0,1,2,4,'\t') for e in(True,False) for s in(None,(',',':'),(', ',': '))] if json.dumps(d,**k).strip()==raw.strip())
    yield d; open(p,'w').write(json.dumps(d,**how)+('\n' if raw.endswith('\n') else ''))
def shots(d): return [(b,s) for a in d.get('acts',[d]) for b,L in a['beats'].items() for s in L]
