# ================= interior (RHD: driver at y<0)
I=[]
def bx(c,s,r,mat,rot=None,seg=3): o=rbox(c,s,r,'int',mat,rot,seg); I.append(o); return o
def stitch(P,r=.0013,mat='StitchBlue'): o=tube(P,r,'int',mat,5); return o
def extr(prof,ys,name,mat,scale=None):
    k=len(prof); Vv=[]; 
    for i,y in enumerate(ys):
        for x,z in prof: dx,dz=(scale(y) if scale else (0,0)); Vv.append((x+dx,y,z+dz))
    return mk(name,Vv,[[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j] for i in range(len(ys)-1) for j in range(k-1)],mat)
# floor, tunnel, bulkheads
bx((-.35,0,.235),(2.6,1.42,.03),.01,'Carpet'); bx((1.03,0,.55),(.03,1.45,.70),.01,'Dark'); bx((.92,0,.33),(.25,1.4,.02),.005,'Carpet',(0,-.7,0))
bx((1.47,0,.50),(.86,.92,.46),.02,'Dark'); bx((-1.62,0,.62),(.60,1.30,.62),.02,'Dark'); bx((0,0,.205),(3.9,1.25,.012),.004,'Dark')
# parcel shelf
bx((-1.43,0,1.000),(.52,1.16,.03),.012,'DashSoft')
# dash
dp=[(.86,.985),(.74,.985),(.60,.985),(.50,.972),(.445,.948),(.430,.915),(.436,.86),(.455,.79),(.47,.74),(.52,.66),(.60,.56),(.70,.48)]
ys_=np.linspace(-.715,.715,25); I.append(extr(dp,ys_,'int','DashSoft',lambda y:(-.10*(abs(y)/.715)**3+.03*0,-.030*(abs(y)/.715)**2)))
# trim strip carbon (passenger side + driver right), silver line
sx=lambda y:-.10*(abs(y)/.715)**3; sz=lambda y:-.030*(abs(y)/.715)**2
def strip(y0,y1,z0,z1,off,mat): 
    yy=np.linspace(y0,y1,12); Vv=[]
    for y in yy:
        for z in(z0,z1): x=np.interp(z,[.74,.79,.86,.915,.948],[.47,.455,.436,.430,.445]); Vv.append((x+sx(y)-off,y,z+sz(y)))
    o=mk('int',Vv,[[i*2,i*2+1,i*2+3,i*2+2] for i in range(11)],mat); I.append(o)
strip(.16,.66,.862,.925,.004,'Carbon'); strip(.16,.66,.852,.858,.007,'Silver'); strip(-.66,-.60,.862,.925,.004,'Carbon')
# binnacle + gauges
bn=[(.66,.99),(.50,1.045),(.40,1.058),(.372,1.050),(.385,1.035)]
I.append(extr(bn,np.linspace(-.565,-.175,13),'int','DashSoft',lambda y:(0,-.045*(abs(y+.37)/.195)**4)))
bx((.455,-.37,.975),(.05,.36,.125),.02,'DashSoft',(0,.25,0))
g=mk('int',[(.392,-.215,.922),(.392,-.525,.922),(.421,-.525,1.036),(.421,-.215,1.036)],[[0,1,2,3]],'Gauges',False); uvmap(g,lambda V_:np.array([[0,0],[1,0],[1,1],[0,1]],float)); I.append(g)
# screen
bx((.505,0,1.045),(.016,.262,.112),.012,'BlackGloss',(0,.22,0)); s_=mk('int',[(.4855,.118,.998),(.4855,-.118,.998),(.5075,-.118,1.092),(.5075,.118,1.092)],[[0,1,2,3]],'Screen',False); uvmap(s_,lambda V_:np.array([[0,0],[1,0],[1,1],[0,1]],float)); I.append(s_)
# vents with slats
def ventb(y,z,w,h,x):
    bx((x,y,z),(.02,w,h),.008,'Silver'); bx((x-.004,y,z),(.02,w-.010,h-.010),.005,'Dark')
    for k in range(5): bx((x-.012,y,z-h/2+.014+k*(h-.028)/4),(.012,w-.014,.0022),.0008,'BlackSatin',(0,.3,0))
ventb(.082,.915,.135,.062,.436); ventb(-.082,.915,.135,.062,.436); ventb(.672,.880,.085,.080,.352); ventb(-.672,.880,.085,.080,.352)
# centre stack: radio, climate
bx((.452,0,.845),(.02,.315,.052),.006,'BlackGloss',(0,-.18,0)); bx((.468,0,.780),(.02,.315,.060),.006,'BlackGloss',(0,-.22,0))
def knob(x,y,z,r,l,mat='Silver',tilt=-.2):
    o=lathe([(r,0),(r,l*.8),(r*.9,l),(0,l)],'int',mat,28); v=verts(o); setv(o,np.c_[x-v[:,1],y+v[:,0],z+v[:,2]]); I.append(o)
knob(.441,0,.846,.015,.016); knob(.458,.115,.781,.017,.018); knob(.458,-.115,.781,.017,.018)
for k in range(8): bx((.440,-.135+k*.0385 if abs(-.135+k*.0385)>.02 else .3,.846),(.008,.030,.013),.002,'BlackSatin')
for k in range(5): bx((.456,-.066+k*.033,.769),(.008,.028,.013),.002,'BlackSatin')
# console
cp=[(-.10,.40),(-.108,.56),(-.098,.585),(-.05,.592),(.05,.592),(.098,.585),(.108,.56),(.10,.40)]
xs=np.linspace(.50,-.52,16); Vv=[]
for x in xs:
    dz=np.interp(x,[-.52,-.2,.15,.40,.50],[.03,.03,.02,.06,.13])
    for y,z in cp: Vv.append((x,y,z+(dz if z>.5 else 0)))
I.append(mk('int',Vv,[[i*8+j,i*8+j+1,(i+1)*8+j+1,(i+1)*8+j] for i in range(15) for j in range(7)],'DashSoft'))
bx((.13,0,.618),(.23,.125,.014),.006,'Silver'); bx((.13,0,.620),(.215,.110,.014),.006,'BlackGloss'); bx((-.045,.045,.624),(.10,.10,.012),.006,'Carbon'); bx((-.045,-.055,.622),(.12,.07,.010),.004,'Carbon')
# DCT selector
sh=smooth_closed([(.145,0,.625),(.143,0,.655),(.138,0,.685),(.128,0,.715),(.118,0,.728)],14,closed=False); I.append(tube(sh,np.interp(np.arange(14),[0,5,9,12,13],[.007,.009,.0165,.0185,.011]),'int','Silver',16)); bx((.122,0,.730),(.030,.026,.010),.005,'BlackGloss',(0,.5,0))
o=lathe([(.026,0),(.027,.018),(.025,.022),(.021,.0235),(0,.0225)],'int','Silver',36); v=verts(o); setv(o,np.c_[-.045+v[:,0],.045+v[:,2],.630+v[:,1]]); I.append(o)
hb=smooth_closed([(-.02,-.062,.635),(-.10,-.062,.655),(-.18,-.062,.672)],8,closed=False); I.append(tube(hb,.016,'int','Leather',12))
bx((-.32,.0,.668),(.24,.165,.055),.022,'Leather',seg=5); 
# steering wheel
def swheel():
    G_=[]; a=np.linspace(0,2*math.pi,73)[:-1]; ring=np.c_[np.cos(a)*.183,np.sin(a)*.183,np.zeros(72)]; ring[:,1]=np.maximum(ring[:,1],-.176); ro=.0155+.002*(np.abs(np.abs(np.cos(a))-.85)<.15)
    G_.append(tube(ring,ro,'int','Leather',14,closed=True)); q=ring.copy(); q[:,2]+=0; q*= (1-.0157/.183); 
    for c_,off in(('StitchBlue',.0025),('StitchRed',-.0025)): z=q.copy(); z[:,2]+=off; G_.append(tube(z,.0011,'int',c_,5,closed=True))
    hub=subsurf([(x,y,z) for z in(-.03,.022) for x,y in[(-.075,.05),(.075,.05),(.085,-.01),(.05,-.062),(-.05,-.062),(-.085,-.01)]],[[5,4,3,2,1,0],[6,7,8,9,10,11]]+[[i,(i+1)%6,(i+1)%6+6,i+6] for i in range(6)],3,'int','DashSoft'); G_.append(hub)
    for s1 in(1,-1): 
        G_.append(plate(Polygon([(s1*.055,.035),(s1*.172,.022),(s1*.175,-.022),(s1*.060,-.035)]).buffer(0),Frame((0,0,1),(0,1,0)),lambda v:np.full(len(v),.004),.02,'int','BlackSatin')); G_.append(plate(Polygon([(s1*.075,.020),(s1*.145,.018),(s1*.145,-.014),(s1*.078,-.018)]).buffer(-.004).buffer(.004),Frame((0,0,1),(0,1,0)),lambda v:np.full(len(v),.009),.006,'int','BlackGloss'))
        G_.append(tube(smooth_closed([(s1*.030,-.055,.006),(s1*.034,-.11,.004),(s1*.045,-.172,.0)],8,closed=False),.007,'int','Silver',8)); G_.append(plate(Polygon([(s1*.10,.005),(s1*.165,.06),(s1*.172,.045),(s1*.12,-.02)]).buffer(0),Frame((0,0,1),(0,1,0)),lambda v:np.full(len(v),-.03),.004,'int','Silver'))
    G_.append(tube(np.linspace((0,0,-.03),(0,0,-.22),4),.035,'int','BlackSatin',16))
    f_=Frame((0,0,1),(0,1,0)); cp_=disk((0,0,.0225),f_,.022,'int','BadgeWheel'); uvmap(cp_,lambda V_:f_.to(V_)/(2*.022*1.03)+.5); G_.append(cp_); w_=join(G_,'steering')
    d=np.array([-.92,0,.38]); d/=np.linalg.norm(d); fr=Frame(d); v=verts(w_); setv(w_,v[:,:1]*fr.u+v[:,1:2]*fr.v+v[:,2:]*fr.d+np.array([.205,-.37,.880])); return add(w_)
swheel()
# seats
def seat(y0):
    G_=[]; L_='Leather'
    def cush(secs,mat=L_,lev=2): o=loft(secs,'seat',mat,lev); G_.append(o); return o
    def cs(x,z,w,h,b): return [(x,y0-w,z-h),(x,y0-w*1.03,z+b*.5),(x,y0-w*.80,z+b),(x,y0-w*.55,z+.004),(x,y0,z),(x,y0+w*.55,z+.004),(x,y0+w*.80,z+b),(x,y0+w*1.03,z+b*.5),(x,y0+w,z-h),(x,y0,z-h)]
    cush([cs(-.40,.500,.235,.12,.035),cs(-.36,.500,.25,.12,.045),cs(-.22,.500,.262,.13,.055),cs(-.05,.515,.262,.14,.055),cs(.08,.530,.255,.14,.045),cs(.135,.520,.24,.12,.03),cs(.150,.485,.23,.08,.02)])
    # backrest: sections up the back, plane tilted
    ax=np.array([-.36,0,.93]); ax/=np.linalg.norm(ax); nx=np.array([.93,0,.36]); nx/=np.linalg.norm(nx); o0=np.array([-.375,y0,.50])
    def bs(t,w,b,th): 
        c_=o0+ax*t; f=lambda y,d:tuple(c_+np.array([0,y,0])+nx*d); return [f(-w,-th),f(-w*1.03,b*.5),f(-w*.82,b),f(-w*.56,.004),f(0,0),f(w*.56,.004),f(w*.82,b),f(w*1.03,b*.5),f(w,-th),f(0,-th-.01)]
    cush([bs(0,.24,.05,.07),bs(.06,.25,.075,.09),bs(.22,.265,.095,.10),bs(.38,.268,.085,.09),bs(.50,.250,.055,.075),bs(.58,.205,.028,.06),bs(.64,.135,.015,.05),bs(.72,.125,.018,.05),bs(.79,.115,.010,.045),bs(.815,.09,-.005,.035)])
    for s1 in(1,-1):
        P=[tuple(o0+ax*t+np.array([0,s1*w,0])+nx*d) for t,w,d in[(.03,.142,.012),(.15,.150,.013),(.30,.152,.013),(.45,.142,.010),(.55,.118,.007),(.68,.075,.005)]]; G_.append(tube(smooth_closed(P,24,closed=False),.0016,'seat','StitchBlue',5))
        P=[(x,y0+s1*.148,z+.0095) for x,z in[(-.34,.497),(-.2,.498),(-.05,.511),(.08,.526),(.125,.520)]]; G_.append(tube(smooth_closed(P,20,closed=False),.0016,'seat','StitchBlue',5))
        P=[tuple(o0+ax*t+np.array([0,s1*w,0])+nx*d) for t,w,d in[(.05,.226,.062),(.2,.238,.083),(.38,.241,.074),(.50,.224,.047)]]; G_.append(tube(smooth_closed(P,20,closed=False),.0016,'seat','StitchBlue',5))
    # M perforated stripes
    for k,(w_) in enumerate((.030,.022,.014)):
        for t in(.30+k*.052,): 
            for s1 in(1,-1): c_=o0+ax*t+nx*.0045; e_=[c_+np.array([0,s1*.062-w_,0])-ax*.018,c_+np.array([0,s1*.062+w_,0])-ax*.018,c_+np.array([0,s1*.062+w_,0])+ax*.018,c_+np.array([0,s1*.062-w_,0])+ax*.018]; G_.append(mk('seat',e_,[[0,1,2,3]],'SeatStripe',False))
        x=-.02-k*.055; G_.append(mk('seat',[(x+dx,y0+dy,.5215+(x+dx)*.10) for dx,dy in((-.018,-.05),(.018,-.05),(.018,.05),(-.018,.05))],[[0,1,2,3]],'SeatStripe',False))
    G_.append(rbox((-.13,y0,.37),(.46,.40,.14),.02,'seat','BlackSatin')); G_.append(rbox((-.13,y0,.275),(.62,.05,.05),.01,'seat','BlackSatin'))
    G_.append(rbox((-.30,y0+(.13 if y0<0 else -.13)*1.55,.545),(.045,.03,.10),.006,'seat','BlackGloss',(0,-.3,0))); G_.append(rbox((-.285,y0+(.13 if y0<0 else -.13)*1.55,.592),(.047,.031,.018),.005,'seat','RedBtn',(0,-.3,0)))
    return add(join(G_,'seat_%s'%('L' if y0>0 else 'R')))
seat(.37); seat(-.37)
# rear bench
for y0 in(.31,-.31):
    I.append(loft([[(x,y0-.24,z-.12),(x,y0-.25,z+.01),(x,y0-.13,z),(x,y0,z-.012),(x,y0+.13,z),(x,y0+.25,z+.01),(x,y0+.24,z-.12)] for x,z in((-1.12,.50),(-1.0,.505),(-.80,.52),(-.66,.525),(-.62,.49))],'int','Leather',2))
    I.append(loft([[(x-.08,y0-.24,z),(x+.02,y0-.25,z),(x+.01,y0-.13,z),(x,y0,z),(x+.01,y0+.13,z),(x+.02,y0+.25,z),(x-.08,y0+.24,z)] for x,z in((-1.06,.48),(-1.09,.62),(-1.16,.80),(-1.22,.95),(-1.26,1.02))],'int','Leather',2))
bx((-1.08,0,.62),(.10,.16,.55),.03,'Leather',(0,-.28,0))
for s1 in(1,-1): bx((-1.02,s1*.70,.70),(.92,.05,.56),.02,'DashSoft'); bx((-.62,s1*.655,1.09),(.05,.016,.24),.008,'Headliner',(0,-.12,0))
# rear view mirror
bx((.215,0,1.215),(.022,.235,.062),.018,'BlackSatin',(0,-.12,0),5); bx((.203,0,1.213),(.004,.215,.048),.0015,'MirrorGlass',(0,-.12,0)); I.append(tube(np.linspace((.215,0,1.24),(.24,0,1.285),4),.009,'int','BlackSatin',8))
# pedals
for y,w_ in((-.44,.05),(-.345,.085)): bx((.78,y,.40),(.012,w_,.11 if w_<.06 else .06),.004,'BlackSatin',(0,-.5,0))
bx((.80,-.25,.40),(.012,.06,.13),.004,'BlackSatin',(0,-.7,0))
for y in(.37,-.37): bx((.35,y,.256),(.68,.44,.012),.005,'Mat',seg=2)
add(join(I,'interior'))
# sill plates
for s1 in(1,-1): add(rbox((.12,s1*.795,.345),(1.05,.05,.006),.002,'sill','Silver'))
# ---------------- door cards
dc=Polygon(door.buffer(-.012)).intersection(box(-.70,.38,.62,1.05))
card=plate(dc,fL,lambda v:SK.hit(v,fL)-.030-.028*np.clip((.86-v[:,1])/.12,0,1),.012,'dcard_L','DashSoft',h=.03,smooth=True)
cw=lambda off:(lambda v:SK.hit(v,fL)-.030-.028*np.clip((.86-v[:,1])/.12,0,1)-.012-off)
def onc(x,z,off): uv=fL.to([(x,0,z)]); return fL.back(uv,cw(off)(uv))[0]
st=np.array([onc(x,z,.002) for x,z in[(.50,.80),(.40,.785),(.10,.78),(-.20,.79),(-.45,.80)]]); st2=st+[0,0,.095]
ins=Polygon(fL.to([(.58,0,.80),(.10,0,.785),(-.45,0,.805),(-.45,0,.880),(.10,0,.862),(.56,0,.865)])); c1=plate(ins,fL,cw(.001),.004,'dins_L','Alcantara',h=.04)
arm_=loft([[tuple(onc(x,z0,d)) for z0,d in((.665,-.004),(.660,.040),(.690,.056),(.715,.052),(.722,-.004))] for x in(.30,.22,.0,-.25,-.42,-.46)],'darm_L','Leather',2)
pull=smooth_closed([onc(.42,.70,.0),onc(.36,.735,.040),onc(.25,.755,.052),onc(.10,.74,.050),onc(.02,.71,.035)],20,closed=False); pl=tube(pull,.0125,'dpull_L','Carbon',12)
hd=rbox(onc(.36,.835,.008),(.115,.014,.026),.006,'dhand_L','Silver'); hd2=rbox(onc(.36,.835,.003),(.15,.010,.050),.004,'dhand2_L','BlackSatin')
pk=rbox(onc(.05,.46,.022),(.75,.050,.13),.02,'dpock_L','DashSoft'); spk=lathe([(.075,0),(.075,.006),(.070,.008),(0,.006)],'dspk_L','Speaker',36); v=verts(spk); pc=onc(.46,.52,.0); setv(spk,np.c_[v[:,0],-v[:,1],v[:,2]]+pc); spk.data.flip_normals()
DCARD=[card,c1,arm_,pl,hd,hd2,pk,spk,tube(smooth_closed(st,20,closed=False),.0016,'dst_L','StitchBlue',5),tube(smooth_closed(st2,20,closed=False),.0016,'dst2_L','StitchBlue',5)]
