import sys; sys.path.insert(0,'work')
import numpy as np,cv2,json
from scipy.optimize import least_squares
from geo import Skin,Frame
V,F=np.load('work/skin.npy',allow_pickle=True); sk=Skin(np.array(V,float),np.array(F,int)); fT=Frame((0,0,1),(1,0,0))
X=np.array([1.55,1.40,1.25,1.10,.98,.88,.80,.745,.710,.690]);
gx=np.array([.70,.745,.80,.88,.98,1.10,1.25,1.40]); gy=np.array([.697,.71,.728,.745,.75,.755,.757,.752]); gz=np.array([sk.hit(fT.to([(x,y,0)]),fT)[0] for x,y in zip(gx,gy)])
G=lambda x:np.array([x,np.interp(x,gx,gy),np.interp(x,gx,gz)])
# free points: prior, sigma, image L(right side y<0), image R
FR=[((1.27,.58,.80),(.06,.05,.05),(160,680),(1795,645)),((1.70,.555,.74),(.08,.06,.04),(205,1212),(1768,1180)),((1.20,.49,.82),(.10,.08,.05),(310,640),(1655,630))]
C=[((.80,0,.995),(.03,.001,.02),(985,298)),((1.82,0,.76),(.06,.001,.04),(985,1440))]
def un(p): return p[:3],p[3:6],p[6]*1600,p[7:7+9].reshape(3,3),p[16:22].reshape(2,3),p[22:26]
def pj(r,t,f,P): q=cv2.Rodrigues(r)[0]@np.asarray(P)+t; return q[:2]/q[2]*f+[1008,756]
m=lambda P:np.array([P[0],-P[1],P[2]])
def res(p):
    r,t,f,A,B_,gxs=un(p); e=[]
    for a,(pr,s,il,ir) in zip(A,FR): e+=list((pj(r,t,f,m(a))-il)/12)+list((pj(r,t,f,a)-ir)/12)+list((a-pr)/s)
    for a,(pr,s,i) in zip(B_,C): e+=list((pj(r,t,f,a)-i)/15)+list((a-pr)/s)
    e+=list((pj(r,t,f,(.665,-.712,.975))-(232,225))/15)+list((pj(r,t,f,(.665,.712,.975))-(1702,205))/15)
    for x,(s,i) in zip(gxs,((1,(1840,320)),(1,(2005,500)),(-1,(104,312)),(-1,(6,430)))): g=G(x); g[1]*=s; e+=list((pj(r,t,f,g)-i)/15)
    e.append((p[6]-1)/.06); return np.array(e)
R0=np.array([[0,1,0],[.7,0,-.7],[-.7,0,-.7]]); r0=cv2.Rodrigues(R0)[0].ravel(); best=None
for cx,cz in((2.0,1.7),(2.3,1.8),(1.8,1.6),(2.1,2.0)):
    d=np.array([1.3,0,.8])-np.array([cx,0,cz]); d/=np.linalg.norm(d); rt=np.array([0,1.,0]); dn=np.cross(d,rt); R0=np.array([rt,dn,d]); 
    if dn[2]>0: R0=np.array([rt,dn,d]); 
    r0=cv2.Rodrigues(R0)[0].ravel(); t0=-R0@np.array([cx,0,cz]); p=np.r_[r0,t0,1,np.ravel([a[0] for a in FR]),np.ravel([a[0] for a in C]),.8,1.0,.8,.9]
    s=least_squares(res,p,max_nfev=400); 
    if best is None or s.cost<best.cost: best=s
r,t,f,A,B_,gxs=un(best.x); R=cv2.Rodrigues(r)[0]; print('cost',best.cost,'cam',(-R.T@t).round(3),'f',f); print(A.round(3));print(B_.round(3),gxs.round(3)); print(pj(r,t,f,(.665,-.712,.975)),pj(r,t,f,(.665,.712,.975)))
J=json.load(open('work/ba.json')); J['cams']['engine']={'r':r.tolist(),'t':t.tolist(),'f':float(f),'size':[2016,1512]}; json.dump(J,open('work/ba.json','w'))
import overlay as O
O.B=J
def pl(px,z): o,d=O.ray('engine',px); return (o+d*((z-o[2])/d[:,2])[:,None]).round(3).tolist()
for n,px,z in(('cover',[(650,510),(1000,790),(990,1100),(580,1130),(470,980),(520,650)],.84),('IC',[(1050,490),(1245,500),(1295,800),(1050,800)],.88),('brace',[(310,640),(1650,640),(985,1430)],.80),('airL',[(90,820),(330,900),(330,1130),(0,1030)],.76),('front',[(140,1215),(140,1500),(1830,1500)],.72)): print(n,pl(px,z))
