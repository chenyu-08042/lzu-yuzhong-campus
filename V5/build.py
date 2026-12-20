"""Build from V5's own directory or from the top of an extracted source bundle.
No network access is needed after the tools and (for music) the CC0 note bank are installed.

    python build.py                    # both web builds and the DCC assets, excluding film
    python build.py web                 # WebGL, software, standalone HTML, static deployment tree
    python build.py glb blend           # one glTF per season, editable Blender project
    python build.py music               # score and effects, from prepared FLACs
    python build.py render              # 1440p60 movie checkpoints, resumable
    python build.py mux exhibit cinema  # assemble the 60 fps film and interactive viewer
    python build.py --list              # inspect targets
"""
from pathlib import Path
import os,subprocess as sp,sys,shlex,argparse
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
# Blender also consults $PWD when launched by a parent using subprocess cwd.
os.environ["PWD"]=os.fspath(ROOT)
W=ROOT/'work';W.mkdir(exist_ok=True)
for k,v in {'OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}.items():os.environ.setdefault(k,v)
commands={}
output={}
def target(name,depends,files):
    def add(fn):commands[name]=(depends.split(),fn);output[name]=files;return fn
    return add
def run(*args,stdin=None,stdout=None):
    print('+',shlex.join(list(map(str,args))),flush=True)
    opts={}
    if stdin:opts['stdin']=open(stdin,'rb')
    if stdout:opts['stdout']=open(stdout,'wb')
    try:sp.run(list(map(str,args)),check=True,**opts)
    finally:
        for h in opts.values():h.close()
def python(*paths):run(sys.executable,*paths)
def build_cpp(src,out):
    compiler=os.getenv('CXX','g++')
    include=['-I'+os.environ['EMBREE_INCLUDE']] if os.getenv('EMBREE_INCLUDE') else []
    lib=shlex.split(os.getenv('EMBREE_LINK','-lembree4'))
    run(compiler,'-std=c++17',*include,'-march=native','-mtune=native','-O3','-ffast-math','-fno-math-errno',
        '-fopenmp',src,'-o','work/'+out,*lib)
def blender(*args):
    paths=[ROOT/v if str(v).endswith(('.blend','.py')) else v for v in args]
    run(os.getenv('BLENDER','blender'),'-b',*paths)
@target('native','',['work/render','work/probe','work/bake','work/nav'])
def build_native():
    """Compile the ray tracer, flight probe, lighting baker and walk surface tool."""
    for src,out in [('film/main.cpp','render'),('film/probe.cpp','probe'),('web/bake.cpp','bake'),('web/nav.cpp','nav')]:
        build_cpp(src,out)
@target('wasm','',['work/fast.wasm'])
def build_wasm():
    """Build the WebAssembly software renderer for devices without hardware WebGL."""
    python('-m','ziglang','c++','-std=c++17','-O3','-DNDEBUG','-Wl,--strip-all','-ffast-math','-fno-exceptions',
           '-fno-rtti','-fno-builtin','-Wl,--no-entry','-Wl,--export-dynamic','-Wl,--export-memory',
           '-Wl,-z,stack-size=393216','-target','wasm32-freestanding','-nostdlib','-nostdinc++','-flto','web/fast.cpp','-o','work/fast.wasm')
@target('scene','',['work/world.bin','work/atlas.png','work/campus.npz','work/kit.npz','work/surface.npz','work/road_network.json'])
def build_scene():
    """Construct terrain, building and sculpture meshes, botanical models, texture and instances."""
    if (W/'master/signature.txt').exists() and not opts.rebuild_scene:
        sys.exit('A movie render uses this geometry. Use a clean source directory or --rebuild-scene after archiving its work/master directory.')
    python('model/atlas.py')
    python('model/build.py')
    python('model/flora.py')
    python('film/prepare.py')
@target('route','',['work/trajectory.txt','work/flight.npy','work/flight.json'])
def build_route():
    """Sample the camera spline at 60 Hz."""
    python('film/tour.py')
@target('probe','native scene route',['work/clear.txt'])
def build_probe():
    """Test the swept camera line and 215 rays at each frame."""
    import numpy as np
    run('work/probe',stdin='work/trajectory.txt',stdout='work/clear.txt')
    python('film/review.py','check')
    a=np.loadtxt('work/clear.txt');assert len(a)==5760 and np.min(a[:,2])>1.
@target('bake','native scene',['work/contact.bin','work/sky.rgb','work/silhouettes.rgba'])
def build_bake():
    """Bake near-contact shading, seasonal skies and distant foliage representations."""
    run('work/bake')
@target('ground','native scene',['work/walkmesh.npz'])
def build_ground():
    """Bake walkable ground, roof and overhang clearances."""
    import numpy as np
    with np.load(W/'campus.npz') as a:
        g=a['groups'];count=int((g==0).sum())
        assert np.all(g[:count]==0) and np.all(g[count:]!=0)
    nav=W/'nav'
    if not nav.is_file() or any(p.stat().st_mtime > nav.stat().st_mtime
                                for p in (ROOT/'web/nav.cpp',ROOT/'film/base.hpp')):
        build_cpp('web/nav.cpp','nav')
    run('work/nav',count);python('web/motion.py')
@target('roots','scene',[])
def check_roots():
    """Check the placement of woody trunks, shrubs and flower beds against the built geometry."""
    build_cpp('tests/roots.cpp','roots')
    run('work/roots')
@target('clearance','web scene',[])
def check_clearance():
    """Ray-test the 47 named walks against native architectural and planting meshes."""
    build_cpp('tests/clearance.cpp','clearance')
    run('node','tests/clearance.cjs')
    run('work/clearance')
@target('corridors','web scene',[])
def check_corridors():
    """Cross-check the unique line segments of all 2,695 map routes at 10 cm intervals."""
    build_cpp('tests/clearance.cpp','clearance')
    run('node','tests/clearance.cjs','--matrix')
    run('work/clearance','--matrix')
@target('guide','ground',['work/guide.json','work/views.txt','work/pack/walk.pack','work/walk-views/poses.json','work/walk-views/poses.txt'])
def build_guide():
    """Snap visitor positions to the walkable surface."""
    python('web/package.py','nav')
    python('web/guide.py','poses')
    python('film/walk_views.py')
@target('pack','bake guide',['work/pack/campus.pack','work/pack/grove.pack','work/pack/horizon.jpg','work/pack/leaves.pack','work/pack/guide.webp'])
def build_pack():
    """Build the browser geometry, vegetation, textures and illustrated guide."""
    python('web/package.py','scene','floraKit','textures')
    python('web/guide.py','map')
@target('thumbs','native scene guide',['work/places/p00.ppm','work/places/p55.ppm','work/walk-views/FIELD-32.ppm'])
def build_thumbs():
    """Render map thumbnails and initial loading screen from the model."""
    run('work/render','work/world.bin','600','338','4','work/views.txt','2','3')
    run('work/render','work/world.bin','448','336','4','work/walk-views/poses.txt','2','3')
    if (ROOT/'web/cover.webp').is_file() and not os.getenv('RENDER_COVER'):return
    (W/'still').mkdir(exist_ok=True)
    lines=[line for line in (ROOT/'film/angles.txt').read_text().splitlines() if '52.ppm ' in line]
    if not lines:lines=['work/still/52.ppm 521 -114.6 10.81 477 -113 11.97 79 0 0 0']
    (W/'cover.txt').write_text(lines[0]+'\n')
    run('work/render','work/world.bin','1376','774','8','work/cover.txt','3','4')
@target('web','pack thumbs route wasm',['榆中漫游.html','work/dist/index.html'])
def build_web():
    """Create both the fully standalone HTML file and a buildless static web directory."""
    python('web/publish.py','work/dist')
    python('tests/static.py','work/dist')
    run('node','tests/nav.cjs');run('node','tests/motion.cjs');run('node','tests/traverse.cjs')
    run('node','tests/handover.cjs');run('node','tests/graded.cjs')
@target('finish','bake guide route',['work/finishes/index.json','work/finishes/camera.npz'])
def build_finish():
    """Bake editable surface colours, seasonal shading and the camera rig."""
    python('model/finish.py')
@target('glb','finish',[f'assets/榆中校区-{k}.glb' for k in '夏秋冬春'])
def build_glb():
    """Export core glTF 2.0 with shared meshes, embedded foliage texture and viewpoints."""
    python('model/export_glb.py')
@target('glb-gpu','finish',[f'work/gpu/榆中校区-{k}.glb' for k in '夏秋冬春'])
def build_accelerated():
    """Optional EXT_mesh_gpu_instancing version for compatible engines."""
    python('model/export_glb.py','--gpu')
@target('parts','finish',['work/components/组件装配表.csv','work/components/植物样本表.csv'])
def build_parts():
    """Re-centre the scene as separate static modules and four seasonal plant libraries."""
    python('model/kits.py')
@target('catalog','parts register',['模型图鉴.html'])
def build_catalog():
    """Package the independent models, orbit inspector, and per-node GLB exporter."""
    python('web/inspect/pack.py')
@target('titles','',['data/地标字幕.srt'])
def build_titles():
    """Write optional SRT landmark cues with Chinese labels."""
    python('film/delivery.py','titles')
@target('blend','finish',['assets/萃英山下-四季.blend'])
def build_blend():
    """Save and re-open the native .blend, including all packed textures and seasonal controls."""
    python('model/prepare_blender.py')
    blender('-t','2','--factory-startup','--python-exit-code','7','--python','model/blender.py')
    blender('assets/萃英山下-四季.blend','-t','2','--python-exit-code','7','--python','tests/blend.py')
@target('sidebar','blend register',[])
def build_sidebar():
    """Exercise the optional editing sidebar without saving or installing it."""
    blender('assets/萃英山下-四季.blend','-t','1','--python-exit-code','7','--python','tests/sidebar.py')
@target('register','finish probe',['data/机位.csv','data/航线.csv','data/场景部件.csv','data/植被布点.csv','data/植物名录.csv','data/道路中心线.json'])
def build_register():
    """Write human-readable indices in metres and a frame-accurate CSV."""
    python('model/register.py')
@target('music','route',['work/mix.wav','work/sound/榆中回声.flac'])
def build_music():
    """Synthesize orchestra, spatial wind and ambience. Uses the bundled CC0 sample subset."""
    if not (W/'bank/index.json').is_file():
        sys.exit('Missing note bank. Install it from the source bundle, or use python film/bank.py --fetch.')
    python('film/score.py','music')
@target('score','music',['assets/榆中回声.flac'])
def build_score():
    """Publish a separate 48 kHz, 24-bit music-only track."""
    python('film/delivery.py','score')
@target('render','probe',[])
def build_film():
    """Render 5,760 frames to checkpointed 1440p60 H.264 video clips. This takes many hours."""
    python('film/produce.py','render')
@target('mux','music',['work/萃英山下-四季穿越-1440p60.mp4'])
def build_mux():
    """Join existing checkpoints and the mix. Missing frames do not silently pass."""
    (ROOT/'assets').mkdir(exist_ok=True)
    python('film/produce.py','mux')
    python('tests/movie.py','work/萃英山下-四季穿越-1440p60.mp4')
@target('exhibit','mux',['assets/萃英山下-四季篇章-1080p60.mp4'])
def build_exhibit():
    """Encode the single 1080p60 release with four season marks and a coda."""
    (ROOT/'assets').mkdir(exist_ok=True)
    python('film/chapters.py')
    python('tests/movie.py','assets/萃英山下-四季篇章-1080p60.mp4')
@target('cinema','web exhibit route',['影片漫游.html'])
def build_cinema():
    """Put the optional local movie player and frame-matched campus in one page."""
    python('web/cinema/pack.py')
@target('screen','probe music',['previews/四季航线-样片.mp4'])
def build_screen():
    """Optional independent 540p editorial proof. This is not the final HD encode."""
    (ROOT/'previews').mkdir(exist_ok=True)
    python('film/proof.py');python('film/proof.py','mux')
    python('tests/movie.py','previews/四季航线-样片.mp4')
@target('stills','native scene guide',['previews/四季同机位.jpg','previews/四季画册.html','previews/4K/机位表.csv'])
def build_stills():
    """Render the comparison plates and gallery views."""
    python('film/gallery.py')
@target('plan','',['work/plan'])
def build_plan():
    """Compile a north-up horizontal section renderer for the walking profiles."""
    build_cpp('film/plan.cpp','plan')
@target('profiles','pack thumbs plan',['previews/地形与步行剖面.html','previews/步行剖面表.csv','work/profile-data.json'])
def build_profiles():
    """Plot the routes, height fields, crossfalls and elevation profiles of the two tour builds."""
    python('film/profiles.py')
@target('court','',['previews/闻欣堂比例图.html','data/闻欣堂放样.json'])
def build_court():
    """Publish the interactive scale drawing from the hall, footpaths and road axes."""
    python('model/court_plan.py')
@target('field','native profiles',['previews/实景补拍手册.html'])
def build_field():
    """Render a self-contained field guide with pedestrian photos, compass and north-up plans."""
    python('film/field.py')
@target('compare','native scene',['previews/V4-V5/机位表.csv','previews/V4与V5同机位.html','previews/同机位对照图/11-校外街道与远景.jpg'])
def build_compare():
    """Render the V4 and V5 scenes with identical cameras and publish the interactive comparison."""
    python('film/compare.py')
@target('compare-index','',['previews/V4与V5同机位.html'])
def build_compare_index():
    """Repackage previously rendered full-HD comparison pairs."""
    python('film/compare.py','--index')
@target('reference','native scene',['work/reference/099746-00.jpg','work/reference/768079-09.jpg'])
def build_reference():
    """Render all 25 camera matches directly from the model. No reference photos needed."""
    python('film/observations.py')
@target('trees','register parts',['previews/乔木四季图鉴.jpg'])
def build_trees():
    """Render the same eight plant prototypes in each season with Blender Cycles."""
    blender('-t',os.getenv('SPECIMEN_THREADS','1'),'--factory-startup','--python-exit-code','7','--python','model/specimens.py')
    python('film/trees.py')
@target('walkshots','native guide',['work/walk-views/proof/FIELD-01.webp','work/walk-views/proof/FIELD-32.webp'])
def build_walkshots():
    """Render the 32 winter walk camera matches at their original 4:3 aspect ratio."""
    python('film/walk_views.py','render')
@target('launcher','reference walkshots stills pack',['打开校园.html','work/打开校园.html'])
def build_launcher():
    """Create the two relative variants of the offline landing page for a full release."""
    python('film/launch.py')
@target('timeline','mux pack',['previews/穿越航线.jpg','previews/正片时间轴.jpg'])
def build_timeline():
    """Export the film route and a still every two seconds with its camera elevation."""
    python('film/flightbook.py','master')
    python('tests/sequence.py')
def build(task):
    if task in completed:return
    if task not in commands:sys.exit('Unknown target '+task+'; use --list')
    if task not in rebuild and output[task] and all((ROOT/f).is_file() for f in output[task]):
        print('Reuse',task);completed.add(task);return
    deps,fn=commands[task]
    for dep in deps:build(dep)
    fn()
    for name in output[task]:
        if not (ROOT/name).is_file():raise FileNotFoundError(name)
    completed.add(task)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Build the V5 Yuzhong campus scene.')
    ap.add_argument('targets',nargs='*',default=['web','glb','blend','parts','register','titles'])
    ap.add_argument('--list',action='store_true',help='List target names and descriptions')
    ap.add_argument('--fresh',action='store_true',help='Also rebuild all prerequisites of the selected targets')
    ap.add_argument('--rebuild-scene',action='store_true',help='Allow explicitly rebuilding geometry in the presence of render checkpoints')
    opts=ap.parse_args()
    if opts.list:
        for name,(_,fn) in commands.items():print(f'{name:10} {fn.__doc__}')
    else:
        completed=set()
        rebuild=set(commands) if opts.fresh else set(opts.targets)
        # Explicitly refreshing a source target also invalidates downstream data, e.g. scene -> pack -> web.
        previous=-1
        while previous!=len(rebuild):
            previous=len(rebuild)
            for k,(deps,fn) in commands.items():
                if any(dep in rebuild for dep in deps):rebuild.add(k)
        for goal in opts.targets:build(goal)
