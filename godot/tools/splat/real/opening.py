"""opening.py: the prologue's way in, all of it on the real street (writes resources/stages/vol6_open_meadowlark.json)."""
import json,numpy as np
from pathlib import Path
import plan as PL
G=str(Path(__file__).resolve().parents[3])+'/'; D=1.0
old=json.load(open(G+'resources/stages/vol6_open_meadowlark.json'))
def aim(frm,to): d=np.subtract(to,frm); return float(np.arctan2(d[1],np.hypot(d[0],d[2]))),float(np.arctan2(-d[0],-d[2]))
def way(keys):                                           # [(x,y,z),(look x,y,z),fov]
    P=[]; last=None
    for f,t,v in keys:
        p,y=aim(f,t)
        if last is not None: y=last+(y-last+np.pi)%(2*np.pi)-np.pi
        last=y; P.append([round(float(q),4) for q in (*f,p,y,v)])
    return P
M=json.load(open(G+'tools/splat/real/meadowlark_move.json')); K=np.array(M['keys'],float)
def at(t):
    t0=np.clip(t,K[0,0],K[-1,0]); i=0
    while i<len(K)-2 and t0>K[i+1,0]: i+=1
    a,b=K[i],K[i+1]; h=b[0]-a[0]; u=(t0-a[0])/h; ma=.6*(b-a)/h if i==0 else (b-K[i-1])/(b[0]-K[i-1,0]); mb=.35*(b-a)/h if i+2>=len(K) else (K[i+2]-a)/(K[i+2,0]-a[0])
    q=(2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*h*ma+(-2*u**3+3*u*u)*b+(u**3-u*u)*h*mb
    return q+(t-t0)*(ma if t<t0 else mb)
T=29.7; walk_=[[round(float(v),4) for v in (q[1],q[2],q[3],q[5],q[4],45)] for q in (at(-D/2+(T+D)*i/30) for i in range(31))]
S=[]
def shot(name,t,path): S.append({'name':name,'set':'street','real':True,'t':t,'path':path})
shot('up from the walk at the west end: the whole block, the tower, the sun on its way',11.6,way([
 ((-49.5,1.1,-2.6),(-30,1.9,-2.4),50),((-47.5,1.5,-2.4),(-28,2.2,-1.6),50),((-45,2.5,-2.0),(-25,2.6,-1.2),50),((-42.3,4.0,-1.5),(-21,2.7,-.8),49),((-40,5.2,-1.0),(-18,2.8,-.4),48)]))
shot('low over the wet street, to the end of it',8.4,way([
 ((22,.42,.9),(45,1.6,-.6),44),((25.5,.5,.7),(48,1.7,-1.0),44),((29,.62,.5),(52,1.8,-1.6),44),((32.5,.8,.4),(56,1.9,-2.4),44)]))
shot('round to the water tower',7.4,way([
 ((21.5,1.25,1.6),(52,5.4,22),44),((23.0,1.45,2.7),(49,8.0,28),43),((24.6,1.75,3.9),(46.5,10.0,33),42),((26.2,2.2,5.2),(45.5,11.4,36),41)]))
shot('along the first lawns: porches, cars, lit windows, nobody',8.6,way([
 ((-43.5,1.55,-6.4),(-37.2,1.5,-15.5),44),((-40.5,1.52,-6.6),(-34.4,1.45,-15.5),44),((-37.5,1.5,-6.8),(-31.6,1.4,-15.5),44),((-34.5,1.5,-7.0),(-28.8,1.4,-15.5),44)]))
shot('one of the 4,891 mailboxes, the street behind it',6.8,way([
 ((22.6,1.75,-3.3),(20.3,1.05,-5.0),42),((22.35,1.55,-3.0),(20.3,1.05,-5.2),41),((21.9,1.4,-2.75),(20.3,1.05,-5.4),40),((21.3,1.3,-2.6),(20.25,1.05,-5.6),39)]))
shot('the houses round the bulb, asleep',10.4,way([
 ((37.5,1.7,4.4),(57,2.4,-14),46),((40,1.62,3.6),(60,2.3,-9),46),((42.5,1.55,2.6),(63,2.2,-3),46),((45,1.5,1.6),(64,2.1,4),45)]))
shot('6:12: the first lawn comes on',10.0,way([
 ((-43.2,.62,-3.9),(-38.4,.5,-7.4),44),((-42.6,.55,-4.0),(-38.3,.55,-7.2),43),((-41.9,.5,-4.1),(-38.2,.65,-7.0),42),((-41.1,.48,-4.15),(-38.0,.8,-7.0),41)]))
shot('coming on, lot after lot',T,walk_)
shot("the Millers'",5.0,way([((29.5,1.55,-6.2),(34.2,1.7,-15.5),46),((30.1,1.55,-7.0),(34.2,1.65,-15.5),46),((30.7,1.55,-7.8),(34.2,1.6,-15.5),45)]))
shot('the head with the hairline crack',8.0,way([((27.0,.62,-4.1),(25.85,.24,-5.5),44),((26.85,.52,-4.25),(25.85,.25,-5.45),42),((26.7,.44,-4.45),(25.8,.26,-5.4),40)]))
shot('where its arc comes down on the walk',8.8,way([((26.7,.78,-3.1),(24.95,.10,-4.5),40),((26.2,.72,-2.95),(24.85,.06,-4.25),37),((25.6,.68,-2.85),(24.75,.03,-4.05),34)]))
shot("in to the Millers' lit window",8.4,way([((31.0,1.6,-9.0),(31.4,1.6,-15.5),38),((31.1,1.6,-10.0),(31.4,1.58,-15.5),37),((31.2,1.58,-11.0),(31.4,1.55,-15.5),36)]))
CRACKED={'Miller_Cracked_Head':[24.83,.02,-4.23,40]}
def SPR(a):
    l=a['6:12: the first lawn comes on']; w=a['coming on, lot after lot']; n=lambda s:'Sprinkler_Head_'+s
    return {n('0_1'):round(l+2.6,2),n('0_0'):round(l+4.0,2),n('0_4'):round(l+5.2,2),n('1_1'):round(w+17.0,2),n('1_4'):round(w+18.2,2),n('2_0'):round(w+19.4,2),n('2_1'):round(w+20.3,2),n('2_4'):round(w+21.2,2),
      n('3_0'):round(w+22.6,2),n('3_1'):round(w+23.4,2),n('3_4'):round(w+24.2,2),'Miller_Cracked_Head':round(w+T-1.0,2)}
LAT={}
t0=0; at_={}
for s in S: at_[s['name']]=t0; t0+=s['t']
start=at_['coming on, lot after lot']
LINES=dict((l['node'],l) for l in old['lines'])
new=dict(old); new.pop('life',None); new['place']='street'; new['shots']=S
new['_note']="The prologue's first pictures: Meadowlark Circle at 6:12 on a Sunday, under nodes 1 to 10 of vol6_ch0_prelude, all of it in the street that is really there (RealPlace.gd; tools/splat/real). The card of node 4 lies over the cut to the first lawn. PlaceOpening.gd plays it; path: x, y, z, pitch, yaw, lens. tools/splat/real/opening.py writes it."
new['look']={'dawn':3.6,'lamps':12.0,'exposure':1.12,'wet':1.0,'etched':[24.93,-4.35,24.38,-3.69]}
new['sprinklers']=SPR(at_); new['cracked']=CRACKED
new['walk']={'in':[-92,.3,-31,70,14,42],'out':[[*h['c'],h['yaw'],round(-h['W']-.35,2),round(h['W']+.35,2),-8.4,.35,5.2] for h in PL.HOMES.values()]}
lens=sum(s['t'] for s in S)
for l in new['lines']:
    if l['node'] in LAT: l['at']=LAT[l['node']]
new['lines'][-1]['at']=round(lens-1.6,2)
json.dump(new,open(G+'resources/stages/vol6_open_meadowlark.json','w'),ensure_ascii=False)
print(round(lens,2),{k:round(v,1) for k,v in at_.items()})
