"""plan.py: the one house plan of Meadowlark Circle. Every house on the street has its garage, drive, front door, walk and entry roof from here and from nowhere else.
Local frame: e along the wall toward the garage, h up, f out from the wall. A house stands at c (x, z of the middle of its front wall), turned by yaw (0 looks south), W is half its front.
The rules (check_plan.py measures them on the finished set, for every house):
  the garage door is as wide as a car needs, on the middle of its drive; the drive is as wide as the door in its frame and runs straight from it over the walk and through a cut in the curb
  a walk leads from the front door straight to the public walk; the slab before the door ends short of the drive, so the garage stands at the drive's level
  between that walk and the drive it is all concrete: one pour from the house to the street, with a joint where the drive begins, never a strip of grass (Andy, 2026-12-29: 'the strips between sidewalk and driveway are usually just all concrete.')
  the entry roof lies over the whole door, its slab and its step, on the door's middle; its posts are clear of the door, the garage and the way of the car
  nothing stands on a drive but its own car, in line with the garage, and nothing on a walk
Some houses are turned over (FLIPPED): the same plan in a mirror, e runs the other way, so every rule and every check holds as it stands. Andy, 2026-12-29: 'Mirror some houses.'"""
import numpy as np
APART=2.55                                              # from the middle of the front door to the middle of the garage
DOOR,FRAME=.42,.505                                     # half the leaf; half of it with its frame
GAR,GARF,GTOP=1.45,1.56,2.13                            # the same for the garage door
DRIVE,WALK=1.56,.525                                    # half widths
SLAB,SLABF,STEP,STEPF=.87,1.55,.62,1.90
ROOF,ROOFF,POST,POSTF=.97,2.02,.72,1.40
LAMP=(.755,4.265)                                       # lamps, from the door's middle: between door and garage; beyond the garage
BOX=5.2-.55                                             # the mailbox, from the door's middle, beyond the drive
def _h(x,z,yaw,W=5.,shift=0.,garage=True): d=.55+shift if garage else 0.; return dict(c=(x,z),yaw=yaw,W=W,door=d,drive=d+APART if garage else None)
HOMES={'Lot1402':_h(-38,-15.5,0),'Lot1408':_h(-20,-15.5,0),'Lot1414':_h(-2,-15.5,0),'Lot1420':_h(16,-15.5,0),'Miller':_h(34,-15.5,0),
 'Kowalski':_h(12,15.5,180),'Salinas':_h(-6,15.5,180),'Caldwell':_h(-24,15.5,180),
 'Block_1396':_h(-56,-15.5,0,5.5,.53),'Block_1390':_h(-74,-15.5,0,5.5,.53),'Block_1384':_h(-92,-15.5,0,5.5,.53),'Block_1378':_h(-110,-15.5,0,5.5,.53),
 'Block_S1':_h(-42,15.5,180,5.5,.53),'Block_S2':_h(-60,15.5,180,5.5,.53),'Block_S3':_h(-78,15.5,180,5.5,.53),'Block_S4':_h(-96,15.5,180,5.5,.53),'Block_S5':_h(-114,15.5,180,5.5,.53),
 'Bulb_NE':_h(57.649,-15.764,-36,5.5,.53),'Bulb_SE':_h(60.876,14.581,-139,5.5,.53),'Geller':_h(64.5,0.,-90,5.,garage=False)}
# not turned: the houses his painted angles show (Lot1402 to Lot1420, Miller, Kowalski), and Salinas and Block_S1, whose drive would run into a street lamp. No plain every-other-one.
FLIPPED=('Caldwell','Block_1396','Block_1384','Block_1378','Block_S2','Block_S3','Block_S5','Bulb_SE')
for _n in HOMES: HOMES[_n]['m']=-1 if _n in FLIPPED else 1
def _ax(n): a=np.radians(HOMES[n]['yaw']); return HOMES[n]['m']*np.array([np.cos(a),0,-np.sin(a)]),np.array([np.sin(a),0,np.cos(a)])
def out(n,p): p=np.asarray(p,float); u,w=_ax(n); x,z=HOMES[n]['c']; return np.array([x,0,z])+p[...,:1]*u+p[...,1:2]*np.array([0,1.,0])+p[...,2:3]*w
def turn(n,v): u,w=_ax(n); return v[...,:1]*u+v[...,1:2]*np.array([0,1.,0])+v[...,2:3]*w
def inn(n,p): p=np.asarray(p,float); u,w=_ax(n); x,z=HOMES[n]['c']; q=p-np.array([x,0,z]); return np.stack([q@u,p[...,1],q@w],-1)
def zones(n,m=0.):                                      # what has to stay free before a house: [(e0,e1,f0,f1)], made wider by m
    h=HOMES[n]; d=h['door']; z=[(d-ROOF-m,d+ROOF+m,-.2,ROOFF+m),(d-WALK-m,(h['drive']-DRIVE if h['drive'] else d+WALK)+m,0,10.7)]
    if h['drive']: g=h['drive']; z+=[(g-DRIVE-m,g+DRIVE+m,-.2,10.7),(d,g,-.2,1.2)]
    return z
def free(p,m=0.):                                       # which places (x,y,z) lie outside of every one of them
    ok=np.ones(len(p),bool)
    for n in HOMES:
        q=inn(n,p)
        for a,b,c,d in zones(n,m): ok&=~((q[:,0]>a)&(q[:,0]<b)&(q[:,2]>c)&(q[:,2]<d))
    return ok
