"""Emit a per-feature ledger. Measures model geometry, not real on-site dimensions."""
from delivery import *
from collections import Counter
def classify(name):
 code=name.split(' ')[0];n=int(code[:2])
 if code=='00':return 'DEM','30 m 地表模型与校园缓坡融合；山体细节程序化。',['DEM']
 if code=='00a':return 'Art','按坡面植被成字；笔画、间距及位置按照片估算。',['DEM','P319292','WEST']
 if code=='00c':return 'Art','山脊植树的分区、密度和株高按照片观感布置。',['DEM','P319292']
 if code=='00b':return 'Art','远景色带，不代表实际地块。',['DEM']
 if code=='01':return 'Plan','公开路网对校方导览和航拍校正；面宽与人行道为估算。路段级依据见 road_network.json。',['OSM','PLAN','LANE','AERIAL','WINTER','ROUTE','S2']
 if code=='01a':return 'Plan','庭院、步道、草坪分叉依公开平面和航拍估计；铺装用色非实测。',['PLAN','OSM','STREET','WINTER','AERIAL']
 if code=='01b':return 'Art','道路与路缘按同一中心线生成，路缘比模型车道高 0.136 米，为表现值。',['STREET','OSM']
 if code=='01c':return 'Art','西段参考旧照的黄虚线，东侧参考较新航拍的白线，过街带位置为示意。',['STREET','AERIAL']
 if code=='02':return 'Plan','圆形广场、东侧草坪和步道据航拍改绘，铺装和尺寸为推定。',['PLAN','AERIAL','PATH','WINTER']
 if code=='40a':return 'Art','蓝底白牌与圆盘参考 2019 年照片。路名仅放在底图同名段，牌点、方向、字距及图案为示意。',['STREET','OSM']
 if n==3:
  if '南部' in name:return 'Inferred','卫星图可辨矩形运动场；场线为示意，并非标准田径场实测。',['S2']
  return 'Plan','运动场分区参照导览及地图；球场数量和画线简化。',['PLAN','OSM']
 if n==12:return 'Plan','导览和绕行图支持大致位置。参考同组坡屋顶；门厅、窗型与楼高没有正面实拍确认，因此不绘门牌。',['PLAN','LANE','AERIAL']
 if n==10:return 'Photo','天山堂为六层，窗格、台阶尺寸、门帘和门厅按照片估计；屏幕文字为场景设计。',['PLAN','FLOORS','TIAN','P233829','MOTTO','PATH']
 if n==11:return 'Photo','参照东面三段台阶、底层柱廊、玻璃中庭和门额。西立面及各层窗格未逐一核实。',['PLAN','P233823','LIBRARY']
 if n==16:return 'Photo','航拍和西视图支持钟塔及中庭形态；高度与投影尺度为估算。',['ATRIUM','P233811','AERIAL','WINTER']
 if code=='18b':return 'Art','基座边长及高度据报道，其余人物群组和周边绿篱均作抽象示意。',['STATUE','AERIAL','S2']
 if code=='20b':return 'Inferred','外形参考校方实景；用地位置为地物比对推断，未核实门牌。',['S2','P233810','NORTH']
 if n==18:return 'Photo','参考校门历史全景，墙饰、英文、浮雕和尺度作了简化。',['PLAN','GATE']
 if n==17:return 'Photo','西部新楼外形及指状组团按校方照片和多时相资料推定，轮廓非实测。',['P319292','WEST','S2']
 if n in [34,35]:return 'Inferred','扩建区域占地和朝向为影像估计；体块与屋面为示意，非逐栋核名。',['PLAN','S2']
 if n==30:
  if code=='30b':return 'Art','宿舍连廊为示意。',['PLAN']
  return 'Plan','部分连体宿舍按一个实体创建。楼号来自公开图，非现行住宿分配确认；西南宿舍屋面参考航拍，细部推定。',['OSM','PLAN','AERIAL']
 if n==23:return 'Photo','闻韶楼外形据照片与旧建筑轮廓估计，西侧连接处参考道路与建筑重叠关系推测为架空通道，未实地核实。',['OSM','PLAN','P233822']
 if n in [31,32]:return 'Plan','附属或住宅体量。名称沿用公开图，四位数是源要素编号尾号，不是门牌。',['OSM','PLAN']
 if n in (40,42,43,45,46):return 'Art','参考航拍和园路照片布置树冠和林带，株数、位置与树种均为造景。',['AERIAL','PATH','PLAN']
 if n>=40:return 'Art','树种、树位、灯、家具等按画面设计；小水面仅参考分区。',['PLAN']
 data={'天山堂':233829,'芝兰苑':233828,'玉树苑':233826,'贺兰堂':233825,'昆仑堂':233823,'闻韶楼':233822,'游泳馆':233821,'校史馆博物馆':233820,'将军院':233819,'体育馆':233818,'闻欣堂':233817,'学术交流中心':233816,'穹顶':233814,'秦岭堂':233813,'陇山堂':233812,'至公楼':233811,'宏远楼':233808}
 for cn,num in data.items():
  if cn in name:
   sources=['PLAN','P'+str(num)]
   if n in (14,15):sources+=['AERIAL','OSM']
   elif n==19:sources+=['S2']
   elif n in (13,20,22,23,24):sources+=['OSM']
   return 'Photo','建筑辨识特征参考实景，主体轮廓与比例简化。高度、细部及装饰按画面估计。',sources
 return 'Plan','参照校方导览和地物布局，细节为推定。',['PLAN','OSM']
def build():
 rows=[]
 for ix,name,V,F,C,M in arrays():
  method,note,source=classify(name)
  rows.append(dict(group=ix,name=name,collection=category(name),basis=method,note=note,sources=source,
    triangles=int(len(F)),model_bounds_ENU_m=np.array([V.min(0),V.max(0)],dtype='f8').round(3).tolist()))
 data=dict(title='兰州大学榆中校区 · 外景分组清单',note='坐标与三角面统计是三维作品的内部值，不是校园实测尺寸。所有外观均为风格化重建，无实景贴图。',references='SOURCES.md',types=dict(DEM='地表数据改编',Photo='外观参考',Plan='平面参考',Inferred='位置或体块推测',Art='视觉设计'),groups=len(rows),triangles=sum(q['triangles'] for q in rows),layers=rows)
 known=(D.parent/'SOURCES.md').read_text(encoding='utf8')
 for q in rows:
  for src in q['sources']:assert src in known,src
 (OUT/'asset_register.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print('Method:',Counter(q['basis'] for q in rows))
 print('Categories:',Counter(q['collection'] for q in rows))
 print('TOTAL',len(rows),data['triangles'])
if __name__=='__main__':build()
