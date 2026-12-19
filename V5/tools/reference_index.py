"""Build an offline, private video field book from the user's *local* videos.

Example:
 python tools/video_reference.py /directory/*099746.mp4 ... --out work/references
 python tools/reference_index.py work/references --out work/review.html
The output includes frames from the input videos and must be kept private.
No screenshots, video data or cached downloads are distributed with the source.
"""
from pathlib import Path
import io, argparse, json, re, base64
from PIL import Image

R=Path(__file__).resolve().parents[1]
def encode(blob,mime='image/webp'):
    return 'data:'+mime+';base64,'+base64.b64encode(blob).decode()

def webp(path,width=None):
    with Image.open(path) as im:
        if width:im.thumbnail((width,width//16*9),Image.Resampling.LANCZOS)
        fp=io.BytesIO()
        im.save(fp,'WEBP',quality=93 if not width else 78,method=4)
        return encode(fp.getvalue())

def read(txt,src,match):
    group=None;n=0
    for row in txt.splitlines():
        if test:=re.match(r'## (\d{6}) · (.*)',row):
            group,subhead=test.groups();n=0
            shots=json.loads((src/group/'shots.json').read_text(encoding='utf8'))
        if not group or not re.match(r'^\| [0-9]+\.[0-9]+–',row):continue
        duration,t,title,desc,points=[v.strip() for v in row.strip('|').split('|')]
        name=title.split(' · ')[-1]
        take=shots[n]
        id=f'{group}-{n:02d}'
        assert abs(take['time']-float(t))<.002,id
        pts=[]
        for label,x,y in re.findall(r'([^()，,]+?)\s*\(([-\d.]+),\s*([-\d.]+)\)',points.replace('−','-')):
            pts.append([label.strip(),float(x),float(y)])
        if '彩绘墙' in title:pts=[['闻韶楼西墙',478.2,-404.],['53 号牌（推定）',493.,-452.55]]
        use='城关' not in title and not points.startswith('排除')
        assert use==bool(pts),id
        reg=take['registered']
        data=dict(id=id,code=group,group=subhead,t=t,duration=duration,name=name,
                  use=use,desc=desc,points=points,pins=pts,frame=take['frame'],
                  count=len(reg),err=round(max([e['residual_px'] for e in reg] or [0]),3))
        for mode in ('raw','clean'):
            path=src/group/f'{mode}-{n:02d}.png'
            data[mode]=webp(path)
        data['thumb']=webp(path,224)
        if match and use and (match/f'{id}.jpg').exists():
            data['match']=webp(match/f'{id}.jpg')
        n+=1
        yield data

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('frames',type=Path)
    p.add_argument('--out',type=Path,default=R/'work/review.html')
    p.add_argument('--match',type=Path)
    args=p.parse_args()
    data=list(read((R/'视频辨位.md').read_text(encoding='utf8'),args.frames,args.match))
    assert len(set(e['id'] for e in data))==len(data)
    if args.match:
        from reproject import calculate
        poses=calculate()
        for row in data:
            if not row['use']:continue
            assert 'match' in row and row['id'] in poses,row['id']
            info=poses[row['id']]
            row['pose']=info['params']
            row['camera']=list(poses).index(row['id'])+56
            row['checks']=sorted(info['checks'],key=lambda v:-v[-1])
            row['median'],row['p90']=info['median'],info['p90']
        assert set(poses)=={r['id'] for r in data if r['use']}
    bounds=json.loads((R/'work/guide.json').read_text(encoding='utf8'))['bounds']
    html=(R/'tools/fieldbook.html').read_text(encoding='utf8')
    html=html.replace('@@MAP@@',encode((R/'work/pack/guide.webp').read_bytes()))
    html=html.replace('@@BOUNDS@@',json.dumps(bounds))
    text=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    html=html.replace('@@DATA@@',text)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(html,encoding='utf8')
    print(len(data),'shots;',sum(e['use'] for e in data),'used;',sum('match' in e for e in data),'matches;',
          sum(e['count'] for e in data),'registered neighbours;',args.out.stat().st_size,'bytes')
if __name__=='__main__':main()
