import json,numpy as np,cv2,sys
B=json.load(open('work/ba.json'))
def cam(n):
    c=B['cams'][n]; R=cv2.Rodrigues(np.array(c['r']))[0]; return R,np.array(c['t']),c['f'],c['size']
def proj(n,P):
    R,t,f,s=cam(n); p=P@R.T+t; return np.c_[p[:,0]/p[:,2]*f+s[0]/2,p[:,1]/p[:,2]*f+s[1]/2],p[:,2]
def ray(n,uv):
    R,t,f,s=cam(n); uv=np.asarray(uv,float); d=np.c_[(uv-[s[0]/2,s[1]/2])/f,np.ones(len(uv))]@R; return -R.T@t,d/np.linalg.norm(d,axis=1)[:,None]
def shade(n,V,F,N,alpha=.5,lines=True,scale=.5):
    """z-buffered shaded overlay"""
    im=cv2.imread(f'work/ph/{n}.jpg'); im=cv2.resize(im,None,fx=scale,fy=scale); h,w=im.shape[:2]
    p,z=proj(n,V); p*=scale; ctr=-cam(n)[0].T@cam(n)[1]
    fc=V[F].mean(1); vis=((ctr-fc)*N).sum(1)>0; o=np.argsort(-np.linalg.norm(fc-ctr,axis=1)); lay=np.zeros_like(im); msk=np.zeros((h,w),np.uint8)
    zz=z[F].min(1)
    for i in o:
        if not vis[i] or zz[i]<.1: continue
        q=np.round(p[F[i]]*8).astype(np.int32); 
        if np.abs(q).max()>40000: continue
        c=N[i]*.5+.5; cv2.fillConvexPoly(lay,q,(c*255).tolist(),shift=3); cv2.fillConvexPoly(msk,q,255,shift=3)
    out=im.copy(); m=msk>0; out[m]=(im[m]*(1-alpha)+lay[m]*alpha).astype(np.uint8)
    e=cv2.morphologyEx(msk,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); out[e>0]=(0,0,255); return out
