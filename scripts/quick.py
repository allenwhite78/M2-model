import bpy,sys,math,json,cv2; sys.path.insert(0,'work')
import numpy as np
from mathutils import Vector,Matrix
a=sys.argv; blend,out=a[1],a[2]; views=a[3].split(','); smp=int(a[4]) if len(a)>4 else 24; W=int(a[5]) if len(a)>5 else 800
bpy.ops.wm.open_mainfile(filepath=blend); sc=bpy.context.scene
def mat(n,bc,me=0,ro=.5,coat=0,tr=0,em=None,al=1):
    m=bpy.data.materials.get(n)
    if not m: return
    m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); 
    if not b: return
    b.inputs['Base Color'].default_value=(*bc,1); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=ro; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Transmission Weight'].default_value=tr
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=1
    b.inputs['Alpha'].default_value=al
import mats; mats.apply()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; e=w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load('/home/claude/dl/threejs/examples/textures/equirectangular/spruit_sunrise_1k.hdr'); w.node_tree.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.2
bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.12,.12,.12,1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8; g.data.materials.append(gm)
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
sc.render.engine='CYCLES'; sc.cycles.samples=smp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.cycles.max_bounces=6
P={'fl':((4.6,2.6,1.25),(.5,0,.6),40),'fr':((4.6,-2.6,1.25),(.5,0,.6),40),'side':((0,8,1.0),(0,0,.65),50),'rl':((-4.8,2.9,1.45),(-.6,0,.65),42),'rr':((-4.6,-2.6,1.3),(-.6,0,.65),42),'front':((6.2,0,.95),(0,0,.62),45),'rear':((-6.4,0,1.1),(0,0,.7),45),'nose':((3.4,1.5,.8),(1.7,.35,.5),45),'tail':((-3.6,1.7,1.0),(-1.9,.4,.72),45),'top':((0,0.01,9),(0,0,0),50),'int':((.1,2.0,1.35),(.15,-.1,.75),28),'z1':((3.0,.9,1.35),(1.93,.45,.74),75),'z2':((2.6,2.3,.9),(1.55,.82,.68),75),'mir':((1.5,1.75,1.25),(.25,.85,1.0),70),'wip':((2.2,1.0,1.7),(.6,0,1.05),60),'wheel':((1.6,2.4,.5),(1.35,.8,.36),50)}
ims=[]; BA=json.load(open('work/ba.json'))
for v in views:
    if v in P:
        p,t,f=P[v]; cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cd.lens=f; cd.sensor_width=36; sc.render.resolution_x=W; sc.render.resolution_y=int(W*.62)
    else:
        c=BA['cams'][v]; R=cv2.Rodrigues(np.array(c['r']))[0]; loc=-R.T@np.array(c['t']); M=np.eye(4); M[:3,:3]=(np.diag([1,-1,-1])@R).T; M[:3,3]=loc; cam.matrix_world=Matrix(M.tolist()); w_,h_=c['size']; cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=c['f']/w_*36; sc.render.resolution_x=int(W*(w_/2016)); sc.render.resolution_y=int(sc.render.resolution_x*h_/w_)
    sc.render.filepath=f'/tmp/q_{v}.png'; bpy.ops.render.render(write_still=True); im=cv2.imread(sc.render.filepath)
    if v in BA['cams']: ph=cv2.resize(cv2.imread(f'work/ph/{v}.jpg'),(im.shape[1],im.shape[0])); im=np.hstack([ph,im])
    ims.append(im); cd.sensor_fit='AUTO'
H=max(i.shape[0] for i in ims); ims=[cv2.copyMakeBorder(i,0,H-i.shape[0],0,4,cv2.BORDER_CONSTANT) for i in ims]
n=2 if len(ims)>1 else 1; mw=max(i.shape[1] for i in ims); ims=[cv2.copyMakeBorder(i,0,0,0,mw-i.shape[1],cv2.BORDER_CONSTANT) for i in ims]
while len(ims)%n: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]),[cv2.IMWRITE_JPEG_QUALITY,90])
