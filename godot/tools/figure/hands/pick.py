"""python pick.py DIR OUT COLS [MAX]: out of a scene's close-ups, a few of each thing each person holds, spread over the scene"""
from where import *
import sys,os,re,glob,subprocess,collections
d,o,c=sys.argv[1:4]; m=int(sys.argv[4]) if len(sys.argv)>4 else 4; g=collections.defaultdict(list)
for f in sorted(glob.glob(d+'/**/n*_0.jpg',recursive=True)):
    b=os.path.basename(f); k=re.match(r'n\d+_\d\w_(.*)_0\.jpg',b).group(1); g[k].append(f)
L=[]
for k,v in g.items():
    i=sorted({round(j*(len(v)-1)/max(1,m-1)) for j in range(m)}); L+=[v[j] for j in i]+[v[j][:-5]+'1.jpg' for j in i[:1]]
print(len(L),{k:len(v) for k,v in g.items()}); subprocess.run([sys.executable,'sh.py',o,c,*L])
