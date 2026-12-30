"""room.py NAME MODEL.glb: a room's model as plain triangles with their colours and the name of the block each belongs to (NAME_glb.npz), for light.py and for finding where a thing stands"""
import sys,numpy as np,trimesh
g=trimesh.load(sys.argv[2]); T=[];C=[];W=[];N=[]
for n in g.graph.nodes_geometry:
    M,k=g.graph[n]; m=g.geometry[k]; v=trimesh.transform_points(m.vertices,M)[m.faces]; c=getattr(m.visual,'material',None); c=np.array(c.baseColorFactor[:3],float)/255 if c is not None and getattr(c,'baseColorFactor',None) is not None else np.ones(3)*.5; T.append(v); C.append(np.tile(c,(len(v),1))); W.append(np.full(len(v),len(N))); N.append(n)
T,C,W=map(np.concatenate,(T,C,W)); np.savez(sys.argv[1]+'_glb.npz',T=T.astype('f4'),C=C.astype('f4'),W=W,N=np.array(N))
