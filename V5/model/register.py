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
        code=int(name[:2])
        if k==0:return '地表模型','DEM + TERRAIN5','按原始高程趋势与路网制订分区标高。微地形、台地和坡度含推定。'
        if code==1:return '平面参考','FIELD-02–03 + FIELD-14–16 + FIELD-26–32 + OSM + TERRAIN5','以道路轴线和地形放样铺装与路沿，车辙和路旁积雪按雪后照片的分布估算。'
        if code==2 or 50<=code<60:return '平面参考','OSM + TERRAIN5 + DY-099746','用高程场连接道路、台阶与场地。铺装、边坡和高度均为模型设计值。'
        if 60<=code:return '位置或体块推定','OUTER + OSM + DEM + DY-099746','校外道路按路网衔接，商铺、交通、农田和远景建筑简化补绘。'
        if code==49:return '外观参考','FIELD-17 + PANO + OSM','正面按实拍补出上翘分羽、银柱、路口和树篱。背面与植株数量推定。'
        if k in (26,165):return '外观参考','DY-099746 + PANO','雪景航拍校正墙、门岗、道路、花坛与植被的位置，常绿色块和盛花期配色含推定。'
        if name.startswith('03f'):return '外观参考','DY-173139 + DY-099746','西侧彩绘墙边可以辨认带网场、蓝色球台和凉亭。使用方向、片数和器材含推定。'
        if k==57:return '外观参考','OSM + DY-173139 + DY-099746','西南翼高低墙面、彩绘与六道竖窗据校方视频手工描绘。彩绘细节和尺寸近似。'
        if k==197:return '外观参考','FIELD-05–10 + OSM + WX5','西侧一副简易羽毛球架。东侧蓝色匹克球场按图试排四片，围网轮廓、片数和方向为推定。'
        if k==32:return '外观参考','FIELD-03–10 + OSM + V4-G','六柱、菱形窗、花池、石阶与东翼通信窗口参考现场。背面、级数和折返坡道推定。'
        if k in (88,89,90):return '外观参考','FIELD-02–03 + OSM','沿隆基大道向东看，北侧为粉色教工宿舍，南侧是低平房。后排楼色彩与临街楼相近，平房用途及减速带、石阶、路牌位置含推定。'
        if k==115:return '位置或体块推定','FIELD-02 + V4-G + OSM','干旱实验室一侧的温室依拍摄者回忆及底图推定。温室数量、断面与连接形式未实测。'
        if k==216:return '外观参考','FIELD-12–32 + OSM','单车停放侧、安亭路车位、路灯与草地按走访调整。车辆、灯具数量和位置示意。'
        if k==60:return '外观参考','FIELD-01 + OSM + V4-G','菊园3–4号公寓，弧形门厅、售货机、白柜、非机动车和针叶树沿路排列。数量和尺寸推定。'
        if k in (16,19,161,211):return '外观参考','FIELD-13–20 + DY-173139 + DY-099746 + PANO','窗框、门厅和附属构件参照不同角度影像。楼前坡道与标高按可达性设计。'
        if k in (21,22,23,162,163,198,199):return '外观参考','FIELD-23–32 + DY-173139 + DY-099746 + V4-G','按雪景实拍和航拍校正红砖门框、透空屏、外廊和连廊。侧面及平台尺寸含推定。'
        if k in (24,183):return '外观参考','DY-768079 + DY-099746 + V4-A','三道拱窗、钟楼与西侧玻璃采光顶对照秋景和雪景。构造及局部尺寸推定。'
        if k in (27,31,182):return '外观参考','DY-768079 + DY-099746 + DY-173139','门窗、屋面和庭院参考航拍，细部与精确位置推定。'
        if k in (33,142,143,144):return '外观参考','DY-099746 + DY-173139 + DY-768079 + PLAN','条窗、竖向分格和组团关系据航拍设计，平面进深与开间推定。'
        if k in (11,12,13,14,15,196):return '外观参考','DY-768079 + DY-099746 + V4-G','区分将军院北侧、东区和南部运动场。线宽、器械、局部用途和围网含推定。'
        if k==1:return '外观参考','P319292 + AERIAL + V4-W','“兰大”植被字贴合西坡。字宽、方向与树株布置为视觉拟合。'
        if k==2:return '艺术设计','DEM','登山小径走向与休憩点为漫游设计。'
        if k==3:return '外观参考','V4-G','根据田径场和食堂照片中的远景轮廓概括，数量和位置为推定。'
        if 150<=k<=155:return '外观参考','V4-G + PLAN','餐厅入口和主要立面参考校园指南，侧立面、屋面设备与尺寸含推定。'
        if 156<=k<=159:return '外观参考','DY-099746 + DY-173139 + V4-G','红墙、白色竖窗、低连廊及两两镜像的楼翼参考航拍。53 号牌落点推定。'
        if k==141:return '外观参考','DY-768079 + PLAN','用三幅秋景交叉复核学术交流中心，两个主体的檐角和前庭更可靠，背面窗列推定。'
        if k in (17,160,205,210):return '外观参考','FIELD-11–12 + LIBRARY + V4-G + DY-173139 + DY-099746','入口阶梯与正立面按实景补绘。南部三段翼楼参考博物馆方向两帧交会，檐口和高度含推定。'
        if k in (20,164,206):return '外观参考','V4-P + V4-W + DY-099746 + DY-173139','外墙颜色、转角和玻璃分格有照片参考，屋面与石材分缝含推定。'
        if k==166:return '外观参考','WEST + P319292','明远楼组团朝向与层次参考既有资料，入口和设备为示意。'
        if 167<=k<=181:return '艺术设计','PLAN + V4-G','沿用各公寓位置，按同类宿舍补充生活设施。逐窗差异仅用于表现。'
        if k==184:return '外观参考','STATUE','石座尺度沿用原资料，石材接缝与台阶为示意。'
        if 185<=k<=192:return '艺术设计','STATUE','依据群雕主题重新塑造的意象人物，服饰、姿势、面貌和道具为艺术处理。'
        if 193<=k<=195:return '外观参考','V4-G + PLAN','参考西看台、东短看台与旧球场描述。器材、围网与车位为示意。'
        if 200<=k<=204:return '外观参考','V4-G','体育馆前校车照片用于车辆外形与色调。车辆数量、停靠点与设备布置为场景设计。'
        if k in (212,219):return '外观参考','PANO + DY-099746','门内南北庭园、横向车道和树列按航拍做透视核对。石景、植物配置和通路含推定。'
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
    assert len(rows)==len(corners)==len(doc['groups']) and sum(r[3] for r in rows)==doc['staticTriangles']
    sheet('场景部件',['编号','集合','部件','导出三角面','最小东向_m','最小北向_m','最低_m','最大东向_m','最大北向_m','最高_m','依据','来源编号','说明'],rows)
def cameras():
    data=json.loads((SURF/'index.json').read_text(encoding='utf-8'))
    guides=json.loads((WORK/'guide.json').read_text(encoding='utf-8'))['places']
    rows=[]
    for i,c in enumerate(data['cameras']):
        R=np.asarray(c['r']);p=c['p']
        idx=c.get('place',i)
        if idx<54 or 'place' in c:target,src,note=guides[idx]['target'],'口袋地图',guides[idx]['note']
        elif c.get('source')=='field':target,src,note=c['target'],'雪后走访',c['note']
        elif 'take' in c:target,src,note=c['target'],'视频对位','模型估算，目标点仅表示视线方向'
        else:target,src,note=CAMERAS[0][2],'工程机位','从东南方向俯瞰校园'
        rows.append([i+1,c['name'],*floats(p),*floats(target),*floats(-R[:,2],7),c['fov'],src,note,
                     c.get('take',''),c.get('seconds',''),c.get('phase',''),c.get('roll',0.),
                     round(math.degrees(math.atan2(-R[0,2],-R[1,2]))%360,5),round(math.degrees(math.asin(R[2,2])),5)])
    sheet('机位',['序号','名称','东向_m','北向_m','相对高度_m','目标东向_m','目标北向_m','目标高程_m','方向X','方向Y','方向Z','水平视角_deg','入口','说明','镜号','片内秒数','参考季相','横滚_deg','方位_deg','下俯_deg'],rows)
def flight():
    flight=np.load(WORK/'flight.npy')
    clear=np.loadtxt(WORK/'clear.txt')
    assert len(clear)==len(flight)==5760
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
