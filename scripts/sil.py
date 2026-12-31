import sys; sys.path.insert(0,'work')
import surf,overlay as O,numpy as np
m,V=surf.body(4)
S={('0015',-1):[(60,250),(40,280),(18,340),(8,400),(6,450),(8,500),(14,560),(20,620),(26,700),(33,780),(45,850),(60,920),(90,985)],
('0019',1):[(1543,515),(1560,530),(1562,580),(1572,598),(1580,615),(1588,635),(1592,650),(1588,665),(1580,690),(1575,715),(1562,740),(1554,770),(1552,800),(1545,830)]}
for (ph,s),pts in S.items():
    o,d=O.ray(ph,pts); W=V[(V[:,1]*s>.3)&(V[:,0]>.9)]
    p2,_=O.proj(ph,W)
    for q,dd in zip(pts,d):
        # silhouette point of skin on same image row
        k=np.abs(p2[:,1]-q[1])<4; a=W[k]; e=p2[k,0]; i=e.argmin() if s<0 else e.argmax(); gap=(e[i]-q[0])*(1 if s<0 else -1); t=np.linalg.norm(a[i]-o); f=O.cam(ph)[2]
        w=np.cross(a[i]-o,dd); print(ph,q,'skin sil',a[i].round(3),'needs out mm',round(gap*t/f*1000))
