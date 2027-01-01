import bpy,sys,math,json,os; sys.path.insert(0,'work')
import numpy as np
from mathutils import Vector,Matrix
import mats
out=sys.argv[1]; views=sys.argv[2].split(','); smp=int(sys.argv[3]); W=int(sys.argv[4])
bpy.ops.wm.open_mainfile(filepath='/home/claude/m2/work/car_eng.blend')
with bpy.data.libraries.load('/home/claude/m2/work/track.blend') as (s,d): d.objects=s.objects
for o in d.objects: bpy.context.scene.collection.objects.link(o)
mats.apply(); sc=bpy.context.scene
# steer front wheels slightly
SUN_AZ=float(os.environ.get('SUN','24'))  # deg from +x towards +y
def world():
    w=bpy.data.worlds.new('w'); sc.world=w; nt=w.node_tree; N=nt.nodes; L=nt.links; N.clear(); o=N.new('ShaderNodeOutputWorld'); E='/home/claude/dl/threejs/examples/textures/equirectangular/'
    # sun in image at u=.5986 ; blender env: u=.5 -> +x?  u = .5 - atan2(y,x)/2pi  (dir +x at centre, +y left)
    rot=(.5-.5986328)*2*math.pi; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rot-math.radians(SUN_AZ)); L.new(tc.outputs['Generated'],mp.inputs[0])
    e1=N.new('ShaderNodeTexEnvironment'); e1.image=bpy.data.images.load('/tmp/env_nosun_s.exr'); e2=N.new('ShaderNodeTexEnvironment'); e2.image=bpy.data.images.load('/tmp/env_vis_s.exr')
    for e in(e1,e2): L.new(mp.outputs[0],e.inputs[0]); e.interpolation='Linear'
    b1=N.new('ShaderNodeBackground'); b1.inputs[1].default_value=1.55; L.new(e1.outputs[0],b1.inputs[0]); b2=N.new('ShaderNodeBackground'); b2.inputs[1].default_value=1.; L.new(e2.outputs[0],b2.inputs[0]); lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(b1.outputs[0],mx.inputs[1]); L.new(b2.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    s=bpy.data.lights.new('sun','SUN'); s.energy=5.2; s.color=(1,.80,.58); s.angle=math.radians(.8); so=bpy.data.objects.new('sun',s); sc.collection.objects.link(so); el=math.radians(13); az=math.radians(SUN_AZ); so.rotation_euler=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
import cv2
if not os.path.exists('/tmp/env_nosun_s.exr'):
    os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
def prep():
    E='/home/claude/dl/threejs/examples/textures/equirectangular/'
    h=cv2.imread(E+'spruit_sunrise_1k.hdr',-1).astype(np.float32); m=h.max(2); k=np.minimum(1,9/np.maximum(m,1e-6)); a=h*k[...,None]
    j=cv2.imread(E+'spruit_sunrise_4k.hdr.jpg').astype(np.float32)/255; lin=np.where(j<.04045,j/12.92,((j+.055)/1.055)**2.4).astype(np.float32); H=cv2.resize(a,(4096,2048),interpolation=cv2.INTER_CUBIC); lh=cv2.GaussianBlur(H,(0,0),4).mean(2); lj=cv2.GaussianBlur(lin,(0,0),4).mean(2); r=np.clip(lh/np.maximum(lj,1e-3),.2,9); r=cv2.GaussianBlur(r,(0,0),6); vis=lin*r[...,None]
    def save(im,p):
        i=bpy.data.images.new('t',im.shape[1],im.shape[0],float_buffer=True); px=np.ones((*im.shape[:2],4),np.float32); px[...,:3]=im[::-1,:,::-1]; i.pixels.foreach_set(px.ravel()); i.filepath_raw=p; i.file_format='OPEN_EXR'; i.save(); bpy.data.images.remove(i)
    save(a,'/tmp/env_nosun_s.exr'); save(vis,'/tmp/env_vis_s.exr')
if not os.path.exists('/tmp/env_vis_s.exr'): prep()
world()
il=bpy.data.lights.new('cl','AREA'); il.size=.35; il.energy=5; il.color=(1,.93,.84); ilo=bpy.data.objects.new('cl',il); sc.collection.objects.link(ilo); ilo.location=(.02,0,1.27); ilo.hide_render=True; ilo.visible_camera=False if hasattr(ilo,'visible_camera') else None
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=smp; c.use_denoising=True; c.max_bounces=8; c.transparent_max_bounces=16; c.transmission_bounces=8; c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXP','.15'))
r.resolution_x=W; r.resolution_y=int(W*9/16)

cam.location=(5.6,3.1,1.02); cam.rotation_euler=(Vector((.45,-.05,.62))-Vector((5.6,3.1,1.02))).to_track_quat('-Z','Y').to_euler(); cd.lens=42; cd.clip_end=2000
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m2/work/m2_scene.blend',compress=True)
