import sys; sys.path.insert(0,'work')
import overlay as O,numpy as np,surf
from scipy.optimize import least_squares
from mathutils.bvhtree import BVHTree; from mathutils import Vector
m,V=surf.body(4); F=[list(p.vertices) for p in m.polygons]; t=BVHTree.FromPolygons(V.tolist(),F)
def dense(P,n=400): P=np.array(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.linspace(0,s[-1],n); return np.c_[np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])]
g19=lambda P:[(x/1.1+200,y/1.1+50) for x,y in P]; g15=lambda P:[(x/.85,y/.85) for x,y in P]; g20=g15
L19=[(944,604),(1000,590),(1100,572),(1200,558),(1300,547),(1400,542),(1477,540)]; L15=[(262,352),(340,352),(450,354),(600,360),(800,369),(1000,380),(1200,396),(1400,415),(1570,435)]; L20=[(28,1303),(60,1302),(100,1297),(200,1273),(322,1240)]
hood={'0019':dense(g19(L19)),'0015':dense(g15(L15)),'0020':dense(g20(L20))}
lam19=dense(g19([(632,553),(660,546),(700,546),(760,558),(840,577),(925,598),(985,618),(1020,640),(1048,668),(1068,697)])); lam15=dense([(78,261),(100,283),(129,317),(167,347),(222,386),(292,434),(333,453),(372,483),(400,528),(420,555),(482,680)])
lam20=dense(g20([(535,1010),(520,1013),(500,1030),(470,1062),(430,1112),(385,1180),(340,1240),(310,1285),(293,1330),(297,1362)]))
def solve(y,views,x0):
    def f(p):
        r=[]
        for ph,cur,s in views:
            q,_=O.proj(ph,np.array([[p[0],s*y,p[1]]])); d=np.hypot(*(cur-q[0]).T); i=d.argmin(); r.append(d[i])
        return np.r_[r,(np.array(p)-x0)*3]
    s=least_squares(f,x0); return s.x,f(s.x)[:len(views)]
print('hood front line'); 
for y in(0,.15,.3,.42,.50,.53):
    x0=np.array([1.99-.05*(y/.5)**2,.79-.03*(y/.5)**2]); vs=[('0019',hood['0019'],-1),('0015',hood['0015'],-1),('0015',hood['0015'],1),('0020',hood['0020'],1),('0019',hood['0019'],1)]
    p,e=solve(y,vs,x0); h=t.find_nearest(Vector((p[0],y,p[1]))); print(y,p.round(3),'res',e.round(1),'to skin mm',round((Vector((p[0],y,p[1]))-h[0]).dot(h[1])*1000),'n',[round(a,2) for a in h[1]])
print('lamp top')
for y in(.45,.5,.55,.6,.65,.7,.74,.77):
    vs=[('0019',lam19,-1),('0015',lam15,-1),('0020',lam20,1)]; p,e=solve(y,vs,np.array([1.93-.9*(y-.5),.74])); h=t.find_nearest(Vector((p[0],y,p[1]))); print(y,p.round(3),e.round(1),'skin',round((Vector((p[0],y,p[1]))-h[0]).dot(h[1])*1000),[round(a,2) for a in h[1]])
