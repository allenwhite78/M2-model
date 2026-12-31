import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(7)
def wrapdraw(N,fn): pass
def noise(N,s,seed): r=np.random.default_rng(seed).standard_normal((N,N)); g=gaussian_filter(r,s,mode='wrap'); return (g-g.mean())/g.std()
def normal(h,k,out):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2)[...,None]; Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(out,quality=92)
# ---- asphalt 2.0m tile, 2048
N=2048
h=np.zeros((N,N),np.float32); alb=np.full((N,N,3),.030,np.float32)+noise(N,1.2,1)[...,None]*.006
n=52000; xs=rng.integers(0,N,n); ys=rng.integers(0,N,n); rs=rng.gamma(3.2,1.55,n)+1.8; o=np.argsort(-rs)
tone=rng.normal(.072,.022,n).clip(.03,.17); lite=rng.random(n)<.05; tone[lite]=rng.uniform(.17,.30,lite.sum()); warm=rng.normal(0,.05,n)
pad=24; H=np.zeros((N+2*pad,N+2*pad),np.float32); A=np.zeros((N+2*pad,N+2*pad,3),np.float32); Mk=np.zeros((N+2*pad,N+2*pad),np.float32)
for i in o:
    r=rs[i]; k=rng.integers(5,8); a=np.sort(rng.random(k))*2*np.pi; rr=r*rng.uniform(.75,1.15,k); p=np.c_[np.cos(a)*rr,np.sin(a)*rr]
    c=(tone[i]*(1+warm[i]),tone[i],tone[i]*(1-warm[i])); hh=float(.5+.5*rng.random())
    for ox in((0,N) if xs[i]<pad else ((0,-N) if xs[i]>N-pad else (0,))):
        for oy in((0,N) if ys[i]<pad else ((0,-N) if ys[i]>N-pad else (0,))):
            q=np.round((p+[xs[i]+ox+pad,ys[i]+oy+pad])*8).astype(np.int32)[None]
            cv2.fillPoly(A,q,c,cv2.LINE_AA,3); cv2.fillPoly(H,q,hh,cv2.LINE_AA,3); cv2.fillPoly(Mk,q,1.,cv2.LINE_AA,3)
c=slice(pad,pad+N); A,H,Mk=A[c,c],H[c,c],Mk[c,c]
alb=alb*(1-Mk[...,None])+A*Mk[...,None]; alb*=(1+.10*noise(N,60,2)+.07*noise(N,14,3))[...,None]; alb*=(.86+.14*np.clip(gaussian_filter(H,2,mode='wrap')*1.6,0,1))[...,None]
srgb=lambda x:(np.clip(np.where(x<.0031308,12.92*x,1.055*np.clip(x,1e-6,1)**(1/2.4)-.055),0,1)*255).astype(np.uint8)
Image.fromarray(srgb(alb*1.05)).save('tex/asphalt.jpg',quality=90); hh=gaussian_filter(H*Mk,1.0,mode='wrap')+.03*noise(N,1,5); normal(hh,1.9,'tex/asphalt_n.jpg')
Image.fromarray((np.clip(.80+.10*(1-H)+.05*noise(N,3,6)-.12*Mk*H,0,1)*255).astype(np.uint8)).save('tex/asphalt_r.jpg',quality=88)
# ---- grass 2m tile
N=2048; I=np.zeros((N+200,N+200,3),np.float32); I[:]=(.030,.034,.012); m1=noise(N+200,90,11)
for L in range(5):
    k=26000; X=rng.integers(0,N+200,k); Y=rng.integers(0,N+200,k); a=rng.random(k)*2*np.pi; l=rng.uniform(18,60,k)
    for i in range(k):
        t=m1[Y[i],X[i]]; b=.35+.16*L; g=np.array([.085+.03*rng.random()+.035*max(0,t),.135+.035*rng.random(),.026+.01*rng.random()])*b*rng.uniform(.7,1.3)
        if rng.random()<.07: g=np.array([.24,.19,.085])*b
        x2=X[i]+l[i]*np.cos(a[i]); y2=Y[i]+l[i]*np.sin(a[i]); cv2.line(I,(int(X[i]),int(Y[i])),(int(x2),int(y2)),g.tolist(),int(rng.integers(1,4)),cv2.LINE_AA)
b=200; J=I[:N,:N].copy(); w=np.linspace(0,1,b)[None,:,None]; J[:,:b]=I[:N,N:N+b]*(1-w)+J[:,:b]*w; I2=I.copy(); I2[:N,:N]=J; tail=I[N:N+b,:N].copy(); J[:b]=tail*(1-w.transpose(1,0,2))+J[:b]*w.transpose(1,0,2)
Image.fromarray(srgb(J)).resize((1024,1024),3).save('tex/grass.jpg',quality=88); normal(gaussian_filter(J.sum(2)*8,1.2,mode='wrap'),1.6,'tex/grass_n.jpg')
# ---- concrete
N=1024; c=.34+.018*noise(N,2,21)+.02*noise(N,30,22)+.02*noise(N,120,23); 
for _ in range(700): x,y,r=rng.integers(0,N),rng.integers(0,N),rng.integers(1,4); cv2.circle(c,(int(x),int(y)),int(r),float(.20),-1)
streak=gaussian_filter(rng.standard_normal((1,N)),(0,4),mode='wrap').repeat(N,0)*np.linspace(1,.2,N)[:,None]; c=c*(1-.55*np.clip(streak,0,1)); Image.fromarray(srgb(np.dstack([c,c*.975,c*.93]))).save('tex/concrete.jpg',quality=88)
# ---- fence alpha
F=Image.new('RGBA',(256,256),(150,152,155,0)); d=ImageDraw.Draw(F)
for k in range(-4,9):
    for w in(3,): d.line([(k*64,0),(k*64+256,256)],fill=(150,152,155,255),width=w); d.line([(k*64,256),(k*64+256,0)],fill=(140,142,145,255),width=w)
F.save('tex/fence.png')
# ---- rubber decal: twin wheel tracks fading
W,Hh=1024,256; al=np.zeros((Hh,W),np.float32); xx=np.linspace(0,1,W); env=np.clip(xx/.04,0,1)*np.clip((1-xx)/.75,0,1)**1.3
for cy in(64,192): al+=np.exp(-(np.abs(np.arange(Hh)-cy)/18.)**4)[:,None]*env*(.72+.18*gaussian_filter(rng.standard_normal((Hh,W)),(2,40))*8)
al=np.clip(al*(.9+.25*gaussian_filter(rng.standard_normal((Hh,W)),1)),0,.85); R=np.zeros((Hh,W,4),np.uint8); R[...,:3]=9; R[...,3]=(al*255).astype(np.uint8); Image.fromarray(R).save('tex/rubber.png')
# racing-line darkening / patches (macro) 
W,Hh=2048,256; a=np.zeros((Hh,W)); yy=np.arange(Hh)/Hh; 
for c_,s,k in((.36,.07,.26),(.62,.08,.24),(.5,.25,.10)): a+=k*np.exp(-((yy[:,None]-c_)/s)**2)
a*=1+.35*gaussian_filter(rng.standard_normal((Hh,W)),(3,60))*12; a+=.10*np.clip(gaussian_filter(rng.standard_normal((Hh,W)),(18,30))*25,-1,1); e=np.clip(np.arange(W)/200,0,1)*np.clip((W-np.arange(W))/200,0,1)
R=np.zeros((Hh,W,4),np.uint8); R[...,:3]=8; R[...,3]=(np.clip(a*e,0,.6)*255).astype(np.uint8); Image.fromarray(R).save('tex/line.png')
# paint wear
w=np.clip(1.15-.9*np.clip(noise(512,1.3,31)*.5+noise(512,20,32)*.35,0,1),0,1); P=np.zeros((512,512,4),np.uint8); P[...,:3]=np.clip(222+7*noise(512,3,33)[...,None],0,255); P[...,3]=(w*255).astype(np.uint8); Image.fromarray(P).save('tex/roadpaint.png')
# boards
f=lambda s,n='/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf':ImageFont.truetype(n,s)
B=Image.new('RGB',(2048,512),(255,255,255)); d=ImageDraw.Draw(B)
for i,(t,bg,fg) in enumerate([('ALDER TYRES',(12,34,84),(255,255,255)),('NORTHGATE OILS',(196,24,32),(255,240,225)),('KESTREL TOOLS',(240,238,232),(18,18,20)),('WEARBANK RACEWAY',(245,190,20),(20,20,22))]):
    x,y=(i%2)*1024,(i//2)*256; d.rectangle([x,y,x+1024,y+256],fill=bg); d.text((x+512,y+130),t,font=f(104 if len(t)<14 else 90),fill=fg,anchor='mm')
B.save('tex/boards.jpg',quality=90)
G=Image.new('RGB',(1024,512),(150,152,155)); d=ImageDraw.Draw(G) # pit building bay: door + glazing
d.rectangle([0,0,1024,210],fill=(38,46,56)); 
for i in range(9): d.rectangle([i*114,0,i*114+6,210],fill=(190,192,195))
d.rectangle([0,205,1024,250],fill=(205,206,208)); d.rectangle([70,268,954,512],fill=(26,27,30))
for i in range(7): d.rectangle([70,268+i*35,954,270+i*35],fill=(52,54,58))
d.rectangle([0,250,70,512],fill=(196,197,199)); d.rectangle([954,250,1024,512],fill=(196,197,199)); d.text((35,300),'P',font=f(50),fill=(180,30,36),anchor='mm'); G.save('tex/pit.jpg',quality=90)
print('done')
