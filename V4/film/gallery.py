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
 ('安亭大道',(35.16,-179.3,16,-103,-179,14,74,5.62),'路面与路标位置固定。留意右侧银杏、垂柳的冠形和左侧国槐的枝杈。'),
 ('东草坪',(478,-108,13.9,388,-111,28.8,66,3.03),'钟楼面向东门，三拱窗在草坪尽头。近处红叶灌木与两侧花带随季节变化。'),
 ('中心花径',(142.13,-116.42,14.23,85,-117.2,17.45,69,7.1),'穿过低矮的花树和绿篱，步道通向中心广场和昆仑堂。'),
 ('中轴鸟瞰',(573,-198,132,265,-111.7,47,64,6.58),'从至公楼的玻璃采光顶望向萃英山。坡上的字林入冬后仍保持深色。'),
]
DETAIL=[
 ('坚守·奋斗',(626.6,-104.78,10.82,611,-105.7,11.36,59,4.),0,'群雕由八个单独建模的铜像组成，台座和花坛围合出纪念空间。'),
 ('萃英山',(71,-243,130,-1122,12,103,42,7.),2,'西侧山脊的冲沟与覆雪，前景是明远楼。在坡面上用常绿树拼出“兰大”。'),
 ('博物馆',(-121,-303,44,-197,-232,28.7,66,7.),1,'环绕转角的深色幕墙与陶色圆筒体。前场金黄和红色树冠交错。'),
 ('南区连廊',(76,-234,15.73,74,-302,19.42,72,9.),1,'秦岭堂和陇山堂之间的架空连廊，路灯沿步道排布。'),
 ('天山堂',(149,-85,13.66,147,-31.5,25,82,7.),2,'横向窗带、蓝灰色幕墙、桁架雨棚和入口两侧常绿树。'),
 ('昆仑堂',(-39,-119.75,15.3,-112,-119.85,28.2,69,7.),2,'图书馆正立面。宽阶、柱廊和横向窗带在雪天仍然清晰。'),
 ('西侧中庭',(209.6,-122.6,12.42,362,-110.62,28.68,68,7.),3,'向东回望至公楼西侧的弧形中庭。灌木与初花点缀中心草坪。'),
 ('东门',(725,-104.9,10.92,687,-105,10,61,4.7),0,'红砂岩墙、金色校名与步行通道。沿轴线向西，可看见草坪后的钟楼。'),
]
def jobs():
    result=[]
    def add(n,name,pose,s,note):
        result.append(dict(id=f'{n+1:02d}-{s}',group=n,name=name,season=MONTH[s],season_id=s,
                     file=f'{n+1:02d}-{name}-{MONTH[s]}.jpg',eye=pose[:3],target=pose[3:6],
                     fov=pose[6],time=pose[7],caption=note,spp=12 if n<4 or n==6 else 16))
    # Prioritize a representative seasonal selection when re-running on slow hardware.
    for n,(name,pose,note) in enumerate(PAIRS):
        for s in [1,2,0,3]:add(n,name,pose,s,note)
    for n,(name,pose,s,note) in enumerate(DETAIL,len(PAIRS)):add(n,name,pose,s,note)
    return result
def lines(records):
    with open(CACHE/'cameras.csv','w',encoding='utf-8-sig',newline='') as fd:
        w=csv.writer(fd);w.writerow(['图片','机位','季节','东_m','北_m','上_m','目标东_m','目标北_m','目标上_m','水平视角_deg','采样数'])
        for row in records:w.writerow([row['file'],row['name'],row['season'],*row['eye'],*row['target'],row['fov'],row['spp']])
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
                    comment=('Cuiying V4 / Yuzhong campus / original virtual 3D scene / '+row['name']+' · '+row['season']).encode())
        os.replace(out.with_suffix('.tmp'),out)
        record.write_text(key,encoding='utf8')
        print('Saved',row['file'],out.stat().st_size,'bytes in %.1f s'%(time.monotonic()-start),flush=True)
def publish():
    from album import build
    build(jobs())
if __name__=='__main__':
    args=sys.argv[1:]
    if 'index' not in args:render([k for k in args if k[0].isdigit()] or None)
    if not args or 'index' in args:publish()
