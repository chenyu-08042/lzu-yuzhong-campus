"""Fit check for the model. No footage is needed to render these views."""
from pathlib import Path
from math import atan2, degrees, hypot, isfinite
import argparse, subprocess, re
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
POSES=ROOT/'film/reference_angles.txt'

def records():
    ids={}
    for row in POSES.read_text(encoding='utf8').splitlines():
        if not row.strip() or row.startswith('#'):continue
        key,*vals=row.split()
        assert re.fullmatch(r'\d{6}-\d\d',key) and key not in ids
        v=[float(n) for n in vals]
        assert len(v)==10 and all(map(isfinite,v)),key
        x,y,z,a,b,c,angle,roll,phase,t=v
        assert 3<angle<120 and abs(roll)<90 and 0<=phase<=4 and hypot(a-x,b-y)>.1
        ids[key]=dict(take=key,p=v[:3],target=v[3:6],fov=angle,roll=roll,phase=phase,
                      bearing=degrees(atan2(a-x,b-y))%360,down=degrees(atan2(z-c,hypot(a-x,b-y))),params=v)
    group=None
    for line in (ROOT/'视频辨位.md').read_text(encoding='utf8').splitlines():
        if m:=re.match(r'## (\d{6}) · ',line):
            group=m[1];n=0
        if not group or not re.match(r'^\| [0-9]+\.[0-9]+–',line):continue
        duration,t,title,desc,points=[v.strip() for v in line.strip('|').split('|')]
        key=f'{group}-{n:02d}';n+=1
        if '城关' in title or points.startswith('排除'):
            assert key not in ids
            continue
        ids[key].update(name=title.split(' · ')[-1],seconds=float(t))
    assert all('name' in d for d in ids.values())
    return list(ids.values())

def web_cards(folder):
    # Only tiny model renders go in the viewer, never the private input video.
    import io,json,base64
    from PIL import Image
    cards={}
    for item in records():
        key=item['take']
        with Image.open(folder/(key+'.jpg')) as im:
            im.thumbnail((224,126),Image.Resampling.LANCZOS)
            fp=io.BytesIO()
            im.save(fp,'WEBP',quality=80,method=5)
            cards[key]=base64.b64encode(fp.getvalue()).decode('ascii')
    (ROOT/'web/view_cards.json').write_text(json.dumps(cards,indent=1)+'\n',encoding='ascii')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--spp',type=int,default=8)
    parser.add_argument('--threads',type=int,default=3)
    parser.add_argument('--out',type=Path,default=WORK/'reference')
    parser.add_argument('--keep',action='store_true',help='keep lossless PPMs')
    parser.add_argument('--cards',action='store_true',help='refresh web thumbnails from the existing model JPGs only')
    parser.add_argument('keys',nargs='*')
    args=parser.parse_args()
    assert args.width%16==0 and args.width>=320 and args.spp>=1 and args.threads>=1
    dest=args.out.resolve();dest.mkdir(parents=True,exist_ok=True)
    if args.cards:return web_cards(dest)
    data={d['take']:d for d in records()}
    selected=args.keys or list(data)
    # A native camera manifest takes whitespace-delimited paths. Run inside dest.
    tasks=dest/'renders.txt'
    tasks.write_text(''.join(k+'.ppm '+' '.join(map(str,data[k]['params']))+'\n' for k in selected))
    subprocess.run([str(WORK/'render'),str(WORK/'world.bin'),str(args.width),str(args.width*9//16),
                    str(args.spp),'renders.txt','3',str(args.threads)],check=True,cwd=dest)
    from PIL import Image
    for k in selected:
        ppm=dest/(k+'.ppm')
        with Image.open(ppm) as im:
            assert im.size==(args.width,args.width*9//16)
            im.save(dest/(k+'.jpg'),quality=97,subsampling=0,optimize=True)
        if not args.keep:ppm.unlink()
    print(len(selected),'observation views',dest)
if __name__=='__main__':main()
