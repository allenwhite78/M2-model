import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=lambda n:cv2.imread(f'work/ph/{n}.jpg')
def warp(n,src,w,h,out,up=1): 
    M=cv2.getPerspectiveTransform(np.float32(src),np.float32([[0,0],[w,0],[w,h],[0,h]])); cv2.imwrite(out,cv2.warpPerspective(P(n),M,(w,h),flags=cv2.INTER_CUBIC))
def disc(n,c,ax,ay,rot,out,s=256):
    c=np.array(c,float); a=np.deg2rad(rot); u=np.array([np.cos(a),np.sin(a)])*ax; v=np.array([-np.sin(a),np.cos(a)])*ay
    warp(n,[c-u-v,c+u-v,c+u+v,c-u+v],s,s,out)
disc('0015',(1120,539),66,55.5,3.5,'tex/badge_front.png'); disc('0004',(720,948),44,43,0,'tex/badge_rear.png'); disc('0002',(777,1105),82,77,17,'tex/badge_wheel.png')
# tail lamp photo crop + emissive mask
im=P('0003')[920:1220,590:1170]; im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
b=cv2.bilateralFilter(im,7,18,5); sh=cv2.addWeighted(b,1.5,cv2.GaussianBlur(b,(0,0),3),-.5,0); cv2.imwrite('tex/tail.png',sh)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); mask=np.zeros(im.shape[:2],np.uint8)
g=lambda pts:np.array([[(x/.95-590)*2,(y/.95+400-920)*2] for x,y in pts],np.int32)
cv2.fillPoly(mask,[g([(600,642),(690,648),(770,666),(950,666),(1000,640),(1030,622),(1045,640),(1030,690),(1000,715),(940,722),(850,718),(800,700),(740,688),(612,670)])],255)
cv2.fillPoly(mask,[g([(790,572),(1000,583),(1008,606),(985,625),(795,625),(768,602)])],120)
mask=cv2.GaussianBlur(mask,(0,0),3).astype(float)/255; em=sh.astype(float)*mask[...,None]*1.3; em[...,:2]*=.25; cv2.imwrite('tex/tail_em.png',np.clip(em,0,255).astype(np.uint8))
# number plates : A11 WHX, 4px/mm
def plate(bg,out):
    s=4; W,H=520*s,111*s; I=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(I); d.rectangle([0,0,46*s,H],fill=(18,58,150))
    import math
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(19*s))
    for k in range(12):
        a=k*math.pi/6; cx,cy=23*s+14*s*math.cos(a),36*s+14*s*math.sin(a); pts=[(cx+(2.3 if i%2==0 else 1)*s*math.sin(i*math.pi/5),cy-(2.3 if i%2==0 else 1)*s*math.cos(i*math.pi/5)) for i in range(10)]; d.polygon(pts,fill=(250,205,40))
    d.text((23*s,78*s),'GB',font=f,fill=(245,245,245),anchor='mm')
    ink=(14,14,16); x=(46+ (520-46-305)/2)*s; y0,y1=16*s,95*s; t=14*s; w=50*s; h=y1-y0
    def poly(p): d.polygon([(x+a,y0+b) for a,b in p],fill=ink)
    c=t*1.06
    def A():
        poly([(0,h),(w*.5-t*.55,0),(w*.5+t*.55,0),(w,h),(w-c,h),(w*.5,h*.16),(c,h)]); poly([(w*.2,h*.62),(w*.8,h*.62),(w*.86,h*.80),(w*.14,h*.80)])
    def one(): poly([(0,0),(t,0),(t,h),(0,h)])
    def WW():
        q=t*.86; poly([(0,0),(q,0),(w*.27,h*.70),(w*.5-q*.42,h*.22),(w*.5+q*.42,h*.22),(w*.73,h*.70),(w-q,0),(w,0),(w*.83,h),(w*.83-q*1.05,h),(w*.5,h*.52),(w*.17+q*1.05,h),(w*.17,h)])
    def HH(): poly([(0,0),(t,0),(t,h),(0,h)]); poly([(w-t,0),(w,0),(w,h),(w-t,h)]); poly([(0,h/2-t/2),(w,h/2-t/2),(w,h/2+t/2),(0,h/2+t/2)])
    def X(): poly([(0,0),(c,0),(w,h),(w-c,h)]); poly([(w-c,0),(w,0),(c,h),(0,h)])
    for g_,adv in((A,61),(one,25),(one,47),(WW,61),(HH,61),(X,50)): g_(); x+=adv*s
    d.rounded_rectangle([1,1,W-2,H-2],radius=6*s,outline=tuple(int(v*.8) for v in bg),width=3)
    I=I.resize((W//2,H//2),Image.LANCZOS); I.save(out)
plate((238,240,238),'tex/plate_front.png'); plate((250,196,22),'tex/plate_rear.png')
rng=np.random.default_rng(3)
# leather bump, carbon weave
def cv(n,a): cv2.imwrite(n,np.clip(a,0,255).astype(np.uint8))
N=256; yy,xx=np.mgrid[:N,:N]; wv=(((xx//16)+(yy//16)*1)%4<2); c=np.where(wv,20+22*np.abs(np.sin((xx%16)/16*np.pi)),12+18*np.abs(np.sin((yy%16)/16*np.pi))); cv('tex/carbon.png',np.dstack([c*1.05,c,c]))
# gauge faces
I=Image.new('RGB',(512,200),(3,3,4)); d=ImageDraw.Draw(I); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
import math
for cx,mx,st in((130,300,50),(382,8,1)):
    n=int(mx/st); d.ellipse([cx-92,8,cx+92,192],outline=(120,125,130),width=3)
    for i in range(n*2+1):
        a=math.radians(135+270*i/(2*n)); r=88; d.line([cx+r*math.cos(a),100+r*math.sin(a),cx+(r-(12 if i%2==0 else 6))*math.cos(a),100+(r-(12 if i%2==0 else 6))*math.sin(a)],fill=(235,235,235),width=2)
        if i%2==0: d.text((cx+64*math.cos(a),100+64*math.sin(a)),str(int(i/2*st)),font=f,fill=(230,230,230),anchor='mm')
    a=math.radians(135+(8 if mx==300 else 28)); d.line([cx,100,cx+70*math.cos(a),100+70*math.sin(a)],fill=(255,60,30),width=4); d.ellipse([cx-16,84,cx+16,116],fill=(20,20,22))
I.save('tex/gauges.png')
I=Image.new('RGB',(512,210),(6,14,26)); d=ImageDraw.Draw(I); F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
for i,t in enumerate(['MEDIA','COMM','NAV','CAR']): d.rounded_rectangle([18+i*122,46,130+i*122,176],8,fill=(16,42,74)); d.text((74+i*122,111),t,font=F(18),fill=(225,235,245),anchor='mm')
d.text((20,12),'19:42',font=F(20),fill=(240,240,240)); I.save('tex/screen.png')
