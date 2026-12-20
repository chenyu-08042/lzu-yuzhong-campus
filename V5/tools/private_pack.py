"""Bundle only the shots listed in 视频辨位.md, without copying raw footage to a public build.
Usage: python tools/private_pack.py work/references ~/实景核对.zip
The optional --match directory must contain the results of film/observations.py (JPG or --keep PPM).
"""
from pathlib import Path
from PIL import Image
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import csv,io,hashlib,json,argparse,re
from reproject import calculate,ROOT
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('frames',type=Path)
    ap.add_argument('zip_file',type=Path)
    ap.add_argument('--match',type=Path,default=ROOT/'work/reference')
    args=ap.parse_args()
    target=args.zip_file.resolve()
    if ROOT.parent in target.parents:ap.error('Contains source images. Use a private destination outside the repository.')
    target.parent.mkdir(exist_ok=True,parents=True)
    o=calculate()
    poses=list(o)
    digest={}
    manifest=io.StringIO()
    w=csv.writer(manifest,lineterminator='\n')
    w.writerow(['镜号','归属','画面','起止秒','取样秒','帧号_从0计','配准邻帧数','识别依据','主体定位_EN_m',
                'V5固定机位','镜头东向_m','镜头北向_m','镜头高程_m','方位_deg','下俯_deg','水平视角_deg','横滚_deg','季相','对应点','中位差_px','P90_px'])
    codes=set()
    tmp=target.with_suffix('.building')
    with ZipFile(tmp,'w') as archive:
        def add(file,content):
            if isinstance(content,Path):content=content.read_bytes()
            if isinstance(content,str):content=content.encode('utf8')
            if file.lower().endswith('.png'):
                with Image.open(io.BytesIO(content)) as im:
                    assert im.size==(1280,720),file
                    im.verify()
            digest[file]=hashlib.sha256(content).hexdigest()
            archive.writestr('实景核对/'+file,content,compress_type=ZIP_STORED if file.endswith(('.png','.jpg')) else ZIP_DEFLATED)
        key=None
        for s in (ROOT/'视频辨位.md').read_text(encoding='utf8').splitlines():
            if m:=re.match(r'^## (\d{6}) · ',s):
                key=m[1];d=args.frames/key;n=0
                meta=json.loads((d/'shots.json').read_text(encoding='utf8'))
                continue
            if not key or not re.match(r'^\| [0-9]+\.[0-9]+–',s):continue
            duration,sec,title,desc,pts=[s.strip() for s in s.strip('|').split('|')]
            code=key+'-%02d'%n
            raw=meta[n]
            assert code not in codes and abs(raw['time']-float(sec))<.002
            codes.add(code)
            use=code in o
            group='榆中' if use else '城关·排除'
            assert ('城关' not in title)==use
            info=[code,group,title.split(' · ')[-1],duration,sec,raw['frame'],len(raw['registered']),desc,pts]
            sub=group+'/'+code+'/'
            for a,b in [('raw','01-原帧'),('clean','02-增强')]:
                add(sub+b+'.png',d/(a+'-%02d.png'%n))
            add(sub+'配准记录.json',json.dumps(raw,indent=2))
            if use:
                obs=o[code]
                info.extend([poses.index(code)+56,*obs['p'],round(obs['bearing'],4), round(obs['down'],4),obs['fov'],
                             obs['roll'],obs['phase'],obs['count'],obs['median'],obs['p90']])
                source=args.match/(code+'.ppm')
                if source.is_file():
                    fp=io.BytesIO()
                    with Image.open(source) as im:im.save(fp,'PNG',compress_level=2)
                    add(sub+'03-V5近似机位.png',fp.getvalue())
                else:
                    source=args.match/(code+'.jpg')
                    with Image.open(source) as im:
                        assert im.size==(1280,720)
                        im.verify()
                    add(sub+'03-V5近似机位.jpg',source)
            else:info.extend(['']*12)
            assert len(info)==21
            w.writerow(info)
            n+=1
        add('镜头和位置.csv','\ufeff'+manifest.getvalue())
        for file in ('控制点.csv','重投影.csv'):add('对位/'+file,ROOT/'data/对位'/file)
        add('机位.txt',ROOT/'film/reference_angles.txt')
        add('说明.txt','''实景核对 ｜ 萃英山下 V5

34 段实景取样。视频文件尾号后接镜号，从 00 起算。片内时间取自解码帧的时间戳。
25 段榆中校区画面各有原帧、邻帧增强图和 V5 近似机位图。9 段城关校区只保留两张实景图。
原帧和增强图为 PNG，模型图按生成时的格式保存为 JPEG 或 PNG。图片按源画幅 1280 × 720 保存。原帧指视频解码后无损保存的 RGB 画面。增强保留水印，不生成新细节。
配准记录中的残差是相邻视频帧间几何配准的误差。对位表的偏差是实景与模型重投影之差，两者不可混用。
镜头和位置.csv 中 U 为模型相对高程。方位角从正北顺时针算。下俯为正。对应点表按原图像素，左上角为原点。
机位的角度和位置供复现模型视角，无法用于实地测绘或确定航线。
资料按文件尾号标识。发布日期与实拍日无法由文件名推断。未处理尾号 056931 的文件。
本包含用户提供的影像帧，仅供个人学习和建模核对，未包含在模型及公开版本中。
''')
        add('SHA256SUMS.txt',''.join(f'{h}  {k}\n' for k,h in sorted(digest.items())))
    assert len(codes)==34 and len(o)==25
    with ZipFile(tmp) as z:
        assert sum(s.endswith(('/01-原帧.png','/02-增强.png')) for s in z.namelist())==68
        assert sum(s.endswith(('/03-V5近似机位.png','/03-V5近似机位.jpg')) for s in z.namelist())==25
        for k,h in digest.items():assert hashlib.sha256(z.read('实景核对/'+k)).hexdigest()==h
    tmp.replace(target)
    print(target,target.stat().st_size,'bytes',len(digest),'verified entries')
if __name__=='__main__':run()
