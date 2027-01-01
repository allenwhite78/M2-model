import bpy,sys,math; sys.path.insert(0,'work')
import numpy as np, mats
from mathutils.bvhtree import BVHTree; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/m2/work/car_web.blend'); mats.apply(cycles=False)
obs=[o for o in bpy.data.objects if o.type=='MESH']; bpy.context.view_layer.update()
VV=[];FF=[];n=0
for o in obs:
    if any(k in o.data.materials[0].name for k in('Glass',)) : continue
    if o.name.split('.')[0] in('hood','hoodframe','hoodpad'): continue
    M=np.array(o.matrix_world); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; VV.append(v)
    FF+=[[i+n for i in p.vertices] for p in o.data.polygons]; n+=len(v)
g=len(FF); VV.append(np.array([[-9,-9,0],[9,-9,0],[9,9,0],[-9,9,0]],float)); FF.append([n,n+1,n+2,n+3])
t=BVHTree.FromPolygons(np.vstack(VV).tolist(),FF)
rng=np.random.default_rng(1); K=22; u=(np.arange(K)+.5)/K; ph=np.arange(K)*2.39996; D=np.c_[np.sqrt(u)*np.cos(ph),np.sqrt(u)*np.sin(ph),np.sqrt(1-u)]
def ao(p,nr,R):
    a=np.cross(nr,[0,0,1] if abs(nr[2])<.9 else [1,0,0]); a/=np.linalg.norm(a)+1e-9; b=np.cross(nr,a); W=D@np.array([a,b,nr]); o=Vector(p+nr*.0025); s=0
    for w in W:
        h=t.ray_cast(o,Vector(w),R)
        s+=1 if h[0] is None else min(1,(h[3]/R))**1.0*.75
    return s/K
for o in obs:
    me=o.data; M=np.array(o.matrix_world); N3=M[:3,:3]; at=me.color_attributes.new('AO','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=at; cache={}
    nv=len(me.vertices); co=np.empty(nv*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@N3.T+M[:3,3]; vn=np.empty(nv*3); me.vertices.foreach_get('normal',vn); vn=vn.reshape(-1,3)
    cn=np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); glass='Glass' in me.materials[0].name
    out=np.ones((len(li),4))
    if not glass:
        for l in range(len(li)):
            nr=cn[l]; k=(li[l],round(nr[0]*3),round(nr[1]*3),round(nr[2]*3))
            if k not in cache: cache[k]=ao(co[li[l]],nr,.55)
            out[l,:3]=cache[k]
    at.data.foreach_set('color',out.ravel())
# ground contact texture 5.4 x 2.8m, 270x140
W,H=270,140; im=np.zeros((H,W)); dn=np.array([0,0,1.])
t2=t
for j in range(H):
    for i in range(W): im[j,i]=ao(np.array([-2.7+(i+.5)*.02,-1.4+(j+.5)*.02,.002]),dn,1.2)
from PIL import Image; import cv2
a=np.clip((1-im)*1.25,0,.96); a=cv2.GaussianBlur(a,(0,0),1.4); e=np.minimum(np.minimum(np.arange(W),W-1-np.arange(W))[None]/14,np.minimum(np.arange(H),H-1-np.arange(H))[:,None]/14).clip(0,1); a=cv2.resize(a*e,(W*2,H*2),interpolation=cv2.INTER_CUBIC).clip(0,1)
R=np.zeros((H*2,W*2,4),np.uint8); R[...,3]=(a[::-1]*255); Image.fromarray(R).save('tex/contact.png')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath='/home/claude/m2/work/car.glb',export_format='GLB',export_image_format='NONE',export_normals=True,export_texcoords=True,export_yup=True,export_animations=False,export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True)
