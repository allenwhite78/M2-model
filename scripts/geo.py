import bpy,bmesh,numpy as np,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union
import shapely.affinity as aff
from scipy.interpolate import splprep,splev
C=bpy.context
def coll(): return C.scene.collection
def mk(name,V,F,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.validate(); me.update()
    ob=bpy.data.objects.new(name,me); coll().objects.link(ob)
    if smooth: me.shade_smooth()
    if mat: me.materials.append(M(mat))
    return ob
MATS={}
def M(n):
    if n not in MATS: MATS[n]=bpy.data.materials.get(n) or bpy.data.materials.new(n)
    return MATS[n]
def dele(o): 
    me=o.data; bpy.data.objects.remove(o); 
    if me.users==0: bpy.data.meshes.remove(me)
def dup(o,n=None):
    q=o.copy(); q.data=o.data.copy(); q.name=n or o.name; coll().objects.link(q); return q
def boolean(o,cut,op='DIFFERENCE',solver='MANIFOLD'):
    m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=cut; m.solver=solver
    dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old=o.data; o.modifiers.clear(); o.data=me; me.name=o.name
    if old.users==0: bpy.data.meshes.remove(old)
    return o
def verts(o):
    n=len(o.data.vertices); a=np.empty(n*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setv(o,V): o.data.vertices.foreach_set('co',np.asarray(V,float).ravel()); o.data.update()
def join(obs,name):
    obs=[o for o in obs if o]
    if any(o.data.uv_layers for o in obs):
        for o in obs:
            if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    C.view_layer.update()
    for o in C.view_layer.objects:
        if o: o.select_set(False)
    for o in obs: o.select_set(True)
    C.view_layer.objects.active=obs[0]; bpy.ops.object.join(); obs[0].name=name; obs[0].data.name=name; return obs[0]
def mirror(o,name=None):
    q=dup(o,name or o.name.replace('_L','_R')); V=verts(q); V[:,1]*=-1; setv(q,V); q.data.flip_normals()
    if o.data.has_custom_normals:
        pass
    return q
def smooth_closed(P,n=80,s=0,closed=True):
    P=np.asarray(P,float); P=P[~np.isnan(P).any(1)]
    if closed: P=np.vstack([P,P[:1]])
    tck,u=splprep(P.T,s=s,per=closed,k=min(3,len(P)-1)); return np.array(splev(np.linspace(0,1,n,endpoint=not closed),tck)).T
def corner_smooth(P,r=.012,closed=True,res=6):
    """round corners of 2d polygon"""
    p=Polygon(P); return np.array(p.buffer(-r,quad_segs=res).buffer(2*r,quad_segs=res).buffer(-r,quad_segs=res).exterior.coords)[:-1]
class Frame:
    def __init__(s,d,up=(0,0,1)):
        s.d=np.array(d,float); s.d/=np.linalg.norm(s.d); up=np.array(up,float); s.u=np.cross(up,s.d); s.u/=np.linalg.norm(s.u); s.v=np.cross(s.d,s.u)
    def to(s,P): P=np.asarray(P,float); return np.c_[P@s.u,P@s.v]
    def w(s,P): return np.asarray(P,float)@s.d
    def back(s,uv,w): uv=np.asarray(uv,float); return uv[:,:1]*s.u+uv[:,1:2]*s.v+np.asarray(w).reshape(-1,1)*s.d
def tri2d(poly,inner=None,h=None):
    """triangulate shapely polygon (with holes), optional interior spacing h; returns verts2d,faces"""
    polys=poly.geoms if hasattr(poly,'geoms') else [poly]
    VV=[];FF=[]
    for p in polys:
        if p.is_empty or p.area<1e-9: continue
        if h: p=p.segmentize(h)
        pts=[];faces=[]
        def ring(r,rev):
            c=list(r.coords)[:-1]; a=sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c)))
            if (a<0)!=rev: c=c[::-1]
            s=len(pts); pts.extend(c); faces.append(list(range(s,len(pts))))
        ring(p.exterior,False)
        for r in p.interiors: ring(r,True)
        if h:
            x0,y0,x1,y1=p.bounds; q=p.buffer(-h*.45)
            for x in np.arange(x0+h/2,x1,h):
                for y in np.arange(y0+h/2,y1,h):
                    if q.contains(Point(x,y)): pts.append((x,y))
        v,_,f,*_=delaunay_2d_cdt([Vector(a) for a in pts],[],faces,3 if p.interiors else 1,1e-7)
        off=len(VV); VV+= [tuple(a) for a in v]; 
        for t in f:
            cx=sum(v[i][0] for i in t)/len(t);cy=sum(v[i][1] for i in t)/len(t)
            if p.interiors and any(Polygon(r).contains(Point(cx,cy)) for r in p.interiors): continue
            FF.append([i+off for i in t])
    return np.array(VV),FF
def prism(poly,fr,w0,w1,name='p'):
    """closed solid from 2d polygon"""
    obs=[]
    V=[];F=[]
    for p in (poly.geoms if hasattr(poly,'geoms') else [poly]):
        v,f=tri2d(p); n=len(v); o=len(V)
        lo=fr.back(v,np.full(n,w0)); hi=fr.back(v,np.full(n,w1)); V+=lo.tolist()+hi.tolist()
        F+=[[i+o for i in t[::-1]] for t in f]+[[i+n+o for i in t] for t in f]
        cnt={}
        for t in f:
            for a,b in zip(t,t[1:]+t[:1]): cnt[(a,b)]=1
        for (a,b) in list(cnt):
            if (b,a) not in cnt: F.append([a+o,b+o,b+n+o,a+n+o])
    return mk(name,V,F,smooth=False)
class Skin:
    """reference skin: ray sampling & normals"""
    def __init__(s,V,F):
        s.V=V; s.F=F; s.t=BVHTree.FromPolygons(V.tolist(),F.tolist())
        a,b,c,d=[V[F[:,i]] for i in range(4)]; fn=np.cross(c-a,d-b); vn=np.zeros_like(V)
        for i in range(4): np.add.at(vn,F[:,i],fn)
        s.vn=vn/np.linalg.norm(vn,axis=1)[:,None]
    def hit(s,uv,fr,start=6.):
        out=[]
        for q in fr.back(uv,np.full(len(uv),start)):
            h=s.t.ray_cast(Vector(q),Vector(-fr.d)); out.append(np.nan if h[0] is None else np.dot(h[0],fr.d))
        w=np.array(out); 
        if np.isnan(w).any():
            g=~np.isnan(w); 
            if g.any(): w[~g]=np.interp(np.where(~g)[0],np.where(g)[0],w[g])
        return w
    def normal(s,p):
        h=s.t.find_nearest(Vector(p)); f=s.F[h[2]]; w=1/(np.linalg.norm(s.V[f]-np.array(h[0]),axis=1)**2+1e-9); n=(s.vn[f]*w[:,None]).sum(0); return n/np.linalg.norm(n),h[3]
def set_normals(o,skin,tol=.0035,ang=.62,offset=0.):
    """custom normals from smooth skin where faces lie on it; sharp elsewhere"""
    me=o.data; V=verts(o); N=[None]*len(V); D=[9]*len(V)
    for i,p in enumerate(V): N[i],D[i]=skin.normal(p)
    out=np.zeros((len(me.loops),3))
    for p in me.polygons:
        fn=np.array(p.normal)
        for l in p.loop_indices:
            v=me.loops[l].vertex_index
            out[l]=N[v] if D[v]<tol+offset and N[v]@fn>ang else (-N[v] if D[v]<.03 and -N[v]@fn>.9 else fn)
    me.shade_smooth(); me.normals_split_custom_set([tuple(n) for n in out]); return o
def plate(poly,fr,wfn,th,name,mat,h=None,smooth=False):
    """thin plate from 2d polygon w/ holes following depth function wfn(uv)->w, thickness th inwards"""
    v,f=tri2d(poly,h=h); n=len(v); w=wfn(v); V=fr.back(v,w).tolist()+fr.back(v,w-th).tolist(); F=[t for t in f]+[[i+n for i in t[::-1]] for t in f]; e={}
    for t in f:
        for a,b in zip(t,t[1:]+t[:1]): e[(a,b)]=1
    # duplicate side verts for crisp edges
    for (a,b) in e:
        if (b,a) not in e: k=len(V); V+=[V[a],V[b],V[b+n],V[a+n]]; F.append([k+1,k,k+3,k+2])
    return mk(name,V,F,mat,smooth)
def ribbon(P,vec,name,mat,closed=True):
    P=np.asarray(P,float);n=len(P);Q=P+np.asarray(vec,float); V=np.vstack([P,Q]); F=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n if closed else n-1)]
    o=mk(name,V,F,mat); return o
def tube(P,r,name,mat,seg=10,closed=False,flat=None):
    P=np.asarray(P,float); n=len(P); T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12
    up=np.array([0,0,1.]) if abs(T[:,2]).mean()<.8 else np.array([1.,0,0]); V=[];F=[]
    rr=np.broadcast_to(r,(n,))
    for i in range(n):
        a=np.cross(up,T[i]); a/=np.linalg.norm(a)+1e-12; b=np.cross(T[i],a)
        for k in range(seg): t=2*math.pi*k/seg; V.append(P[i]+rr[i]*(math.cos(t)*a+math.sin(t)*b*(flat or 1)))
    for i in range(n if closed else n-1):
        for k in range(seg): F.append([i*seg+k,i*seg+(k+1)%seg,((i+1)%n)*seg+(k+1)%seg,((i+1)%n)*seg+k])
    if not closed: F+= [list(range(seg))[::-1],[(n-1)*seg+k for k in range(seg)]]
    return mk(name,V,F,mat)
def lathe(prof,name,mat,seg=96,axis='y'):
    """prof [(r,h)] revolve around y"""
    n=len(prof); V=[];F=[]
    for i in range(seg):
        t=2*math.pi*i/seg
        for r,h in prof: V.append((r*math.cos(t),h,r*math.sin(t)))
    for i in range(seg):
        for j in range(n-1): F.append([i*n+j,i*n+j+1,((i+1)%seg)*n+j+1,((i+1)%seg)*n+j])
    return mk(name,V,F,mat)
def rbox(c,s,r=.01,name='box',mat=None,rot=None,seg=3,sub=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
    for v in bm.verts: v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,min(s)*.49),segments=seg,profile=.5,affect='EDGES')
    if rot is not None: bmesh.ops.rotate(bm,verts=bm.verts,matrix=Matrix(rot) if not isinstance(rot,tuple) else (Matrix.Rotation(rot[2],3,'Z')@Matrix.Rotation(rot[1],3,'Y')@Matrix.Rotation(rot[0],3,'X')))
    bmesh.ops.translate(bm,verts=bm.verts,vec=c); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); o=bpy.data.objects.new(name,me); coll().objects.link(o)
    if mat: me.materials.append(M(mat))
    return o
def subsurf(V,F,lev,name,mat,creases=None):
    o=mk(name,V,F,mat); 
    if creases:
        a=o.data.attributes.new('crease_edge','FLOAT','EDGE')
        for i,e in enumerate(o.data.edges): a.data[i].value=creases.get(tuple(sorted(e.vertices)),0)
    m=o.modifiers.new('s','SUBSURF'); m.levels=lev; dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; me.shade_smooth(); return o
