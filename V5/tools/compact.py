"""Make small, independently usable downloads and a byte-exact offline assembly page.

Run inside V5 after bundle.py. Remote uploads are not part of this script.
    python tools/compact.py core models comparison album extras assemble
The output in work/publish never includes the original reference footage.
"""
from pathlib import Path
import base64,hashlib,io,json,os,shutil,struct,sys,zipfile
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import bundle as b
from PIL import Image
DEST=ROOT/'work/publish'
MODELS=DEST/'01 模型与源码'
GALLERY=DEST/'02 校景画册与导览'
PAIRS=DEST/'03 版本对照'
SUPPORT=DEST/'04 重建与校验'
FOLDERS=[MODELS,GALLERY,PAIRS,SUPPORT]
for path in [DEST,*FOLDERS]:path.mkdir(exist_ok=True,parents=True)
LIMIT=100*2**20
ENGINEERING='榆中校区_三维模型与展示工程'
EXTRA='重建输入与音符库'
BOOK='导览与配套文件'
BASENAME='00 从这里开始.html'
def copy(src,folder):
    assert src.is_file() and not src.is_symlink(),src
    target=folder/src.name
    if target.is_file():
        if b.sha(target)==b.sha(src):return
        # Replace only the generated, explicitly named staging link. Never alter the source.
        tmp=folder/(src.name+'.working')
        shutil.copyfile(src,tmp);os.replace(tmp,target)
    else:
        try:os.link(src,target)
        except OSError:shutil.copyfile(src,target)
    assert b.sha(target)==b.sha(src)
def pack(name,entries,folder):
    b.archive(name,entries,folder)
    assert (folder/(name+'.zip')).stat().st_size<LIMIT,name

def core():
    entries=b.inputs(False,False)|b.from_paths([b.BLEND,ROOT/'previews/校园导览.jpg',ROOT/'previews/九处实机检查.jpg',ROOT/'previews/雪后走访.jpg'])
    entries.update({'编译说明.md':ROOT/'BUILD.md','先读我.txt':ROOT/'使用说明.txt'})
    pack(ENGINEERING,entries,MODELS)
    other={p:file for p,file in b.inputs().items() if p not in entries}
    assert all(k.startswith(('V5/baseline/','V5/work/bank/')) for k in other)
    other.update({'使用方法.md':ROOT/'BUILD.md','许可.txt':ROOT/'film/VSCO-CC0.txt'})
    pack(EXTRA,other,SUPPORT)
    copy(b.TOUR,DEST)
    copy(b.PREVIEW/'实景补拍手册.html',GALLERY)
    copy(b.PREVIEW/'闻欣堂比例图.html',GALLERY)
    copy(ROOT/'模型图鉴.html',MODELS)
    copy(b.PREVIEW/'地形与步行剖面.html',GALLERY)
    for src in ['东门依据.md','教学楼依据.md','视频辨位.md','地形设计.md','核验记录.md']:
        assert (ROOT/src).is_file()
def models():
    for season in '春夏秋冬':
        path=ROOT/'assets'/f'榆中校区-{season}.glb'
        # Put one GLB at the first level. Include source notes in the same archive.
        entries=b.from_paths(b.attribution())|{path.name:path,'先读我.txt':ROOT/'使用说明.txt'}
        pack(path.stem,entries,MODELS)
def sized_books(tag,files,common,dest=GALLERY):
    groups=[[]];n=0
    for src in sorted(files):
        k=src.stat().st_size
        if k>95*2**20:raise ValueError(src.name)
        if n+k>95*2**20:
            groups.append([]);n=0
        groups[-1].append(src);n+=k
    for i,group in enumerate(groups):
        name=tag+('-%02d'% (i+1) if len(groups)>1 else '')
        entries=b.from_paths(group)|common
        pack(name,entries,dest)
def comparison():
    copies=b.paired_files()
    copy(b.PREVIEW/'V4与V5同机位.html',PAIRS)
    refs=b.from_paths(b.attribution())|{'先读我.txt':ROOT/'gallery/对照说明.txt'}
    full=b.PREVIEW/'V4-V5'
    common=refs|b.from_paths([p for p in copies if p.parent==full and p.suffix!='.jpg'])
    sized_books('同机位原图',full.glob('*.jpg'),common,PAIRS)
    pack('十一组对照图版',refs|b.from_paths(b.contents(b.PREVIEW/'同机位对照图')),PAIRS)
def album():
    files=b.plate_files()
    copy(b.PREVIEW/'四季画册.html',GALLERY)
    common=b.from_paths(b.attribution()+[b.PREVIEW/'4K/机位表.csv'])|{'先读我.txt':ROOT/'gallery/说明.txt'}
    sized_books('四季4K原图',[p for p in files if p.parent.name=='4K' and p.suffix=='.jpg'],common)
def extras():
    copy(ROOT/'地标与植被组件.zip',MODELS)
    copy(ROOT/'影片漫游.html',GALLERY)
    copy(b.EXHIBIT,DEST)
    for name in ['乔木四季图鉴','穿越航线']:copy(b.PREVIEW/(name+'.jpg'),GALLERY)
    included=['四季同机位','四季同机位-速览','沿线步行','漫游界面','手机漫游','影片漫游界面',
              '三维模型图鉴','东门版本对照','正片时间轴','入口剖面']
    entries={'打开校园.html':b.WORK/'打开校园.html','V5/打开校园.html':ROOT/'打开校园.html'}
    entries.update(b.from_paths([b.PREVIEW/(name+'.jpg') for name in included]))
    entries.update({'V5/static/'+p.name:p for p in b.contents(b.WORK/'dist')})
    entries.update(b.from_paths([ROOT/'assets/榆中回声.flac',b.PREVIEW/'步行剖面表.csv']))
    entries['先读我.txt']=ROOT/'使用说明.txt'
    pack(BOOK,entries,SUPPORT)

def card(p):
    return {'name':p.name,'size':p.stat().st_size,'sha':b.sha(p),'folder':str(p.parent.relative_to(DEST))}
def write(plan,key):
    (b.WORK/(key+'-assembly.json')).write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))
    print('Verified assembly',plan['name'],len(plan['inputs']),len(plan['plan']),plan['size'],plan['sha'],flush=True)

def span(z,info):
    z.fp.seek(info.header_offset);data=z.fp.read(30)
    assert data[:4]==b'PK\x03\x04'
    lo=info.header_offset+30+sum(struct.unpack('<HH',data[26:30]))
    return lo,lo+info.compress_size
def digest_range(f,at,size):
    f.seek(at);h=hashlib.sha256()
    while size>0:
        block=f.read(min(size,2**20))
        if not block:raise EOFError()
        h.update(block);size-=len(block)
    return h.digest()
def assemble_zip(target,inputs,permitted_literal=2048):
    # Use the compressed member bytes already present in the individual downloads.
    # The short literal ranges are ZIP headers, file lists and the checksums of this collection.
    # Files are verified by digest, including their exact compressed byte range.
    ranges=defaultdict(list)
    for source in inputs:
        if source.suffix=='.zip':
            with zipfile.ZipFile(source) as z:
                for i in z.infolist():
                    if i.compress_size>=permitted_literal:
                        ranges[i.compress_size].append((source,*span(z,i)))
        else:ranges[source.stat().st_size].append((source,0,source.stat().st_size))
    plans=[];sources=[];last=0;literal=0
    h=hashlib.sha256()
    with zipfile.ZipFile(target) as full,target.open('rb') as f:
        def inline(start,end):
            nonlocal literal
            if start>=end:return
            f.seek(start);raw=f.read(end-start)
            assert len(raw)==end-start
            literal+=len(raw);h.update(raw)
            plans.append(base64.b64encode(raw).decode('ascii'))
        for idx in sorted(full.infolist(),key=lambda x:x.header_offset):
            a,d=span(full,idx)
            if d-a<permitted_literal:continue
            expected=digest_range(f,a,d-a)
            for source,lo,hi in ranges[d-a]:
                with source.open('rb') as src:
                    if digest_range(src,lo,hi-lo)!=expected:continue
                    if source not in sources:sources.append(source)
                    inline(last,a)
                    plans.append([sources.index(source),lo,hi])
                    src.seek(lo);h.update(src.read(hi-lo))
                    last=d
                    break
            else:
                if idx.filename.endswith('/SHA256SUMS.txt'):continue
                raise RuntimeError('Missing archive member '+idx.filename+' '+str(d-a))
        inline(last,target.stat().st_size)
    assert literal<2.2*2**20,literal
    assert h.hexdigest()==b.sha(target)
    return {'name':target.name,'size':target.stat().st_size,'sha':h.hexdigest(),'type':'application/zip',
        'inputs':[card(p) for p in sources],'plan':plans}
def downloads():
    return sorted(p for p in DEST.rglob('*') if p.is_file() and not p.name.startswith('00 ') and p.suffix in ('.mp4','.html','.jpg','.zip'))
def render(plans,path):
    html=(ROOT/'tools/restore.html').read_text()
    def picture(season):
        src=next((b.PREVIEW/'4K').glob('01-*'+season+'.jpg'))
        with Image.open(src) as im:
            im.thumbnail((1024,576),Image.Resampling.LANCZOS)
            s=io.BytesIO();im.save(s,format='WEBP',quality=86)
        return 'data:image/webp;base64,'+base64.b64encode(s.getvalue()).decode()
    s=json.dumps(plans,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=html.replace('/*PLAN*/',s).replace('/*AUTUMN*/',picture('秋')).replace('/*WINTER*/',picture('冬'))
    path.write_text(html,encoding='utf8')
def seal(project,source):
    """Keep one edition and one release MP4. Verify every file, including inner archive names."""
    message=SUPPORT/'使用与还原说明.txt'
    checks=SUPPORT/'SHA256SUMS.txt'
    names={x.name for x in DEST.iterdir() if x.is_file()}
    assert names=={BASENAME,b.TOUR.name,b.EXHIBIT.name},names
    values='\n'.join(p['name']+'    '+p['sha'] for p in [project,source])
    contents=f"""萃英山下    兰州大学榆中校区 V5

进入校园
  完整下载时，先解压网盘自动添加的外层 ZIP，保持 01 至 04 文件夹的名字和位置。打开「{BASENAME}」。
  漫游中按 C 查看 32 个雪后走访机位和 25 个视频对位机位。按 J 选择「出菊园，沿隆基大道到闻欣堂」，
  顺着道路走到礼堂正门。02 中的「闻欣堂比例图.html」可放大、量距和按 A3 原尺寸打印。
  单独游玩只需「榆中漫游.html」。在浏览器中打开，拖动转头，WASD 移动，M 看地图，J 沿线步行，T 跟随航线，数字 1 至 4 选择春夏秋冬。

观看正片
  「{b.EXHIBIT.name}」全长 96 秒，含四季过渡、音乐、9 章与 19 条可选字幕。所有播放器共用这支影片。
  02 里的「影片漫游.html」可暂停并接管飞行。按 W 进入三维场景，C 返回影片。如浏览器未自动加载，请点「选择影片」，选根目录的 MP4。

编辑和查看模型
  01 里的「{ENGINEERING}.zip」包含 V5/assets/萃英山下-四季.blend、建模源码、场景表、编译说明和可选的 Blender 榆中侧栏。
  使用 Blender 4.3.2 打开后，请另存手工修改的副本。单独的四季 GLB 包可按需要选一季解压。「模型图鉴.html」可旋转观察、选择与导出部件。
  02 收录四季画册、4K 原图、航线、步行剖面与补拍说明。03 专门存放版本对照，旧版完整工程保留在原来的 V4 存档。04 存放还原输入、配乐与校验表。
  本项目是三维外景艺术重构。闻欣堂西侧为一副简易羽网，东侧蓝色匹克球场的片数与方向按底图推算。模型地形、台阶和树种布点含推定。请勿用作实地导航、测量或真实飞行依据。

还原完整 ZIP
  打开根目录的「{BASENAME}」，在页面下方选「完整工程」，导入整个文件夹，或分批添加清单中的 {len(project['inputs'])} 份文件。请保留每份 ZIP 原样。显示已校验后保存完整包，解压双击「打开校园.html」。
  只需源码包时选择「建模工程」，按清单导入 01 的工程 ZIP、04 的重建输入与音符库 ZIP 和顶层的漫游 HTML。重建用的少量旧场景输入只为复现同机位对比。
  还原过程在浏览器本地完成，建议使用桌面版 Chrome 或 Edge。源文件和重建脚本见工程内的 V5/BUILD.md，资料与许可见 V5/SOURCES.md、V5/CREDITS.txt。

还原后的 SHA-256
{values}

04 文件夹的 SHA256SUMS.txt 列出各项下载文件的校验值。可在最上层目录中运行
sha256sum -c "04 重建与校验/SHA256SUMS.txt"
"""
    message.write_text(contents,encoding='utf-8-sig')
    items=sorted(x for x in DEST.rglob('*') if x.is_file() and x!=checks)
    assert len({x.name for x in items})==len(items)
    assert {x.name for x in items if x.suffix=='.mp4'}=={b.EXHIBIT.name}
    assert b.sha(DEST/b.EXHIBIT.name)==b.sha(b.EXHIBIT)
    for f in items:
        assert f.stat().st_size<LIMIT and not f.is_symlink()
        if f.suffix=='.zip':
            with zipfile.ZipFile(f) as archive:
                assert archive.testzip() is None
                for row in archive.namelist():
                    assert not row.lower().endswith(('.mp4','.mov','.mkv','.avi','.blend1')),row
                    assert all(w not in row for w in ['私人核对','抖音2026','原帧与增强图','/attachments/','/tmp/','/V4/']),row
    checks.write_text(''.join(b.sha(p)+'  '+str(p.relative_to(DEST))+'\n' for p in items))
    print('Verified a single MP4 across',len(items)+1,'delivery files.',flush=True)

def assemble():
    src=downloads()
    assert len({p.name for p in src})==len(src)
    assert all(p.stat().st_size<LIMIT for p in src)
    assert [p for p in src if p.suffix=='.mp4']==[DEST/b.EXHIBIT.name]
    assert {p.name for p in DEST.iterdir() if p.is_dir()}=={p.name for p in FOLDERS}
    project=assemble_zip(ROOT/(b.FULL+'.zip'),src)
    write(project,'collection')
    source=assemble_zip(ROOT/(b.SOURCE+'.zip'),[MODELS/(ENGINEERING+'.zip'),SUPPORT/(EXTRA+'.zip'),DEST/b.TOUR.name])
    write(source,'source')
    render([project,source],DEST/BASENAME)
    seal(project,source)
    for f in DEST.rglob('*'):
        if f.is_file():assert f.stat().st_size<LIMIT,f
def sample():
    # Exercise identical code on a real build before the complete artwork is rendered.
    # Common use: reassemble the source ZIP from three independent downloads.
    path=ROOT/(b.SOURCE+'.zip')
    example=assemble_zip(path,[MODELS/(ENGINEERING+'.zip'),SUPPORT/(EXTRA+'.zip'),DEST/b.TOUR.name])
    render([example],b.WORK/'sample-assembly.html')
    write(example,'source')
if __name__=='__main__':
    tasks={fn.__name__:fn for fn in [core,models,comparison,album,extras,assemble,sample]}
    for arg in sys.argv[1:] or [k for k in tasks if k!='sample']:tasks[arg]()
