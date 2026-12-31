import bpy,sys,json,cv2,numpy as np
sys.argv=['x','/tmp/c','hero','1','64']; src=open('/home/claude/m2/work/final.py').read().split("P={'hero'")[0]; exec(src)
# crop render from a photo camera : name x0 y0 x1 y1 (photo px)
import ast
JOBS=ast.literal_eval(open('/tmp/jobs').read()); B=json.load(open('work/ba.json')); ims=[]
bpy.data.objects['sun'].hide_render=False
for o in bpy.data.objects:
    if o.name.startswith('T_') and any(k in o.name for k in('Seat','Stand','Conc','Roof','Steel','Panel','Fence')): o.hide_render=True
for n,x0,y0,x1,y1,s in JOBS:
    c=B['cams'][n]; R=cv2.Rodrigues(np.array(c['r']))[0]; loc=-R.T@np.array(c['t']); M=np.eye(4); M[:3,:3]=(np.diag([1,-1,-1])@R).T; M[:3,3]=loc; cam.matrix_world=Matrix(M.tolist()); w,h=c['size']
    cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=c['f']/w*36; r.resolution_x=int(w*s); r.resolution_y=int(h*s); r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x0/w; r.border_max_x=x1/w; r.border_min_y=1-y1/h; r.border_max_y=1-y0/h; sc.cycles.samples=28; r.filepath='/tmp/cr.png'; bpy.ops.render.render(write_still=True)
    a=cv2.imread('/tmp/cr.png'); p=cv2.resize(cv2.imread(f'work/ph/{n}.jpg')[y0:y1,x0:x1],(a.shape[1],a.shape[0])); ims.append(np.hstack([p,a]))
m=max(i.shape[1] for i in ims); cv2.imwrite('/home/claude/m2/work/crop.jpg',np.vstack([cv2.copyMakeBorder(i,0,4,0,m-i.shape[1],cv2.BORDER_CONSTANT) for i in ims]))
