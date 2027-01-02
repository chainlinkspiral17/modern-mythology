"""cyc.py look OUT CAM.. | bake SPP | around X,Y,Z SPP: the room in Cycles. around: what brass, glass and varnish have in them (painted_set.gdshader "around"), all round from one place, root of the light over 4"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import sys,json,bpy,numpy as np,time; sys.path.insert(0,CH2)
from mathutils import Vector,Matrix
t0=time.time(); G=np.load('out/geo.npz'); J=json.load(open('out/room.json')); Z=lambda P:np.column_stack([P[:,0],-P[:,2],P[:,1]]); alb=np.load('out/albedo_small.npy').astype('f'); H,W=alb.shape[:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.max_bounces=6; c.diffuse_bounces=5; c.transparent_max_bounces=8; c.caustics_reflective=c.caustics_refractive=False; sc.view_settings.view_transform='Standard'
CLAY='clay' in sys.argv
def image(n,a): i=bpy.data.images.new(n,a.shape[1],a.shape[0],alpha=False,float_buffer=True); i.colorspace_settings.name='Non-Color'; b=np.ones((*a.shape[:2],4),'f'); b[...,:3]=a[::-1]; i.pixels.foreach_set(b.ravel()); return i
I=image('alb',alb); T=image('to',np.zeros((H,W,3),'f'))
def material(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); a=t.nodes.new('ShaderNodeTexImage'); a.image=I; col=a.outputs[0]
    if CLAY: r=t.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value=(.5,.5,.5,1); col=r.outputs[0]
    d=t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(col,d.inputs[0]); s=d.outputs[0]
    if n in('cloth','leaf','paper'): tr=t.nodes.new('ShaderNodeBsdfTranslucent'); t.links.new(col,tr.inputs[0]); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value={'cloth':.55,'leaf':.42,'paper':.18}[n]; t.links.new(s,mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); s=mx.outputs[0]
    if n=='cloth': tp=t.nodes.new('ShaderNodeBsdfTransparent'); tp.inputs[0].default_value=(1,.86,.66,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.30; t.links.new(s,mx.inputs[1]); t.links.new(tp.outputs[0],mx.inputs[2]); s=mx.outputs[0]
    if n=='glass': tp=t.nodes.new('ShaderNodeBsdfTransparent'); s=tp.outputs[0]
    if n=='stain':                                       # coloured glass: the sun goes through it and takes its colour along; whoever looks at it sees it lit
        g=t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=.8; t.links.new(col,g.inputs[0]); tp=t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(g.outputs[0],tp.inputs[0]); s=tp.outputs[0]
    if n=='glow':
        e=t.nodes.new('ShaderNodeEmission'); t.links.new(col,e.inputs[0]); lp=t.nodes.new('ShaderNodeLightPath'); tp=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs[0],mx.inputs[0]); t.links.new(tp.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); s=mx.outputs[0]
    b=t.nodes.new('ShaderNodeTexImage'); b.image=T; t.nodes.active=b; b.select=True; t.links.new(s,o.inputs[0]); return m
F,K=G['F'],G['K']; me=bpy.data.meshes.new('room'); me.from_pydata(Z(G['P']).tolist(),[],F.tolist()); kinds=['solid','cloth','leaf','paper','glow','glass','stain']; [me.materials.append(material(n)) for n in kinds]
uv=me.uv_layers.new(name='u'); q=G['U'][F.ravel()].copy(); q[:,1]=1-q[:,1]; uv.data.foreach_set('uv',q.astype('f').ravel()); me.polygons.foreach_set('material_index',G['kind'][K].astype(np.int32)); me.polygons.foreach_set('use_smooth',G['smooth'][K]); me.update(); ob=bpy.data.objects.new('room',me); sc.collection.objects.link(ob)
YARD=WORK+'/bayou'                                       # the real yard outside (tools/splat/real/bayou, built first): its oaks, moss and rail stand between the sun and the room, so the light comes in through leaves
if J.get('sky') is None and os.path.exists(YARD+'/leaf.npz'):
    def yard(n,V,F,c,tr):
        m=bpy.data.meshes.new(n); m.from_pydata(Z(V).tolist(),[],F.tolist()); y=bpy.data.materials.new(n); y.use_nodes=True; b=y.node_tree; b.nodes.clear(); o=b.nodes.new('ShaderNodeOutputMaterial'); d=b.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*c,1); l=b.nodes.new('ShaderNodeBsdfTranslucent'); l.inputs[0].default_value=(*c,1); mx=b.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=tr; b.links.new(d.outputs[0],mx.inputs[1]); b.links.new(l.outputs[0],mx.inputs[2]); b.links.new(mx.outputs[0],o.inputs[0]); m.materials.append(y); sc.collection.objects.link(bpy.data.objects.new(n,m))
    L=np.load(YARD+'/leaf.npz'); q=(L['P'][:,2]<17)&(np.abs(L['P'][:,0]-1)<16)&(L['P'][:,2]>.05)&(L['P'][:,1]>-1.2); p,nn,s_,a=L['P'][q].astype(float),L['N'][q].astype(float),L['S'][q],L['A'][q]; nar=np.where(L['K'][q]==5,.3,1.)
    u=np.where(np.abs(nn[:,1:2])>.95,np.array([[1.,0,0]]),np.array([[0,1.,0]])); sd=np.cross(nn,u); sd/=np.linalg.norm(sd,axis=1,keepdims=True); l_=np.cross(nn,sd); al=(sd*np.cos(a)[:,None]+l_*np.sin(a)[:,None])*s_[:,None]; ac=np.cross(nn,al)*.6*nar[:,None]; V=np.stack([p-al,p+ac,p+al,p-ac],1).reshape(-1,3); yard('leaves',V,np.arange(len(V)).reshape(-1,4),(.10,.10,.03),.45)
    w=np.load(YARD+'/wood.npz')['T'].astype(float); w=w[(w[:,:,2].max(1)<17)&(np.abs(w[:,0,0]-1)<16)&(w[:,:,2].min(1)>.05)]; yard('wood',w.reshape(-1,3),np.arange(len(w)*3).reshape(-1,3),(.07,.055,.04),0.)
    S_=np.load(YARD+'/solid.npz'); f=S_['F']; mid=S_['P'][f].mean(1); f=f[(mid[:,2]>.05)&(mid[:,2]<14)&(np.abs(mid[:,0]-1)<15)&(mid[:,1]<2.6)]; u_,i_=np.unique(f,return_inverse=True); yard('ground',S_['P'][u_].astype(float),i_.reshape(-1,3),(.10,.09,.04),0.); print('the yard stands outside',len(V)//4,len(w),len(f))
if os.path.exists('around.py'): exec(open('around.py').read())      # what stands round a thing that stands outdoors: it shades it and throws light back
def lamp(kind,n,at,e,col,**k):
    l=bpy.data.lights.new(n,kind); l.energy=e; l.color=col; [setattr(l,a,b) for a,b in k.items() if a!='face']; o=bpy.data.objects.new(n,l); o.location=(at[0],-at[2],at[1]); sc.collection.objects.link(o)
    if 'face' in k: d=k['face']; o.rotation_euler=Vector((-d[0],d[2],-d[1])).to_track_quat('Z','Y').to_euler()
    return o
if J.get('sky') is None:
    el=np.radians(15.5); way=np.array([.40*np.cos(el),-np.sin(el),-.915*np.cos(el)]); lamp('SUN','sun',(0,3,3),19.,(1,.57,.26),angle=.022,face=tuple(way))
    SK=(1,.55,.27); 
    for at,sx,sy,f,e in (((-1.475,1.52,.02),1.0,1.0,(0,0,-1),1.),((-.32,1.3,.02),.45,1.3,(0,0,-1),1.),((3.135,1.51,.02),.9,1.0,(0,0,-1),1.),((5.0,1.64,-1.52),.46,.76,(-1,0,0),1.),((-.72,1.5,-3.12),.42,1.2,(0,0,1),1.8)): lamp('AREA','sky',at,np.pi*sx*sy*1.0*e,SK,shape='RECTANGLE',size=sx,size_y=sy,face=f)
    lamp('AREA','screen',(5.63,1.35,-2.44),.5,(.70,.82,1.),shape='RECTANGLE',size=.6,size_y=.34,face=(-1,0,0))
else:
    for l in J['suns']: lamp('SUN','sun',(0,3,3),l['e'],l['c'],angle=.022,face=l['way'])
    for l in J['sky']: lamp('AREA','sky',l['at'],np.pi*l['size'][0]*l['size'][1]*l['e'],l['c'],shape='RECTANGLE',size=l['size'][0],size_y=l['size'][1],face=l['face'])
for l in J['lights']: lamp('POINT','l',l['at'],l['w']*1.35,l['c'],shadow_soft_size=l['r'])
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(1,.55,.28,1); bg.inputs['Strength'].default_value=.02 if J.get('sky') is None else .004; bg.inputs['Color'].default_value=(*(J.get('world') or bg.inputs['Color'].default_value)[:3],1); bg.inputs['Strength'].default_value=(J.get('world') or [0,0,0,bg.inputs['Strength'].default_value])[3]; print([i.name for i in bg.inputs],[(l.from_node.name,l.to_node.name) for l in w.node_tree.links])
if sys.argv[1]=='look':
    import os
    if 'off' in os.getcwd(): CF={}
    elif 'din' in os.getcwd() or 'day' in os.getcwd(): sys.path.insert(0,os.getcwd()); from g2 import C as CF,basis
    else: from grid import F as CF,basis
    c.samples=int(next((a[2:] for a in sys.argv if a[:2]=='s='),24)); c.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=1120,630; ca=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',ca); sc.collection.objects.link(co); sc.camera=co; ca.sensor_fit='VERTICAL'; ca.clip_start=.02; sc.view_settings.exposure=float(os.environ.get('EV',.6))
    for a in sys.argv[3:]:
        if a=='clay' or a[:2]=='s=': continue
        if ',' in a: v=list(map(float,a.split(','))); e,l=np.array(v[:3]),np.array(v[3:6]); f=(l-e)/np.linalg.norm(l-e); s=np.cross(f,[0,1,0]); s/=np.linalg.norm(s); R=np.stack([s,np.cross(s,f),-f],1); fov=np.radians(v[6]); n='x%d'%sys.argv.index(a)
        else: e,R,ff=basis(CF[a]); fov=2*np.arctan(576/ff); n=a
        A=np.array([[1,0,0],[0,0,-1],[0,1,0]]); M=Matrix.Identity(4); RR=A@R
        for i in range(3):
            for j in range(3): M[i][j]=RR[i,j]
            M[i][3]=(A@e)[i]
        co.matrix_world=M; ca.angle_y=fov; sc.render.filepath=sys.argv[2]+n+'.png'; bpy.ops.render.render(write_still=True); print(n,round(time.time()-t0),flush=True)
elif sys.argv[1]=='around':
    v=list(map(float,sys.argv[2].split(','))); c.samples=int(sys.argv[3]); c.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=1024,512; sc.view_settings.view_transform='Raw'; ca=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',ca); sc.collection.objects.link(co); sc.camera=co; ca.type='PANO'; ca.panorama_type='EQUIRECTANGULAR' if hasattr(ca,'panorama_type') else ca.cycles.panorama_type; co.location=(v[0],-v[2],v[1]); co.rotation_euler=(np.pi/2,0,0)      # its middle looks to -z, x goes to the right
    sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.render.filepath=os.getcwd()+'/out/around.exr'; bpy.ops.render.render(write_still=True); r=bpy.data.images.load(sc.render.filepath); r.colorspace_settings.name='Non-Color'; W_,H_=r.size; q=np.empty(W_*H_*r.channels,'f'); r.pixels.foreach_get(q); q=q.reshape(H_,W_,-1)[::-1,:,:3]; import cv2; cv2.imwrite('out/around.png',np.clip(np.sqrt(np.maximum(q,0)/4)*255+.5,0,255).astype(np.uint8)[...,::-1]); print('around',q.mean(),np.percentile(q,99.5),q.max(),round(time.time()-t0))
else:
    c.samples=int(sys.argv[2]); c.use_denoising=False; ob.select_set(True); bpy.context.view_layer.objects.active=ob; sc.render.bake.margin=2; sc.render.bake.margin_type='EXTEND'; sc.render.bake.use_clear=True
    many=int(sys.argv[2]); each=16 if many>16 else many; tell='%d %d'%(H,int(os.path.getmtime('out/geo.npz'))); part='out/light_part.npz'; A_=np.zeros((H,W,3),'f'); done=0      # a part at a time, each kept: a bake that was cut short goes on where it was
    if os.path.exists(part):
        z=np.load(part)
        if str(z['tell'])==tell: A_,done=z['sum'].astype('f'),int(z['done'])
    print('from',done,'of',many,flush=True); c.samples=each
    while done<many:
        c.seed=done+1; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); b=np.empty(H*W*4,'f'); T.pixels.foreach_get(b); A_+=b.reshape(H,W,4)[::-1,:,:3]*each; done+=each; np.savez('out/part_.npz',sum=A_,done=done,tell=tell); os.replace('out/part_.npz',part); print('part',done,round(time.time()-t0),flush=True)
    np.save('out/light.npy',(A_/done).astype('f2')); os.remove(part); print('baked',round(time.time()-t0))
