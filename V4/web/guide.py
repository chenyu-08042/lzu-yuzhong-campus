"""Cartography from the playable ground and footprint data, plus curated arrival poses."""
import json, math, sys, subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import shapely
from scipy.ndimage import gaussian_filter
from skimage.measure import find_contours
R=Path(__file__).resolve().parents[1];W=R/'work'
sys.path.insert(0,str(R/'model'))
import flora,motion
from ridge import GroundSurface
# name, search aliases, marker east/north, visitor camera, sight line, thumbnail weather, short field note
SITES=[
 ('至公楼','钟楼 东草坪 行政楼',[380,-111],[513,-113.25,0],[382,-111,31],0,'从东草坪望向三拱门和钟楼，楼后是圆形中庭。'),
 ('东门','正门 校名石 兰州大学',[691,-105],[726,-104.9,0],[687,-105,10],0,'校名石墙在正中，两边的通道都能进校。'),
 ('坚守·奋斗','群雕 雕塑 人物 铜像',[611,-105.7],[623,-102.2,0],[611,-105.7,11.5],0,'沿花带绕行，可以看到八个人物和错落的石座。'),
 ('昆仑堂','图书馆 中心广场',[-151,-120],[-54,-119.2,0],[-112,-120,28.2],2,'顺着中轴走过广场，沿宽阶登上图书馆门廊。'),
 ('天山堂','教学楼 天山堂教室',[152,-15],[156,-75,0],[150,-40,21.8],1,'蓝灰窗带下，教学楼入口正对树帜大道。'),
 ('安亭大道','银杏 林荫道 道路',[13,-180],[35.16,-179.3,0],[-109,-182,18.4],1,'沿林荫道向西，左侧是陇山堂，右侧通往中心广场。'),
 ('南区连廊','秦岭堂 陇山堂',[73,-244],[74.55,-193.55,0],[73,-233,18.7],1,'沿两座架空连廊下的小径穿行，尽头是南区。'),
 ('博物馆','校史馆 校史博物馆',[-210,-234],[-125,-298,39],[-203,-230,24.7],1,'从东南侧俯瞰陶色塔楼和转角玻璃幕墙。'),
 ('萃英山','翠英山 后山 兰大 远眺',[-1004,46],[-82,-96,121],[-1011,19,86],2,'向西看，沿坡展开的深色植被组成“兰大”二字。'),
 ('中轴全景','全校 航拍 总览',[342,-111],[721,-139,179],[111,-112,14],3,'从东向西看，钟楼、草坪、昆仑堂与山脊前后相接。'),
 ('中心草坪','草坪 西草坪 花园 花坛',[175,-116],[218,-112,0],[364,-111,32],3,'转身看至公楼的弧形背立面，近处是花带和草坪。'),
 ('西区田径场','西操 跑道 看台',[-449,342],[-417,309,0],[-491,352,19.7],0,'西侧看台上方有白色张拉棚，远处是山脊。'),
 ('东区田径场','东操 足球场',[607,180],[545,140,0],[661,196,12],0,'从跑道西南角看短看台与球门。'),
 ('体育馆','校车 停车场 篮球馆',[299,111],[271,75,0],[273,99,13],0,'体育馆旁停放着蓝色校车。'),
 ('嘉禾苑','食堂 餐厅 连桥',[-163,183],[-170,125,0],[-161,156,21],1,'嘉禾苑外墙有折线楼梯，二层连廊通往芝兰苑。'),
 ('玉树苑','食堂 宿舍区',[-383,132],[-381,75,0],[-382,110,23],3,'宿舍区旁的红色食堂，正面有竖向窗带。'),
 ('闻欣堂','礼堂 报告厅',[-127,95],[-127,53,0],[-127,63,20.82],2,'从隆基大道一侧看礼堂与常绿树。'),
 ('明远楼','西区 楼群',[-653,48],[-518,16,61],[-638,71,38],2,'从东侧看西区组团。各翼的进深和外观含推定。'),
 ('南区公寓','学24 学25 学26 宿舍',[-403,-287],[-245,-389,74],[-411,-277,29],1,'南区公寓用架空廊道相连，建筑沿坡地展开。'),
 ('山脊步道','山顶 登高 小径',[-1115,-43],[-1115,-43,0],[-180,-99,59],0,'从山脊朝东回望校区。步道按地形设计，不能用于实地登山。'),
 ('芝兰苑','食堂 学生活动中心',[-102,191],[-93,124,0],[-104,154,19.8],1,'从南侧看浅色门楣，沿着楼侧可以走到小铺。'),
 ('紫芝苑','南区 食堂 研究生公寓',[357,-395],[360,-352,0],[357,-377,21.77],0,'南区的红砖食堂，后方是研究生公寓。'),
 ('桃李食园','餐厅 食堂',[-285,4],[-282,-28,0],[-284,-8,18.7],0,'一层小楼，门楣有一条蓝绿色横带。'),
 ('将军院','红屋顶 院落',[134,132],[112,108,0],[136,117,13.4],3,'低矮的红瓦屋顶散在树木之间。'),
]
X0=-1480;Y1=630;X1=934;Y0=-676;S=3
def trace(pts):return [(round((x-X0)*S),round((Y1-y)*S)) for x,y in pts]
def make_map():
    W0,H0=(X1-X0)*S,(Y1-Y0)*S
    im=Image.new('RGB',(W0,H0),'#dbe5ca')
    d=ImageDraw.Draw(im)
    data=np.load(W/'surface.npz')
    surface=GroundSurface(data['xs'],data['ys'],data['z'])
    xs=np.arange(X0,X1+20,7.);ys=np.arange(Y1,Y0-20,-7.)
    h=gaussian_filter(surface(xs[None,:],ys[:,None]),1.7)
    # The light hillshade and contour strokes use model elevation, not a photographic tile.
    yy,xx=np.gradient(h)
    lum=np.clip(.13*xx-.05*yy,-1,1)
    a=np.array([218,230,204.])+7*lum[:,:,None]
    t=np.clip((h-22)/118,0,1)[:,:,None]
    a=a*(1-t)+(np.array([179,205,175])+12*lum[:,:,None])*t
    paper=Image.fromarray(a.clip(0,255).astype('u1')).resize(((len(xs)-1)*7*S,(len(ys)-1)*7*S),Image.Resampling.BICUBIC)
    im.paste(paper,(0,0))
    for level in range(30,270,9):
        for line in find_contours(h,level):
            q=shapely.LineString([(X0+7*x,Y1-7*y) for y,x in line]).simplify(2.2)
            if q.length>21:d.line(trace(q.coords),fill='#a9c3a6',width=2)
    def poly(obj,fill,edge=None,wide=1,offset=(0,0)):
        exterior=trace([(x+offset[0],y+offset[1]) for x,y in obj.exterior.coords])
        d.polygon(exterior,fill=fill,outline=edge,width=wide)
        for hole in obj.interiors:d.polygon(trace(hole.coords),fill='#d8e5c9')
    def read(file):return shapely.from_wkb((W/(file+'.wkb')).read_bytes())
    for cx,cy,ww,hh in [(607,180,106,191),(-447,342,104,189),(262,-436,102,150)]:
        def rect(k):return trace([(cx-ww/2+k,cy+hh/2-k),(cx+ww/2-k,cy-hh/2+k)])
        d.rounded_rectangle(rect(0),radius=ww*S/2,fill='#cb917c',outline='#f5ebe0',width=4)
        d.rounded_rectangle(rect(7),radius=(ww-14)*S/2,fill='#9bc192',outline='#f7dcc6',width=3)
        d.rectangle(rect(19),outline='#ebedcd',width=3)
        d.line(trace([(cx-ww*.31,cy),(cx+ww*.31,cy)]),fill='#ebedcd',width=3)
    for x,y,w,h in [(353,154,63,44),(-366,343,50,156),(129,239,60,50),(579,16,63,52)]:
        corners=trace([(x-w*.5,y+h*.5),(x+w*.5,y-h*.5)])
        d.rectangle(corners,fill='#ccac91',outline='#eff0d5',width=4)
        d.line(trace([(x,y-h*.5),(x,y+h*.5)]),fill='#eff0d5',width=3)
    for g in read('walks').geoms:poly(g,'#f3f1dc')
    roads=read('roads')
    # Redraw the background below the holes of the joined network.
    void=Image.new('L',im.size,0);mask=ImageDraw.Draw(void)
    for g in roads.geoms:
        mask.polygon(trace(g.exterior.coords),fill=255)
        for h in g.interiors:mask.polygon(trace(h.coords),fill=0)
    base=Image.new('RGB',im.size,'#fffdf0')
    im.paste(base,(0,0),void)
    for b in read('buildings').geoms:
        if b.area>33:poly(b,'#acb69f',offset=(2.45,-2.52))
        poly(b,'#cabcaa',edge='#ab9e8f',wide=2)
    for b in read('buildings').geoms:
        if b.area<1400:continue
        m=b.buffer(-2.4)
        for q in shapely.get_parts(m):
            if not q.is_empty and q.area>60:poly(q,'#dacebb')
    kit,inst,col,labels,zone=flora.load()
    for x,y,z,sw,sd,sz,yaw,proto,species in inst:
        if species>8 or x<-1480 or y<Y0 or y>Y1:continue
        u,v=trace([(x,y)])[0]
        radius=max(2,int((.17 if species>5 else .316)*sw*S))
        color='#7eaa88' if species in (6,7) else '#a3be8c' if species in (0,1) else '#94b784'
        d.ellipse([u-radius,v-radius,u+radius,v+radius],fill=color)
    path=[(-797,-139),(-833,-146),(-845,-86),(-907,-6),(-918,-91),(-945,-62),(-952,10),(-998,-39),(-1025,32),(-1048,-51),(-1070,-18),(-1092,-9),(-1134,-65),(-1164,-36),(-1199,-73),(-1230,-21),(-1258,34),(-1277,-13),(-1310,50),(-1342,76)]
    d.line(trace(path),fill='#f5f0cf',width=6,joint='curve')
    im=im.resize((round((X1-X0)*1.55),round((Y1-Y0)*1.55)),Image.Resampling.LANCZOS)
    # Feather the outer survey boundary into the map canvas to avoid a sharp paper edge.
    xx=np.minimum(np.arange(im.width),np.arange(im.width)[::-1])
    yy=np.minimum(np.arange(im.height),np.arange(im.height)[::-1])
    d=np.minimum(xx[None,:],yy[:,None]).astype('f4')
    t=(d/(154*1.55)).clip(0,1)
    edge=Image.fromarray(np.rint(255*(3-2*t)*t*t).astype('u1'))
    im=Image.composite(im,Image.new('RGB',im.size,'#dbe6ce'),edge)
    im.save(W/'pack/guide.webp',quality=82,method=5)
    print('Map',im.size,(W/'pack/guide.webp').stat().st_size)
def plan():
    # Query the actual decompressed web walk layer for each arrival outside of elevated stops.
    js="""const fs=require('fs');let src=fs.readFileSync('web/loader.js','utf8');
    const [inflate,Pack,WalkLayer]=require('vm').runInNewContext(src+'\\n[inflate,Pack,WalkLayer]',{TextDecoder});
    const layer=new WalkLayer(new Pack(inflate(fs.readFileSync('work/pack/walk.pack'))));
    const a=JSON.parse(fs.readFileSync(0,'utf8')).map(([x,y,z])=>{
      if(!z)[x,y]=layer.safe(x,y,.695);
      return [x,y,layer.floor(x,y)+1.685,layer.radius(x,y),...layer.height(x,y)];});
    console.log(JSON.stringify(a))"""
    poses=json.loads(sp.check_output(['node','-e',js],input=json.dumps([a[3] for a in SITES]).encode(),cwd=R))
    sights=[];out=[]
    for i,((name,alias,p,origin,target,s,note),ground) in enumerate(zip(SITES,poses)):
        a,b,h,radius,roof,air=ground
        x,y,z=origin
        assert abs(x-a)+abs(y-b)<20, (name,origin,ground)
        pose=[round(a,3),round(b,3),round(z or h,3)]
        print(i,name,pose,'free',round(radius,2),'roof',round(roof,1),'ceiling',round(air,1))
        sights.append(dict(name=name,alias=alias,p=p,pose=pose,target=target,fly=bool(z),note=note))
        out.append('work/places/p%02d.ppm '%i+' '.join(map(str,pose+target+[74,0,s,0]))+'\n')
    (W/'places').mkdir(exist_ok=True)
    (W/'views.txt').write_text(''.join(out))
    guide=dict(bounds=[X0,Y0,X1,Y1],places=sights)
    (W/'guide.json').write_text(json.dumps(guide,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
    if 'map' in sys.argv or len(sys.argv)==1:make_map()
    if 'poses' in sys.argv or len(sys.argv)==1:plan()
