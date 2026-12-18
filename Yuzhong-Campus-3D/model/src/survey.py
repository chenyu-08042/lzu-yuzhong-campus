"""Two independent image-to-map fits and leave-one-out diagnostics.
No campus or aerial photographs needed or distributed. Tie coordinates are
manually identified image positions, not surveyed ground control points.
See SOURCES.md for PLAN, WINTER and OSM attribution. ENU in model metres.
"""
from pathlib import Path
from scipy.optimize import least_squares
from shapely.geometry import Polygon
import numpy as np, json
D=Path(__file__).resolve().parent
layout=json.loads((D/'layout.json').read_text(encoding='utf8'))
base={i:Polygon(p).centroid for i,n,k,t,p in layout if k=='building' and len(p)>=3}
# pixel locations on map reduced 1550x975. All tie points are withheld one at a time for validation.
ties=[
 ('West outer',536.8,214.5,-339.72,257.31),
 ('North east',1237,196.5,401.15,278.61),
 ('School promenade NW',539,398,-336,51.37),
 ('School promenade NE',1241,387,407.67,70.07),
 ('Shuzhi W',795,503,-65.51,-56.49),
 ('Shuzhi E',1062.9,499,217.28,-49.95),
 ('SW bend',364,630,-514.49,-189.41),
 ('Housing crossing',446,626,-428.79,-189.52),
 ('Museum turn',568.5,625,-300.9,-185.7),
 ('Library east',752,622,-111.28,-183.13),
 ('Lecture south',1102.5,619,260.87,-172.51),
 ('Sports hall',1245,483,410.23,-21.44),
 ('East drive',1455,482,630.6,-17.37),
 ('Museum X',640,735,-226.52,-297.83),
 ('Southeast X',1210,727,380,-287),
 ('West plaza',926,562,75,-118),
 ('West service',445,512,-431.06,-70.15),
 ('North circle',923,463,71.3,-13.1),
 ('Southern elbow',1144,794,307.5,-361.54),
 ('Eastern dome',1057,200,204.86,273.54),
]
for k,u,v in [(232146051,585,183),(232146057,654,34),(232146074,767,33),(232146101,582,34),(232146095,490,318),(232146122,736,348),(232146108,1140,351),(232146097,1087,258),(232146112,1086,214),(232146083,644,667),(232146096,1360,801),(346918607,589,453),(464554880,645,328),(464554913,307,807),(464554892,1332,446)]:
 ties.append(('W'+str(k),u,v,base[k].x,base[k].y))
def fit(points):
 A=np.array([[i[1],i[2],1] for i in points]);B=np.array([i[3:] for i in points])
 tr=np.linalg.lstsq(A,B,rcond=None)[0]
 return least_squares(lambda f:(A@f.reshape((3,2))-B).ravel(),tr.ravel(),loss='soft_l1',f_scale=3.0).x.reshape((3,2))
tr=fit(ties)
def proj(xy,M):
 q=np.atleast_2d(xy)
 p=np.c_[q[:,:2],np.ones(len(q))]@M.T
 return p[:,:2]/p[:,2,None]
def solve_h(ss):
 a=np.array([q[1:3] for q in ss]);b=np.array([q[3:5] for q in ss])
 def eq(par):
  return (proj(a,np.r_[par,1].reshape((3,3)))-b).ravel()
 B=np.column_stack((a,np.ones(len(a))))
 h0=np.r_[np.linalg.lstsq(B,b,rcond=None)[0].T.ravel(),0,0]
 h=least_squares(eq,h0,loss='soft_l1',f_scale=2)
 return np.r_[h.x,1].reshape(3,3)
ss1=[
 ('plaza',75,-118,655,246),
 ('plaza s',76,-178,591,244),
 ('plaza n',74,-53.35,724,245),
 ('museum E',-111.28,-183.13,601,155),
 ('power',-226.52,-297.83,484,88),
 ('LiXing',380,-287,402,481),
 ('L junction',300,-198,539,406),
 ('L diagonal',308,-362,340,399),
 ('main E',410,-21.44,782,512),
 ('main S',414,-188,532,513),
 ('main NW',290,-24.73,774,408),
 ('library apron',-59,-121,658,167),
 ('road arc',-138,-373,392,133),
 ('NW gardens',-66,58,813,156),
 ('East center',413,-111,657,514),
 ('Wen',407.66,70.07,923,510),
 ('Wenhua',401.15,278.6,1219,493)]

def assess(data,typ):
 out=[]
 for i,row in enumerate(data):
  subset=data[:i]+data[i+1:]
  if typ=='PLAN':
   k,u,v,x,y=row
   en=np.array([u,v,1]) @ fit(subset)
  else:
   k,x,y,u,v=row
   en=proj([[u,v]],np.linalg.inv(solve_h(subset)))[0]
  out.append(dict(id=k,pixel=[u,v],reference_xy=[x,y],leaveOutXY=en.round(3).tolist(),leaveOutDistance_m=round(float(np.linalg.norm(en-[x,y])),3)))
 er=np.array([r['leaveOutDistance_m'] for r in out])
 T=fit(data).T if typ=='PLAN' else np.linalg.inv(solve_h(data))
 print(typ,len(data),'p50 / p95',np.percentile(er,[50,95]))
 return dict(reference=typ,note='矩阵乘列向量 [u,v,1]，最后一行为 3 行时使用齐次除法。图像宽度按下列像素数等比缩放，像素坐标起点左上角。',imageWidthPx=1550 if typ=='PLAN' else 1330,matrixPixelToXY=T.tolist(),count=len(data),median_m=round(float(np.median(er)),3),p95_m=round(float(np.percentile(er,95)),3),pairs=out)
if __name__=='__main__':
 root=D.parent/'out';root.mkdir(exist_ok=True)
 stats=dict(scope='控制点逐一留出后，公开导览/斜照与路网参考点的平面差异。这不是仪器测得的地面精度。斜照按局部平面近似，不能反算楼高。',source='SOURCES.md · PLAN, WINTER, OSM. © OpenStreetMap contributors, ODbL 1.0',surveys=[assess(ties,'PLAN'),assess(ss1,'WINTER')])
 (root/'survey_controls.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
