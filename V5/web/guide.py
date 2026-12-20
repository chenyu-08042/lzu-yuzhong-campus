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
import terrain5
import wenxin as wx
import wenxin_sides as sides
from wenxin_hall import access_routes as hall_access

EAST_GAME, WEST_GAME = '闻欣堂东匹克球场', '闻欣堂西羽毛球架'
DORM = '菊园3–4号公寓'

def hall_xy(u,v):
    return [round(float(i),4) for i in wx._hall().xy(u,v)]
RIDGE_SEAT=(-1328.762,82.163)
VISTA=(-1262.61,-30.43)
# name, search aliases, marker east/north, visitor camera, sight line, thumbnail weather, short field note
SITES=[
 ('至公楼','钟楼 东草坪 行政楼',[380,-111],[513,-113.25,0],[382,-111,31],0,'从东草坪望向三拱门和钟楼，楼后是圆形中庭。'),
 ('东门','正门 校名石 兰州大学',[687,-105],[714,-104.9,0],[687,-105,10.15],0,'正对校名石墙，从两翼步行进校，回头能看到校徽花坛。'),
 ('坚守·奋斗','群雕 雕塑 人物 铜像',[611,-105.7],[623,-102.2,0],[611,-105.7,11.5],0,'沿花带绕行，可以看到八个人物和错落的石座。'),
 ('昆仑堂','图书馆 中心广场',[-151,-120],[-54,-119.2,0],[-112,-120,28.2],2,'顺着中轴走过广场，沿宽阶登上图书馆门廊。'),
 ('天山堂','教学楼 天山堂教室',[169,-20],[157,-63.44,0],[169,-39,18.8],1,'蓝色窗帘、玻璃转角和桁架雨棚正对树帜大道，路对面是共享单车停放区。'),
 ('安亭大道','银杏 林荫道 道路',[13,-180],[35.16,-179.3,0],[-109,-182,18.4],1,'沿林荫道向西，左侧是陇山堂，右侧通往中心广场。'),
 ('南区连廊','过街楼 双廊 架空连廊',[73,-244],[75.94,-171.84,0],[75.7,-197.7,18.45],1,'沿两座架空连廊下的小径穿行，尽头是南区。'),
 ('博物馆','校史馆 校史博物馆',[-210,-234],[-125,-298,39],[-203,-230,24.7],1,'从东南侧俯瞰陶色塔楼和转角玻璃幕墙。'),
 ('萃英山','翠英山 后山 兰大 远眺',[-1004,46],[-82,-96,121],[-1011,19,86],2,'向西看，沿坡展开的深色植被组成“兰大”二字。'),
 ('中轴全景','全校 航拍 总览',[342,-111],[721,-139,179],[111,-112,14],3,'从东向西看，钟楼、草坪、昆仑堂与山脊前后相接。'),
 ('中心草坪','草坪 西草坪 花园 花坛',[175,-116],[194,-122.55,0],[354,-111,30],3,'斜径穿过草地，东面是至公楼的弧形背立面和玻璃采光顶。'),
 ('西区田径场','西操 跑道 看台',[-449,342],[-417,309,0],[-491,352,19.7],0,'西侧看台上方有白色张拉棚，远处是山脊。'),
 ('东区田径场','东操 足球场',[607,180],[633.88,161.14,0],[660.3,181.26,9.27],0,'从场内看东侧短看台与球场边界。'),
 ('体育馆','校车 停车场 篮球馆',[299,111],[271,75,0],[273,99,13],0,'体育馆旁停放着蓝色校车。'),
 ('嘉禾苑','食堂 餐厅 连桥',[-163,183],[-167.,138.36,0],[-161,156,20.25],1,'嘉禾苑外墙有折线楼梯，二层连廊通往芝兰苑。'),
 ('玉树苑','食堂 宿舍区',[-383,132],[-381,75,0],[-382,110,23],3,'宿舍区旁的红色食堂，正面有竖向窗带。'),
 ('闻欣堂','礼堂 报告厅 大礼堂 闻欣堂门廊',[-127,95],[-125.8,43.86,0],[-126,68.4,18.73],2,'从隆基大道登石阶，穿过六根圆柱。面朝礼堂，左边是简易羽毛球架，右边是匹克球场。'),
 ('明远楼','西区 楼群',[-653,48],[-457,-106,126],[-651,61,36],2,'从东侧看西区组团。各翼的进深和外观含推定。'),
 ('南区公寓','学24 学25 学26 宿舍',[-403,-287],[-245,-389,74],[-411,-277,29],1,'南区公寓用架空廊道相连，建筑沿坡地展开。'),
 ('山脊步道','登高 观景 小径',list(terrain5.TRAIL_VIEW),[*terrain5.TRAIL_VIEW,0],[-180,-99,59],0,'从山脊朝东回望校区。步道按地形设计，不能用于实地登山。'),
 ('芝兰苑','食堂 学生活动中心',[-102,191],[-87.21,138.31,0],[-104,154,19.1],1,'从南侧看浅色门楣，沿着楼侧可以走到小铺。'),
 ('紫芝苑','南区 食堂 研究生公寓',[357,-395],[360,-352,0],[357,-377,21.77],0,'南区的红砖食堂，后方是研究生公寓。'),
 ('桃李食园','餐厅 食堂',[-285,4],[-290,-23,0],[-284,-8,18.7],0,'一层小楼，门楣有一条蓝绿色横带。'),
 ('将军院','红屋顶 院落',[139,121],[112.69,94.91,0],[126,119,12.87],3,'低矮的红瓦屋顶散在树木之间。'),
 ('秦岭堂','教学楼 北入口 雨棚 台阶 坡道',[164.5,-213],[164.5,-161.5,0],[164.5,-192.5,20.6],0,'安亭大道南侧，层层红砖框围住门厅。沿柱廊向西可以看到通透的大拱券。'),
 ('贺兰堂','教学楼 东翼 门厅 台阶 坡道',[-34,-17],[-28.9,-63.9,0],[-36.35,-39,20.91],3,'穿过树帜大道，走近砖红基座与四格雨棚。竖排楼名在门厅西面。'),
 (EAST_GAME,'闻欣堂 东侧 匹克球 皮克球 pickleball 蓝场 绿网 球网 运动场',hall_xy(sides.AISLE,sides.CROSS),
  [*sides.east_route()[-1],0],[*hall_xy(sides.COLUMNS[0],sides.ROWS[-1]),12.40],0,
  '从东翼外的绿色网门进蓝场。根据路网和楼宽暂排四片，实际片数与朝向待核。'),
 ('天贺庭院','天贺大院 天贺广场 大鸟 展翅 雕塑',[71.16,-12.55],[71.87,-34.5,0],[71.16,-12.55,14.87],1,'从蓝色导览牌旁的石板路往北，穿过常绿树和矮篱，仰看银柱上展开的双翼。'),
 ('东门内侧','出校 校内看东门 门岗',[667,-105],[654.6,-120,0],[690,-106,10.1],3,'背向钟楼看门岗与石墙，沿两侧通道走出校园。'),
 ('校徽花坛','东门花坛 校名墙 迎宾广场',[730,-104],[746,-97,14.9],[730,-104.5,8.39],0,'俯看校门外的环形花带和校徽。图案与花色是推定方案。'),
 ('树帜大道','教学区上坡 路缘 人行道',[111,-52.5],[227,-49.82,0],[-19,-55.5,15.31],1,'沿天山堂南侧向西，路旁是台地、树阵和教学楼。'),
 ('圆形广场','西草坪 台阶 北侧 弧形阶梯 中轴',[74.7,-118],[74.1,-54.4,0],[75,-118,14.42],3,'沿中央步道向南，登上圆形广场，右转可见昆仑堂。'),
 ('学府大道','东门外 校外街道 进校',[807,-104.85],[819,-105.1,0],[695,-105.4,11.2],0,'从学府大道向西，经过东门外广场进入校园。'),
 ('公交站','校外公交 公交站牌 商铺',[822.9,-146],[821.3,-126.4,0],[820,-148,9.98],1,'沿街有人行道、站棚和店面。站位、车型和店招按场景推定。'),
 ('夏官营街市','商业街 菜市场 小吃街 村庄 校外',[1428,228.2],[1412,228.2,0],[1469,229.4,10],3,'从小摊之间的通道穿行。街市为远景补绘，店铺与摊点仅作示意。'),
 ('西区坡道','上坡 西区 连接段 台地',[-414,-189.36],[-307.18,-185.83,0],[-514,-189,19.55],0,'沿安亭大道西接段向西，体会运动场和教学台地间的高差。'),
 ('迪生大道','弯道 博物馆 南公寓',[-281,-245],[-297.75,-226.57,0],[-218,-306,17.26],2,'沿博物馆外侧的弯道走向南区，沿途可见分层绿地。'),
 ('隆基大道','隆基路 闻欣堂路口 教工宿舍 东区 西区',[-73,58.25],[-56,58.72,0],[-242,53.86,16.86],0,'沿路向西，闻欣堂和两侧球场在右手边。隔路旧场的现用途待核。'),
 ('过谷桥','山谷 农田 远景 校外 过桥',[1144,-94.2],[1052,-91.74,0],[1300,-86.45,11.43],2,'从高出谷地的桥面看两侧林带，沿路向东前往街市。'),
 ('山城远眺','外围 城镇 田野 航拍 全校 远山',[1247,344],[1267,371,192],[28,-81,27],1,'从校外上空看街区、田野、校园与西侧的萃英山。'),
 ('陇山堂','教学楼 南区 红砖连廊 入口',[-26.44,-220],[-26.44,-171.45,0],[-26.44,-198.5,21.2],0,'与秦岭堂隔着连廊相望。台阶和无障碍坡道通向北门。'),
 ('人文社科组团','历史文化学院 采光庭 南区白楼',[149,-429],[195.85,-387.56,0],[180.4,-399.55,21.34],0,'南操场西侧的白色院落，连桥以南可见历史文化学院塔楼。'),
 ('致远楼','竖窗 北区 致远',[-1,333],[-2.14,264.22,0],[-3.25,300.9,24.89],1,'沿北区道路仰看竖向窗带和两层通高的凹窗。'),
 ('宏远楼','白楼 红屋顶 列柱',[552,-234],[552,-161.88,0],[552,-204.9,22.82],2,'北侧入口有深色玻璃门厅、白色柱列和三角形山花。'),
 ('南部运动场','南操场 南区 篮球场 田径场',[261.3,-436],[248.95,-367,0],[255,-433,15.2],3,'从北门进入跑道，西侧是三片篮球场和一片带网场地。'),
 ('北区网球场','网球 将军院 北区',[129,239],[112.64,216.2,0],[129,242,10],0,'在将军院北面沿东西向并列七片场地，可从南面两个入口进场。'),
 ('闻韶楼彩绘墙','墙绘 音乐 南区 闻韶楼',[478.22,-401],[445.3,-377.6,0],[478,-404,19.51],1,'从西北方看退进的两段彩绘墙，沿外侧道路向南是四座红色公寓。'),
 ('研究生公寓','红楼 53号楼 公寓 南区',[503,-474],[477,-437.88,0],[487,-452.55,21.35],0,'两两相接的红色楼群。圆形 53 号牌所在楼栋按两段航拍交会估计。'),
 ('闻韶楼西侧球场','乒乓球 羽毛球 凉亭 彩绘墙',[437,-395],[428,-370.26,0],[434,-385.1,14.8],0,'从北口进场，凉亭后可见球网和乒乓球台。场地类型、数量按航拍局部推定。'),
 ('萃英山脚','山脚 登山口 西区 步道',list(terrain5.STOPS[0]),[*terrain5.STOPS[0],0],[-833,-146,51.41],1,'从西区步入萃英山。全程约 1.23 公里，分三段到山顶。步道为地形设计，不能用于实地导航。'),
 ('萃英山顶','山顶 山巅 远眺 步道',list(RIDGE_SEAT),[*RIDGE_SEAT,0],[-220,-110,66],3,'从高处向东俯看校园。山顶位置和步道按地形推定，不能用于实地导航。'),
 ('山腰观景台','远眺 平台 山顶 萃英山 俯瞰',list(VISTA),[*VISTA,0],[-220,-110,66],0,'从登顶前的休息台向东俯瞰校区全景。栏杆、石凳与步道按场景设计。'),
 ('博物馆前庭','双排松树 玻璃幕墙 馆前岔道 力行西路',[-188.6,-250.76],[-172.8,-265.88,0],[-192,-234,24.65],2,'从力行西路的三角路口回望馆名、玻璃和两排常青树。'),
 ('学术交流中心','酒店 学术交流中心 交流楼',[348,3],[344.1,-31.04,0],[343.6,-9.4,16.78],0,'正对挑檐与玻璃门厅。白楼体量由南北两个斜拍角度交会估计。'),
 # Keep the original 54 public place numbers stable.
 (WEST_GAME,'闻欣堂 西侧 羽毛球 羽毛球场 羽球 简易球架 露天',hall_xy(*sides.W_NET),
  [*sides.west_route()[-1],0],[*hall_xy(*sides.W_NET),12.93],2,
  '礼堂西侧是一副露天羽毛球架，沿树带有黑色长凳。雪下没有可辨的整套球线。'),
 (DORM,'菊园 学3 学4 学生宿舍 3-4号 3号 4号 售货机 外卖柜',[-464.,-5.35],[-441.8,-5.35,0],[-464.,-5.35,23.56],2,
  '沿常绿树间的小路进菊园。入口左侧是售货机和取餐柜，右侧停有自行车。'),
]
X0=-1480;Y1=630;X1=1670;Y0=-676;S=3
def approaches():
    import teaching
    result={name:[('走台阶',p['steps']),('走坡道',p['ramp'])] for name,p in teaching.access_routes().items()}
    result['南区连廊']=[('穿过双廊',teaching.side_routes()['南区双廊'])]
    result['南部运动场']=[('进入南操',[(249,-367),(249,-376),(249,-390),(260,-421)])]
    result['北区网球场']=[('走进球场',[(112.64,216.2),(112.64,222.9),(112.64,232)])]
    result['人文社科组团']=[('走台阶',[(193.5,-397.25),(189.6,-397.25),(187.1,-397.25),(182.7,-398.81)])]
    gate=[]
    for label,sg in (('南侧进校',-1),('北侧进校',1)):
        gate.append((label,[(714,-105),(702,-105),*[(x,-105.+sg*r) for x,r in
                    [(698,28.93),(688,30.51),(682,31.54),(668,31.73),(645,30.67)]]]))
    result['东门']=gate
    result['东门内侧']=[(a.replace('进校','出校'),p[::-1]) for a,p in gate]
    entry,ramp=hall_access()
    west=entry[:2]+sides.west_route()
    east=entry[:2]+sides.east_route()
    result['闻欣堂']=[('走台阶',entry),('走坡道',ramp),('西侧羽网',west),('东侧匹克球',east)]
    result[EAST_GAME]=[('回闻欣堂',east[:0:-1]+entry[2:])]
    result[WEST_GAME]=[('回闻欣堂',west[:0:-1]+entry[2:])]
    result[DORM]=[('到公寓门口',[(-441.8,-5.35),(-451.,-5.35),(-459.,-5.35),(-462.35,-5.35)])]
    result['紫芝苑']=[('走台阶',[(357,-363),(357,-369.75),(357,-372.25),(357,-374.4),(357,-376.85)]),
                     ('走坡道',[(347.8,-363),(347.8,-368.3),(330.8,-368.3),(330.8,-376.8),
                              (347.8,-376.8),(357,-376.85)])]
    result['圆形广场']=[('登上广场',[(74.1,-54.4),(74.46,-74.3),(74.8,-94),(74.85,-116.7)])]
    result['学府大道']=[('走向东门',[(819,-105.1),(800,-101),(760,-103),(749,-117.8),(732,-117.92),(719,-117.8),(714,-105)])]
    result['西区坡道']=[('上坡向西',[(-307.18,-185.83),(-428.79,-189.52),(-504.3,-189.42)])]
    result['闻韶楼西侧球场']=[('走进球场',[(428.,-370.26),(428.,-377.4),(426.85,-381.7),
                                  (426.85,-395.4),(442.5,-395.44),(450.22,-400.4)])]
    trail=terrain5.trail_points()
    split=min(range(len(trail)),key=lambda j:math.dist(terrain5.TRAIL_VIEW,trail[j]))
    trail[split]=terrain5.TRAIL_VIEW
    result['萃英山脚']=[('上山脊',trail[:split+1])]
    high=min(range(len(trail)),key=lambda j:math.dist(VISTA,trail[j]))
    seat=min(range(len(trail)),key=lambda j:math.dist(RIDGE_SEAT,trail[j]))
    trail[high]=VISTA
    trail[seat]=RIDGE_SEAT
    result['山脊步道']=[('去观景台',trail[split:high+1]),('回山脚',trail[:split+1][::-1])]
    result['山腰观景台']=[('上山顶',trail[high:seat+1]),('回山脊',trail[split:high+1][::-1])]
    result['萃英山顶']=[('去观景台',trail[high:seat+1][::-1])]
    return result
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
    for level in [*range(4,30,2),*range(30,270,9)]:
        for line in find_contours(h,level):
            q=shapely.LineString([(X0+7*x,Y1-7*y) for y,x in line]).simplify(2.2)
            if q.length>21:d.line(trace(q.coords),fill='#a9c3a6' if level>=30 else '#b8cbaa',width=2)
    def poly(obj,fill,edge=None,wide=1,offset=(0,0)):
        exterior=trace([(x+offset[0],y+offset[1]) for x,y in obj.exterior.coords])
        d.polygon(exterior,fill=fill,outline=edge,width=wide)
        for hole in obj.interiors:d.polygon(trace(hole.coords),fill='#d8e5c9')
    def read(file):return shapely.from_wkb((W/(file+'.wkb')).read_bytes())
    import ground,sports
    for cx,cy,ww,hh in [(607,180,96,176),(-446,341.5,94,168),
                         (sports.TRACK_X,sports.TRACK_Y,sports.TRACK_W,sports.TRACK_H)]:
        def rect(k):return trace([(cx-ww/2+k,cy+hh/2-k),(cx+ww/2-k,cy-hh/2+k)])
        d.rounded_rectangle(rect(0),radius=ww*S/2,fill='#cb917c',outline='#f5ebe0',width=4)
        d.rounded_rectangle(rect(7),radius=(ww-14)*S/2,fill='#9bc192',outline='#f7dcc6',width=3)
        d.rectangle(rect(19),outline='#ebedcd',width=3)
        d.line(trace([(cx-ww*.31,cy),(cx+ww*.31,cy)]),fill='#ebedcd',width=3)
    # Preserve the painted courts inside holes surrounded by linked paths.
    mask=Image.new('1',im.size);painter=ImageDraw.Draw(mask)
    for g in sorted(shapely.get_parts(read('walks')),key=lambda g:-g.area):
        painter.polygon(trace(g.exterior.coords),fill=1)
        for interior in g.interiors:painter.polygon(trace(interior.coords),fill=0)
    im.paste('#f3f1dc',(0,0,*im.size),mask)
    def court(x,y,w,h,clay,lines):
        def frame(dw,dh):return trace([(x-dw*.5,y+dh*.5),(x+dw*.5,y-dh*.5)])
        d.rectangle(frame(w+1.71,h+2.67),fill='#cf9883')
        d.rectangle(frame(w,h),fill=clay,outline='#fff9e2',width=2)
        d.line(trace([(x-w*.5,y),(x+w*.5,y)]),fill='#fffee8',width=2)
        for yy in lines:
            d.line(trace([(x-w*.5,y+yy),(x+w*.5,y+yy)]),fill='#fffee8',width=1)
    for x in sports.TENNIS_X:court(x,sports.TENNIS_Y,10.97,23.77,'#569a7f',(-6.4,6.4))
    for x,y in ground.WEST_VOLLEY+[sports.SOUTH_NET]:court(x,y,9,18,'#a4baa0',(-3,3))
    for x,y in ground.WEST_BASKET:court(x,y,15,28,'#b18066',(-8.2,8.2))
    for p in sports.EAST_BASKET:court(*p,'#79acbf',(-7.3,7.3))
    for p in sports.SOUTH_BASKET:court(*p,'#8eb195',(-8.2,8.2))
    court(562.8,28.3,32,16,'#a9c0a0',())
    roads=read('roads')
    # Redraw the background below the holes of the joined network.
    void=Image.new('L',im.size,0);mask=ImageDraw.Draw(void)
    for g in shapely.get_parts(roads):
        mask.polygon(trace(g.exterior.coords),fill=255)
        for h in g.interiors:mask.polygon(trace(h.coords),fill=0)
    base=Image.new('RGB',im.size,'#fffdf0')
    im.paste(base,(0,0),void)
    for b in shapely.get_parts(read('buildings')):
        if b.area>33:poly(b,'#acb69f',offset=(2.45,-2.52))
        poly(b,'#cabcaa',edge='#ab9e8f',wide=2)
    for b in shapely.get_parts(read('buildings')):
        if b.area<1400:continue
        m=b.buffer(-2.4)
        for q in shapely.get_parts(m):
            if not q.is_empty and q.area>60:poly(q,'#dacebb')
    # The west net is a single stroke. The eastern gate and non-volley
    # zones come directly from the same dimensions as the 3D objects.
    H=wx._hall()
    for bounds,base in ((sides.WEST,'#bec2ad'),(sides.EAST,'#58acc4')):
        poly(H.plan(shapely.box(*bounds)),base)
    u,v=sides.W_NET
    d.line(trace([H.xy(u-3.12,v),H.xy(u+3.12,v)]),fill='#3d5246',width=3)
    a,b,c,e=sides.FENCE
    d.line(trace([H.xy(x,y) for x,y in [(a,sides.GATE[0]),(a,b),(c,b),(c,e),(a,e),(a,sides.GATE[1])]]),
           fill='#12634b',width=2)
    for u in sides.COLUMNS:
        for v in sides.ROWS:
            half,end=sides.WIDTH*.5,sides.LENGTH*.5
            poly(H.plan(shapely.box(u-half,v-end,u+half,v+end)),'#477899','#f5fbf8',1)
            for k in (-1,1):
                n=v+k*sides.KITCHEN
                d.line(trace([H.xy(u-half,n),H.xy(u+half,n)]),fill='#f5fbf8',width=1)
                d.line(trace([H.xy(u,n),H.xy(u,v+k*end)]),fill='#f5fbf8',width=1)
            d.line(trace([H.xy(u-half-.3,v),H.xy(u+half+.3,v)]),fill='#294959',width=2)
    # Wenshao Hall, far to the southeast, retains its own badminton markings.
    for x,y,a in json.loads((W/'courts.json').read_text()):
        def loc(u,v):return x+math.cos(a)*u-math.sin(a)*v,y+math.cos(a)*v+math.sin(a)*u
        frame=trace([loc(u,v) for u,v in ((-3.05,-6.7),(-3.05,6.7),(3.05,6.7),(3.05,-6.7))])
        d.polygon(frame,fill='#579b87',outline='#fffae4',width=2)
        d.line(trace([loc(-3.5,0),loc(3.5,0)]),fill='#535e61',width=2)
    import teaching
    for name,routes in teaching.access_routes().items():
        for a,b in zip(routes['steps'][1:],routes['steps'][2:]):
            if math.dist(a,b)>1:continue
            x,y=a
            d.line(trace([(x-3.4,y),(x+3.4,y)]),fill='#939684',width=1)
        d.line(trace(routes['ramp']),fill='#9b957e',width=2)
    # The circular island is also an obstacle on the map.
    d.ellipse(trace([(719.35,-93.35),(740.65,-114.65)]),fill='#61955d',outline='#de8970',width=6)
    d.ellipse(trace([(724,-98),(736,-110)]),fill='#d8d4b6',outline='#f7f1d3',width=3)
    kit,inst,col,labels,zone=flora.load()
    for x,y,z,sw,sd,sz,yaw,proto,species in inst:
        if species>8 or x<-1480 or y<Y0 or y>Y1:continue
        u,v=trace([(x,y)])[0]
        radius=max(2,int((.17 if species>5 else .316)*sw*S))
        color='#7eaa88' if species in (6,7) else '#a3be8c' if species in (0,1) else '#94b784'
        d.ellipse([u-radius,v-radius,u+radius,v+radius],fill=color)
    path=terrain5.trail_points()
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
def player_poses(origins):
    """Snap ground-level origins with the same floor, clearance and eye height as the tour."""
    js="""const fs=require('fs');let src=['loader','engine','movement'].map(n=>fs.readFileSync('web/'+n+'.js','utf8')).join('\\n');
    const [inflate,Pack,WalkLayer,Pilot]=require('vm').runInNewContext(src+'\\n[inflate,Pack,WalkLayer,Pilot]',{TextDecoder});
    const layer=new WalkLayer(new Pack(inflate(fs.readFileSync('work/pack/walk.pack'))));
    const pilot=new Pilot(layer,{fov:74,speed:1});
    const a=JSON.parse(fs.readFileSync(0,'utf8')).map(([x,y,z])=>{
      if(!z)[x,y]=layer.safe(x,y,.695,(a,b)=>pilot.flightSafe(a,b,layer.floor(a,b)+1.685));
      return [x,y,layer.floor(x,y)+1.685,layer.radius(x,y),...layer.height(x,y)];});
    console.log(JSON.stringify(a))"""
    return json.loads(sp.check_output(['node','-e',js],input=json.dumps(origins).encode(),cwd=R))

def plan():
    poses=player_poses([a[3] for a in SITES])
    sights=[];out=[]
    walks=approaches()
    for i,((name,alias,p,origin,target,s,note),ground) in enumerate(zip(SITES,poses)):
        a,b,h,radius,roof,air=ground
        x,y,z=origin
        assert abs(x-a)+abs(y-b)<20, (name,origin,ground)
        pose=[round(a,3),round(b,3),round(z or h,3)]
        print(i,name,pose,'free',round(radius,2),'roof',round(roof,1),'ceiling',round(air,1))
        sights.append(dict(name=name,alias=alias,p=p,pose=pose,target=target,fly=bool(z),note=note,
                           walks=[dict(name=t,line=line) for t,line in walks.get(name,[])]))
        out.append('work/places/p%02d.ppm '%i+' '.join(map(str,pose+target+[74,0,s,0]))+'\n')
    (W/'places').mkdir(exist_ok=True)
    (W/'views.txt').write_text(''.join(out))
    guide=dict(bounds=[X0,Y0,X1,Y1],places=sights,gateHeight=round(sights[1]['pose'][2]-1.685,3))
    (W/'guide.json').write_text(json.dumps(guide,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
    if 'map' in sys.argv or len(sys.argv)==1:make_map()
    if 'poses' in sys.argv or len(sys.argv)==1:plan()
