from where import *
import json,numpy as np,grips,rig,hm
from scipy.spatial.transform import Rotation as Ro
b=json.load(open(HERE+'/grips.json'))['pen']; X=rig.skin(grips.V0,grips.W0,grips.r_.pose(b['pose'])); R=np.array(b['axes']).T; c=np.array(b['pos'])-.012*np.array(b['axes'][1])   # pen in the hand
best=[]; f0=np.array([.45,-.12,.88]); f0/=np.linalg.norm(f0)
for yaw in np.radians(np.arange(5,60,5)):
  for pit in np.radians(np.arange(-40,45,4)):
    for rol in np.radians(np.arange(-90,91,4)):
        # hand y forward along yaw; palm down at roll 0
        y=np.array([np.sin(yaw)*np.cos(pit),np.sin(pit),np.cos(yaw)*np.cos(pit)]); z0=np.array([0,-1,0.]); z=z0-y*(z0@y); z/=np.linalg.norm(z); z=Ro.from_rotvec(y*rol).apply(z); H=np.stack([np.cross(y,z),y,z],1)
        P=(X-c)@H.T; low=P[:,1].min(); pen=H@R[:,1]; lean=np.degrees(np.arccos(pen[1]))
        if low<-.0015 or lean>62: continue
        best.append((abs(low-.0005)*400+abs(lean-42)*.02+abs(np.degrees(pit))*.012+abs(np.degrees(yaw)-32)*.01+max(0,pen[2]+.1)*2+max(0,abs(pen[0])-.35)*1.0+max(0,-np.degrees(rol))*.004,low*1000,lean,np.degrees(yaw),np.degrees(pit),np.degrees(rol),pen.round(3).tolist(),y.round(3).tolist(),z.round(3).tolist()))
best.sort(key=lambda a:a[0]); [print(a) for a in best[:6]]; print(len(best))
