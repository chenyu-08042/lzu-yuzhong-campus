"""Render an overview from the camera track, the shipped minimap and 12 actual video frames.
Run after publishing the web and film targets. Use 'proof' to preview the sheet from the 540p copy.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageColor
import sys,os,math,subprocess as sp,json
import numpy as np
from tour import WORK,ROOT,DURATION,FPS
from album import font
from produce import MASTER
FOLDER=WORK/'flightbook'
FOLDER.mkdir(exist_ok=True)
HIGHLIGHTS=[
 (1.5,'东门'),(9.,'「坚守·奋斗」群雕'),(21.,'至公楼钟塔'),(28.5,'中心草坪'),
 (34.5,'天山堂'),(46.5,'南区连廊'),(58.5,'兰州大学博物馆'),(69.,'安亭大道'),
 (75.,'林荫道初雪'),(85.5,'昆仑堂'),(94.5,'雪映萃英山'),(114.,'回望校园')]
ink='#163e34';pale='#f7f6f0';grey='#546c61';wire='#c6d2c8'
colours=['#196647','#aa5211','#22588b','#a24669']
def image_at(source,t):
    """Fast seek then decode to a 1/30-second sample that also exists at 60 Hz."""
    args=['ffmpeg','-v','error','-nostdin','-xerror','-threads','2','-ss',str(t),'-i',str(source),'-map','0:v:0',
          '-frames:v','1','-vf','scale=608:342:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-threads','1','-']
    raw=sp.check_output(args)
    assert len(raw)==608*342*3
    return Image.frombytes('RGB',(608,342),raw)
def colour(day):
    floor=int(day);leg=day-floor
    a,b=(ImageColor.getrgb(colours[k]) for k in (floor,(floor+1)%4))
    return tuple(round((1.-leg)*m+leg*n) for m,n in zip(a,b))
def legend_label(d,origin,text,font,ink,back='#f7f6f0'):
    d.text(origin,text,font=font,fill=ink,anchor='mm',stroke_fill=back,stroke_width=4)
def page(mode):
    if mode=='master':
        file=MASTER;out=ROOT/'previews/穿越航线.jpg';note='1440p60 正片截帧'
    elif mode=='proof':
        file=ROOT/'previews/四季航线-样片.mp4';out=FOLDER/'proof.jpg';note='540p30 样片截帧'
    elif mode=='draft':
        file=None;out=FOLDER/'draft.jpg';note='排练机位'
    else:raise ValueError(mode)
    data=np.load(WORK/'flight.npy')
    assert data.shape==(7022,8)
    guide=json.loads((WORK/'guide.json').read_text())
    hleft,hlow,hright,hhigh=guide['bounds']
    left,right,bottom,top=-488,842,-440,168
    pad=52;gap=16
    w,h=608,342
    mw=4*w+3*gap
    scale=mw/(right-left);mh=round(scale*(top-bottom))
    chart=298;titleh=144;row=h+61
    art=Image.new('RGB',(pad*2+mw,titleh+mh+chart+row*3+108),pale)
    d=ImageDraw.Draw(art)
    f0,f1,f2,f3,f4=map(font,[54,32,26,23,19])
    xend=art.width-pad
    def text(x,y,z,f=f2,c=ink,anchor='lm'):
        d.text((x,y),z,font=f,fill=c,anchor=anchor)
    text(pad,58,'萃英山下   /   穿越航线',f0)
    text(pad,112,'兰州大学榆中校区    ·    校园中轴与南区    /    '+note,f2,grey)
    text(xend,56,'01′57″    ·    2.73 km    ·    一镜到底',f1,ink,'rm')
    for i,label in enumerate(['盛夏','金秋','初雪','春回']):
        a=xend-(4-i)*123+18
        d.line((a,111,a+32,111),fill=colours[i],width=7)
        text(a+41,111,label,f2,colours[i])
    with Image.open(WORK/'pack/guide.webp') as plan:
        rx=plan.width/(hright-hleft);ry=plan.height/(hhigh-hlow)
        bbox=((left-hleft)*rx,(hhigh-top)*ry,(right-hleft)*rx,(hhigh-bottom)*ry)
        art.paste(plan.convert('RGB').resize((mw,mh),Image.Resampling.LANCZOS,box=bbox),(pad,titleh))
    def xy(x,y):
        return (round(pad+scale*(x-left)),round(titleh+scale*(top-y)))
    pts=[xy(x,y) for x,y in data[:,:2]]
    # Make the moving camera position distinct from the building it looks towards.
    path=pts[::4]+[pts[-1]]
    d.line(path,fill=pale,width=18,joint='curve')
    def ribbon(line):
        for i in range(0,len(line)-1,4):
            j=min(i+4,len(line)-1)
            d.line((line[i],line[j]),fill=colour(data[i,7]),width=9)
    ribbon(pts)
    for t in [4.5,13.5,24,31.9,38.6,43.1,51.4,56.3,63.7,70.8,79.7,83.4,88.5,100,108.7]:
        i=round(t*FPS)
        a=np.array(pts[i-9]);b=np.array(pts[i+9]);u=b-a;u=u/np.linalg.norm(u)
        n=np.array([-u[1],u[0]]);m=np.array(pts[i])
        triangle=[m+13*u,m-11*u+11*n,m-11*u-11*n]
        d.polygon([tuple(q) for q in triangle],fill=colour(data[i,7]),outline=pale,width=2)
    for a,b,name in [(-367,110,'玉树苑'),(-126,91,'闻欣堂'),(134,120,'将军院'),(303,109,'体育馆'),
                        (611,119,'东区田径场'),(-159,-113,'昆仑堂'),(-229,-235,'博物馆'),
                        (-369,-303,'南区公寓'),(149,-11,'天山堂'),(119,-253,'南区连廊'),(353,-387,'紫芝苑'),
                        (382,-46,'至公楼'),(599,-64,'群雕'),(713,-63,'东门'),(-54,-211,'安亭大道'),
                        (230,-151,'中心草坪')]:
        legend_label(d,xy(a,b),name,f3,ink)
    x,y=xy(-388,-105)
    d.line((x-52,y,x+35,y),fill=ink,width=4)
    d.polygon([(x-58,y),(x-35,y+10),(x-35,y-10)],fill=ink)
    text(x-55,y-33,'萃英山方向',f2)
    x,y=xend-62,titleh+74
    d.polygon([(x,y-10),(x+16,y+41),(x,y+32),(x-16,y+41)],fill=ink)
    text(x,y-29,'北',f3,ink,'mm')
    x,y=pad+44,titleh+mh-44
    d.line((x,y-10,x,y,x+100*scale,y,x+100*scale,y-10),fill=ink,width=4)
    text(x+50*scale,y-24,'100 m',f3,ink,'mm')
    text(xend-30,y-3,'数字表示镜头位置    /    北向朝上    /    仅供三维漫游',f3,ink,'rm')
    for j,(t,_) in enumerate(HIGHLIGHTS):
        i=round(t*FPS)
        x,y=pts[i];r=23
        d.ellipse((x-r,y-r,x+r,y+r),fill=colours[round(float(data[i,7]))],outline='#fff',width=3)
        text(x,y-1,f'{j+1:02d}',f3,'#fff','mm')
    # This is elevation in the model reference frame, not altitude above the real terrain.
    cy=titleh+mh
    text(pad,cy+42,'镜头高度',f1)
    text(pad+156,cy+44,'模型局部高程，单位米',f3,grey)
    text(xend,cy+44,'时间沿横轴从左到右推进',f3,grey,'rm')
    cstart=pad+62;end=xend-8
    def at(t):return cstart+(end-cstart)*t/DURATION
    def level(z):return cy+236-z*.732
    for z in (0,100,200):
        y=level(z)
        text(cstart-13,y,str(z),f3,grey,'rm')
        d.line((cstart,y,end,y),fill=wire,width=2)
    for t in [0,15,30,45,60,75,90,105,117]:
        x=at(t)
        text(x,cy+260,f'{t//60:02d}′{t%60:02d}″',f4,grey,'mm' if t!=117 else 'rm')
    profile=[(at(i/FPS),level(z)) for i,z in enumerate(data[:,2])]
    ribbon(profile)
    for j,(t,_) in enumerate(HIGHLIGHTS):
        i=round(t*FPS);x,y=profile[i]
        d.ellipse((x-7,y-7,x+7,y+7),fill=colour(data[i,7]),outline=pale,width=2)
    for j,(t,name) in enumerate(HIGHLIGHTS):
        i=round(FPS*t)
        if file:pic=image_at(file,t)
        else:
            with Image.open(WORK/'rehearsal'/('%04d.ppm'%i)) as p:pic=p.resize((w,h),Image.Resampling.LANCZOS)
        x=pad+(j%4)*(w+gap);y=cy+chart+(j//4)*row
        art.paste(pic,(x,y))
        c=colours[round(float(data[i,7]))]
        text(x,y+h+26,f'{j+1:02d}',f2,c)
        text(x+50,y+h+26,name,f2,ink)
        text(x+w,y+h+26,('%02d′%04.1f″'%(int(t//60),t%60)),f3,grey,'rm')
    y=cy+chart+3*row+7
    d.line((pad,y,xend,y),fill=wire,width=2)
    text(pad,y+31,'上图显示镜头所在位置，镜头朝向会随转弯与后退改变。图中航线只用于动画，不可作为现实飞行或导航依据。',f3,ink)
    text(pad,y+70,'© OpenStreetMap contributors  /  ODbL 1.0      ·      Copernicus DEM      ·      Contains modified Copernicus Sentinel data 2026',f4,grey)
    text(xend,y+70,'V4   /   榆中校区外景重构',f4,grey,'rm')
    art.save(out,quality=95,optimize=True,progressive=True,subsampling=0)
    print(out,art.size,flush=True)
if __name__=='__main__':page(sys.argv[1] if len(sys.argv)>1 else 'master')
