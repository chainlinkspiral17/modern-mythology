"""grips.json + the shapes set by hand -> resources/figures/real_hands.json"""
from where import *
import json
g=json.load(open(HERE+'/grips.json')); L=['index','middle','ring','pinky']
def sh(rows,th,cup=0): return {**{f:r for f,r in zip(L,rows)},'thumb':th,'cup':cup}
P={'flat':sh([[0,3,2,3],[0,3,2,0],[0,3,2,-3],[1,4,2,-8]],[-12,-4,0,0,-4]),
 'easy':sh([[20,24,12,2],[26,29,15,0],[30,33,17,-3],[33,35,19,-6]],[2,4,8,8,10],4),
 'rest':sh([[16,24,13,1],[21,29,16,0],[25,32,17,-2],[28,33,18,-5]],[-4,2,6,8,8],3),
 'table':sh([[3,13,9,4],[2,15,10,0],[3,16,10,-3],[5,17,10,-9]],[-22,-6,4,4,4],0),
 'table_easy':sh([[6,24,15,1],[5,27,17,-1],[7,28,17,-3],[9,27,16,-5]],[-14,4,10,8,8],5),
 'loose':sh([[12,27,15,1],[17,33,19,0],[22,37,21,-2],[27,38,22,-4]],[2,8,8,10,12],6),
 'thigh':sh([[14,18,10,4],[15,20,11,0],[17,22,12,-3],[20,24,13,-8]],[-10,0,6,6,6],4),
 'open':sh([[-4,10,6,7],[-5,11,6,1],[-3,12,7,-5],[0,13,8,-12]],[6,-10,0,0,0],0),
 'spread':sh([[-6,2,1,12],[-6,2,1,2],[-6,2,1,-9],[-4,3,1,-15]],[-4,-20,0,-4,-6],0),
 'talk':sh([[6,18,10,5],[13,23,12,0],[19,27,14,-4],[23,30,16,-9]],[6,-2,4,6,8],3)}
H={}
for n,b in g.items():
    P[n]=b['pose']
    if n in('table','table_easy'): b['axes'][0]=[-v for v in b['axes'][0]]; b['axes'][2]=[-v for v in b['axes'][2]]      # what lies before it is where the fingers point
    if n=='pen': b['pos']=[p-.012*a for p,a in zip(b['pos'],b['axes'][1])]      # slid through the fingers: more of its point shows
    if 'thing' in b: H[n]={'pose':n,'pos':b['pos'],'axes':b['axes'],'flip':'z' if n in('mug',) else 'x'}
P['thigh']['thumb'][1]-=6; P['thigh']['thumb'][0]-=6
P['tumbler_pre']={'index':[2,14,9,5],'middle':[4,15,10,0],'ring':[5,16,10,-4],'pinky':[5,16,10,-9],'thumb':[44,-12,0,-6,2],'cup':2}
P['mug_pre']={**P['mug'],'index':[P['mug']['index'][0]-2,P['mug']['index'][1]-2,4,0],'middle':[P['mug']['middle'][0]-2,90-P['mug']['middle'][0],4,2],'ring':[48,40,14,-4],'pinky':[46,38,14,-4],'thumb':[P['mug']['thumb'][0]+14,P['mug']['thumb'][1]-18,0,4,2]}
json.dump({'_note':'The shared hand (tools/figure/hands/): what each shape is in its own joints, degrees, and where a thing lies in it, metres in the hand\'s own space for a hand 19 cm long. Fitted by grips.py against the things\' own surfaces. finger: [knuckle, middle, end, spread]; thumb: [out of the palm, across it, about itself, middle, end]; cup: the outer edge of the palm.','poses':P,'holds':H},open(GODOT+'/resources/figures/real_hands.json','w'),separators=(',',':'))
print(len(P),list(H))
