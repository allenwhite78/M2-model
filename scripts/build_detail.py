# ================= inner faces dark
def arch(c):
    return c.z>.15 and abs(c.y)>.6 and (abs(math.hypot((c.x-1.33)/.405,(c.z-.325)/.374)-1)<.035 or abs(math.hypot((c.x+1.36)/.392,(c.z-.325)/.386)-1)<.035)
def inner(o,mat='Headliner'):
    me=o.data; me.materials.append(M(mat)); k=len(me.materials)-1; Vv=verts(o)
    me.materials.append(M('Gap')); g=k+1; wall=(o.name!='door_L'); vd=[SK.normal(v_)[1] for v_ in Vv]
    for p in me.polygons:
        n,d=SK.normal(np.array(p.center)); q=np.dot(n,p.normal)
        if d>.008 and q<-.3: p.material_index=k
        elif wall and q<.985 and max(vd[i] for i in p.vertices)>.0012 and not arch(p.center): p.material_index=g
for o in (B,DR,L): inner(o)
inner(H,'PaintInner')
def disk(c,fr,r,name,mat,off=0,seg=48):
    a=np.arange(seg)*2*math.pi/seg; uv=fr.to([c])[0]+r*np.c_[np.cos(a),np.sin(a)]; w=fr.w(np.array([c]))[0]+off
    o=mk(name,fr.back(uv,np.full(seg,w)),[list(range(seg))],mat); return o
def uvmap(o,fn):
    me=o.data; u=me.uv_layers.new(name='UVMap'); Vv=verts(o); q=fn(Vv)
    for l in me.loops: u.data[l.index].uv=q[l.vertex_index]
    return o
def badge(c,d,r,name,mat,th=.004):
    fr=Frame(d); o=disk(c,fr,r,name,mat,th); cc=fr.to([c])[0]; uvmap(o,lambda V_:(fr.to(V_)-cc)/(2*r*1.03)+.5)
    s=lathe([(r*1.0,-.004),(r*1.0,th-.0006),(r*.985,th+.0004),(r*.95,th-.0002)],'bz','Chrome',48); v=verts(s); setv(s,fr.back(np.c_[v[:,0],v[:,2]]+cc,v[:,1]+fr.w(np.array([c]))[0])); return add(join([o,s],name))
def on(y,z,fr): s=fr.to([(0,1,0)])[0,0]; uv=np.array([[s*y,z]]); return fr.back(uv,SK.hit(uv,fr))[0]
p=on(0,.748,fF); n,_=SK.normal(p); badge(p,n,.041,'badgeF','BadgeRear')
p=on(0,.967,fR); n,_=SK.normal(p); badge(p,n,.041,'badgeR','BadgeRear')
# plates
def nplate(tl,bl,mat,name,back):
    c=(np.array(tl)+np.array(bl))/2; up=np.array(tl)-np.array(bl); up/=np.linalg.norm(up); d=np.cross([0,1,0],up)*back; d/=np.linalg.norm(d); fr=Frame(d,up); uvc=fr.to([c])[0]; w=fr.w(np.array([c]))[0]
    rr=Polygon(box(-.26,-.0555,.26,.0555).buffer(-.006).buffer(.006,quad_segs=5).exterior); q=aff.translate(rr,*uvc)
    a=plate(q,fr,lambda v:np.full(len(v),w+.0012),.0011,name,mat); uvmap(a,lambda V_:(fr.to(V_)-uvc)/[.52,.111]+.5)
    b=plate(q.buffer(.004),fr,lambda v:np.full(len(v),w),.012,name+'h','BlackSatin'); add(a);add(b); return fr,uvc,w
nplate((2.168,0,.483),(2.171,0,.372),'PlateFront','plateF',1); nplate((-2.181,0,.888),(-2.203,0,.779),'PlateRear','plateR',-1)
# text badges
def text(s,font,size,c,d,up,mat,name,th=.0015,shear=.25,right=None):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=s; cu.font=bpy.data.fonts.load(font); cu.size=size; cu.extrude=th; cu.shear=shear; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.resolution_u=4
    t=bpy.data.objects.new(name,cu); coll().objects.link(t); fr=Frame(d,up); t.matrix_world=Matrix(np.block([[np.c_[fr.u,fr.v,fr.d],np.array(c).reshape(3,1)],[0,0,0,1]]).tolist())
    dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); me.transform(t.matrix_world); bpy.data.objects.remove(t); o=bpy.data.objects.new(name,me); coll().objects.link(o); me.materials.clear(); me.materials.append(M(mat)); return add(o)
HV='/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'; import os.path
if not os.path.exists(HV): HV='/usr/share/fonts/opentype/inter/InterDisplay-MediumItalic.otf'
def m2badge(c,d,up,s,sub=True,ink='BlackGloss'):
    fr=Frame(d,up); c=np.array(c)+fr.d*.002
    for i,m_ in enumerate(('MBlue','MNavy','MRed')):
        q=Polygon([(0,0),(.0075*s,0),(.0135*s,.022*s),(.006*s,.022*s)]); q=aff.translate(q,(-.050+i*.0085)*s,-.011*s); uc=fr.to([c])[0]; add(plate(aff.translate(q,*uc),fr,lambda v:np.full(len(v),fr.w(np.array([c]))[0]+.001),.003,'mst',m_))
    text('M2',HV,.030*s,c+fr.u*.012*s,d,up,ink,'M2',.0015)
    if sub: text('competition',HV,.0125*s,c+fr.u*.002*s-fr.v*.020*s,d,up,'Silver','comp',.0007)
p=on(-.50,.957,fR); n,_=SK.normal(p); m2badge(p,n,(0,0,1),1.05)
m2badge((2.105,.282,.665),(1,.12,.1),(0,0,1),.8,False,'Silver')
# ---------------- headlights
sc,ox,oy=trace.G['0019']
def hp(pts,off):
    P=tp('0019',-1,pts); return P+fH.d*off
HB=Polygon(hl.exterior)
hh=lambda off:(lambda v:SK.hit(v,fH)+off)
LG=[]
a=plate(HB.buffer(.006),fH,hh(-.105),.003,'hlback_L','LampDark',h=.03); LG.append(a)
e=np.array(HB.exterior.coords)[:-1]; ew=SK.hit(e,fH); P3=fH.back(e,ew); LG.append(ribbon(P3-fH.d*.0015,-fH.d*.11,'hlw_L','BlackSatin'))
brow=Polygon(fH.to(hp([(640,557),(680,550),(720,552),(765,562),(845,581),(928,602),(988,623),(1028,649),(1050,676),(1018,658),(962,634),(900,620),(830,605),(760,588),(705,574),(655,567)],0))).buffer(0)
bw=plate(brow,fH,hh(-.007),.010,'brow_L','LightBrow',h=.02,smooth=False); set_normals(bw,SK,.03,.5); LG.append(bw)
line2=smooth_closed(hp([(705,592),(745,597),(800,608),(870,622)],-.026),20,closed=False); LG.append(tube(line2,.0014,'brow2_L','Silver',6))
fd=np.array([1,.18,0.02]); fd/=np.linalg.norm(fd); fc=Frame(fd)
for px,rad in (((806,632),.047),((925,658),.046)):
    c=hp([px],-.074)[0]; uc=fc.to([c])[0]; w=fc.w(np.array([c]))[0]
    a=np.linspace(0,2*math.pi,49)[:-1]; ro=rad*np.minimum(1,.80/np.maximum(.80,-np.sin(a))); ring=np.c_[np.cos(a)*ro,np.sin(a)*ro]
    ring[:,1]=np.maximum(ring[:,1],-rad*.74)
    LG.append(tube(fc.back(uc+ring,np.full(48,w+.022)),.0040,'ring_L','LightRing',10,closed=True))
    LG.append(tube(fc.back(uc+ring*1.13,np.full(48,w+.012)),.003,'ring2_L','Chrome',8,closed=True))
    con=lathe([(rad*1.0,.018),(rad*.86,-.004),(rad*.66,-.018),(rad*.62,-.02)],'cone','LampChrome',48); v=verts(con); setv(con,fc.back(np.c_[v[:,0],v[:,2]]+uc,v[:,1]+w)); con.name='cone_L'; LG.append(con)
    ln=lathe([(rad*.64,-.02),(rad*.62,-.004),(rad*.5,.008),(rad*.3,.015),(0,.018)],'pl','LampLens',32); v=verts(ln); setv(ln,fc.back(np.c_[v[:,0],v[:,2]]+uc,v[:,1]+w)); ln.name='proj_L'; LG.append(ln)
    bz=lathe([(rad*1.5,-.022),(rad*1.2,-.006),(rad*1.02,.012)],'bz','LampDark',48); v=verts(bz); setv(bz,fc.back(np.c_[v[:,0],v[:,2]]+uc,v[:,1]+w)); bz.name='bzz_L'; LG.append(bz)
# trim everything to the lamp volume
vol=pr(HB.buffer(.002),fH,w=((ew.min()-.12),(ew.max()+.05)))
for o in LG: add(o,True)
dele(vol)
gl=piece(HB,fH,'hlglass_L','GlassLamp',SG,g=.0012); nrm(gl,offset=.01); setv(gl,verts(gl)+fH.d*.0028); add(gl,True)
# ---------------- tail lights : photo projected
Tm=plate(tl.buffer(-.0014),fTl,lambda v:SK.hit(v,fTl)-.0006,.02,'tail_L','TailLamp',h=.018)
def tuv(V_):
    Q=V_.copy(); Q[:,1]*=-1; p2,_=O.proj('0003',Q); return np.c_[(p2[:,0]-590)/580,1-(p2[:,1]-920)/300]
uvmap(Tm,tuv); nrm(Tm,tol=.003); add(Tm,True)
e=np.array(tl.exterior.coords)[:-1]; add(ribbon(fTl.back(e,SK.hit(e,fTl)-.001),-fTl.d*.03,'tlw_L','Dark'),True)
# ---------------- spoiler lip
ys=np.linspace(-.598,.598,61); sec=[]
for y in ys:
    s=fR.to([(0,1,0)])[0,0]; xr=-SK.hit(np.array([[s*y,1.022]]),fR)[0]
    def ztop(x): q=fT.to([(x,y,0)]); return SK.hit(q,fT)[0]
    k=max(0,1-abs(y/.6)**7); zA=ztop(xr+.085); z2=ztop(xr+.05)
    sec.append([(xr+.085,y,zA+.0004),(xr+.055,y,z2+.002*k),(xr+.02,y,zA-.004+.012*k),(xr-.004,y,zA-.006+.0155*k),(xr-.0095,y,zA-.007+.0145*k),(xr-.010,y,zA-.009+.011*k),(xr-.004,y,zA-.012+.007*k),(xr+.006,y,1.024)])
n_=len(sec[0]); Vv=np.array(sec).reshape(-1,3); add(mk('spoiler',Vv,[[i*n_+j,(i+1)*n_+j,(i+1)*n_+j+1,i*n_+j+1] for i in range(len(ys)-1) for j in range(n_-1)],'Paint'))
# ---------------- mirror
def loft(secs,name,mat,lev=2):
    k=len(secs[0]); Vv=[p for s in secs for p in s]; Fc=[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(len(secs)-1) for j in range(k)]+[list(range(k))[::-1],[(len(secs)-1)*k+j for j in range(k)]]
    return subsurf(Vv,Fc,lev,name,mat)
def msec(y,z0,z1,xf,xb=.222): zm=(z0+z1)/2; return [(xb,y,z0+.012),(xb+.03,y,z0),(xf-.03,y,z0+.006),(xf,y,zm-.012),(xf-.006,y,zm+.018),(xf-.045,y,z1-.004),(xb+.035,y,z1),(xb,y,z1-.012)]
ms=[(.728,.985,1.080,.310),(.742,.960,1.106,.335),(.785,.944,1.100,.356),(.85,.936,1.094,.362),(.92,.937,1.084,.350),(.975,.950,1.060,.315),(.998,.972,1.034,.278)]
def msh(i,s):
    o_=msec(*s); k=[1,.75,.35,0,0,0,0][i]; zt=max(p[2] for p in o_)
    return [(x,y+k*.085*((zt-z)/(zt-s[1]))**1.3-.012*k,z+(.010*k if z>zt-.006 else 0)) for x,y,z in o_]
mir=loft([msh(i,s) for i,s in enumerate(ms)],'mirror_L','Paint',3); me=mir.data; me.materials.append(M('BlackGloss'))
bm=bmesh.new(); bm.from_mesh(me); pn=Vector((0,-.055,1)).normalized(); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,.80,.984),plane_no=pn); bm.to_mesh(me); bm.free()
for p in me.polygons:
    c_=p.center
    if (c_-Vector((0,.80,.984))).dot(pn)<0 or c_.x<.2235: p.material_index=1
mg=rbox((.2212,.876,1.020),(.004,.168,.086),.0018,'mglass_L','MirrorGlass',seg=2)
arm=[]
for (a,b,r) in (((.47,.742,.955),(.315,.800,.960),.017),((.40,.752,.957),(.275,.80,.952),.013)): arm.append(tube(np.linspace(a,b,6),r,'marm_L','BlackGloss',12,flat=.6))
MIR=[mir,mg]+arm
# ---------------- door handle
ex,ez=-.385,.897; hc=aff.rotate(aff.scale(Point(-ex,ez).buffer(1,quad_segs=16),.070,.031),4.5)
c=pr(hc,fL); boolean(DR,c); dele(c); 
cup=plate(hc.buffer(.0008),fL,lambda v:SK.hit(v,fL)-.004-.018*np.clip(1-((v[:,0]+ex)/.070)**2-((v[:,1]-ez)/.031)**2,0,1)**.6,.002,'hcup_L','Paint',h=.008,smooth=True)
hs=smooth_closed([(-.285,0,.8885),(-.33,0,.8935),(-.41,0,.8985),(-.48,0,.9045),(-.532,0,.9085)],16,closed=False); w=SK.hit(fL.to(hs),fL); hs[:,1]=w+np.interp(hs[:,0],[-.532,-.50,-.45,-.36,-.31,-.285],[.004,.016,.020,.020,.014,.002])
ht=tube(hs,np.interp(np.arange(16),[0,2,6,12,15],[.005,.0085,.0098,.0098,.008]),'handle_L','Paint',14,flat=1.55); 
HND=[cup,ht]
# ---------------- antenna, wipers
def fin():
    st=np.linspace(0,1,9); secs=[]
    for t in st:
        x0=-.925-.030*0+0; zb=1.396
        h=.072*t**.75*(1 if t<1 else 1); xf=-.925-.205*t**1.5; xb=-1.165+.045*t**2; wd=.033*(1-t)**.75+.004
        z=zb+h; secs.append([(xf,0,z),(xf-.35*(xf-xb),wd,z),(xf-.7*(xf-xb),wd*.8,z),(xb,0,z-.0*t),(xf-.7*(xf-xb),-wd*.8,z),(xf-.35*(xf-xb),-wd,z)])
    return loft(secs,'antenna','Paint',2)
add(fin())
def wiper(y0,y1,piv):
    g=[]; ys_=np.linspace(y0,y1,14); pts=[]
    for y in ys_:
        q=fW.to([(.76-.06*0,y,0)]); 
        x=.735-.16*(abs(y)/.7)**2; z=SK.hit(fT.to([(x,y,0)]),fT)[0]; pts.append((x,y,z+.009))
    pts=np.array(pts); g.append(tube(pts,.0075,'wip','WiperBlack',6,flat=.8)); g.append(tube(pts[2:-2]+[0,0,.008],.005,'wip','WiperBlack',6)); mid=pts[7]+[0,0,.014]; pv=np.array(piv); arm_p=smooth_closed(np.array([pv,pv*.72+mid*.28+[.018,0,.012],pv*.4+mid*.6+[.010,0,.010],mid]),14,closed=False); g.append(tube(arm_p,np.linspace(.013,.007,14),'wip','WiperBlack',8,flat=.55)); g.append(rbox(tuple(pv),(.035,.035,.022),.008,'wip','WiperBlack')); return join(g,'wiper')
add(wiper(-.54,.06,(.775,-.60,.985))); add(wiper(.12,.63,(.800,.02,1.016)))
# ---------------- wheels
R_=.2535
def wn(pts):
    out=[]
    for x,y in pts:
        r=0.6
        for _ in range(6): cx,cy=738-1*r,717-34*r; dx,dy=(x-cx)/681,(y-cy)/(608); r=min(1,math.hypot(dx,dy))
        out.append((dx*R_,-dy*R_))
    return Polygon(out).buffer(0)
ARM=wn([(712,828),(745,893),(770,920),(826,905),(832,925),(828,1000),(846,1030),(976,1226),(960,1236),(828,1054),(820,1057),(803,1292),(789,1292),(801,1040),(795,1008),(760,950),(727,907),(680,977),(666,972),(707,882),(712,850),(692,843),(662,880),(658,895),(650,972),(636,965),(637,888),(640,872),(694,824)])
STR=wn([(812,906),(834,905),(838,806),(818,798)])
VEE=wn([(651,993),(649,1020),(626,1292),(612,1292),(629,1062),(619,1052),(459,1238),(442,1228),(640,1000)])
rot=lambda p,k:aff.rotate(p,72*k,origin=(0,0))
sil=unary_union([rot(q,k) for k in range(5) for q in(ARM,STR,VEE)]).buffer(.0006)
ann=Point(0,0).buffer(R_,quad_segs=48).difference(Point(0,0).buffer(R_*.962,quad_segs=48))
notch=unary_union([rot(wn(p),k) for k in range(5) for p in([(604,1240),(611,1240),(611,1310),(604,1310)],[(806,1250),(813,1250),(813,1310),(806,1310)])]); ann=ann.difference(notch)
silver=unary_union([sil.intersection(Point(0,0).buffer(R_*.985)),ann])
blk=sil.buffer(.0045).union(unary_union([rot(wn([(700,800),(780,800),(700,985),(640,1010),(630,985)]),k) for k in range(5)])).union(Point(0,0).buffer(.062))
lug=unary_union([Point(.056*math.cos(math.radians(-73+72*k)),.056*math.sin(math.radians(-73+72*k))).buffer(.0165) for k in range(5)])
dish=lambda v:-.010-.026*np.clip(1-np.hypot(v[:,0],v[:,1])/R_,0,1)**1.3
def wheel(name,TR_,TW,disc_r,cal_ang):
    fr=Frame((0,1,0)); G_=[]
    blk2=blk.difference(lug).intersection(Point(0,0).buffer(R_*.97))
    G_.append(plate(silver,fr,lambda v:dish(v)+.0006,.004,'w','AlloyFace',h=.03))
    a=plate(blk2,fr,lambda v:dish(v)-.001,.030,'w','AlloyBlack',h=.03); G_.append(a)
    a=plate(sil.buffer(.0075).intersection(Point(0,0).buffer(R_*.96)),fr,lambda v:dish(v)-.022,.026,'w','AlloyBlack'); G_.append(a)
    G_.append(plate(Point(0,0).buffer(.078),fr,lambda v:np.full(len(v),-.062),.03,'w','AlloyBlack'))
    for k in range(5):
        t=math.radians(-73+72*k); b=lathe([(.0085,-.02),(.0085,-.002),(.007,0),(.004,0),(.004,-.006),(0,-.006)],'w','BoltBlack',6*4); v=verts(b); setv(b,v+[.056*math.cos(t),-.044,.056*math.sin(t)]); G_.append(b)
    G_.append(lathe([(R_+.0045,-.012),(R_+.0045,-.004),(R_+.001,-.0045),(R_-.004,-.009),(R_*.955,-.020),(R_*.90,-.034),(R_*.885,-.10),(R_*.90,-.16),(R_*.955,-TW+.01),(R_+.003,-TW)],'w','AlloyBlack',96))
    cap=disk((0,-.0305,0),fr,.034,'w','BadgeWheel'); uvmap(cap,lambda V_:np.c_[fr.to(V_)/(2*.034*1.03)+.5]); G_.append(cap); G_.append(lathe([(.036,-.05),(.036,-.032),(.0345,-.030),(.033,-.0304)],'w','Chrome',48))
    vs=rbox((-.178,-.045,.115),(.009,.03,.009),.004,'w','Silver'); G_.append(vs)
    # tyre
    b=R_+.003; H_=TR_-b; pf=[(b,-.014),(b+.004,-.004),(b+.012,.0005),(b+.30*H_,.006),(b+.52*H_,.0075),(b+.72*H_,.004),(b+.88*H_,-.006),(TR_-.006,-.016),(TR_-.001,-.027)]
    gr=[.055,.095,.150,.190] ; tr_=[]; wx=TW
    for g_ in gr: q=g_/.245*TW; tr_+=[(TR_,-(q-.0045)),(TR_-.0065,-(q-.0035)),(TR_-.0065,-(q+.0035)),(TR_,-(q+.0045))]
    pf2=pf+tr_+[(r,-TW-h) for r,h in pf[::-1]]
    ty=lathe(pf2,'tyre','Tyre',120); 
    me=ty.data; u=me.uv_layers.new(name='UVMap'); npf=len(pf2); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(pf2),axis=0).T))]; L_/=L_[-1]
    for p in me.polygons:
        i0=p.index//(npf-1); j0=p.index%(npf-1)
        for l,(i,j) in zip(p.loop_indices,[(i0,j0),(i0,j0+1),(i0+1,j0+1),(i0+1,j0)]): u.data[l].uv=(i/120*12,L_[j])
    # disc & caliper
    D=[]; ho=[]
    for k in range(24):
        for r_,o_ in((.128,0),(.146,5),(.163,10)): t=math.radians(k*15+o_); ho.append(Point(r_*math.cos(t),r_*math.sin(t)).buffer(.0033,quad_segs=2))
    dk=Point(0,0).buffer(disc_r,quad_segs=32).difference(Point(0,0).buffer(.108,quad_segs=24)).difference(unary_union([h for h in ho])); D.append(plate(dk,fr,lambda v:np.full(len(v),-.098),.028,'d','BrakeDisc'))
    D.append(lathe([(.110,-.10),(.108,-.088),(.080,-.083),(0,-.083)],'d','DiscHat',48))
    t0=math.radians(cal_ang); th=np.linspace(-.42,.42,14); ca=Polygon([(( disc_r+.022)*math.cos(t0+t),(disc_r+.022)*math.sin(t0+t)) for t in th]+[(.118*math.cos(t0+t),.118*math.sin(t0+t)) for t in th[::-1]*.92]).buffer(-.012).buffer(.012)
    K=[plate(ca,fr,lambda v:-.070-.9*np.clip(np.abs(np.hypot(v[:,0],v[:,1])-.157)-.022,0,1)**1.0,.075,'cal','Caliper',h=.012,smooth=False)]
    c_=np.array([.150*math.cos(t0),-.067,.150*math.sin(t0)]); c2=fr.back([[-c_[0] if fr.u[0]<0 else c_[0],c_[2]]],[-.067])[0]
    upv=(math.cos(t0)*(1 if fr.u[0]>0 else -1),0,math.sin(t0)); upv=np.array(upv)
    K.append(text('M',HV,.026,fr.u*.150*math.cos(t0)+fr.v*.150*math.sin(t0)+fr.d*(-.0685),fr.d,(0,0,1),'Silver','calM',.0008)); PART.remove(K[-1])
    wh=join(G_,name); st_=join([ty],name.replace('wheel','tyre')); br=join(D+K,name.replace('wheel','brake')); return wh,st_,br
WH=[]
for nm,xc,TR_,TW,yo,dr,ang in(('wheelF_L',1.3465,.327,.232,.888,.198,195 if 1 else 0),('wheelR_L',-1.3465,.334,.250,.915,.190,-15)):
    # frame u=-x : angle measured in (u,v)
    for o in wheel(nm,TR_,TW,dr,-15 if 'F' in nm else 180+15):
        setv(o,verts(o)+[xc,yo-.0075,TR_]); WH.append(o)
for o in list(WH): WH.append(mirror(o))
# mirrored caliper text reads backwards -> drop on right side
exec(open('work/build_interior.py').read())
exec(open('work/build_engine.py').read())
# ================= hierarchy
C.view_layer.update()
for o in list(bpy.data.objects):
    if o.name.split('.')[0] in('S','SG','p','sf','c'): print('rm',o.name); dele(o)

C.view_layer.update()
def empty(n,loc): e=bpy.data.objects.new(n,None); e.location=loc; coll().objects.link(e); return e
def parent(o,e): o.parent=e; o.matrix_parent_inverse=Matrix.Translation(e.location).inverted()
DOOR+=MIR+HND+DCARD
C.view_layer.update()
hL=empty('DOOR_L',(.660,.800,.62)); hR=empty('DOOR_R',(.660,-.800,.62)); C.view_layer.update()
for o in DOOR: r=mirror(o); parent(o,hL); parent(r,hR)
hO=empty('HOOD',(.78,0,.93)); C.view_layer.update()
for o in [H]+HOODP: parent(o,hO)
for o in WH:
    v=verts(o); 
for ax,x in(('F',1.3465),('R',-1.3465)):
    for s_,y in(('L',.8),('R',-.8)):
        e=empty(f'WHEEL_{ax}{s_}',(x,y,.327 if ax=='F' else .334)); C.view_layer.update()
        for o in WH:
            c_=verts(o).mean(0)
            if (c_[0]>0)==(x>0) and (c_[1]>0)==(y>0): parent(o,e)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m2/work/car.blend')
print('objs',len(bpy.data.objects),'tris',sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons))
