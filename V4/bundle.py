"""Prepare portable release archives, verify decompressed hashes, and report actual file sizes.
Usage in the release workspace: python bundle.py kits assets source gallery cinema collection
"""
from pathlib import Path
import sys,zipfile,hashlib,os,subprocess as sp
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
V3=BASE/'Yuzhong-Campus-3D/model'
WORK=ROOT/'work'
def digest(src):
    return hashlib.file_digest(src,'sha256').hexdigest()
def sha(path):
    with path.open('rb') as f:return digest(f)
def contents(folder):
    return sorted(x for x in folder.rglob('*') if x.is_file()
                  and '__pycache__' not in x.parts and not x.name.startswith('.') and x.suffix!='.pyc')
def archive(name,entries):
    root=name.removesuffix('.zip')+'/'
    out=ROOT/(name if name.endswith('.zip') else name+'.zip')
    tmp=WORK/(out.name+'.partial')
    entries={k:v for k,v in sorted(entries.items())}
    hashes={}
    print('Writing',out.name,len(entries),'files',flush=True)
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for rel,file in entries.items():
            assert file.is_file() and not file.is_symlink(),file
            assert '..' not in Path(rel).parts and not Path(rel).is_absolute()
            flat=file.suffix.lower() in {'.wav','.mp4','.flac','.m4a','.jpg','.webp','.png','.pack','.zip','.blend'}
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
            V3/'OFL.txt',V3/'src/layout.json',V3/'out/asset_register.json',*contents(ROOT/'data')]
def kits():
    d=WORK/'components'
    assert len(list(d.glob('*.glb')))==47
    entries=from_paths(attribution())
    entries['先读我.txt']=ROOT/'组件说明.txt'
    guide=ROOT/'previews'/'乔木四季图鉴.jpg'
    if guide.exists():entries[guide.name]=guide
    for f in contents(d):entries['V4/components/'+f.name]=f
    archive('地标与植被组件',entries)
def assets():
    files=sorted((ROOT/'assets').glob('榆中校区-?.glb'))
    assert len(files)==4
    entries=from_paths([*attribution(),*files,ROOT/'assets/萃英山下-四季.blend',ROOT/'榆中漫游.html'])
    entries['先读我.txt']=ROOT/'使用说明.txt'
    archive('四季3D资产',entries)
def source():
    inputs=[*attribution(),*contents(V3/'src')]
    for folder in ['model','film','web','tests','work/bank']:
        inputs.extend(contents(ROOT/folder))
    inputs.extend(ROOT/p for p in ('build.py','dev.py','bundle.py','requirements.txt','BUILD.md','使用说明.txt','组件说明.txt','.gitignore'))
    if (ROOT/'gallery').exists():inputs.extend(contents(ROOT/'gallery'))
    entries=from_paths(inputs)
    entries['编译说明.md']=ROOT/'BUILD.md'
    archive('重建工程',entries)
def site():
    folder=WORK/'dist'
    sp.run([sys.executable,'tests/static.py',str(folder)],cwd=ROOT,check=True)
    files=contents(folder)
    assert len(files)==8
    tmp=WORK/'site-partial.zip'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in files:z.write(f,f.name)
    with zipfile.ZipFile(tmp,'r') as z:
        for f in files:assert z.read(f.name)==f.read_bytes()
    out=ROOT/'静态网页.zip'
    os.replace(tmp,out)
    print(out.name,round(out.stat().st_size/2**20,2),'MiB',sha(out),flush=True)
def gallery():
    pictures=contents(ROOT/'previews/4K')
    assert len(pictures)>=20
    extra=[ROOT/'previews'/p for p in ['乔木四季图鉴.jpg','建筑与雕塑-版本对照.jpg','园林与场地-版本对照.jpg']]
    entries=from_paths([*attribution(),*pictures,ROOT/'previews/四季同机位.jpg',ROOT/'previews/四季画册.html',
                        *(p for p in extra if p.exists())])
    entries['先读我.txt']=ROOT/'gallery/说明.txt'
    archive('四季校景4K画册',entries)
def cinema():
    # Keep the page and video side-by-side in the same layout used during development.
    mp4=ROOT/'assets/萃英山下-四季穿越-1080p30.mp4'
    entries=from_paths(attribution())
    entries['先读我.txt']=ROOT/'web/cinema/说明.txt'
    entries['影片漫游.html']=ROOT/'影片漫游.html'
    entries['assets/'+mp4.name]=mp4
    archive('影片漫游',entries)
def launcher():
    """Generate the root launcher and an in-place copy with the same relative links."""
    raw=(ROOT/'gallery/home.html').read_text(encoding='utf-8')
    title=(ROOT/'web/cinema/title.svg').read_text(encoding='utf-8')
    arrow='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19 19 5M5 5h14v14"/></svg>'
    doc=raw.replace('<!--TITLE-->',title).replace('<!--ARROW-->',arrow)
    assert doc.count('<!--BASE-->')==1 and doc.count(arrow)==3
    name='打开校园.html'
    (ROOT/name).write_text(doc.replace('<!--BASE-->',''),encoding='utf-8')
    (WORK/name).write_text(doc.replace('<!--BASE-->','<base href="V4/">'),encoding='utf-8')
def collection():
    """One extraction provides the tour, film, models, editable data, score and 24 stills."""
    launcher()
    files=[*attribution(),ROOT/'榆中漫游.html',ROOT/'影片漫游.html',
           ROOT/'模型图鉴.html',ROOT/'使用说明.txt',ROOT/'assets/榆中回声.flac',
           ROOT/'assets/萃英山下-四季.blend',ROOT/'assets/萃英山下-四季穿越-1080p30.mp4',
           *sorted((ROOT/'assets').glob('榆中校区-?.glb')),*contents(ROOT/'previews/4K')]
    for name in ('四季画册.html','穿越航线.jpg','正片时间轴.jpg','校园导览.jpg','乔木四季图鉴.jpg'):
        files.append(ROOT/'previews'/name)
    assert sum(p.suffix=='.glb' for p in files)==4
    entries=from_paths(files)
    entries['打开校园.html']=WORK/'打开校园.html'
    archive('萃英山下',entries)
def inventory():
    files=[]
    for f in ROOT.iterdir():
        if f.suffix.lower() in ('.html','.zip','.md','.txt') and f.name!='SHA256SUMS.txt':files.append(f)
    for d in ['assets','previews','data']:files+=contents(ROOT/d)
    (ROOT/'SHA256SUMS.txt').write_text(''.join(sha(f)+'  '+str(f.relative_to(ROOT))+'\n' for f in sorted(files)))
    print(len(files),'files hashed')
if __name__=='__main__':
    jobs={'kits':kits,'assets':assets,'source':source,'site':site,'gallery':gallery,'cinema':cinema,'collection':collection,'inventory':inventory}
    for task in sys.argv[1:] or jobs.keys():jobs[task]()
