"""Prepare portable release archives, verify decompressed hashes, and report actual file sizes.
Usage in the release workspace: python bundle.py source assets site kits comparison gallery cinema collection inventory
"""
from pathlib import Path
import sys,zipfile,hashlib,os,subprocess as sp
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
V3=BASE/'Yuzhong-Campus-3D/model'
WORK=ROOT/'work'
WORK.mkdir(exist_ok=True)
SOURCE='榆中校区_三维模型与展示工程_V5'
FULL='萃英山下-V5-完整工程'
BLEND=ROOT/'assets/萃英山下-四季.blend'
TOUR=ROOT/'榆中漫游.html'
EXHIBIT=ROOT/'assets/萃英山下-四季篇章-1080p60.mp4'
PREVIEW=ROOT/'previews'
FOLDERS=['model','film','web','tools','tests','work/bank','gallery','data']
INFO=['东门依据','教学楼依据','闻欣堂依据','校外依据','地形设计','视频辨位']
def digest(src):
    return hashlib.file_digest(src,'sha256').hexdigest()
def sha(path):
    with path.open('rb') as f:return digest(f)
def contents(folder):
    return sorted(x for x in folder.rglob('*') if x.is_file()
                  and '__pycache__' not in x.parts and not x.name.startswith('.') and x.suffix!='.pyc')
def archive(name,entries,dest=ROOT):
    root=name.removesuffix('.zip')+'/'
    out=dest/(name if name.endswith('.zip') else name+'.zip')
    # Publish atomically even when work/ is on a separate render volume.
    tmp=out.with_suffix('.zip.partial')
    entries={k:v for k,v in sorted(entries.items())}
    hashes={}
    assert all('\\' not in rel and '\n' not in rel and ':' not in rel for rel in entries)
    # The film sources include Python that can process private clips in a separate
    # directory. No original clips, stills, credentials or photographs are bundled.
    assert all(not any(k in rel.lower() for k in ('credential','.git/','.env','私人核对','douyin/','/attachments/')) for rel in entries)
    assert all(p==EXHIBIT for p in entries.values() if p.suffix.lower()=='.mp4')
    print('Writing',out.name,len(entries),'files',flush=True)
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for rel,file in entries.items():
            assert file.is_file() and not file.is_symlink(),file
            assert '..' not in Path(rel).parts and not Path(rel).is_absolute()
            flat=file.suffix.lower() in {'.wav','.mp4','.flac','.m4a','.jpg','.webp','.png','.pack','.zip','.blend'}
            # Keep the standalone HTML downloads byte-addressable in the collection.
            # This lets the offline Drive assembly step copy their slices, even on a phone.
            if name in (SOURCE,FULL) and rel in {'V5/模型图鉴.html','V5/榆中漫游.html',
                    'V5/previews/V4与V5同机位.html','V5/previews/四季画册.html','V5/影片漫游.html',
                    'V5/previews/地形与步行剖面.html','V5/previews/实景补拍手册.html','V5/previews/闻欣堂比例图.html'}:
                flat=True
            z.write(file,root+rel,compress_type=zipfile.ZIP_STORED if flat else zipfile.ZIP_DEFLATED)
            hashes[rel]=sha(file)
        z.writestr(root+'SHA256SUMS.txt',''.join(h+'  '+k+'\n' for k,h in hashes.items()))
    with zipfile.ZipFile(tmp,'r') as z:
        assert len(z.namelist())==len(entries)+1
        for rel,checksum in hashes.items():
            with z.open(root+rel) as f:assert digest(f)==checksum,rel
        lines=z.read(root+'SHA256SUMS.txt').decode().splitlines()
        assert len(lines)==len(entries)
    os.replace(tmp,out)
    print(out.name,'%.1f MiB'%(out.stat().st_size/2**20),sha(out),flush=True)
def from_paths(files):
    return {str(p.relative_to(BASE)):p for p in files}
def attribution():
    return [ROOT/'CREDITS.txt',ROOT/'SOURCES.md',ROOT/'film/VSCO-CC0.txt',V3/'SOURCES.md',V3/'CREDITS.txt',
            V3/'OFL.txt',V3/'src/layout.json',V3/'out/asset_register.json',*contents(ROOT/'data'),*[ROOT/(k+'.md') for k in INFO]]
def inputs(add_baseline=True,add_music=True):
    files=[*attribution(),*contents(V3/'src'),V3/'requirements.txt']
    files.append(PREVIEW/'Blender榆中侧栏.png')
    files.extend(ROOT/x for x in ['build.py','dev.py','bundle.py','requirements.txt','.gitignore','CREDITS.txt','使用说明.txt','组件说明.txt'])
    files+=sorted(ROOT.glob('*.md'))
    for folder in FOLDERS:
        if folder=='work/bank' and not add_music:continue
        files.extend(contents(ROOT/folder))
    entries=from_paths(files)
    if add_music:assert len([k for k in entries if k.endswith('.flac') and '/bank/' in k])==142
    if add_baseline:
        for key,src,variable in [('v4.bin','world.bin','V4_WORLD'),('v4-walk.pack','pack/walk.pack','V4_WALK')]:
            f=ROOT/'baseline'/key
            if not f.is_file():f=BASE/'V4/work'/src
            if os.environ.get(variable):f=Path(os.environ[variable])
            assert f.is_file(),f
            entries['V5/baseline/'+key]=f
    return entries
def components():
    d=WORK/'components'
    assert len(list(d.glob('*.glb')))==57
    return {'V5/components/'+p.name:p for p in contents(d)}
def models():
    paths=sorted((ROOT/'assets').glob('榆中校区-?.glb'))
    assert len(paths)==4
    return from_paths([BLEND,TOUR,*paths])
def kits():
    files=from_paths(attribution())|components()
    files['先读我.txt']=ROOT/'组件说明.txt'
    files['乔木四季图鉴.jpg']=PREVIEW/'乔木四季图鉴.jpg'
    archive('地标与植被组件',files)
def assets():
    files=from_paths(attribution()+[ROOT/'tools/cuiying_v5.py',PREVIEW/'Blender榆中侧栏.png'])|models()
    files['先读我.txt']=ROOT/'使用说明.txt'
    archive('四季3D资产',files)
def source():
    files=inputs()|from_paths([TOUR,BLEND])
    files['先读我.txt']=ROOT/'使用说明.txt'
    files['编译说明.md']=ROOT/'BUILD.md'
    archive(SOURCE,files)
def site():
    folder=WORK/'dist'
    sp.run([sys.executable,'tests/static.py',str(folder)],cwd=ROOT,check=True)
    files=contents(folder)
    assert len(files)==8
    tmp=ROOT/'静态网页.zip.partial'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in files:z.write(f,f.name)
    with zipfile.ZipFile(tmp,'r') as z:
        for f in files:assert z.read(f.name)==f.read_bytes()
    out=ROOT/'静态网页.zip'
    os.replace(tmp,out)
    print(out.name,round(out.stat().st_size/2**20,2),'MiB',sha(out),flush=True)
def plate_files():
    pictures=contents(PREVIEW/'4K')
    assert len([p for p in pictures if p.suffix=='.jpg'])==40
    return pictures+[PREVIEW/'四季画册.html',PREVIEW/'四季同机位.jpg']
def paired_files():
    plate=contents(PREVIEW/'同机位对照图')
    pairs=contents(PREVIEW/'V4-V5')
    assert len(plate)==11 and len([p for p in pairs if p.suffix=='.jpg'])==72
    return plate+pairs+[PREVIEW/'V4与V5同机位.html',PREVIEW/'步行剖面表.csv',PREVIEW/'地形与步行剖面.html',PREVIEW/'入口剖面.jpg',PREVIEW/'实景补拍手册.html',PREVIEW/'闻欣堂比例图.html']
def gallery():
    files=from_paths(attribution()+plate_files()+[PREVIEW/'乔木四季图鉴.jpg'])
    files['先读我.txt']=ROOT/'gallery/说明.txt'
    archive('四季校景4K画册',files)
def comparison():
    files=from_paths(attribution()+paired_files()+[TOUR])
    files['先读我.txt']=ROOT/'gallery/对照说明.txt'
    archive('V4与V5同机位',files)
def cinema():
    files=from_paths(attribution())
    files['先读我.txt']=ROOT/'web/cinema/说明.txt'
    files['影片漫游.html']=ROOT/'影片漫游.html'
    files['assets/'+EXHIBIT.name]=EXHIBIT
    archive('影片漫游',files)
def launcher():
    sp.run([sys.executable,'film/launch.py'],cwd=ROOT,check=True)
def collection():
    """An offline collection, from original generator inputs to the finished V5.
    Do not archive arbitrary files from the workspace or include the large master.
    """
    launcher()
    files=inputs()|components()|models()
    files.update(from_paths(plate_files()+paired_files()+[EXHIBIT,ROOT/'assets/榆中回声.flac',
        ROOT/'影片漫游.html',ROOT/'模型图鉴.html',ROOT/'打开校园.html']))
    files.update(from_paths([PREVIEW/(x+'.jpg') for x in ['乔木四季图鉴','穿越航线','正片时间轴',
         '校园导览','四季同机位-速览','沿线步行','漫游界面','手机漫游','影片漫游界面','三维模型图鉴','九处实机检查','雪后走访','东门版本对照']]))
    files.update({'V5/static/'+f.name:f for f in contents(WORK/'dist')})
    files.update({'打开校园.html':WORK/'打开校园.html','先读我.txt':ROOT/'使用说明.txt','编译说明.md':ROOT/'BUILD.md'})
    archive(FULL,files)
def inventory():
    files=[p for p in ROOT.iterdir() if p.suffix in ('.zip','.html','.md','.txt') and p.name!='SHA256SUMS.txt']
    for d in ['assets','previews','data']:files+=contents(ROOT/d)
    files=[f for f in files if '样片' not in f.name and '试映' not in f.name and not f.name.endswith('秒.mp4')]
    (ROOT/'SHA256SUMS.txt').write_text(''.join(sha(f)+'  '+str(f.relative_to(ROOT))+'\n' for f in sorted(files)))
    print(len(files),'files hashed')
if __name__=='__main__':
    jobs={fn.__name__:fn for fn in (source,assets,site,kits,comparison,gallery,cinema,collection,inventory)}
    for task in sys.argv[1:] or jobs.keys():jobs[task]()
