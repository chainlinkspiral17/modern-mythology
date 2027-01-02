"""cover.py (lots): corners that lie under another piece take their neighbours' light"""
import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; import build as B
S=np.load('solid.npz'); P,N,F=S['P'].astype(float),S['N'].astype(float),S['F']; T=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True); C=np.zeros(len(P),bool); O=P+N*.003
for i in np.where(B.off(P[:,[0,2]])<26)[0]:
    h=T.ray_cast(Vector(O[i]),Vector(N[i]),.09)
    if h[0] is not None: C[i]=True
np.save('covered.npy',C); print(C.sum(),'covered')
