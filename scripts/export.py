import bpy,sys,math,json; sys.path.insert(0,'work')
import numpy as np, mats
which=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=f'/home/claude/m2/work/{"car_web" if which=="car" else "track"}.blend')
mats.apply(cycles=False)
from mathutils import Matrix
C=bpy.context
# drop procedural 'Mix' tint nodes for gltf: factor only
def uvs(o): 
    if not o.data.uv_layers: return
if which=='car':
    # dedupe wheels: left/right share by mirrored geometry -> keep; merge static parts by material
    stat=[o for o in bpy.data.objects if o.type=='MESH' and o.parent is None]
    from collections import defaultdict
    sys.argv=['x']; 
    for o in stat: 
        for l in o.data.uv_layers: pass
else: stat=[o for o in bpy.data.objects if o.type=='MESH']
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=f'/home/claude/m2/work/{which}.glb',export_format='GLB',export_image_format='NONE',export_apply=False,export_normals=True,export_texcoords=True,export_tangents=False,export_yup=True,export_materials='EXPORT',export_animations=False,export_cameras=False,export_lights=False)
