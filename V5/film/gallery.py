"""Render native 3840×2160 plates from the film geometry, independent of the movie timeline.
Every seasonal group keeps the camera transform and lens exactly fixed. Each still is a
separate render, so an interrupted run resumes without overwriting approved frames.
"""
from pathlib import Path
import sys,os,subprocess as sp,json,csv,time,hashlib
from PIL import Image
from tour import ROOT,WORK
IMAGES=ROOT/'previews'/'4K'
CACHE=WORK/'gallery'
SIZE=(3840,2160)
MONTH=['夏','秋','冬','春']
# Eye ENU, aim ENU, horizontal FOV in degrees, fixed phase of wildlife and weather.
PAIRS=[
 ('东门广场',(768.1,-104.1,19.8,691,-105.2,5.65,58,3.7),'从校外向西，校徽花坛、网格路面和校名墙依次排开。近处的花色与分区是依据航拍和早期全景做的推定。'),
 ('至公楼东草坪',(478,-111.5,11.47,388,-111,29.02,68,3),'钟楼正对开阔草坪，三扇拱窗立在两株常绿树之间。入秋后，树冠从深绿分化出黄、橙与红。'),
 ('安亭大道',(35.16,-179.3,16,-103,-179,14,74,5.62),'沿林荫路向西看，教学楼外墙与右侧的树列相对。比对秋冬两季的树冠、主枝和路边积雪。'),
 ('中轴鸟瞰',(573,-198,132,265,-111.7,47,64,6.58),'从至公楼东南上空望向萃英山。楼后的弧形采光顶、中心草坪和昆仑堂沿着中轴依次展开。'),
]
DETAIL=[
 ('校名石',(693,-118,10.08,687,-106,9,71,4.81),0,'斜看墙上的金色校名、石材分缝和贴着墙脚的花带。前方的网格线标出车行区域。'),
 ('雪过东门',(878,-97.5,116,690.6,-103,45.5,54,4.81),2,'从校外向西，对照雪景片末尾的航拍角度。门岗后的树岛和横路分开了校门与群雕广场。'),
 ('坚守·奋斗',(627,-110.7,11.7,611,-105.7,11.98,59,4),3,'花带围着浅色石台，八个铜像面向不同方向。人物动态和衣褶按可辨认的姿态重新塑造。'),
 ('至公楼西庭',(209.6,-122.6,12.42,362,-110.62,28.68,68,7),3,'从草坪向东回望弧形中庭，圆弧形落地窗上方是蓝灰色玻璃顶，背后可见钟楼。'),
 ('天山堂',(169,-76.5,13.77,169,-41,22,68,3),0,'沿蓝色窗带望向深灰色玻璃幕墙。钢桁架向前挑出，立柱落在宽阶和门前平台上。'),
 ('天山堂台阶',(192,-52,13.5,169,-40,14.3,67,4.81),0,'沿路走近门厅。雨棚下的金属支架、踏步侧缘、扶手和无障碍坡道共享一个楼前平台。'),
 ('秦岭堂',(164.5,-157,14.9,164.5,-192.5,20.6,78,4.81),1,'红色门框罩住整个入口。镜头从路边望向台阶，车架分布在过街带两旁。'),
 ('南区俯瞰',(230,-115,84,159.37,-218,23.83,64,4.81),2,'沿秦岭堂的屋脊向南看，内庭和连廊越过主楼一路延伸。屋面设备和背侧窗列有推定。'),
 ('贺兰堂',(-32.3,-59.55,13.98,-30.49,-39,20.9,93,3),3,'银色竖排楼名位于入口西侧。中央砖柱把玻璃门厅分为两组，雨棚上部有四格采光窗。'),
 ('天贺庭院',(73.34,-59.5,11.98,71.16,-12.55,16.89,50,4.81),3,'导览牌后，绿篱和松柏沿步道分列。银色立柱向上收腰，双翼在两座教学楼之间展开。'),
 ('闻欣堂',(-144.11,51.98,13.55,-124.1,68.4,20.4,87,3),2,'从隆基大道向东北望，浅色圆柱、菱形窗格和红色花台围合门廊。三字楼名高出檐口。'),
 ('闻欣堂两侧',(-121,20,111,-126.7,94,12,64,4.81),1,'从隆基大道上空向北看，左边是单副简易羽网，右边是绿网内的蓝色匹克球场。片数和边界按地图比例估算。'),
 ('匹克球场',(-100.664,75.625,13.264,-97.582,82.32,13.29,65,4.81),0,'走到闻欣堂东翼侧门附近，蓝色球场和低网透过菱形绿网露出。场线和网柱以匹克球常用尺寸放样。'),
 ('将军院',(124,-42.5,119,154,192.7,-30,61,4.81),1,'两条车道穿过红顶低楼，院北是一排七片带网场地。线型与网球场相符。'),
 ('闻韶楼彩绘',(390,-315,29,495,-420,17.4,44,4.75),1,'西墙彩绘旁有凉亭和小场，后方为成组红楼。镜头中的小场位置与闻欣堂两侧不同。'),
 ('南区拱廊',(93.24,-173.25,14.21,77.9,-194.63,17.85,82,6),0,'拱环与透孔砖屏下方是深色侧门，沿中间步道可以穿过两道架空连廊。'),
 ('紫芝苑',(365,-365,18.2,343,-374,14.3,72,4.81),1,'沿着路边看前庭的宽阶与折返坡道。两条线路到达同一平台，入口约高出两米。'),
 ('人文社科组团',(233,-319,109,136,-423,39.5,58,4.81),3,'从南区运动场上空看两座内庭、相连的白色楼翼和高塔。背面开间按局部航拍推定。'),
 ('兰州大学博物馆',(-121,-303,44,-197,-232,28.7,66,7),1,'秋日，深色玻璃幕墙绕过转角。馆名前方的斜向步道两侧种有松树。'),
 ('昆仑堂',(36,-130.75,17.5,-112,-119.85,28.2,50,4.81),2,'雪后的图书馆正面。楼前的旗台、树池和台阶串联出一条由广场进入门廊的路径。'),
 ('西区田径场',(-343,183,105,-477,370,0,70,5),0,'场地在山脚收平，白色看台和弧形跑道沿边界展开。远侧可见农田与山麓的衔接。'),
 ('萃英山',(36.951837,-92.67421,141.667243,-3.651364,-85.088987,134.061693,67.341355,101.066667),2,'从昆仑堂上方继续向西。落叶树与覆盖在山坡上的积雪衬出常绿树拼成的“兰大”。'),
 ('学府大道',(879,-11,114,782,-141,7,65,4.81),0,'从校门外看路口、街角商住楼和停车区域。道路按地理关系延伸，店面和待客区按场景推定。'),
 ('山上望城',(-1119,-45,133,409,-130,13,51,4),1,'从山脊回看校区。近处的坡地、逐层抬升的西区、远处的城镇与黄土丘陵叠在同一幅画面里。'),
]
def jobs():
    result=[]
    def add(n,name,pose,s,note):
        result.append(dict(id=f'{n+1:02d}-{s}',group=n,name=name,season=MONTH[s],season_id=s,
                     file=f'{n+1:02d}-{name}-{MONTH[s]}.jpg',eye=pose[:3],target=pose[3:6],
                     fov=pose[6],time=pose[7],caption=note,spp=16 if n in (1,2,4,13,16,18,24) else 12))
    # Prioritize a representative seasonal selection when re-running on slow hardware.
    for n,(name,pose,note) in enumerate(PAIRS):
        for s in [1,2,0,3]:add(n,name,pose,s,note)
    for n,(name,pose,s,note) in enumerate(DETAIL,len(PAIRS)):add(n,name,pose,s,note)
    return result
def lines(records):
    with open(CACHE/'cameras.csv','w',encoding='utf-8-sig',newline='') as fd:
        w=csv.writer(fd);w.writerow(['图片','机位','季节','东_m','北_m','上_m','目标东_m','目标北_m','目标上_m','水平视角_deg','采样数','动画时间_s','说明'])
        for row in records:w.writerow([row['file'],row['name'],row['season'],*row['eye'],*row['target'],row['fov'],row['spp'],row['time'],row['caption']])
    (CACHE/'list.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),encoding='utf8')
def sig():
    key=hashlib.sha256()
    for path in [WORK/'world.bin',ROOT/'film/main.cpp',*sorted((ROOT/'film').glob('*.hpp'))]:
        key.update(path.read_bytes())
    key.update(str(SIZE).encode())
    return key.hexdigest()
def render(limit=None):
    CACHE.mkdir(parents=True,exist_ok=True)
    IMAGES.mkdir(parents=True,exist_ok=True)
    items=jobs()
    lines(items)
    base=sig()
    for j,row in enumerate(items):
        if limit and row['id'] not in limit:continue
        out=IMAGES/row['file']
        key=base+json.dumps(row,sort_keys=True)
        record=CACHE/(row['id']+'.sig')
        if record.is_file() and out.is_file() and record.read_text(encoding='utf8')==key:
            with Image.open(out) as f:
                if f.size==SIZE:f.verify();continue
        tmp=CACHE/(row['id']+'.ppm')
        camera=CACHE/(row['id']+'.txt')
        pose=[*row['eye'],*row['target'],row['fov'],0,row['season_id'],row['time']]
        camera.write_text(str(tmp.relative_to(ROOT))+' '+' '.join(map(str,pose))+'\n')
        print(f"{j+1}/{len(items)}  {row['file']}  {row['spp']} spp",flush=True)
        start=time.monotonic()
        sp.run(['work/render','work/world.bin',*map(str,SIZE),str(row['spp']),str(camera),'3',os.getenv('GALLERY_THREADS','2')],
               cwd=ROOT,check=True)
        with Image.open(tmp) as im:
            assert im.size==SIZE and im.mode=='RGB'
            # The entire image is taken directly from the renderer. Only the file format changes.
            im.save(out.with_suffix('.tmp'),'JPEG',quality=96,subsampling=0,optimize=True,progressive=True,
                    comment=('Cuiying V5 / Yuzhong campus / original virtual 3D scene / '+row['name']+' · '+row['season']).encode())
        os.replace(out.with_suffix('.tmp'),out)
        record.write_text(key,encoding='utf8')
        tmp.unlink()
        print('Saved',row['file'],out.stat().st_size,'bytes in %.1f s'%(time.monotonic()-start),flush=True)
def publish():
    from album import build
    build(jobs())
if __name__=='__main__':
    args=sys.argv[1:]
    if 'index' not in args:render([k for k in args if k[0].isdigit()] or None)
    if not args or 'index' in args:publish()
