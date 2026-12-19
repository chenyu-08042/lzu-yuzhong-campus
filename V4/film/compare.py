"""Visual regression plate. Render original V3 and current V4 geometry using the same lens and daylight.
The original V3 surface indices 0 to 9 are shared with the new renderer. No reference images are used.
"""
from pathlib import Path
import os,sys,struct,json,subprocess as sp,shutil,csv
import numpy as np
from PIL import Image,ImageDraw
from album import font
from tour import ROOT,WORK
LEGACY=ROOT.parent/'Yuzhong-Campus-3D'/'model'
D=WORK/'comparison'
# The renderer takes world-space eye, target, horizontal FOV, roll, season and time.
SHOTS=[
 ('「坚守·奋斗」',(626.6,-104.78,10.82,611,-105.7,11.36,59),'台座层次、八个人物、铜材质与铭牌'),
 ('至公楼',(449,-115.6,31,370,-111,35,76),'钟盘、拱窗、塔顶与窗框'),
 ('昆仑堂',(-85,-121.52,17.1,-116,-120,24,90),'柱廊、入口石材、台阶、护栏和车架'),
 ('天山堂',(147,-67,13.27,152,-41,19.65,83),'窗带分格、雨棚、入口与设备'),
 ('博物馆',(-121,-303,44,-197,-232,28.7,66),'转角、玻璃幕墙与前场园林'),
 ('嘉禾苑',(-194,137.1,14.3,-166.3,171,22,80),'砖墙、玻璃折梯、入口窗格与楼名'),
 ('南区连廊',(76,-234,15.73,74,-302,19.42,72),'廊桥、两侧窗带与庭院'),
 ('西区田径场',(-341,265,28,-480,340,25,68),'看台、张拉膜顶和运动地面'),
 ('体育馆',(249,76,10.4,270,106,11.8,72),'入口外场、停车位与校车'),
 ('东草坪',(478,-108,13.9,388,-111,28.8,66),'灌木、花带、草丛与树冠层次'),
 ('安亭大道',(35.16,-179.3,16,-103,-179,14,74),'行道树、垂柳、路缘、树干和座椅'),
 ('萃英山',(-322,-155,134,-1115,10,97,59),'坡面沟壑、林带、字林和步道'),
]
def legacy():
    original=LEGACY/'out/campus.npz'
    if not original.exists():
        # No files are written into V3. This fallback only runs with a reduced source bundle.
        copy=D/'legacy'
        shutil.copytree(LEGACY/'src',copy/'src',dirs_exist_ok=True)
        shutil.copy2(LEGACY/'CREDITS.txt',copy/'CREDITS.txt')
        (copy/'out').mkdir(exist_ok=True)
        sp.run([sys.executable,str(copy/'src/assembly.py')],check=True,cwd=copy)
        original=copy/'out/campus.npz'
    with np.load(original) as f, (D/'legacy.bin').open('wb') as fp:
        v,t,c,m=(f[k] for k in ['vertices','faces','colors','materials'])
        assert m.min()==0 and m.max()==9
        fp.write(struct.pack('<IIIIII',0x49525934,0,0,1,len(v),len(t)))
        v.astype('<f4').tofile(fp);t.astype('<u4').tofile(fp);np.c_[c,m].astype('u1').tofile(fp)
        fp.write(bytes([255,255]))
        print('Original',original,len(t),'triangles',flush=True)
def run():
    D.mkdir(exist_ok=True,parents=True)
    legacy()
    settings=[1360,765,8] if 'draft' not in sys.argv else [688,387,2]
    requested=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--shots=')),None)
    selected=set(int(x)-1 for x in requested.split(',')) if requested else set(range(len(SHOTS)))
    assert selected and min(selected)>=0 and max(selected)<len(SHOTS)
    for label,file in [('V3',D/'legacy.bin'),('V4',WORK/'world.bin')]:
        pose=D/(label+'.txt')
        with pose.open('w') as f:
            for i,(name,p,caption) in enumerate(SHOTS):
                if i not in selected:continue
                print(f'work/comparison/{label}-{i:02}.ppm',*p,0,0,3,file=f)
        sp.run(['work/render',str(file),*map(str,settings),str(pose),'3',os.getenv('GALLERY_THREADS','2')],cwd=ROOT,check=True)
def plate():
    dest=ROOT/'previews'
    dest.mkdir(exist_ok=True)
    for j,(name,positions) in enumerate([('建筑与雕塑',[0,1,2,3,4,5]),('园林与场地',[6,7,8,9,10,11])]):
        w=1120;h=w*9//16;pad=42;gap=16
        y=178
        paper=Image.new('RGB',(w*2+gap+pad*2,y+(h+71)*len(positions)+90),'#f6f5ef')
        d=ImageDraw.Draw(paper)
        main,sub,small,foot=font(43),font(29),font(24),font(18)
        ink='#193e34';gray='#536c62'
        d.text((pad,56),'榆中校区    /    '+name,font=main,fill=ink,anchor='lm')
        d.text((paper.width-pad,59),'同机位对照     '+str(j+1)+'  /  2',font=sub,fill=gray,anchor='rm')
        d.line((pad,100,paper.width-pad,100),fill='#c3cdc3',width=2)
        for a,label in enumerate(['V3   原工程网格','V4   四季外景网格']):
            d.text((pad+a*(w+gap)+w//2,137),label,font=sub,fill=ink,anchor='mm')
        for idx in positions:
            title,_,caption=SHOTS[idx]
            for a,version in enumerate(['V3','V4']):
                with Image.open(D/f'{version}-{idx:02}.ppm') as picture:
                    assert picture.size==(1360,765)
                    paper.paste(picture.resize((w,h),Image.Resampling.LANCZOS),(pad+a*(w+gap),y))
            d.text((pad,y+h+29),str(idx+1).zfill(2)+'     '+title+'      /      '+caption,font=small,fill=ink,anchor='lm')
            y+=h+71
        d.line((pad,y,paper.width-pad,y),fill='#c3cdc3',width=2)
        d.text((pad,y+25),'使用同一渲染器、相机、水平视角和夏季日光。V3 沿用原网格配色。V4 使用夏季植被。画面均为虚拟三维外景。',font=foot,fill=gray,anchor='lm')
        d.text((pad,y+58),'© OpenStreetMap contributors    /    Copernicus DEM    /    Contains modified Copernicus Sentinel data 2026',font=foot,fill=gray,anchor='lm')
        path=dest/(name+'-版本对照.jpg')
        paper.save(path,quality=94,subsampling=0,optimize=True,progressive=True)
        print(path,paper.size,flush=True)
if __name__=='__main__':
    if 'plate' not in sys.argv:run()
    if 'draft' not in sys.argv:plate()
