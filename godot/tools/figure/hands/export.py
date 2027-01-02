"""grips.json + the shapes set by hand -> resources/figures/real_hands.json"""
from where import *
import json
g=json.load(open(HERE+'/grips.json')); L=['index','middle','ring','pinky']
def sh(rows,th,cup=0): return {**{f:r for f,r in zip(L,rows)},'thumb':th,'cup':cup}
P={'flat':sh([[0,3,2,3],[0,3,2,0],[0,3,2,-3],[1,4,2,-8]],[-12,-4,0,0,-4]),
 'easy':sh([[20,24,12,2],[26,29,15,0],[30,33,17,-3],[33,35,19,-6]],[2,4,8,8,10],4),
 'rest':sh([[16,24,13,1],[21,29,16,0],[25,32,17,-2],[28,33,18,-5]],[-4,2,6,8,8],3),
 'table':sh([[3,13,9,4],[2,15,10,0],[3,16,10,-3],[5,17,10,-9]],[-22,-6,4,4,4],0),
 'thigh':sh([[14,18,10,4],[15,20,11,0],[17,22,12,-3],[20,24,13,-8]],[-10,0,6,6,6],4),
 'open':sh([[-4,10,6,7],[-5,11,6,1],[-3,12,7,-5],[0,13,8,-12]],[6,-10,0,0,0],0),
 'spread':sh([[-6,2,1,12],[-6,2,1,2],[-6,2,1,-9],[-4,3,1,-15]],[-4,-20,0,-4,-6],0),
 'talk':sh([[6,18,10,5],[13,23,12,0],[19,27,14,-4],[23,30,16,-9]],[6,-2,4,6,8],3)}
H={}
for n,b in g.items():
    P[n]=b['pose']
    if n=='table': b['axes'][0]=[-v for v in b['axes'][0]]; b['axes'][2]=[-v for v in b['axes'][2]]      # what lies before it is where the fingers point
    if n=='pen': b['pos']=[p-.012*a for p,a in zip(b['pos'],b['axes'][1])]      # slid through the fingers: more of its point shows
    if 'thing' in b: H[n]={'pose':n,'pos':b['pos'],'axes':b['axes'],'flip':'z' if n in('mug',) else 'x'}
P['mug_pre']={**P['mug'],**{f:[P['mug'][f][0]+a,b_,5,P['mug'][f][3]] for f,a,b_ in(('index',4,14),('middle',4,14))},'thumb':[P['mug']['thumb'][0]+12,P['mug']['thumb'][1]-16,10,2,2]}
json.dump({'_note':'The shared hand (tools/figure/hands/): what each shape is in its own joints, degrees, and where a thing lies in it, metres in the hand\'s own space for a hand 19 cm long. Fitted by grips.py against the things\' own surfaces. finger: [knuckle, middle, end, spread]; thumb: [out of the palm, across it, about itself, middle, end]; cup: the outer edge of the palm.','poses':P,'holds':H},open(GODOT+'/resources/figures/real_hands.json','w'),separators=(',',':'))
print(len(P),list(H))
