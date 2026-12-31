import sys; sys.path.insert(0,'work')
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from geo import *
rng=np.random.default_rng(5)
Y0,Y1=-9.4,3.9   # track edges
def quadgrid(x0,x1,y0,y1,nx,ny,z,name,mat,uv=lambda x,y:(x/2,y/2)):
    X=np.linspace(x0,x1,nx+1);Y=np.linspace(y0,y1,ny+1); Vv=[(x,y,z(x,y) if callable(z) else z) for x in X for y in Y]; F=[[i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1] for i in range(nx) for j in range(ny)]
    o=mk(name,Vv,F,mat); u=o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: v=o.data.vertices[l.vertex_index].co; u.data[l.index].uv=uv(v.x,v.y)
    return o
def boxes(L,name,mat,uvs=None):
    """list of (cx,cy,cz,sx,sy,sz)"""
    Vv=[];F=[];U=[]
    for c in L:
        x,y,z,a,b,h=c; o=len(Vv)
        for s in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]: Vv.append((x+s[0]*a/2,y+s[1]*b/2,z+s[2]*h/2))
        F+=[[o+i for i in f] for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
    o=mk(name,Vv,F,mat,smooth=False); u=o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        n=p.normal
        for l in p.loop_indices:
            v=o.data.vertices[o.data.loops[l].vertex_index].co; u.data[l].uv=((v.x if abs(n.x)<.5 else v.y)/2,(v.z if abs(n.z)<.5 else v.y)/2)
    return o
quadgrid(-120,150,Y0,Y1,90,6,0,'T_asphalt','Asphalt')
quadgrid(-120,150,Y0,Y1,40,1,.0015,'T_line','RaceLine',lambda x,y:((x+120)/90,(y-Y0)/(Y1-Y0)))
P=[(-120,150,Y1-.32,Y1-.20),(-120,150,Y0+.20,Y0+.32)]
def grid(x,y): return [(x-.10,x+.10,y-1.30,y+1.30),(x-1.1,x-.1,y+1.18,y+1.30),(x-1.1,x-.1,y-1.30,y-1.18)]
for i in range(9): P+=grid(2.62-8*i,0 if i%2==0 else -5.6)
P+=[(10.0,10.30,Y0+.32,Y1-.32)]
for k,(a,b,c,d) in enumerate(P): quadgrid(a,b,c,d,max(1,int((b-a)/6)),1,.0022,'T_paint%d'%k,'RoadPaint',lambda x,y:(x/1.7,y/1.7+.13*x*0))
# chequer band
sq=.44; n=int((Y1-Y0-.64)/sq)
for ix in range(2):
    for iy in range(n):
        x=10.42+ix*sq; y=Y0+.32+iy*sq; quadgrid(x,x+sq,y,y+sq,1,1,.0022,'T_chk',('RoadPaint' if (ix+iy)%2 else 'RoadBlack'),lambda x,y:(x/1.7,y/1.7))
for i in range(7):
    x=-1.0-8*i; y=0 if i%2==0 else -5.6; quadgrid(x-13,x,y-1.05,y+1.05,1,1,.0030+.0002*i,'T_rub%d'%i,'Rubber',lambda X,Y,x=x,y=y:((x-X)/13,(Y-y+1.05)/2.1))
# kerbs
def kerb(y0,s,name):
    pf=[(0,0),(.05,.018),(.45,.045),(.95,.030),(1.05,-.01)]; V={0:[],1:[]};F={0:[],1:[]}
    for i in range(-60,90):
        c=i%2; Vv=V[c]; o=len(Vv)
        for x in(i,i+1): 
            for a,h in pf: Vv.append((x,y0+s*a,h))
        for j in range(4): q=[o+j,o+5+j,o+6+j,o+1+j]; F[c].append(q if s>0 else q[::-1])
    for c in(0,1): 
        o=mk(name+str(c),V[c],F[c],'KerbRed' if c else 'KerbWhite'); u=o.data.uv_layers.new(name='UVMap')
        for l in o.data.loops: v=o.data.vertices[l.vertex_index].co; u.data[l.index].uv=(v.x/1.7,v.y/1.7)
kerb(Y1,1,'T_kerbL'); kerb(Y0,-1,'T_kerbR')
# grass
gz=lambda x,y:-.012+.05*math.sin(x*.11)*math.sin(y*.19)*min(1,max(0,(abs(y+2.7)-8)/12))
quadgrid(-130,170,Y1+1.0,90,60,20,gz,'T_grassL','Grass',lambda x,y:(x/2.6,y/2.6)); quadgrid(-130,170,-12.3,Y0-1.0,60,2,-.012,'T_grassR','Grass',lambda x,y:(x/2.6,y/2.6))
quadgrid(-130,170,-90,-12.3,50,18,-.02,'T_paddock','Asphalt2'); quadgrid(-260,-120,-90,90,10,10,-.03,'T_grassB','Grass',lambda x,y:(x/2.6,y/2.6)); quadgrid(150,300,-90,90,10,10,-.03,'T_grassF','Grass',lambda x,y:(x/2.6,y/2.6))
# grass tufts
Vv=[];F=[]
def tuft(x,y,s):
    for _ in range(9):
        a=rng.random()*6.28; l=s*rng.uniform(.6,1.2); w=.0035; b=rng.uniform(.15,.75); px,py=x+rng.normal(0,.022),y+rng.normal(0,.022); o=len(Vv); dx,dy=math.cos(a),math.sin(a)
        Vv.extend([(px-dy*w,py+dx*w,-.012),(px+dy*w,py-dx*w,-.012),(px+dx*b*l*.35+dy*w*.7,py+dy*b*l*.35-dx*w*.7,l*.6-.012),(px+dx*b*l*.35-dy*w*.7,py+dy*b*l*.35+dx*w*.7,l*.6-.012),(px+dx*b*l,py+dy*b*l,l*(1-.35*b)-.012)]); F.extend([[o,o+1,o+2,o+3],[o+3,o+2,o+4]])
for _ in range(5200):
    y=Y1+1.02+abs(rng.normal(0,1.5)); x=rng.normal(0,9); tuft(x,y,.085)
for _ in range(2400): tuft(rng.normal(0,9),Y0-1.02-abs(rng.normal(0,.8)),.08)
mk('T_tufts',Vv,F,'GrassBlade',smooth=False)
# left: armco + boards
L=[];posts=[]
for z in(.42,.74): 
    pf=[(0,-.15),(.05,-.12),(.05,-.05),(0,0),(.05,.05),(.05,.12),(0,.15)]; Vq=[(x,9.6-a,z+b) for x in(-120,150) for a,b in pf]; mk('T_armco',Vq,[[j,j+1,8+j,7+j] for j in range(6)],'Galv')
boxes([(x,9.72,.45,.10,.12,.95) for x in np.arange(-60,90,2)],'T_posts','Galv')
def fence(y,z0,z1,x0,x1,nm):
    Vq=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; o=mk(nm,Vq,[[0,1,2,3]],'Fence',smooth=False); u=o.data.uv_layers.new(name='UVMap')
    for l,(a,b) in zip(o.data.loops,[(0,0),((x1-x0)/.42,0),((x1-x0)/.42,(z1-z0)/.42),(0,(z1-z0)/.42)]): u.data[l.index].uv=(a,b)
    boxes([(x,y+.05*(1 if y>0 else -1),(z0+z1)/2,.07,.07,z1-z0+.1) for x in np.arange(x0,x1+.1,4)]+[((x0+x1)/2,y,z1,x1-x0,.04,.04)],nm+'p','Galv')
fence(10.4,0,3.4,-60,80,'T_fenceL'); 
def boards(y,z0,h,x0,n,w,face,nm):
    for i in range(n):
        x=x0+i*w; k=[0,3,1,2][i%4]; u0,v0=(k%2)*.5,.5-(k//2)*.5; xa,xb=(x,x+w-.04)
        o=mk('%s%d'%(nm,i),[(xa,y,z0),(xb,y,z0),(xb,y,z0+h),(xa,y,z0+h)],[[0,1,2,3]],'Boards',smooth=False); u=o.data.uv_layers.new(name='UVMap'); q=[(0,0),(1,0),(1,1),(0,1)] if face<0 else [(1,0),(0,0),(0,1),(1,1)]
        for l,(a,b) in zip(o.data.loops,q): u.data[l.index].uv=(u0+a*.5,v0+b*.5)
boards(9.86,1.05,1.0,-44,22,4.2,-1,'T_adL'); 
# grandstand
seat=[[],[],[]];deck=[]
for r in range(14):
    y=15+r*.85; z=.8+r*.46; deck.append((-6,y,z/2,64,.85,z))
    for x in np.arange(-37.6,25.6,.55):
        if abs((x+37.6)%16)<.9: continue
        c=0 if (rng.random()<.86) else 1; c=2 if int((x+60)/10.5)%3==1 and rng.random()<.9 else c; seat[c].append((x,y-.05,z+.22,.42,.38,.05)); seat[c].append((x,y+.17,z+.42,.42,.05,.40))
boxes(deck,'T_stand','Concrete'); [boxes(s,'T_seat%d'%i,m) for i,(s,m) in enumerate(zip(seat,('SeatBlue','SeatWhite','SeatRed')))]
Vq=[(-39,12.5,11.2),(27,12.5,11.2),(27,28.5,9.6),(-39,28.5,9.6)]; mk('T_sroof',Vq+[(x,y,z-.25) for x,y,z in Vq],[[0,1,2,3],[7,6,5,4],[4,5,1,0],[5,6,2,1],[7,4,0,3]],'RoofWhite',smooth=False)
cols=[]
for x in np.arange(-37,27,8.8): cols+=[(x,27.6,4.8,.30,.30,9.6),(x,20.5,10.0,.14,15.5,.16)]
boxes(cols,'T_scol','SteelWhite'); boxes([(-6,14.4,1.0,64,.12,2.0)],'T_sfront','PanelBlue')
# right: pit wall, fence, building
boxes([(15,-12.45,.52,270,.32,1.04)],'T_pitwall','Concrete'); fence(-12.45,1.04,3.3,-60,80,'T_fenceR'); boards(-12.285,.12,.80,-45.5,24,3.9,1,'T_adR')
for i in range(13):
    x=-54+i*8; o=mk('T_pit%d'%i,[(x,-26,0),(x+8,-26,0),(x+8,-26,7.2),(x,-26,7.2)],[[1,0,3,2]],'PitFace',smooth=False); u=o.data.uv_layers.new(name='UVMap')
    for l,(a,b) in zip(o.data.loops,[(0,0),(1,0),(1,1),(0,1)]): u.data[l.index].uv=(a,b)
boxes([(-2,-31,3.6,104,9.9,7.2)],'T_pitb','PanelGrey'); boxes([(-2,-27.6,7.45,106,7.5,.30),(-2,-25.2,3.72,104,1.8,.14)],'T_pitr','RoofWhite'); boxes([(-54+i*8,-24.4,1.86,.12,.12,3.7) for i in range(14)]+[(-2,-24.35,4.75,104,.05,.05),(-2,-24.35,4.30,104,.03,.03)]+[(-54+i*2,-24.35,4.25,.04,.04,1.0) for i in range(53)],'T_pitc','SteelWhite')
# start gantry
G_=[]; gx=13.2
for y in(Y1+1.9,Y0-1.75):
    for a in(-.28,.28):
        for b in(-.28,.28): G_.append((gx+a,y+b,3.0,.07,.07,6.0))
    for k in range(8): G_+=[(gx,y-.28,.4+k*.75,.56,.04,.04),(gx,y+.28,.4+k*.75,.56,.04,.04),(gx-.28,y,.4+k*.75,.04,.56,.04),(gx+.28,y,.4+k*.75,.04,.56,.04)]
yc,yl=(Y0+Y1)/2,(Y1-Y0)+4.2
for a in(-.28,.28):
    for z in(5.5,6.05): G_.append((gx+a,yc,z,.07,yl,.07))
for k in np.arange(-yl/2,yl/2,.62): G_+=[(gx-.28,yc+k,5.77,.035,.035,.55),(gx+.28,yc+k,5.77,.035,.035,.55),(gx,yc+k,6.05,.56,.035,.035)]
boxes(G_,'T_gantry','SteelWhite'); boxes([(gx-.36,-2.75,5.15,.12,3.6,.95)],'T_lbox','PanelBlack')
for k in range(5):
    for z in(5.36,4.95):
        c=lathe([(.13,0),(.13,.02),(.10,.035),(0,.045)],'T_start','StartLight',20); v=verts(c); setv(c,np.c_[gx-.425-v[:,1],-2.75+(k-2)*.64+v[:,0],z+v[:,2]])
boxes([(gx-.33,2.6,5.78,.05,4.4,.62)],'T_gsign','PanelBlue'); boxes([(gx-.33,-8.0,5.78,.05,4.4,.62)],'T_gsign2','PanelBlue')
def ttext(s,size,loc,mat,rot): 
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.font=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf'); cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.resolution_u=3; t=bpy.data.objects.new('t',cu); coll().objects.link(t); t.location=loc; t.rotation_euler=rot; C.view_layer.update(); dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); me.transform(t.matrix_world); bpy.data.objects.remove(t); o=bpy.data.objects.new('T_text',me); coll().objects.link(o); me.materials.clear(); me.materials.append(M(mat))
for y in(2.6,-8.0): ttext('START',.50,(gx-.362,y,5.78),'SignWhite',(math.pi/2,0,-math.pi/2))
# light masts, distance boards, bollards
boxes([(x,31.5,8,.25,.25,16) for x in(-50,40)]+[(x,-36.5,8,.25,.25,16) for x in(-50,10,55)]+[(x,31.2,16,2.6,.3,1.2) for x in(-50,40)],'T_mast','Galv')
for i,(x,t) in enumerate(((62,'150'),(84,'100'))): boxes([(x,6.4,.9,.05,.95,1.1)],'T_db','PanelBlack'); ttext(t,.5,(x-.03,6.4,.95),'SignWhite',(math.pi/2,0,-math.pi/2))
groups={}
for o in list(bpy.data.objects):
    if o.type=='MESH': groups.setdefault(o.data.materials[0].name,[]).append(o)
for m_,l in groups.items():
    if len(l)>1 and m_ not in('Rubber',): join(l,'T_'+m_)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m2/work/track.blend'); print('track tris',sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons),len(bpy.data.objects))
