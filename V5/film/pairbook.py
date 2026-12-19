"""Generate a single-file comparison viewer and hi-res side-by-side reference sheets.
From V5, use python film/compare.py --index after rendering the source JPEGs.
"""
from pathlib import Path
import sys,json,re,html
from PIL import Image,ImageDraw
from album import encode,font
ROOT=Path(__file__).resolve().parents[1]
def season(t):
    base=int(t)%4
    prefix=['夏','秋','冬','春']
    d=t-int(t)
    if d<.15:return prefix[base]+'季'
    if d<.5:return '暮'+prefix[base]
    if d<.85:return '初'+prefix[(base+1)%4]
    return prefix[(base+1)%4]+'季'
CHAPTERS=[
('东门与花坛',1,4),('从东门望向至公楼',5,6),
('闻欣堂与羽毛球场试排',7,10),('将军院与闻韶楼的场地',11,12),
('天山堂',13,15),('秦岭堂',16,18),('贺兰堂与庭院',19,21),
('台阶与道路',22,25),('山脚与全校地形',26,27),
('南区与昆仑堂',28,31),('校外街道与远景',32,36),
]
def sheets(rows,folder,out,draft):
    assert len(rows)==sum(1+b-a for name,a,b in CHAPTERS)
    out.mkdir(exist_ok=True,parents=True)
    # 16:9 in both columns. Fixed crop, identical local coordinates, no reframing.
    scale=1 if draft else 3
    s=lambda x:int(round(scale*x))
    ink,quiet,accent='#143c37','#48645e','#955527'
    pad=s(21);gap=s(5);width=s(432);height=s(243);extra=s(44)
    title=font(s(18));tag=font(s(9));body=font(s(10));strong=font(s(12))
    head=s(80)
    for i,(name,first,last) in enumerate(CHAPTERS,1):
        sheet=Image.new('RGB',(pad*2+width*2+gap,head+(height+extra)*(1+last-first)+s(30)),'#f7f6ef')
        pen=ImageDraw.Draw(sheet)
        def text(x,y,content,face=body,color=ink,anchor='lm'):
            pen.text((x,y),content,font=face,fill=color,anchor=anchor)
        right=sheet.width-pad
        text(pad,s(17),'萃英山下     /     兰州大学榆中校区    ·    三维模型同机位对照',tag,quiet)
        text(right,s(17),f'{i:02d}     /     {len(CHAPTERS):02d}',tag,quiet,'rm')
        text(pad,s(39),name,title)
        text(right,s(41),'两版共用相机、季节和光照     ·     地面高度按各版模型计算',body,quiet,'rm')
        pen.line([pad,s(55),right,s(55)],fill='#b3c2b9',width=s(.6))
        for n,k in enumerate(('V4','V5')):
            text(pad+n*(width+gap),s(67),k+'   /   '+['四季版','校景更新'][n],strong,accent if n else quiet)
        for j,x in enumerate(rows[first-1:last]):
            y=head+j*(height+extra)
            for n,k in enumerate(('V4','V5')):
                with Image.open(folder/x[k]) as im:
                    sheet.paste(im.resize((width,height),Image.Resampling.LANCZOS),(pad+n*(width+gap),y))
            q=y+height+s(12)
            text(pad,q,x['id']+'    '+x['subject'],strong)
            text(right,q,x['sub']+'    /    '+season(x['pose'][8])+'    /    '+str(x['pose'][6])+'°',body,quiet,'rm')
            assert pen.textlength(x['caption'],font=body)<=right-pad
            text(pad,q+s(16),x['caption'],body,quiet)
        pen.line([pad,sheet.height-s(26),right,sheet.height-s(26)],fill='#b3c2b9',width=s(.6))
        text(pad,sheet.height-s(13),'三维效果图   ·   地形和部分外观为推定',tag,quiet)
        text(right,sheet.height-s(13),'© OpenStreetMap contributors    /    Copernicus DEM    /    Contains modified Copernicus Sentinel data 2026',tag,quiet,'rm')
        sheet.save(out/(f'{i:02d}-'+name+'.jpg'),quality=95,progressive=True,subsampling=0,optimize=True)

def build(rows,folder,draft=False):
    out=folder.parent
    info=[]
    for row in rows:
        d={k:v for k,v in row.items() if k not in ('V4','V5')}
        d['season']=season(row['pose'][8])
        for k in ('V4','V5'):
            with Image.open(folder/row[k]) as im:
                if not draft:assert im.size==(1920,1080),row
                d[k]=encode(im,1920,91)
                if k=='V5':d['thumb']=encode(im,224,83)
        info.append(d)
    path=ROOT/'gallery'
    string=lambda name:(path/name).read_text(encoding='utf8')
    credits='\n'.join((ROOT/'CREDITS.txt').read_text(encoding='utf-8-sig').splitlines()[3:8])
    links=re.sub(r'https://[^\s]+',lambda m:'<a rel="noopener noreferrer" target="_blank" href="'+m[0]+'">'+m[0]+'</a>',html.escape(credits))
    page=string('changes.html').replace('<!--@ICONS@-->',(ROOT/'web/icons.svg').read_text(encoding='utf8')).replace('/*@CSS@*/',string('changes.css')).replace('<!--@CREDIT@-->',links)
    page=page.replace('/*@SCRIPT@*/',string('changes.js')).replace('/*@DATA@*/',json.dumps(info,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    assert '/*@' not in page and '<!--@' not in page
    file=out/'V4与V5同机位.html'
    file.write_text(page,encoding='utf8')
    print('Published',file,round(file.stat().st_size/2**20,2),'MiB',flush=True)
    sheets(rows,folder,out/'同机位对照图',draft)
    print('Reference sheets',len(CHAPTERS),'total',len(rows),'pairs',flush=True)

if __name__=='__main__':
    from compare import jobs,OUT,WORK
    draft='draft' in sys.argv
    build(jobs(),(WORK/'change-draft'/'V4-V5' if draft else OUT),draft)
