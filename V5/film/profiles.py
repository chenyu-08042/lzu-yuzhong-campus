"""Publish the walk-mesh profile atlas, with no live web sources."""
from pathlib import Path
import sys,subprocess as sp,json,base64,csv,io
from PIL import Image, ImageDraw
import numpy as np
from scipy.ndimage import gaussian_filter
import shapely
import plans
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'model/sitebase'))
from terrain5 import GroundSurface
WORK=ROOT/'work'
OUT=ROOT/'previews'
ASSETS=ROOT/'gallery'
COLORS=[(-26,'#8ba6ae'),(-9,'#a7c1b6'),(0,'#a7c6a8'),(4,'#bdd4ac'),(9,'#dae1b6'),(15,'#e9daab'),
        (26,'#e3c598'),(48,'#d2ad84'),(92,'#b39172'),(137,'#a48a79'),(183,'#bca897'),(225,'#eee3cb')]
def relief(scene):
    with np.load(WORK/'surface.npz') as f:
        surface=GroundSurface(f['xs'],f['ys'],f['z'])
    x0,y0,x1,y1=scene['bounds']
    # Centre samples within pixels. The profile itself is NOT read from this
    # raster. It comes from the unscaled navigation layers via profiles.cjs.
    xs=np.arange(x0,x1)+.5
    ys=np.arange(y1,y0,-1)-.5
    height=np.empty((len(ys),len(xs)),dtype=np.float32)
    for j in range(0,len(ys),100):
        height[j:j+100]=surface(xs[None,:],ys[j:j+100,None])-scene['gate']
    t=np.array([v[0] for v in COLORS])
    rgb=np.array([list(bytes.fromhex(col[1:])) for _,col in COLORS])
    gy,gx=np.gradient(gaussian_filter(height,1.1))
    grade=np.hypot(gy,gx)
    light=(.85+.88*gx+.49*gy)/np.sqrt(1+grade*grade)
    # Thin contours every 2 m around the campus. Space the contour interval
    # at higher relief, where a 2 m interval would darken steep ravines.
    step=np.where(height>=40.,10.,2.)
    contour=np.abs(height-step*np.rint(height/step))
    line=np.maximum(0,1-contour/np.clip(1.15*grade,.022,.47))
    mult=np.clip(1.+.69*(light-.85)-.22*line,.53,1.14)
    base=np.empty((*height.shape,3),'u1')
    for k in range(3):base[:,:,k]=np.clip(np.interp(height,t,rgb[:,k])*mult,0,255).astype('u1')
    sheet=Image.fromarray(base)
    def ring(c):return [(round(x-x0),round(y1-y)) for x,y in c]
    for layer,tint,opacity in [('roads','#fffdf3',200),('buildings','#93816b',136)]:
        mask=Image.new('L',sheet.size,0);drawing=ImageDraw.Draw(mask)
        for g in shapely.get_parts(shapely.from_wkb((WORK/(layer+'.wkb')).read_bytes())):
            drawing.polygon(ring(g.exterior.coords),fill=opacity)
            for void in g.interiors:drawing.polygon(ring(void.coords),fill=0)
        sheet.paste(tint,(0,0,*sheet.size),mask)
    sheet.save(WORK/'relief.webp',quality=91,method=4)

def write_table(scene):
    with (OUT/'步行剖面表.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['分组','路线','水平长度_m','起点_m','终点_m','高差_m','最低_m','最高_m','采样数','V4缺测数','说明'])
        for r in scene['routes']:
            a=r['samples']
            w.writerow([r['kind'],r['name'],r['length'],a[0][2],a[-1][2],r['change'],r['min'],r['max'],
                         len(a),sum(v[3] is None for v in a),r['desc']])
# Additional stops on the dormitory walk lie between named map places.
# Each shot stands on the same vertex shown by the profile marker.
WAYPOINTS={
    '隆基大道西段':(-306.3,54.21,19.89,83),
    '老教工宿舍':(-255.3,65,19.78,79),
    '通往闻欣堂的路口':(-127,67.62,18.1,76),
    '闻欣堂正门平台':(-126.1,50.2,12.63,89)
}

def approach_plates(scene,ids):
    tasks=[]
    for r in scene['routes']:
        for t,station in r['marks']:
            if station in ids:continue
            samples=r['samples']
            east,north,z=samples[round(t*(len(samples)-1))][:3]
            idx=len(scene['pins'])
            ids[station]=idx
            scene['pins'].append([station,east,north])
            aim=WAYPOINTS[station]
            tasks.append(' '.join(map(str,[f'work/places/p{idx:02d}.ppm',east,north,round(z+scene['gate']+1.685,4),*aim,0,2,3])))
    if tasks:
        prompt=WORK/'profile-views.txt'
        prompt.write_text('\n'.join(tasks)+'\n',encoding='utf-8')
        sp.run(['work/render','work/world.bin','600','338','5',str(prompt),'3','2'],cwd=ROOT,check=True)

def build(fast=False):
    OUT.mkdir(exist_ok=True)
    if not fast:sp.run(['node','film/profiles.cjs'],cwd=ROOT,check=True)
    scene=json.loads((WORK/'profile-data.json').read_text(encoding='utf8'))
    if not fast or not (WORK/'relief.webp').is_file():relief(scene)
    write_table(scene)
    plans.generate(scene,quick=fast)
    # Use the same named, fixed cameras as the tour. Only the stop changes
    # along the path. These small images are not personal video evidence.
    ids={pt[0]:idx for idx,pt in enumerate(scene['pins'])}
    approach_plates(scene,ids)
    scene['images']={}
    for r in scene['routes']:
        if r['marks']:r['plates']=[[t,ids[label]] for t,label in r['marks']]
        elif r['width']:r['plates']=[[0,ids[r['name']]]]
        else:r['plates']=[[0,int(r['id'].split('-')[1])-1]]
        for _,pid in r['plates']:
            if str(pid) in scene['images']:continue
            with Image.open(WORK/'places'/f'p{pid:02d}.ppm') as img:
                stream=io.BytesIO()
                img.save(stream,format='WEBP',quality=87,method=4)
                scene['images'][str(pid)]='data:image/webp;base64,'+base64.b64encode(stream.getvalue()).decode()
    scene['color']=COLORS
    for name,file in [('map','pack/guide.webp'),('shade','relief.webp')]:
        scene[name]='data:image/webp;base64,'+base64.b64encode((WORK/file).read_bytes()).decode('ascii')
    src=lambda name:(ASSETS/name).read_text(encoding='utf8')
    page=src('terrain.html').replace('/*@CSS@*/',src('terrain.css')).replace('/*@SCRIPT@*/',src('terrain.js'))
    page=page.replace('<!--@ICONS@-->',(ROOT/'web/icons.svg').read_text(encoding='utf8'))
    page=page.replace('/*@DATA@*/',json.dumps(scene,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    assert '/*@' not in page and '<!--@' not in page
    out=OUT/'地形与步行剖面.html';out.write_text(page,encoding='utf8')
    print(out,len(scene['routes']),'profiles',round(out.stat().st_size/2**20,2),'MiB')
if __name__=='__main__':
    if 'map' in sys.argv:relief(json.loads((WORK/'profile-data.json').read_text(encoding='utf8')))
    else:build('quick' in sys.argv)
