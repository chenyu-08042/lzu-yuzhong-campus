"""Portable scene indices. Values describe the artwork in metres rather than a measured campus survey."""
from common import *
from finish import SURF,category
import flora
import csv
D=ROOT/'data'
D.mkdir(exist_ok=True)
def sheet(name,cols,records):
    with open(D/(name+'.csv'),'w',encoding='utf-8-sig',newline='') as dst:
        wr=csv.writer(dst)
        wr.writerow(cols)
        for row in records:
            assert len(row)==len(cols),(len(cols),len(row),row)
            wr.writerow(row)
def floats(v,precision=4):return [round(float(x),precision) for x in v]
def features():
    doc=json.loads((SURF/'index.json').read_text(encoding='utf8'))
    old=json.loads((V3/'out/asset_register.json').read_text(encoding='utf8'))
    sources={g['name']:g for g in old['layers']}
    rows=[]
    label={'DEM':'地表模型','Photo':'外观参考','Plan':'平面参考','Inferred':'位置或体块推定','Art':'艺术设计'}
    corners=json.loads((WORK/'features.json').read_text(encoding='utf-8'))
    def provenance(g):
        k=g['id'];name=g['name']
        if k==0:return '地表模型','DEM + V4-G','保留地表高程趋势。山沟与微地形程序化生成。'
        if k==1:return '外观参考','P319292 + AERIAL + V4-W','“兰大”植被字贴合西坡。字宽、方向与树株布置为视觉拟合。'
        if k==2:return '艺术设计','DEM','登山小径走向与休憩点为漫游设计。'
        if k==3:return '外观参考','V4-G','根据田径场和食堂照片中的远景轮廓概括，数量和位置为推定。'
        if 4<=k<=7:return '平面参考','OSM + PLAN + LANE + V4-G','沿用道路底图，增加生活区通道。路宽、铺装、边石、标线含推定。'
        if 150<=k<=155:return '外观参考','V4-G + PLAN','餐厅入口和主要立面参考校园指南，侧立面、屋面设备与尺寸含推定。'
        if 156<=k<=159:return '位置或体块推定','PLAN + S2 + V4-G','东南组团的楼栋关系为估计。'
        if k in (160,205):return '外观参考','LIBRARY + V4-G + V4-W','入口阶梯、栏杆与立面按公开角度补绘，屋面与侧立面细部含推定。'
        if k==161:return '外观参考','TIAN + V4-G + V4-W','窗带与入口按公开照片复原，设备与尺度含推定。'
        if k in (162,163,198,199):return '外观参考','V4-G + STREET + PLAN','按可辨认的外廊、红砖和跨街连廊补造，开间、底板与梁架为示意。'
        if k in (164,206):return '外观参考','V4-P + V4-W','外墙颜色、转角和玻璃分格有照片参考，屋面与石材分缝含推定。'
        if k==165:return '外观参考','GATE + PLAN','门墙、门岗和人行通道的尺寸含推定。'
        if k==166:return '外观参考','WEST + P319292','明远楼组团朝向与层次参考既有资料，入口和设备为示意。'
        if 167<=k<=181:return '艺术设计','PLAN + V4-G','沿用各公寓位置，按同类宿舍补充生活设施。逐窗差异仅用于表现。'
        if k==182:return '艺术设计','PLAN + AERIAL','院落体块结合平面记录，门窗与烟囱为同类构件推定。'
        if k in (24,183):return '外观参考','V4-A + V4-P + ATRIUM + WINTER','东面三拱窗与钟楼、西侧采光顶分别参考不同视角。色号、钟面与内部构造含推定。'
        if k==184:return '外观参考','STATUE','石座尺度沿用原资料，石材接缝与台阶为示意。'
        if 185<=k<=192:return '艺术设计','STATUE','依据群雕主题重新塑造的意象人物，服饰、姿势、面貌和道具为艺术处理。'
        if 193<=k<=197:return '外观参考','V4-G + PLAN','参考西看台、东短看台与旧球场描述。器材、围网与车位为示意。'
        if 200<=k<=204:return '外观参考','V4-G','体育馆前校车照片用于车辆外形与色调。车辆数量、停靠点与设备布置为场景设计。'
        if k>=207:return '艺术设计','V4-A + V4-P + V4-W + V4-R','花带、树种搭配、座椅、灯具、标牌等按参考印象布置，数量与位置均为模型数据。'
        if name in sources:
            x=sources[name]
            return label[x['basis']],' + '.join(x['sources']),x['note'].replace('；','。')
        raise ValueError(name)
    for item,box in zip(doc['groups'],corners):
        k=item['id']
        assert box['name']==item['name']
        v=provenance(item)
        with np.load(SURF/f'group{k:03d}.npz') as lines:
            n=sum(len(lines['t'+str(m)]) for m in item['mats'])
        rows.append([k,item['cat'],item['name'],n,*floats(box['min'],3),*floats(box['max'],3),*v])
    assert len(rows)==218 and sum(r[3] for r in rows)==1262937
    sheet('场景部件',['编号','集合','部件','导出三角面','最小东向_m','最小北向_m','最低_m','最大东向_m','最大北向_m','最高_m','依据','来源编号','说明'],rows)
def cameras():
    data=json.loads((SURF/'index.json').read_text(encoding='utf-8'))
    guides=json.loads((WORK/'guide.json').read_text(encoding='utf-8'))['places']
    rows=[]
    for i,c in enumerate(data['cameras']):
        R=np.asarray(c['r']);p=c['p']
        target=guides[i]['target'] if i<len(guides) else CAMERAS[0][2]
        rows.append([i+1,c['name'],*floats(p),*floats(target),*floats(-R[:,2],7),c['fov'],
                     '口袋地图' if i<len(guides) else '工程机位',guides[i]['note'] if i<len(guides) else '从东南方向俯瞰校园'])
    sheet('机位',['序号','名称','东向_m','北向_m','相对高度_m','目标东向_m','目标北向_m','目标高程_m','方向X','方向Y','方向Z','水平视角_deg','入口','说明'],rows)
def flight():
    flight=np.load(WORK/'flight.npy')
    clear=np.loadtxt(WORK/'clear.txt')
    assert len(clear)==len(flight)==7022
    with np.load(SURF/'camera.npz') as a:rot=a['r'];q=a['quat']
    speed=np.linalg.norm(np.gradient(flight[:,:3],axis=0),axis=1)*60
    out=[]
    for j,p in enumerate(flight):
        out.append([j+1,round(j/60,7),*floats(p[:3],5),*floats(-rot[j,:,2],7),*floats(q[j],8),
                 *floats(p[3:7],5),round(float(p[7]),6),round(float(speed[j]),4),round(float(clear[j,2]),4)])
    sheet('航线',['帧_从1起','时间_s','东向_m','北向_m','相对高度_m','视向X','视向Y','视向Z','旋转qx','旋转qy','旋转qz','旋转qw',
               '偏航_西向南_deg','俯仰_deg','侧倾_deg','水平视角_deg','季节_夏0秋1冬2春3','速度_m每秒','探针最近命中_m'],out)
    print('Camera path',len(out),'frames,',float(np.sum(np.linalg.norm(np.diff(flight[:,:3],axis=0),axis=1))),'m. Nearest probe',float(clear[:,2].min()))
def species():
    _,a,pallets,labels,zones=flora.load()
    def code(c):return '#'+''.join('%02X'%int(v) for v in c)
    def rows():
        for i,entry in enumerate(a):
            s=flora.SPEC[int(entry[-1])]
            yield [i+1,flora.SPECIES[s][0],s,labels[int(entry[-2])],str(zones[i]),*floats(entry[:6]),round(math.degrees(float(entry[6])),4),
                   *(code(col) for col in pallets[i])]
    sheet('植被布点',['序号','中文名','类别','原型','分区','东向_m','北向_m','基部高程_m','横向缩放','纵向缩放','竖向缩放','绕Z角_deg','夏色','秋色','冬色','春色'],rows())
    brief=[]
    for i,key in enumerate(flora.SPEC):
        s=flora.SPECIES[key]
        if i<=5:w='落叶，保留枝干'
        elif i<=10:w='常绿或灌木，保留冠形并局部覆雪'
        elif i==14:w='仅秋天可见'
        else:w='冬天隐藏'
        brief.append([s[0],key,int((a[:,8]==i).sum()),w,*['#'+a.upper() for a in s[3:]]])
    sheet('植物名录',['中文名','类别','模型实例数','冬季和季相','夏色基准','秋色基准','冬色基准','春色基准'],brief)
def main():
    features();cameras();flight();species()
    (D/'道路中心线.json').write_bytes((WORK/'road_network.json').read_bytes())
    print('Published',len(list(D.glob('*.csv'))),'CSV indices')
if __name__=='__main__':main()
