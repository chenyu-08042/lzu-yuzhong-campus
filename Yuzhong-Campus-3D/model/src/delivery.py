"""Common scene settings. Uses only the Python standard library and NumPy."""
from pathlib import Path
import numpy as np,json
D=Path(__file__).resolve().parent
OUT=D.parent/'out'
CREDIT=(D.parent/'CREDITS.txt').read_text(encoding='utf8').strip()
SURFACES=[
 ('01 · 石材与砖墙 | masonry',.79,.00),('02 · 玻璃 | glazing',.23,.24),
 ('03 · 水 | pond',.18,.19),('04 · 林木 | trees',.89,.00),
 ('05 · 山地 | terrain',.91,.00),('06 · 灯 | lights',.51,.00),
 ('07 · 道路 | roads',.83,.00),('08 · 金属 | metal',.42,.59),
 ('09 · 字牌 | lettering',.57,.16),('10 · 运动场 | sport',.86,.00)]
# Horizontal FOV; metres in east/north/up coordinates
CAMERAS=[
 ('01 · 校园全景 | Campus',[533,-1335,868],[-15,-145,-13],68),
 ('02 · 迪生大道博物馆弯道 | Bend',[-298.02,-225.02,19.61],[-259.3,-255.7,24.55],78.8),
 ('03 · 安亭大道 | Anting',[-360,-187.25,19.97],[-207,-185.1,20.1],65),
 ('04 · 昆仑堂 | Kunlun',[-35,-118.86,15.0],[-111,-120,28.31],75),
 ('05 · 天山堂 | Tianshan',[162.7,-89.4,13.13],[150,-39.5,23.2],82),
 ('06 · 萃英山 | Cuiying',[57,-255,112],[-917,19,83.5],34),
 ('07 · 东部中轴 | East lawn',[757.17,-99.74,116.32],[420.4,-109.02,-10.1],57),
 ('08 · 西部中轴 | West plaza',[373,-111,109],[-133,-120,22],55),
 ('09 · 正门 | Gate',[754,-104,9.42],[683,-104.5,11.74],74),
 ('10 · 南区 | South',[-71,-710,260],[37,-174,30],82),
 ('11 · 学校主路与南侧组团 | Southeast',[578,-190.14,10.72],[437,-193.2,20.4],69.5),
 ('12 · 至公楼西面 | Atrium',[204,-143,13.10],[337,-108.5,24.9],53)]
def category(label):
 code=int(label[:2])
 if code<3:return '01 · 地形与道路 | Terrain'
 if code<10:return '02 · 运动场地 | Athletics'
 if code<25:return '03 · 校园地标 | Landmarks'
 if code==30:return '04 · 学生公寓 | Residences'
 if code<33:return '05 · 配套与住宅 | Auxiliary'
 if code<40:return '06 · 补充建筑群 | Extensions'
 return '07 · 植被与细节 | Landscape'
def camera_pose(eye,spot):
 p=np.array(eye,dtype='f8');q=np.array(spot,dtype='f8');z=p-q;z/=np.linalg.norm(z)
 x=np.cross((0,0,1),z);x/=np.linalg.norm(x); y=np.cross(z,x)
 A=np.eye(4);A[:3,0]=x;A[:3,1]=y;A[:3,2]=z;A[:3,3]=p
 return A
def arrays():
 with np.load(OUT/'campus.npz',allow_pickle=False) as fs:
  V,F,C,G,M,L=[fs[n] for n in ['vertices','faces','colors','groups','materials','labels']]
 # Stable face order; avoid repeated copying of whole model when splitting.
 order=G.argsort(kind='stable'); start=0
 for j,size in enumerate(np.bincount(G)):
  if size<1:continue
  I=order[start:start+size]; start+=size
  used,ind=np.unique(F[I].ravel(),return_inverse=True)
  yield j,str(L[j]),V[used],ind.reshape(-1,3).astype('i4'),C[I],M[I]
