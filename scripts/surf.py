import numpy as np,bpy,bmesh,json,sys
sys.path.insert(0,'work')
import importlib,cage; importlib.reload(cage)
def subd(vv,ff,lev,crease=()):
    me=bpy.data.meshes.new('c'); me.from_pydata(vv.tolist(),[],ff); me.update(calc_edges=True)
    if crease:
        a=me.attributes.new('crease_edge','FLOAT','EDGE'); d=dict(crease)
        for i,e in enumerate(me.edges): a.data[i].value=d.get(tuple(sorted(e.vertices)),0.)
    ob=bpy.data.objects.new('c',me); bpy.context.scene.collection.objects.link(ob)
    m=ob.modifiers.new('m','MIRROR'); m.use_axis=(False,True,False); m.use_clip=True; m.merge_threshold=1e-5
    s=ob.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=lev; s.use_limit_surface=True; s.quality=4
    dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg); m2=bpy.data.meshes.new_from_object(ev)
    n=len(m2.vertices); V=np.empty(n*3); m2.vertices.foreach_get('co',V); 
    bpy.data.objects.remove(ob); return m2,V.reshape(-1,3)
def body(lev=4,it=6,k=.75):
    keys,tv,ff=cage.build(); c=tv.copy()
    idx={kk:i for i,kk in enumerate(keys)}
    cr={}
    for q in ff:
        for a,b in zip(q,q[1:]+q[:1]):
            ka,kb=keys[a],keys[b]
            w=0
            if ka[0]==kb[0]=='b' and ka[2]==kb[2]: w={7:.35,2:.45}.get(ka[2],0) if 4<ka[1]<22 else ({5:.5,9:.6,6:.35}.get(ka[2],0) if ka[1]>=22 else 0)
            if w: cr[tuple(sorted((a,b)))]=w
    cen=[i for i in range(len(tv)) if tv[i,1]==0]
    for _ in range(it):
        m,V=subd(c,ff,1,cr.items()); d=tv-V[:len(tv)]; c+=k*d; c[cen,1]=0; bpy.data.meshes.remove(m)
    print('fit max err mm',np.abs(d).max()*1000)
    m,V=subd(c,ff,lev,cr.items()); return m,V
