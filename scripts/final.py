import bpy,sys,math,json,os; sys.path.insert(0,'work')
import numpy as np
from mathutils import Vector,Matrix
import mats
out=sys.argv[1]; views=sys.argv[2].split(','); smp=int(sys.argv[3]); W=int(sys.argv[4])
bpy.ops.wm.open_mainfile(filepath='/home/claude/m2/work/car.blend')
with bpy.data.libraries.load('/home/claude/m2/work/track.blend') as (s,d): d.objects=s.objects
for o in d.objects: bpy.context.scene.collection.objects.link(o)
mats.apply(); sc=bpy.context.scene
# steer front wheels slightly
SUN_AZ=float(os.environ.get('SUN','24'))  # deg from +x towards +y
def world():
    w=bpy.data.worlds.new('w'); sc.world=w; nt=w.node_tree; N=nt.nodes; L=nt.links; N.clear(); o=N.new('ShaderNodeOutputWorld'); E='/home/claude/dl/threejs/examples/textures/equirectangular/'
    # sun in image at u=.5986 ; blender env: u=.5 -> +x?  u = .5 - atan2(y,x)/2pi  (dir +x at centre, +y left)
    rot=(.5-.5986328)*2*math.pi; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rot-math.radians(SUN_AZ)); L.new(tc.outputs['Generated'],mp.inputs[0])
    e1=N.new('ShaderNodeTexEnvironment'); e1.image=bpy.data.images.load('/tmp/env_nosun.exr'); e2=N.new('ShaderNodeTexEnvironment'); e2.image=bpy.data.images.load('/tmp/env_vis.exr')
    for e in(e1,e2): L.new(mp.outputs[0],e.inputs[0]); e.interpolation='Linear'
    b1=N.new('ShaderNodeBackground'); b1.inputs[1].default_value=1.55; L.new(e1.outputs[0],b1.inputs[0]); b2=N.new('ShaderNodeBackground'); b2.inputs[1].default_value=1.; L.new(e2.outputs[0],b2.inputs[0]); lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(b1.outputs[0],mx.inputs[1]); L.new(b2.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    s=bpy.data.lights.new('sun','SUN'); s.energy=5.2; s.color=(1,.80,.58); s.angle=math.radians(.8); so=bpy.data.objects.new('sun',s); sc.collection.objects.link(so); el=math.radians(13); az=math.radians(SUN_AZ); so.rotation_euler=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
import cv2
if not os.path.exists('/tmp/env_nosun.exr'):
    os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
def prep():
    E='/home/claude/dl/threejs/examples/textures/equirectangular/'
    h=cv2.imread(E+'spruit_sunrise_1k.hdr',-1).astype(np.float32); m=h.max(2); k=np.minimum(1,9/np.maximum(m,1e-6)); a=h*k[...,None]
    j=cv2.imread(E+'spruit_sunrise_4k.hdr.jpg').astype(np.float32)/255; lin=np.where(j<.04045,j/12.92,((j+.055)/1.055)**2.4).astype(np.float32); H=cv2.resize(a,(4096,2048),interpolation=cv2.INTER_CUBIC); lh=cv2.GaussianBlur(H,(0,0),4).mean(2); lj=cv2.GaussianBlur(lin,(0,0),4).mean(2); r=np.clip(lh/np.maximum(lj,1e-3),.2,9); r=cv2.GaussianBlur(r,(0,0),6); vis=lin*r[...,None]
    def save(im,p):
        i=bpy.data.images.new('t',im.shape[1],im.shape[0],float_buffer=True); px=np.ones((*im.shape[:2],4),np.float32); px[...,:3]=im[::-1,:,::-1]; i.pixels.foreach_set(px.ravel()); i.filepath_raw=p; i.file_format='OPEN_EXR'; i.save(); bpy.data.images.remove(i)
    save(a,'/tmp/env_nosun.exr'); save(vis,'/tmp/env_vis.exr')
if not os.path.exists('/tmp/env_vis.exr'): prep()
world()
il=bpy.data.lights.new('cl','AREA'); il.size=.35; il.energy=5; il.color=(1,.93,.84); ilo=bpy.data.objects.new('cl',il); sc.collection.objects.link(ilo); ilo.location=(.02,0,1.27); ilo.hide_render=True; ilo.visible_camera=False if hasattr(ilo,'visible_camera') else None
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=smp; c.use_denoising=True; c.max_bounces=8; c.transparent_max_bounces=16; c.transmission_bounces=8; c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXP','.15'))
r.resolution_x=W; r.resolution_y=int(W*9/16)
P={'bay':((3.05,-.55,1.75),(1.35,-.02,.78),34,8),'bayt':((2.25,.0,1.62),(1.36,0,.80),24,9),'hoodup':((5.2,2.9,1.35),(.7,-.05,.85),40,5),'hero':((5.6,3.1,1.02),(.45,-.05,.62),42,3.2),'front':((6.0,-1.6,.75),(.6,-.05,.66),45,4),'rear':((-5.5,3.0,1.25),(-.4,-.05,.64),42,4),'rear2':((-5.4,-2.7,1.05),(-.5,0,.66),42,4),'side':((.3,8.6,1.15),(0,0,.66),50,5.6),'high':((7.6,-5.2,3.2),(-.6,-.2,.4),35,5.6),'wheel':((-2.55,2.35,.62),(-1.32,.84,.40),52,3.5),'nose':((3.75,1.25,.78),(1.95,.28,.55),50,3.5),'cab':((-.50,-1.60,1.30),(.30,-.12,.74),27,8),'lamp':((-3.7,1.75,1.0),(-2.05,.62,.80),58,3.5)}
def lights(on):
    for n,v in(('LightRing',14),('LightBrow',1.4),('TailLamp',5),('Gauges',1.5),('Screen',1.5),('StartLight',9)):
        m=bpy.data.materials.get(n)
        if not on and n in('LightBrow','LightRing'): v=.10; 
        for b in m.node_tree.nodes:
            if b.type=='BSDF_PRINCIPLED': b.inputs['Emission Strength'].default_value=v if (on or n in('LightBrow','LightRing')) else 0
def strut(op):
    for o in [o for o in bpy.data.objects if o.name.startswith('ST_')]: bpy.data.objects.remove(o)
    if not op: return
    bpy.context.view_layer.update(); Mh=bpy.data.objects['HOOD'].matrix_world
    for s_ in(1,-1):
        a=Vector((.93,s_*.655,.83)); b=Mh@Vector((1.22-.78,s_*.640,.880-.93))
        for r_,u0,u1,m_ in((.0105,0,.55,'BlackSatin'),(.005,.5,1,'Silver')):
            p0=a.lerp(b,u0);p1=a.lerp(b,u1); bpy.ops.mesh.primitive_cylinder_add(radius=r_,depth=(p1-p0).length,location=(p0+p1)/2); o=bpy.context.object; o.name='ST_'; o.rotation_euler=(p1-p0).to_track_quat('Z','Y').to_euler(); o.data.materials.append(bpy.data.materials[m_])
for v in views:
    n=v.rstrip('*+h') if v not in P else v; lights('*' in v)
    for s_,nm in((1,'DOOR_L'),(-1,'DOOR_R')): bpy.data.objects[nm].rotation_euler=(0,0,s_*math.radians(-58) if '+' in v and s_<0 else 0)
    ilo.hide_render='+' not in v
    ho=bpy.data.objects['HOOD']; op='h' in v[len(n):]; ho.rotation_euler=(0,math.radians(-58) if op else 0,0); ho.location=(.78+(.05 if op else 0),0,.93+(.075 if op else 0)); strut(op)
    p,t,f,st=P[n]; cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cd.lens=f; cd.dof.use_dof=True; cd.dof.aperture_fstop=st; cd.dof.focus_distance=(Vector(t)-Vector(p)).length-.7; cd.clip_end=2000
    r.filepath=f'{out}_{n}.png'; bpy.ops.render.render(write_still=True)
