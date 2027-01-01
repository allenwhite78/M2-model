import sys,os; sys.path.insert(0,'work')
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from geo import *; import surf,trace,overlay as O
LEV=int(os.environ.get('LEV','4')); GAP=.0021; GH=.0023
m,V=surf.body(LEV); F=np.array([list(p.vertices) for p in m.polygons])
if ((np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]))*(V[F].mean(1)-[0,0,.6])).sum()<0: F=F[:,::-1]
def relax(V,F,cs,it):
    e=np.vstack([F[:,[i,(i+1)%4]] for i in range(4)]); e=np.vstack([e,e[:,::-1]]); n=len(V); deg=np.bincount(e[:,0],minlength=n)[:,None]
    w=np.zeros(n)
    for (x,y,z,rad) in cs:
        for s in(1,-1): d=np.linalg.norm(V-[x,s*y,z],axis=1)/rad; w=np.maximum(w,np.clip(1-d*d,0,1)**2)
    V0=V.copy()
    for k in range(it):
        for lam in(.6,-.62): L=np.zeros_like(V); np.add.at(L,e[:,0],V[e[:,1]]); V=V+lam*w[:,None]*(L/deg-V)
    print('relax max mm',np.linalg.norm(V-V0,axis=1).max()*1000); return V
V=relax(V,F,[(1.86,.64,.765,.20),(-1.98,.66,1.0,.13),(.69,.715,.955,.13)],60*4**(LEV-3)); SK=Skin(V,F); T=trace.run(SK.t); np.save('work/skin.npy',np.array([V,F],dtype=object),allow_pickle=True)
fF,fR,fT,fL=Frame((1,0,0)),Frame((-1,0,0)),Frame((0,0,1),(1,0,0)),Frame((0,1,0))
fH=Frame((.80,.55,.25)); fTl=Frame((-.80,.60,.08)); fQ=Frame((.86,.5,.05)); fW=Frame((.72,0,.7)); fG=Frame((-.6,0,.8)); fB=Frame((-.75,.66,0))
def solid(off,th,name):
    n=len(V); A=V+SK.vn*off; B=V+SK.vn*(off-th); fc=F.tolist(); FF=fc+[[i+n for i in f[::-1]] for f in fc]; e={}
    for f in fc:
        for a,b in zip(f,f[1:]+f[:1]): e[(a,b)]=1
    FF+=[[b,a,a+n,b+n] for (a,b) in e if (b,a) not in e]
    return mk(name,np.vstack([A,B]),FF)
S=solid(0,.014,'S'); SG=solid(-.004,.004,'SG')
W0,W1=.10,.12
def pr(poly,fr,skin_pts=None,w=None,name='p'):
    if w is None: 
        p=poly if poly.geom_type=='Polygon' else max(poly.geoms,key=lambda g:g.area); ww=SK.hit(np.array(p.exterior.coords),fr); w=(ww.min()-W0,ww.max()+W1)
    return prism(poly,fr,w[0],w[1],name)
def pair(ob): r=mirror(ob,ob.name+'r'); return join([ob,r],ob.name)
def P2(pts,fr,sm=0): 
    p=fr.to(pts); 
    if sm: p=corner_smooth(p,sm)
    return Polygon(p).buffer(0)
def cutS(o,cut,keep=False): boolean(o,cut); (None if keep else dele(cut)); return o
def piece(poly,fr,name,mat,src=None,w=None,g=GAP):
    p=dup(src or S,name); c=pr(poly.buffer(-g,join_style=1) if g else poly,fr,w=w); boolean(p,c,'INTERSECT'); dele(c); p.data.materials.clear(); p.data.materials.append(M(mat)); return p
def flip(o,n=None): q=mirror(o,n); dele(o); return q
PART=[]
def add(o,both=False):
    PART.append(o)
    if both: PART.append(mirror(o))
    return o
nrm=lambda o,**k:set_normals(o,SK,**k)
sideP=lambda xz:Polygon([(-x,z) for x,z in xz]).buffer(0)
# ---------- outlines
dlo=smooth_closed([(-x,z) for x,z in [(.549,.979),(.472,1.046),(.373,1.121),(.26,1.191),(.156,1.242),(.04,1.286),(-.089,1.318),(-.253,1.342),(-.432,1.354),(-.615,1.354),(-.739,1.345),(-.88,1.326),(-.96,1.306),(-1.059,1.275),(-1.166,1.223),(-1.254,1.165),(-1.309,1.123),(-1.327,1.102),(-1.318,1.078),(-1.290,1.052),(-1.262,1.038),(-1.21,1.028)]],140,closed=False)
DLO=Polygon(np.vstack([dlo,[(.939,1.018),(.676,1.007),(.527,1.000),(.2,.980),(-.2,.957),(-.606,.931)]])).buffer(0)
# wheel arches, averaged from rays through photos 0020/0011/0019 (front) and 0001/0009 (rear)
def archP(xz):
    q=smooth_closed(np.array([(-x,z) for x,z in xz]),80,s=1e-4,closed=False) if len(xz)<60 else xz; q=np.asarray(q); return Polygon([(q[0][0],-.2),*map(tuple,q),(q[-1][0],-.2)]).buffer(0)
arF=archP([(.985,.215),(.972,.245),(.957,.285),(.951,.335),(.955,.395),(.969,.455),(.993,.512),(1.030,.562),(1.083,.611),(1.145,.653),(1.205,.685),(1.26,.706),(1.32,.717),(1.38,.716),(1.435,.702),(1.49,.674),(1.541,.634),(1.584,.585),(1.620,.525),(1.650,.455),(1.674,.380),(1.688,.310),(1.694,.240),(1.696,.20)])
arR=archP([(-.980,.215),(-.972,.265),(-.972,.330),(-.982,.402),(-1.007,.472),(-1.043,.538),(-1.090,.596),(-1.148,.645),(-1.21,.683),(-1.28,.706),(-1.345,.715),(-1.415,.709),(-1.485,.689),(-1.557,.650),(-1.612,.600),(-1.657,.537),(-1.695,.463),(-1.716,.385),(-1.725,.325),(-1.728,.260),(-1.728,.215)])
door=sideP([(.606,.931),(.647,.893),(.680,.859),(.706,.820),(.7165,.763),(.7195,.65),(.713,.503),(.694,.387),(.677,.320),(.304,.3155),(-.152,.320),(-.474,.330),(-.504,.394),(-.535,.514),(-.582,.656),(-.598,.764),(-.600,.845),(-.598,.905),(-.573,.951),(-.527,1.000),(-.2,.980),(.2,.957)])
door=Polygon(corner_smooth(np.array(door.exterior.coords)[:-1],.012))
Hh=T['headlight'];Hc=Hh.mean(0); g2=T['hoodgap2']; g1=T['hoodgap']
cor=g2[2][:2]; hlj=g2[3][:2]
low=[p[:2]+np.array([.020,.012]) for p in smooth_closed(Hh[2:9],20,closed=False)[::-1] if cor[1]+.015<p[1]<hlj[1]+.02]
c4=np.linalg.solve([[.3**2,.3**4],[.53**2,.53**4]],[1.984-2.001,1.948-2.001]); yf=np.linspace(0,cor[1]+.004,14); fr0=np.c_[2.001+c4[0]*yf**2+c4[1]*yf**4,yf]; print('cor',cor,fr0[-1])
xs_=np.array([1.70,1.55,1.40,1.25,1.10,.98,.88,.80,.745,.710,.690]); ya=np.interp(xs_,g2[3:][::-1,0],g2[3:][::-1,1]); yb=np.interp(xs_,g1[::-1,0],g1[::-1,1]); yy=np.where(xs_>1.26,ya-.010*(xs_<1.5),(ya+yb)/2)
yy[-3:]=[.722,.706,.692]
side_=smooth_closed(np.c_[np.r_[hlj[0]+.03,xs_],np.r_[hlj[1]+.004,yy]],50,s=.00006,closed=False)
hood=[tuple(p) for p in fr0]+[tuple(p) for p in low]+[tuple(p) for p in side_]+[(.700,.680),(.744,.646),(.794,.573),(.818,.499),(.826,.419),(.830,.2),(.832,0)]
print('hood corner',cor,hlj,len(low))
hoodP=Polygon([(-y,x) for x,y in hood]+[(y,x) for x,y in hood[::-1]]).buffer(0)
if abs(fT.to([(1,0,0)])[0,0])>.5: hoodP=Polygon([(x,y) for x,y in hood]+[(x,-y) for x,y in hood[::-1]]).buffer(0)
else:
    s=fT.to([(0,1,0)])[0,0]; hoodP=Polygon([(s*y,x) for x,y in hood]+[(-s*y,x) for x,y in hood[::-1]]).buffer(0)
sR=fR.to([(0,1,0)])[0,0]
lidh=[(.616,1.25),(.616,1.089),(.634,1.045),(.628,1.018),(.603,.965),(.585,.947),(.546,.931),(.468,.916),(.435,.855),(.435,.815),(.451,.79),(.487,.778),(.517,.766),(.503,.725),(.480,.703),(.445,.6935),(.384,.6905),(0,.690)]
lidP=Polygon([(sR*y,z) for y,z in lidh]+[(-sR*y,z) for y,z in lidh[::-1]]).buffer(0)
kid=fF.to(np.array([(0,y,z) for y,z in [(0,.674),(.013,.677),(.037,.695),(.076,.705),(.153,.7115),(.24,.7115),(.325,.7045),(.376,.692),(.3945,.681),(.387,.664),(.3655,.635),(.338,.595),(.310,.560),(.289,.543),(.255,.531),(.187,.5235),(.106,.521),(.06,.524),(.033,.537),(.012,.5455),(0,.546)]]))
kidH=Polygon(kid); kidH=Polygon(corner_smooth(np.array(kidH.exterior.coords)[:-1],.011)); kidP=unary_union([kidH.buffer(1e-4),aff.scale(kidH,-1,1,origin=(0,0)).buffer(1e-4)])
li=[(-.36,.402),(.36,.402),(.402,.365),(.442,.300),(.394,.285),(.323,.281),(.220,.283),(.120,.286),(-.120,.286),(-.220,.283),(-.323,.281),(-.394,.285),(-.442,.300),(-.402,.365)]
lowP=Polygon(corner_smooth(li,.008))
hl=P2(smooth_closed(T['headlight'],120),fH); tl=P2(smooth_closed(np.vstack([T['tail']]),160),fTl)
wsE=[(.158,0,1.334),(.158,.18,1.330),(.150,.40,1.318),(.138,.49,1.308),(.129,.535,1.298),(.140,.556,1.284),(.30,.605,1.192),(.432,.642,1.111),(.55,.680,1.043),(.664,.716,.976),(.700,.697,.971),(.744,.646,.971),(.794,.573,.979),(.818,.499,.988),(.826,.419,.996),(.830,.2,1.010),(.832,0,1.016)]
def symP(E,fr): a=fr.to(E); b=fr.to([(x,-y,z) for x,y,z in E[::-1]]); return Polygon(np.vstack([a,b])).buffer(0)
WS=symP(wsE,fW)
rgE=[(-1.205,0,1.386),(-1.195,.25,1.380),(-1.175,.45,1.364),(-1.165,.528,1.350),(-1.185,.548,1.340),(-1.40,.583,1.235),(-1.60,.608,1.128),(-1.672,.612,1.090),(-1.705,.590,1.086),(-1.752,.40,1.092),(-1.783,.2,1.098),(-1.79,0,1.100)]
RG=symP(rgE,fG)
# --- cutters on main body
B=dup(S,'body'); B.data.materials.append(M('Paint'))
cuts=[]
def cut(poly,fr,both=True,w=None): 
    c=pr(poly,fr,w=w); 
    if both:c=pair(c)
    boolean(B,c); dele(c)
cut(WS,fW,False,w=(.2,1.7)); cut(RG,fG,False,w=(1.4,2.4))
cut(DLO,fL); cut(arF.intersection(box(-3,-.3,3,2)),fL,w=(.55,1.1)); cut(arR,fL,w=(.55,1.1))
cut(kidP,fF,False); cut(lowP,fF,False); cut(hl,fH); cut(tl,fTl)
cut(hoodP.buffer(GH),fT,False,w=(.5,1.5)); cut(door.buffer(GAP),fL)
cut(lidP.buffer(GAP),fR,False,w=(1.672,2.6))
# seams
def seam(pts,fr,g=.0016):
    l=LineString(fr.to(smooth_closed(pts,30,closed=False) if len(pts)>3 else pts)); cut(l.buffer(g,cap_style=2),fr)
seam([(1.600,.79,.742),(1.535,.827,.713),(1.472,.868,.672),(1.42,.89,.63)],fL)
seam([(-1.92,.81,.83),(-1.893,.828,.79),(-1.756,.878,.722),(-1.634,.908,.669),(-1.53,.92,.628)],fL)
cut(LineString([(-x,z) for x,z in [(.93,.2885),(.677,.3135),(.304,.309),(-.152,.3135),(-.474,.3235),(-.985,.3365)]]).buffer(.0013),fL)
fuel=Polygon(fL.to(smooth_closed(T['fuel'],60))).buffer(0)
c=flip(pr(fuel.buffer(.0015),fL)); boolean(B,c); dele(c)
vent=Polygon(corner_smooth(fL.to(T['vent']),.004)); cut(vent,fL)
# front side intakes : facets traced on photo 0019
def tp(ph,s,pts): 
    sc,ox,oy=trace.G[ph]; o,d=O.ray(ph,[(x/sc+ox,y/sc+oy) for x,y in pts]); r=[]
    for q in d:
        h=SK.t.ray_cast(Vector(o),Vector(q)); p=np.array(h[0]) if h[0] else np.full(3,np.nan); p[1]*=s; r.append(p)
    return np.array(r)
QV=dict(a=(783,790),b=(850,797),c=(960,822),d=(1075,850),e=(1092,862),f=(980,862),g=(850,858),h=(803,868),s1=(797,793),s2=(752,905),i=(742,908),j=(885,938),k=(718,940),l=(985,1012),m=(1032,935),n=(820,1010),o=(765,985),r=(900,1012))
QP={k:p for k,p in zip(QV,tp('0019',-1,list(QV.values())))}
D=dict(a=0,b=0,c=0,d=0,e=0,f=-.030,g=-.040,h=-.046,s1=-.012,s2=-.052,i=-.052,j=-.045,k=.004,l=.016,m=0,n=0,o=0,r=.004)
def facet(names,mat,h=.02):
    P=np.array([QP[n] for n in names]); uv=fQ.to(P); dv=np.array([D[n] for n in names]); v,f=tri2d(Polygon(uv),h=h)
    w=SK.hit(v,fQ); 
    # mean-value style interpolation of offsets via boundary-aware RBF
    from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    tt=np.linspace(0,1,8,endpoint=False); bp=[];bd=[]
    for i in range(len(uv)):
        j=(i+1)%len(uv)
        for t in tt: bp.append(uv[i]*(1-t)+uv[j]*t); bd.append(dv[i]*(1-t)+dv[j]*t)
    L=LinearNDInterpolator(bp,bd); N=NearestNDInterpolator(bp,bd); q=L(v); q=np.where(np.isnan(q),N(v),q)
    return mk('fac',fQ.back(v,w+q),f,mat)
Qp=Polygon(fQ.to([QP[n] for n in 'a b c d e m l r n o k'.split()])).buffer(0); cut(Qp,fQ)
fac=[facet(n.split(),'Paint') for n in ['s1 b c d e f g h','k i j f l','f e m l','k l r n o','s1 h i s2']]
for nm in ['s1 h','h g f']: pass
add(join(fac,'intake_L'),True)
sl=facet('a s1 s2 i k'.split(),'BlackGloss'); setv(sl,verts(sl)-fQ.d*.03); add(sl,True).name='slit_L'
def hexgrid(poly,cell,bar,ax=1.6):
    x0,y0,x1,y1=poly.bounds; H=[];dy=cell*.866;dx=cell*1.5*ax/1.0; r=0; y=y0-dy
    holes=[]
    while y<y1+dy:
        x=x0-dx+(dx/1 if r%2 else 0)
        while x<x1+dx*2:
            holes.append(Polygon([(x+cell*ax*math.cos(a)*.98,y+cell*math.sin(a)*.98) for a in np.arange(6)*math.pi/3]).buffer(-bar/2)); x+=dx*2
        y+=dy; r+=1
    hh=unary_union(holes).intersection(poly.buffer(-bar*.6)); return poly.difference(hh)
mp=Polygon(fQ.to([QP[n] for n in 'i h g f j'.split()])).buffer(.004)
def wq(off): return lambda v:SK.hit(v,fQ)+off
add(plate(hexgrid(mp,.012,.004),fQ,wq(-.056),.008,'imesh_L','BlackSatin'),True)
add(plate(mp.buffer(.01),fQ,wq(-.09),.002,'iback_L','Dark'),True)
for k in ('a b c d e m l r n o k',): add(ribbon(smooth_closed([QP[n] for n in k.split()],11*1) if 0 else np.array([QP[n] for n in k.split()]),-fQ.d*.05,'iwall_L','Paint'),True)
# kidneys
kf=lambda off:(lambda v:SK.hit(v,fF)+off)
kin=[]
hole=kidH.buffer(-.0085); hole=hole.difference(box(-1,-1,1,1).intersection(box(-.016,-1,.016,2)))
hole=Polygon(corner_smooth(np.array((hole if hole.geom_type=='Polygon' else max(hole.geoms,key=lambda g:g.area)).exterior.coords)[:-1],.012))
hole=hole.intersection(aff.translate(hole,0,-.009)); holeR=aff.scale(hole,-1,1,origin=(0,0))
add(plate(kidP.buffer(-.0008).difference(unary_union([hole,holeR])),fF,kf(.0035),.05,'kidney_frame','BlackGloss',h=.03))
hx0,hy0,hx1,hy1=hole.bounds; sgn=1 if hx0>0 else -1
for sg in (1,-1):
    for y in np.linspace(.052,.348,6):
        for dy in(-.0085,.0085):
            c=LineString([(sg*(y+dy)*.985-0,.5),(sg*(y+dy)*1.02,.73)]).buffer(.0021,cap_style=2).intersection(hole if (sg>0)==(sgn>0) else holeR)
            if c.is_empty: continue
            add(plate(c,fF,lambda v:SK.hit(v,fF)-.006-.010*((v[:,1]-.62)/.09)**2,.035,'slat','BlackGloss'))
add(plate(kidP.buffer(.01),fF,kf(-.075),.002,'kback','Dark'))
for z in np.arange(.535,.70,.0125): 
    b=box(-.40,z,.40,z+.002).intersection(kidP.buffer(.005)); add(plate(b,fF,kf(-.068),.004,'rad','Radiator'))
# lower intake
add(plate(hexgrid(lowP.buffer(-.001),.0165,.0045,1.9),fF,kf(-.030),.010,'lowmesh','BlackSatin')); add(plate(lowP.buffer(.02),fF,kf(-.085),.002,'lowback','Dark'))
lw=np.array(lowP.exterior.coords)[:-1]; add(ribbon(fF.back(lw,SK.hit(lw,fF)),-fF.d*.04,'lowwall','Paint'))
# centre lip scoops
for sg,pt in ((1,[(-.118,.2),(-.088,.248),(.088,.248),(.118,.2)]),(1,[(.150,.2025),(.182,.247),(.318,.240),(.372,.205)]),(-1,[(.150,.2025),(.182,.247),(.318,.240),(.372,.205)])):
    p=Polygon(corner_smooth([(sg*y,z) for y,z in pt],.005)); cut(p,fF,False); e=np.array(p.exterior.coords)[:-1]
    add(ribbon(fF.back(e,SK.hit(e,fF)),-fF.d*.024,'scw','Paint')); add(plate(p.buffer(.001),fF,lambda v:SK.hit(v,fF)-.006-.018*np.clip((.248-v[:,1])/.045,0,1),.002,'scf','Paint',h=.02,smooth=False))
# bumper roundels
for y,z,fr,r in ((.302,.470,fF,.0105),(-.302,.470,fF,.0105),(-.402,.476,fF,.037),(.302,.612,fR,.0105),(-.302,.612,fR,.0105),(-.430,.505,fR,.040)):
    s=fr.to([(0,1,0)])[0,0]; ring=Point(s*y,z).buffer(r,quad_segs=16); cut(ring.buffer(.0009).difference(ring.buffer(-.0007)),fr,False)
for sg in(1,-1):
    pass
# rear bumper: crease + reflector + diffuser
RC=smooth_closed(T['rcrease'],40,closed=False)
cre=fB.to(RC); inn=np.vstack([cre,fB.to([(-2.24,.40,.33),(-2.30,.34,.48),(-2.27,.40,.66)])])
inP=Polygon(inn).buffer(0)
def rdisp(o,fr=fB):
    V_=verts(o); cl=LineString(cre); d2=np.array([cl.distance(Point(*q)) for q in fr.to(V_)]); y=V_[:,1]; k=np.clip((y-.40)/.22,0,1); k=k*k*(3-2*k); endf=np.clip((V_[:,2]-.36)/.05,0,1)*np.clip((.70-V_[:,2])/.05,0,1)
    dd=(.015*np.exp(-(d2/.10)**2))*k*endf; setv(o,V_-dd[:,None]*fB.d)
rin=piece(inP,fB,'rbump_in_L','Paint',g=.0001); 
diffP=Polygon([(-.585,.10),(-.578,.290),(-.553,.300),(-.525,.335),(-.482,.375),(-.352,.398),(0,.405),(.352,.398),(.482,.375),(.525,.335),(.553,.300),(.578,.290),(.585,.10)])
wR=(1.6,2.6)
c=pair(pr(inP,fB)); boolean(B,c); dele(c)
c=prism(diffP,fR,*wR); boolean(B,c); boolean(rin,c); dele(c)
rf=Polygon(corner_smooth(fB.to(T['refl'])[[0,1,2,3,4,5,6,7,8]],.003)).buffer(.0015)
c=pr(rf,fB); boolean(rin,c); boolean(B,pair(dup(c))); dele(c)
nrm(rin); rdisp(rin); add(rin,True)
rfl=plate(rf.buffer(-.001),fB,lambda v:SK.hit(v,fB)-.006,.01,'reflector_L','RedReflector',h=.02); add(rfl,True)
e=np.array(rf.exterior.coords)[:-1]; add(ribbon(fB.back(e,SK.hit(e,fB)),-fB.d*.022,'refw_L','Paint'),True)
dif=piece(diffP,fR,'diffuser','BlackSatin',w=wR); nrm(dif); Vd=verts(dif); Vd[:,0]+=.012*np.clip((.42-Vd[:,2])/.05,0,1); setv(dif,Vd); add(dif)
# diffuser central scoop + fins
sc=Polygon([(-.215,.352),(-.185,.375),(.185,.375),(.215,.352),(.20,.335),(-.20,.335)]); add(plate(sc,fR,lambda v:SK.hit(v,fR)-.004,.004,'dscoop','Dark'))
add(plate(Polygon([(-.25,.318),(-.235,.332),(.235,.332),(.25,.318)]),fR,lambda v:SK.hit(v,fR)+.012,.03,'dblade','BlackSatin'))
for y in(-.255,.255): add(rbox((-2.17,y,.262),(.13,.007,.075),.002,'fin','BlackSatin'))
add(rbox((-1.98,0,.235),(.30,1.0,.012),.004,'underR','Dark'))
EX=[]
for sg in(1,-1):
    for y in(.326,.427):
        o=lathe([(.036,.16),(.036,.004),(.0375,0),(.0445,-.002),(.0465,.002),(.0468,.16)],'exh','BlackChrome',48); setv(o,(lambda q:np.c_[-2.250-.014*(y<.4)+q[:,1],q[:,0]+sg*y,q[:,2]+.292])(verts(o))); EX.append(o)
        i=lathe([(.0355,.02),(.0355,.15),(0,.15)],'exi','ExhaustInner',32); setv(i,(lambda q:np.c_[-2.252+q[:,1],q[:,0]+sg*y,q[:,2]+.292])(verts(i))); EX.append(i)
add(join(EX,'exhausts'))
nrm(B); add(B)
# ---- panels
H=piece(hoodP,fT,'hood','Paint',w=(.5,1.5),g=GH*.6); 
for p,fr in ((hl,fH),): c=pair(pr(p,fr)); boolean(H,c); dele(c)
nrm(H); add(H)
L=piece(lidP,fR,'bootlid','Paint',w=(1.672,2.6)); c=pair(pr(tl.buffer(GAP),fTl)); boolean(L,c); dele(c); c=prism(RG,fG,1.4,2.4); boolean(L,c); dele(c); nrm(L); add(L)
DR=piece(door,fL,'door_L','Paint'); nrm(DR); 
fl=piece(fuel,fL,'fuel_L','Paint'); fl=flip(fl,'fuelflap'); nrm(fl); add(fl)
# skirt blade
sk=Polygon(corner_smooth(fL.to(T['skirt']),.003)); SKb=piece(sk,fL,'skirt_L','Paint',g=0); nrm(SKb); Vk=verts(SKb); top=LineString([(-.5,.284),(-.105,.294),(.414,.299),(.548,.298)]); dd=np.array([top.distance(Point(*q)) for q in fL.to(Vk)]); Vk[:,1]+=.001+np.clip(dd/.035,0,1)*.016; setv(SKb,Vk); add(SKb,True)
# vent insert
add(plate(vent.buffer(.001),fL,lambda v:SK.hit(v,fL)-.010,.004,'vent_L','BlackSatin',h=.02),True)
bl=smooth_closed([(.905,0,.7505),(.86,0,.757),(.80,0,.764),(.722,0,.7705)],14,closed=False); w=SK.hit(fL.to(bl),fL); bl[:,1]=w+.002; add(tube(bl,np.linspace(.0085,.0035,14),'ventblade_L','BlackGloss',10,flat=.6),True)
# side glass + trim
Bp=(.603+.523)/2
inner=DLO.buffer(-.017,join_style=1); bpillar=Polygon([(.603,1.40),(.523,.95),(.541,.95),(.632,1.40)])
trimF=DLO.difference(inner).buffer(0); frontcut=Polygon([(-1,.5),(-1,1.5),(.5955,1.40),(.5225,.95),(.5225,.5)])
gf=inner.intersection(frontcut).difference(Polygon([(-.62,.9),(-.62,1.1),(-.48,1.045),(-.40,.965),(-.40,.9)])); gr=inner.difference(frontcut).difference(bpillar)
tri=inner.intersection(frontcut).intersection(Polygon([(-.62,.9),(-.62,1.1),(-.48,1.045),(-.40,.965),(-.40,.9)]))
doorTrim=[];
belt=Polygon([(-.62,.88),(-.60,.948),(.5225,1.024),(.5225,.88)]); tF=piece(trimF.difference(belt.buffer(.001)),fL,'trim_L','ShadowTrim',g=0); nrm(tF); add(tF,True); tB=piece(trimF.intersection(belt),fL,'belt_L','ShadowTrim',g=0); nrm(tB)
bpz=piece(bpillar.intersection(inner),fL,'bpillar_L','BlackGloss',g=0); nrm(bpz); add(bpz,True)
GF=piece(gf.buffer(.002),fL,'glassF_L','GlassSide',SG,g=0); nrm(GF,offset=.01)
GR=piece(gr.buffer(.002),fL,'glassR_L','GlassTint',SG,g=0); nrm(GR,offset=.01); add(GR,True)
TR=piece(tri,fL,'mirrorbase_L','BlackSatin',g=0); nrm(TR)
# screens
cowl=LineString(fW.to([(x,s*y,z) for s in(1,) for x,y,z in wsE[10:]]+[(x,-y,z) for x,y,z in wsE[10:][::-1]])).buffer(.050)
wsi=WS.difference(cowl); W=piece(wsi,fW,'glassW','GlassWS',SG,w=(.2,1.7),g=.001); nrm(W,offset=.01); add(W)
co=piece(WS.intersection(cowl),fW,'cowl','BlackSatin',w=(.2,1.7),g=.001); nrm(co); setv(co,verts(co)-[0,0,.012]); add(co)
fr_=lambda pol,t:pol.difference(pol.buffer(-t,join_style=1))
def frit(pol,t,fr,w,name): 
    s=solid(-.0085,.001,'sf'); c=pr(fr_(pol,t),fr,w=w); boolean(s,c,'INTERSECT'); dele(c); s.name=name; s.data.materials.clear(); s.data.materials.append(M('Frit')); nrm(s,offset=.012); return add(s)
frit(wsi.buffer(-.001),.030,fW,(.2,1.7),'fritW'); frit(RG,.038,fG,(1.4,2.4),'fritR')
R_=piece(RG,fG,'glassB','GlassTint',SG,w=(1.4,2.4),g=.0015); nrm(R_,offset=.01); add(R_)
# arches: lips + liners
for ar,xc,nm in((arF,1.322,'F'),(arR,-1.350,'R')):
    e=np.array(ar.exterior.coords)[:-1]; e=e[(e[:,1]>(.21 if nm=='F' else .27))]; o=np.argsort(np.arctan2(e[:,1]-.1,e[:,0]+xc)); e=e[o]; w=SK.hit(e,fL); p3=fL.back(e,w-.0005)
    add(ribbon(p3,(0,-.028,0),'lip%s_L'%nm,'Paint',closed=False),True)
    a=np.linspace(-.25,math.pi+.25,48); q=np.array([(xc+.392*math.cos(t),(.79 if nm=='F' else .85),.335+.397*math.sin(t)) for t in a]); add(ribbon(q,(0,-.36,0),'liner%s_L'%nm,'Dark',closed=False),True)
    vv=[(xc,.50,.335)]+[(x,.50,z) for x,_,z in q]; add(mk('lback%s_L'%nm,vv,[[0,i,i+1] for i in range(1,len(q))],'Dark'),True)
DOOR=[DR,GF,TR,tB]
import pickle
exec(open('work/build_detail.py').read())
