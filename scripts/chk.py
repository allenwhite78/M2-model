import sys; sys.path.insert(0,'work')
import surf,overlay as O,numpy as np,cv2,json
m,V=surf.body(3)
F=np.array([list(p.vertices) for p in m.polygons]); a,b,c,d=V[F[:,0]],V[F[:,1]],V[F[:,2]],V[F[:,3]]; N=np.cross(c-a,d-b); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
print('outward?',(N*(V[F].mean(1)-[0,0,.6])).sum(1).mean())
if (N*(V[F].mean(1)-[0,0,.6])).sum(1).mean()<0:N=-N
from mathutils.bvhtree import BVHTree; from mathutils import Vector
t=BVHTree.FromPolygons(V.tolist(),F.tolist())
for k,p in O.B['pts'].items():
    if k in('gF','gR','FW','RW','antT','exI','exO','lip','pfT','pfB'): continue
    h=t.find_nearest(Vector(p)); s=Vector(p)-h[0]
    if h[3]>.009: print(k,[round(q*1000) for q in s],end='; ')
print()
ims=[O.shade(n,V,F,N,.45) for n in sys.argv[1:]]
H=max(i.shape[0] for i in ims); cv2.imwrite('work/chk.jpg',np.hstack([cv2.copyMakeBorder(i,0,H-i.shape[0],0,6,cv2.BORDER_CONSTANT) for i in ims]))
