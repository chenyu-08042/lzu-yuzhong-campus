"""Contact sheet and offline viewer for the original renders. No reference photos are used."""
from pathlib import Path
import base64,html,io,json,os,re,sys,subprocess as sp
from PIL import Image,ImageDraw,ImageFont
from tour import ROOT,WORK
SRC=ROOT/'gallery'
PRE=ROOT/'previews'
def font(size):
    override=os.getenv('CAMPUS_FONT')
    try:name=override or sp.check_output(['fc-match','Noto Serif CJK SC:style=Bold','-f','%{file}'],text=True)
    except (FileNotFoundError,sp.CalledProcessError):name=''
    if not name:raise RuntimeError('Set CAMPUS_FONT to a Chinese TTF or OTF file for contact-sheet captions.')
    # Noto CJK TTC files are ordered JP, KR, SC, TC, HK. A standalone Chinese face needs index 0.
    index=2 if Path(name).name.lower().startswith('notoserifcjk') and name.lower().endswith('.ttc') else 0
    return ImageFont.truetype(name,size,index=index)
def plate(records,folder,target,draft=False):
    s=1 if draft else 2
    w,h=464*s,261*s
    pad,gap=32*s,8*s
    top=115*s;extra=36*s
    sheet=Image.new('RGB',(pad*2+w*4+gap*3,top+4*(h+extra)+pad),(246,245,239))
    d=ImageDraw.Draw(sheet)
    ink='#193e34'
    def line(x,y,text,color,f,anchor='lm'):
        d.text((x,y),text,font=f,fill=color,anchor=anchor)
    small=font(14*s);medium=font(21*s);title=font(33*s)
    line(pad,40*s,'萃英山下   /   四季同机位',ink,title)
    line(sheet.width-pad,44*s,'兰州大学榆中校区   ·   三维外景重构','%s'%ink,medium,'rm')
    d.line((pad,71*s,sheet.width-pad,71*s),fill='#c3cdc3',width=s)
    for i,season in enumerate(['春','夏','秋','冬']):
        x=pad+i*(w+gap)
        line(x+w*.5,92*s,['春   /   初花','夏   /   浓荫','秋   /   金叶','冬   /   新雪'][i],
             ['#935967','#325736','#985a20','#45678a'][i],medium,'mm')
        for j in range(4):
            rec=next(r for r in records if r['group']==j and r['season']==season)
            path=folder/(rec['id']+'.ppm' if draft else rec['file'])
            y=top+j*(h+extra)
            with Image.open(path) as im:sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
            if i==0:line(x,y+h+16*s,'0'+str(j+1)+'   '+rec['name'],ink,small)
    line(sheet.width-pad,sheet.height-17*s,'© OpenStreetMap contributors     /     Copernicus DEM     /     Contains modified Copernicus Sentinel data 2026',
         '#5e6d64',font(11*s),'rm')
    sheet.save(target,quality=95,subsampling=0,optimize=True,progressive=True)
    print('Plate',target,sheet.size,flush=True)
def encode(im,side,quality):
    out=io.BytesIO()
    im=im.copy()
    im.thumbnail((side,side),Image.Resampling.LANCZOS)
    im.save(out,'WEBP',quality=quality,method=4)
    return 'data:image/webp;base64,'+base64.b64encode(out.getvalue()).decode('ascii')
def booklet(records,folder,target,draft):
    paper=(SRC/'album.html').read_text(encoding='utf8')
    paper=paper.replace('<!--@ICONS@-->',(ROOT/'web/icons.svg').read_text(encoding='utf8'))
    paper=paper.replace('/*@CSS@*/',(SRC/'album.css').read_text(encoding='utf8'))
    paper=paper.replace('/*@SCRIPT@*/',(SRC/'album.js').read_text(encoding='utf8'))
    credit=(ROOT/'CREDITS.txt').read_text(encoding='utf-8-sig').splitlines()
    lines='\n'.join(credit[3:8])
    links=re.sub(r'https://[^\s]+',lambda m:'<a rel="noopener noreferrer" target="_blank" href="'+m[0]+'">'+m[0]+'</a>',html.escape(lines))
    paper=paper.replace('<!--@CREDIT@-->',links)
    paper=paper.replace('<!--@N@-->',str(len(records))).replace('<!--@S@-->',str(sum(1 for r in records if r['group']>=4)))
    data=[]
    for r in records:
        file=folder/(r['id']+'.ppm' if draft else r['file'])
        with Image.open(file) as im:
            assert im.size==((864,486) if draft else (3840,2160))
            data.append(dict(r,src=encode(im,1920,89),thumb=encode(im,330,85)))
    paper=paper.replace('/*@DATA@*/',json.dumps(data,ensure_ascii=False,separators=(',',':')))
    assert '/*@' not in paper and '<!--@' not in paper
    target.write_text(paper,encoding='utf8')
    print('Viewer',target,round(target.stat().st_size/2**20,2),'MiB',flush=True)
def build(records,draft=False):
    folder=WORK/'draft' if draft else PRE/'4K'
    out=folder if draft else PRE
    plate(records,folder,out/'四季同机位.jpg',draft)
    booklet(records,folder,out/'四季画册.html',draft)
    if not draft:
        (folder/'机位表.csv').write_bytes((WORK/'gallery/cameras.csv').read_bytes())
if __name__=='__main__':
    from gallery import jobs
    build(jobs(),'draft' in sys.argv)
