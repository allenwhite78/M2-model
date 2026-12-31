import numpy as np,cv2,json
from scipy.optimize import least_squares
# car frame: x fwd (0 = mid wheelbase), y left, z up. Points given for LEFT; suffix used in obs
P0=dict(badgeF=(2.10,0,.80),HLin=(2.02,.50,.63),HLout=(1.68,.80,.80),hoodF=(2.02,.52,.77),hoodHL=(1.90,.64,.79),kOT=(2.10,.40,.73),kN=(2.16,0,.72),kBO=(2.13,.30,.55),kBC=(2.17,0,.54),
pfT=(2.20,.26,.50),pfB=(2.20,.26,.39),wsT=(.25,.53,1.36),wsB=(.98,.70,.98),acT=(1.95,.80,.50),acB=(1.95,.85,.30),lip=(2.12,.60,.2),towF=(2.12,.44,.48),pdcF=(2.17,.33,.47),
FW=(1.3465,.88,.327),RW=(-1.3465,.88,.334),drFT=(.80,.80,.95),drFB=(.72,.86,.33),ventR=(.85,.90,.72),ventF=(1.05,.90,.68),
dloB=(-.45,.78,.99),dloR=(-1.05,.70,1.10),handle=(-.42,.87,.85),sillF=(.98,.86,.30),drRB=(-.35,.88,.33),kink=(-.60,.85,.86),hoodR=(1.0,.68,.95),
antT=(-1.0,0,1.44),rgT=(-1.0,.50,1.33),rgB=(-1.65,.60,1.03),tlF=(-1.85,.80,.85),tlTR=(-2.10,.72,.88),seam=(-1.62,.90,.68),sillR=(-.98,.88,.33),bootC=(-2.05,.60,.98),
fuel=(-1.35,.88,.88),refB=(-2.08,.80,.35),refT=(-2.08,.80,.53),badgeR=(-2.2,0,.88),prT=(-2.2,.26,.80),prB=(-2.22,.26,.70),tlIB=(-2.13,.50,.70),tlN=(-2.1,.62,.89),tlOU=(-1.85,.82,.86),
pdcR=(-2.18,.62,.52),pdcRi=(-2.25,.33,.52),towR=(-2.25,.40,.42),exO=(-2.18,.55,.25),exI=(-2.18,.45,.25),drFTk=(.86,.88,.80),gF=(1.3465,.88,0),gR=(-1.3465,.88,0))
CEN={'badgeF','kN','kBC','antT','badgeR'}
O={
'0019':dict(gRR=(318,566),gFR=(665,932),badgeF=(1382,581),HLinR=(1171,684),HLoutR=(775,553),hoodFR=(1058,599),hoodHLR=(909,564),hoodFL=(1543,541),kOTR=(1186,641),kN=(1412,641),kBOR=(1259,745),kOTL=(1533,593),kBC=(1405,725),pfTR=(1277,782),pfTL=(1510,738),pfBR=(1269,854),pfBL=(1505,800),wsBR=(604,315),wsTR=(586,132),wsTL=(1000,157),acTR=(914,768),acBR=(853,905),lipR=(1091,975),towFR=(1179,794),pdcFR=(1244,794)),
'0015':dict(badgeF=(1120,539),HLinR=(482,680),HLinL=(1680,741),hoodFR=(308,414),hoodFL=(1847,512),kOTR=(492,576),kOTL=(1690,649),kN=(1118,688),kBOR=(659,853),kBOL=(1541,876),kBC=(1106,885),pfTR=(688,955),pfTL=(1476,986),pfBR=(689,1085),pfBL=(1445,1115),acBR=(88,935),lipR=(376,1174),lipL=(1665,1209),towFR=(486,908),pdcFR=(626,948),pdcFL=(1521,986)),
'0020':dict(gFL=(1040,1330),gRL=(1252,450),badgeF=(123,1579),HLinL=(349,1602),HLoutL=(629,1188),hoodFL=(379,1459),hoodHLL=(480,1329),hoodFR=(33,1533),kN=(139,1635),kOTL=(294,1579),wsTL=(612,400),wsBL=(688,676),wsTR=(303,665),wsBR=(268,976),FWL=(871,1235),RWL=(1196,371),drFTL=(735,645),drFBL=(1009,918),ventRL=(829,743),acTL=(608,1543),acBL=(794,1582),lipL=(641,1774),dloBL=(888,312)),
'0011':dict(wsTL=(644,563),wsBL=(486,895),hoodRL=(442,903),drFTL=(537,926),drFBL=(539,1458),ventRL=(526,1122),ventFL=(421,1195),dloBL=(963,739),RWL=(1147,1008),handleL=(1000,798),sillFL=(395,1608),FWL=(16,1800)),
'0010':dict(wsTL=(959,298),hoodRL=(354,688),drFTL=(434,746),drFBL=(410,1378),ventRL=(288,969),ventFL=(63,991),dloBL=(1675,663),drRBL=(1556,1303),handleL=(1713,785),sillFL=(116,1428),kinkL=(1784,779),antT=(1903,171)),
'0009':dict(gRL=(1231,1493),dloBL=(254,556),handleL=(233,703),kinkL=(325,694),drRBL=(300,1281),RWL=(1213,1225),rgTL=(988,94),rgBL=(1525,398),tlFL=(1750,600),seamL=(1479,959),sillRL=(831,1238),antT=(946,75),bootCL=(1900,425)),
'0001':dict(gRR=(990,1464),RWR=(994,1202),dloBR=(1796,605),handleR=(1831,720),drRBR=(1741,1196),fuelR=(900,668),rgBR=(691,470),rgTR=(1222,234),tlFR=(504,668),seamR=(794,990),sillRR=(1331,1201),antT=(1106,161),bootCR=(302,495),refBR=(325,1124)),
'0003':dict(gRR=(1337,1674),badgeR=(296,868),prTL=(247,898),prTR=(498,979),prBR=(483,1089),prBL=(238,985),rgBR=(1103,777),rgTR=(1305,516),rgBL=(447,695),tlIBR=(684,1166),tlFR=(1142,1005),tlNR=(784,947),refTR=(947,1353),refBR=(974,1561),pdcRR=(803,1389),pdcRiR=(411,1289),fuelR=(1360,911),antT=(953,484),bootCR=(842,871),RWR=(1447,1416),seamR=(1400,1221),exOR=(553,1595),exIR=(484,1549),towRR=(518,1428)),
'0006':dict(gRL=(79,1706),badgeR=(1011,927),prTL=(835,1021),prTR=(1079,957),prBR=(1092,1035),prBL=(851,1115),rgBL=(295,853),rgTL=(126,644),rgBR=(926,789),tlIBL=(668,1179),tlFL=(253,1032),tlNL=(556,984),refTL=(416,1345),refBL=(403,1542),pdcRL=(542,1376),pdcRiL=(903,1292),bootCL=(513,925),exOL=(795,1574),exIL=(861,1540),antT=(460,611),seamL=(26,1254)),
'0004':dict(badgeR=(720,948),prTL=(438,1019),prTR=(1021,1023),prBR=(1019,1147),prBL=(437,1140),rgBL=(237,742),rgBR=(1293,739),rgTL=(405,528),rgTR=(1163,521),tlIBL=(184,1139),tlIBR=(1305,1153),tlNR=(1421,905),tlNL=(79,900),pdcRiL=(369,1368),pdcRiR=(1075,1380),towRR=(1212,1479),exOL=(284,1632),exIL=(384,1637),exIR=(1079,1658),exOR=(1187,1653),antT=(771,447),bootCL=(76,832),bootCR=(1414,829)),
}
size={k:((1512,2016) if k in('0020','0011','0003','0006','0004') else (2016,1512)) for k in O}
names=sorted({ (k if k in CEN else k[:-1]) for o in O.values() for k in o}); ix={n:i for i,n in enumerate(names)}
X0=np.array([P0[n] for n in names],float)
def split(k): return (k,1) if k in CEN else (k[:-1],1 if k[-1]=='L' else -1)
cams=list(O); F0=1560.
def K(c,f): return np.array([[f,0,size[c][0]/2],[0,f,size[c][1]/2],[0,0,1.]])
rv,tv=[],[]
for c in cams:
    p=[];q=[]
    for k,uv in O[c].items(): n,s=split(k); a=X0[ix[n]].copy(); a[1]*=s; p.append(a); q.append(uv)
    p=np.array(p);q=np.array(q,float)
    best=None
    for fl in (cv2.SOLVEPNP_SQPNP,cv2.SOLVEPNP_EPNP):
        ok,r,t=cv2.solvePnP(p,q,K(c,F0),None,flags=fl)
        ok,r,t=cv2.solvePnP(p,q,K(c,F0),None,r,t,True)
        e=np.linalg.norm(cv2.projectPoints(p,r,t,K(c,F0),None)[0][:,0]-q,axis=1).mean()
        if best is None or e<best[0]: best=(e,r,t)
    print(c,'pnp err',round(best[0],1)); rv.append(best[1].ravel()); tv.append(best[2].ravel())
nC=len(cams)
ob=[(ci,)+split(k)+tuple(uv) for ci,c in enumerate(cams) for k,uv in O[c].items()]
oc=np.array([o[0] for o in ob]);oi=np.array([ix[o[1]] for o in ob]);os_=np.array([o[2] for o in ob]);uv=np.array([o[3:5] for o in ob],float)
cx=np.array([[size[c][0]/2,size[c][1]/2] for c in cams])
from scipy.spatial.transform import Rotation as R
def unpack(v): return v[:nC*3].reshape(-1,3),v[nC*3:nC*6].reshape(-1,3),v[nC*6:nC*7],v[nC*7:].reshape(-1,3)
def proj(v):
    r,t,f,X=unpack(v); Y=X[oi].copy(); Y[:,1]*=os_
    p=R.from_rotvec(r[oc]).apply(Y)+t[oc]; return p[:,:2]/p[:,2:]*f[oc][:,None]*F0+cx[oc]
def res(v):
    r,t,f,X=unpack(v); e=((proj(v)-uv)/6).ravel()
    e=np.sign(e)*np.sqrt(2*(np.sqrt(1+e*e)-1))
    g=lambda n:X[ix[n]]
    c=[(g('FW')[0]-1.3465)*500,(g('FW')[2]-.327)*300,(g('RW')[0]+1.3465)*500,(g('RW')[2]-.334)*300,
       (g('pfT')[1]-.26)*800,(g('pfB')[1]-.26)*800,(g('prT')[1]-.26)*800,(g('prB')[1]-.26)*800,(np.linalg.norm(g('prT')-g('prB'))-.111)*800,(np.linalg.norm(g('pfT')-g('pfB'))-.111)*800,
       g('gF')[2]*400,g('gR')[2]*400,(g('gF')[0]-1.3465)*60,(g('gR')[0]+1.3465)*100,(g('gF')[1]-.89)*40,(g('gR')[1]-.90)*40,
       (g('RW')[1]-.87)*15,(g('FW')[1]-.86)*15]
    cc=[X[ix[n]][1]*2000 for n in CEN]
    return np.concatenate([e,c,cc,(f-1)*25,((X-X0)*[2,2,2]).ravel()])
v=np.concatenate([np.ravel(rv),np.ravel(tv),np.ones(nC),X0.ravel()])
s=least_squares(res,v,x_scale='jac',max_nfev=300); v=s.x
r,t,f,X=unpack(v); e=np.linalg.norm(proj(v)-uv,axis=1)
for ci,c in enumerate(cams):
    m=oc==ci; print(c,'med',round(np.median(e[m]),1),'f',round(f[ci]*F0),[(ob[i][1]+'LR'[ob[i][2]<0],int(e[i])) for i in np.where(m&(e>15))[0]])
for n in names: print(n,np.round(X[ix[n]],3),(oi==ix[n]).sum())
json.dump({'pts':{n:X[ix[n]].tolist() for n in names},'cams':{c:{'r':r[i].tolist(),'t':t[i].tolist(),'f':float(f[i]*F0),'size':size[c]} for i,c in enumerate(cams)}},open('work/ba.json','w'))
