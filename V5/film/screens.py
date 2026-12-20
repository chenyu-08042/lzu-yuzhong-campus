"""Build small repository illustrations from real browser tests and existing rendered plates."""
from pathlib import Path
from shutil import copyfile
from PIL import Image
import sys
ROOT=Path(__file__).resolve().parents[1]
PREVIEW=ROOT/'previews'
WORK=ROOT/'work'
PREVIEW.mkdir(exist_ok=True)
def copy(name,source):
    path=WORK/source
    with Image.open(path) as im:
        assert im.width>300 and im.height>300
        im.load()
    copyfile(path,PREVIEW/(name+'.jpg'))
    print(name,path.name,im.size)
def plate(name,source,size):
    with Image.open(PREVIEW/source) as im:
        im.thumbnail(size,Image.Resampling.LANCZOS)
        im.save(PREVIEW/(name+'.jpg'),quality=92,optimize=True,subsampling=0,progressive=True)
    print(name,im.size)
def web():
    # player.py full + mobile, views.py, itineraries.py, catalog.py all, raster.py
    for name,path in [('漫游界面','ui/desk-field.jpg'),('手机漫游','ui/touch-start.jpg'),
                    ('沿线步行','routes/desk-start.jpg'),
                    ('校园导览','ui/desk-match-long.jpg'),('三维模型图鉴','inspect/d-asset5.jpg')]:
        copy(name,path)
    with Image.open(WORK/'profile-test'/'walk-25-2.png') as im:
        assert im.width==1930
        im.convert('RGB').save(PREVIEW/'入口剖面.jpg',quality=94,optimize=True,subsampling=0,progressive=True)
    sheet=Image.new('RGB',(3*726,3*411),'#f7f6ef')
    for k,i in enumerate([1,29,26,4,24,25,35,38,39]):
        with Image.open(WORK/'cpu-sweep'/f'place-{i:02d}-0-0.jpg') as im:
            assert im.size==(720,405)
            sheet.paste(im,(3+k%3*726,3+k//3*411))
    sheet.save(PREVIEW/'九处实机检查.jpg',quality=94,optimize=True,subsampling=0,progressive=True)
def survey():
    """One sheet made from the same model-only views used in the launcher."""
    import json
    from PIL import ImageDraw
    from album import font
    rows=json.loads((ROOT/'data/雪后走访.json').read_text(encoding='utf8'))
    shots=[
        (1,'菊园公寓门前'),(2,'隆基大道西段'),(4,'闻欣堂六柱门廊'),
        (6,'西院简易羽网'),(10,'东院匹克球场'),(11,'昆仑堂与广场'),
        (13,'贺兰堂南入口'),(17,'天贺庭院与展翅雕塑'),(19,'天山堂桁架雨棚'),
        (24,'秦岭堂北门'),(26,'安亭大道向西'),(32,'南区连廊砖拱')]
    margin,gap=68,26
    w,h,cap=760,570,84
    start=228
    width=margin*2+w*3+2*gap
    height=start+4*(h+cap)+86
    page=Image.new('RGB',(width,height),'#f6f4ed')
    d=ImageDraw.Draw(page)
    ink='#113c38';ochre='#8e552b';stone='#4f655c'
    face=font(65);name=font(34);small=font(26);tag=font(24)
    def label(x,y,text,f=small,c=stone,a='lm'):
        d.text((x,y),text,font=f,fill=c,anchor=a)
    right=width-margin
    label(margin,54,'兰州大学   /   榆中校区                                     萃英山下     V5',tag,stone)
    label(right,54,'实景机位选录    12   /   32',tag,stone,'rm')
    d.line((margin,94,right,94),'#9daea1',2)
    label(margin,155,'雪后走访',face,ink)
    label(right,156,'从菊园出发，沿隆基大道走到闻欣堂，再经教学区去看安亭大道的砖拱。',small,ink,'rm')
    for i,(seq,caption) in enumerate(shots):
        key='FIELD-%02d'%seq
        assert rows[seq-1]['id']==key
        x=margin+(w+gap)*(i%3)
        y=start+(h+cap)*(i//3)
        with Image.open(WORK/'walk-views/proof'/(key+'.webp')) as view:
            assert view.size==(1152,864)
            page.paste(view.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        label(x,y+h+34,caption,name,ink)
        label(x+w,y+h+34,key,tag,ochre,'rm')
    d.line((margin,height-82,right,height-82),'#9daea1',2)
    label(margin,height-44,'以上均为三维模型渲染。实拍机位按地物估算，匹克球场的片数与方向按底图试排。',tag,stone)
    label(right,height-44,'在漫游中按 C，输入右下角编号即可复看。',tag,ink,'rm')
    page.save(PREVIEW/'雪后走访.jpg',quality=92,optimize=True,subsampling=0,progressive=True)
    print('雪后走访',page.size)
def cinema():
    copy('影片漫游界面','cinema-test-final/desk-chapters.jpg')
def gallery():
    plate('四季同机位-速览','四季同机位.jpg',(2032,2000))
def compare():
    plate('东门版本对照','同机位对照图/01-东门与花坛.jpg',(1560,2140))
if __name__=='__main__':
    tasks={cmd.__name__:cmd for cmd in [web,compare,gallery,cinema,survey]}
    for name in sys.argv[1:] or tasks:tasks[name]()
