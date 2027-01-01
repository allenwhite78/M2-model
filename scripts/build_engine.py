# ================= engine bay, textured from the owner's photo
import overlay as OV_
import importlib as _il; OV_.B=__import__('json').load(open('work/ba.json'))
EN=[];HOODP=[]
def epx(px,z0,sl=0.): 
    """photo pixels -> car space on plane z=z0+sl*(x-1.4)"""
    o,d=OV_.ray('engine',px); n=np.array([-sl,0,1.]); return o+d*(((z0-sl*1.4)-o@n)/(d@n))[:,None]
def euv(o):
    def fn(V_): p,z=OV_.proj('engine',V_); return np.c_[p[:,0]/2016,1-p[:,1]/1512]
    return uvmap(o,fn)
def layer(px,z0,sl=-.06,depth=.12,crown=.010,edge=.018,mat='Engine',h=.018,r=.006):
    P=epx(px,z0,sl); pl=Polygon(P[:,:2]).buffer(0); pl=pl.buffer(-r,quad_segs=4).buffer(2*r,quad_segs=4).buffer(-r,quad_segs=4)
    if pl.geom_type!='Polygon': pl=max(pl.geoms,key=lambda g:g.area)
    v,f=tri2d(pl,h=h); n=len(v); ex=pl.exterior; ds=np.array([ex.distance(Point(*q)) for q in v]); k=np.clip(1-ds/edge,0,1); z=z0+sl*(v[:,0]-1.4)-crown*k**2
    V_=np.vstack([np.c_[v,z],np.c_[v,z-depth]]); F_=[list(t) for t in f]; e={}
    for t in f:
        for a,b in zip(t,t[1:]+t[:1]): e[(a,b)]=1
    for (a,b) in e:
        if (b,a) not in e: F_.append([b,a,a+n,b+n])
    o=mk('eng',V_,F_,mat); 
    if o.data.polygons[0].normal.z<0: o.data.flip_normals()
    o.data.shade_auto_smooth(angle=math.radians(50)) if hasattr(o.data,'shade_auto_smooth') else None
    EN.append(euv(o)); return o
def ering(cx,cy,r,n=28): t=np.linspace(0,2*math.pi,n,endpoint=False); return [(cx+r*math.cos(a),cy+r*.92*math.sin(a)) for a in t]
def etube(px,z,r,flat=None,mat='EngineTube',n=44,seg=14):
    z=np.broadcast_to(z,(len(px),)); P=np.array([epx([p],zz)[0] for p,zz in zip(px,z)]); P=smooth_closed(P,n,closed=False); o=tube(P,r,'eng',mat,seg,flat=flat); EN.append(euv(o)); return o
# base tub: follows the bonnet opening, then drops away
ho=hoodP.buffer(-.004); v,f=tri2d(ho,h=.028); fx=fT.back(v,np.zeros(len(v))); skz=SK.hit(v,fT); ds=np.array([ho.exterior.distance(Point(*q)) for q in v]); x_=fx[:,0]; y_=np.abs(fx[:,1])
flo=np.interp(x_,[.80,.95,1.15,1.5,1.72,1.80,2.0],[.90,.84,.62,.58,.62,.72,.70]); side=np.clip((y_-.44)/.12,0,1); flo=np.maximum(flo,side*np.interp(x_,[.8,1.0,1.35,1.6,1.8],[.86,.80,.74,.70,.70]))
k=np.clip(ds/.055,0,1); k=k*k*(3-2*k); zb=(skz-.022)*(1-k)+np.minimum(flo,skz-.05)*k; Vb=np.c_[x_,fx[:,1],zb]; pq,_=OV_.proj('engine',Vb); inside=(pq[:,0]>2)&(pq[:,0]<2014)&(pq[:,1]>2)&(pq[:,1]<1508)
b_=mk('eng',Vb,f,'Engine'); b_.data.materials.append(M('BlackSatin'))
if b_.data.polygons[0].normal.z<0: b_.data.flip_normals()
for p in b_.data.polygons: p.material_index=0 if all(inside[i] for i in p.vertices) else 1
EN.append(euv(b_))
# scuttle and side panels
layer([(255,335),(620,312),(985,303),(1350,308),(1688,315),(1690,392),(1190,402),(800,402),(262,412)],.915,.02,.05,.004)
layer([(262,415),(640,412),(800,412),(620,470),(420,545),(270,590),(60,618),(120,520),(215,470)],.862,0,.06); layer([(1180,410),(1690,400),(1720,430),(1842,495),(1835,560),(1885,590),(1660,585),(1540,540),(1390,480)],.862,0,.06)
layer([(185,490),(255,478),(320,500),(300,545),(262,556),(200,535)],.882,0,.03,.004,.006)
layer(ering(62,597,46),.845,0,.04,.006,.012); layer([(55,640),(240,622),(275,700),(230,742),(100,742),(38,705)],.812,0,.10); layer([(1690,622),(1885,605),(1915,660),(1862,702),(1722,712),(1682,665)],.812,0,.10)
# air boxes
layer([(88,818),(268,848),(322,900),(352,1080),(292,1130),(130,1122),(2,1030),(12,930)],.768,-.06,.14,.012,.03); layer([(1720,815),(1880,868),(1985,1055),(1962,1085),(1640,1112),(1655,905)],.768,-.06,.14,.012,.03)
# engine cover
layer([(655,512),(840,560),(960,655),(1000,760),(1004,1075),(962,1110),(620,1130),(552,1096),(470,990),(472,900),(528,640),(572,556)],.842,-.07,.13,.016,.035,h=.015,r=.012)
layer(ering(618,1015,72),.836,-.07,.02,.006,.02)
# charge pipes, intercooler
for px in([(655,552),(740,528),(840,533),(935,548)],[(638,628),(740,605),(830,618),(915,640)]): etube(px,.865,.030)
layer([(920,500),(1050,488),(1056,792),(1000,735),(918,662)],.872,-.10,.12,.014,.025); layer([(1240,500),(1360,560),(1430,640),(1430,705),(1372,770),(1300,785),(1290,690)],.868,-.10,.12,.014,.025)
layer([(1045,482),(1242,498),(1300,715),(1300,808),(1045,800)],.893,-.10,.14,.003,.006,r=.003); layer([(912,482),(945,432),(1018,430),(1105,448),(1145,478),(1140,500),(920,505)],.888,0,.08); layer(ering(983,448,36),.905,0,.03,.004,.008)
# coolant tank, oil filter housing
layer([(1435,740),(1470,700),(1560,700),(1588,745),(1542,870),(1482,918),(1332,872),(1338,792)],.800,-.06,.14,.014,.03); layer(ering(1505,718,66),.832,-.04,.045,.006,.012)
layer([(1002,980),(1060,955),(1078,905),(1130,872),(1210,882),(1232,960),(1300,1010),(1245,1110),(1165,1160),(1012,1120)],.745,-.05,.12,.008,.012); layer(ering(1150,935,74),.778,-.04,.05,.006,.012)
layer([(372,745),(500,690),(522,760),(492,862),(392,832)],.775,0,.08,.02,.03)
# latch brackets
for q in([(110,1165),(315,1170),(300,1330),(235,1506),(4,1506),(62,1290)],[(1655,1172),(1872,1152),(2012,1430),(2012,1506),(1742,1506)]): layer(q,.742,0,.05,.003,.006)
# hoses, front intake pipe
etube([(700,1268),(850,1288),(1100,1288),(1350,1240),(1500,1150)],.725,.045); etube([(1262,785),(1290,850),(1332,920),(1348,1020),(1292,1110),(1180,1170),(1000,1186),(800,1186),(600,1215)],[.83,.82,.80,.79,.785,.785,.785,.785,.77],.013); etube([(1020,825),(1130,812),(1210,830),(1250,890),(1262,960),(1272,1040),(1238,1130)],[.80,.81,.81,.80,.79,.78,.76],.013)
# strut braces: moulded rear hoop + carbon U
etube([(62,627),(270,585),(420,545),(600,472),(800,420),(985,406),(1190,424),(1400,502),(1540,557),(1650,590),(1888,603)],[.835,.845,.86,.88,.89,.893,.89,.88,.86,.845,.835],.019,flat=.8,n=60)
etube([(302,640),(326,800),(372,950),(432,1100),(520,1240),(650,1355),(800,1425),(985,1448),(1170,1428),(1325,1350),(1448,1230),(1540,1080),(1592,930),(1628,780),(1655,640)],[.845,.842,.835,.825,.81,.80,.793,.79,.793,.80,.81,.825,.835,.842,.845],.026,flat=.72,n=90,seg=18)
add(join(EN,'engine'))
# bonnet underside: pressed frame over a pad
hb=hoodP.buffer(-.035); sx_=lambda pts:Polygon(fT.to(np.array([(x,y,0) for x,y in pts]))).buffer(0)
cut_=[sx_([(1.02,.05),(1.02,.30),(1.30,.38),(1.52,.33),(1.60,.05)]),sx_([(1.02,-.05),(1.02,-.30),(1.30,-.38),(1.52,-.33),(1.60,-.05)]),sx_([(.98,.40),(1.00,.60),(1.38,.61),(1.36,.48)]),sx_([(.98,-.40),(1.00,-.60),(1.38,-.61),(1.36,-.48)]),sx_([(1.70,-.32),(1.70,.32),(1.80,.28),(1.80,-.28)]),sx_([(1.55,.42),(1.50,.60),(1.72,.58),(1.72,.42)]),sx_([(1.55,-.42),(1.50,-.60),(1.72,-.58),(1.72,-.42)])]
fr2=hb.difference(unary_union([c.buffer(-.02).buffer(.02) for c in cut_]))
HOODP.append(plate(fr2,fT,lambda v:SK.hit(v,fT)-.0145,.016,'hoodframe','PaintInner',h=.05)); HOODP.append(plate(hb.buffer(-.01),fT,lambda v:SK.hit(v,fT)-.0142,.003,'hoodpad','HoodPad',h=.05))
for o in HOODP: add(o)
