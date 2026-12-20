"""Generate north-up horizontal section plates for the short, detailed walking routes.
Floor geometry comes from the active world, not the interpolated walk layer.
"""
from pathlib import Path
import base64,json,math,subprocess as sp,sys
from PIL import Image,ImageDraw,ImageChops
import numpy as np
import shapely
R=Path(__file__).resolve().parents[1]
W=R/'work';F=W/'plans'
TONES=['769e57','608953','8db35e','79974c','799958','a9b963','286754','426d42','668b50','588744',
       '92514b','f4c459','ce503d','d87992']
# A plate is shared between the two directions and the alternative entry routes.
# Its ID is tied to the actual station ID used by the player.
def tile_key(route):
    if not route['id'].startswith('walk-'):return ''
    j=route['id'].split('-')[1]
    if j in ('2','29','33'):return 'gate'
    if j in ('27','55') or route['id'] in ('walk-17-3','walk-17-4'):return 'courts'
    if j in ('5','7','17','22','25','26','32','41','42','45','46','49','56'):return 'p'+j
    return ''
def tiles(scene):
    result={}
    for r in scene['routes']:
        code=tile_key(r)
        if not code:continue
        r['plan']=code
        result.setdefault(code,[]).extend(q[:3] for q in r['samples'])
    for code,points in sorted(result.items()):
        a=np.array(points)
        cx,cy,_=(a.max(axis=0)+a.min(axis=0))/2
        sx,sy,_=np.ptp(a,axis=0)
        if code=='courts':
            # Full eastern enclosure, west stand and hall on the same sheet.
            cx,cy,sx,sy=-126.9,93.,85.,60.
        dx=max(90,sx+60,1.14*(sy+43))
        dy=max(66,sy+43,.63*dx)
        # Keep room for the buildings as well as the approaches. The landing
        # is intentionally below the horizontal slice, the overhead roof above it.
        cut=round(scene['gate']+a[:,2].max()+1.34,3)
        scale=max(8,min(31,int(3020/max(dx,dy))))
        w,h=[int(math.ceil(n*scale/4))*4 for n in (dx,dy)]
        left,top=round(cx-w/2/scale,4),round(cy+h/2/scale,4)
        yield (code,w,h,left,top,scale,cut)

def silhouettes(kit):
    # Read each actual 3-D crown into a radial envelope. For the plan key alone,
    # omit the outermost ten percent so visitors can still see the path.
    crowns={}
    for k in np.unique(kit['instances'][:,7]).astype(int):
        pts=kit[f'V{k}'][:,:2].astype(float)
        a=np.arctan2(pts[:,1],pts[:,0]);n=40
        index=np.floor(a*n/(math.pi*2)+.5).astype(int)%n
        radius=np.zeros(n)
        np.maximum.at(radius,index,np.hypot(pts[:,0],pts[:,1]))
        radius=np.maximum(radius,.67*np.maximum(np.roll(radius,1),np.roll(radius,-1)))
        angle=np.arange(n)*math.tau/n
        crowns[k]=np.column_stack([np.cos(angle),np.sin(angle)])*radius[:,None]
    return crowns

def tint(raw,spec,footprints,plants,crowns):
    key,w,h,left,top,s,cut=spec
    def ring(pts):
        return [(round((x-left)*s-.5),round((top-y)*s-.5)) for x,y in pts]
    outer=shapely.box(left,top-h/s,left+w/s,top)
    m=Image.new('L',(w,h),0)
    brush=ImageDraw.Draw(m)
    for g in footprints[shapely.intersects(footprints,outer)]:
        brush.polygon(ring(g.exterior.coords),fill=255)
        for hole in g.interiors:brush.polygon(ring(hole.coords),fill=0)
    # A bare terrain pixel underneath a building shell does not describe any
    # interior. Hatch just that intersection, leaving the entrance floor exposed.
    with Image.open(F/(key+'.pgm')) as green:
        inside=ImageChops.multiply(green,m)
    hatch=Image.new('RGB',raw.size,'#d8d8ca');d=ImageDraw.Draw(hatch)
    for offset in range(0,w+h,max(10,int(.77*s))):
        d.line([(offset,0),(offset-h,h)],fill='#c1c6b9',width=max(1,s//16))
    raw.paste(hatch,(0,0),inside)
    d=ImageDraw.Draw(raw,'RGBA')
    visible=plants[(plants[:,0]>=left-9)&(plants[:,0]<=left+w/s+9)&
                   (plants[:,1]>=top-h/s-9)&(plants[:,1]<=top+9)&(plants[:,-1]<14)]
    # Shrubs and flower beds are filled. Tree crowns use translucent symbols
    # with a dot at the trunk. Dimensions and azimuth use the film transform.
    for x,y,z,sx,sy,sz,a,k,j in sorted(visible.tolist(),key=lambda p:(p[-1]<8,p[2]+p[5])):
        k,j=int(k),int(j)
        cs,sn=math.cos(a),math.sin(a)
        canopy=crowns[k]@np.array([[cs*sx,sn*sx],[-sn*sy,cs*sy]])*(.90 if j<8 else 1.)
        loop=ring(canopy+[x,y]);(u,v),=ring([(x,y)])
        rgb=tuple(bytes.fromhex(TONES[j]))
        if j<8:
            pine=j in (6,7)
            d.polygon(loop,fill=rgb+(59 if pine else 45,),outline=(63,98,68,139),width=max(1,round(s*.052)))
            for i in range(0,len(loop),5):
                bx,by=loop[i]
                d.line((u,v,.45*u+.55*bx,.45*v+.55*by),fill=(58,90,59,80),width=max(1,s//20))
            b=max(2,round(s*.158));d.ellipse((u-b,v-b,u+b,v+b),fill=(44,80,57,211))
        else:
            d.polygon(loop,fill=rgb+(185,),outline=(45,86,53,77))
            if j>=11:
                b=max(1,round(s*.09));d.ellipse((u-b,v-b,u+b,v+b),fill=(251,235,189,200))
    return len(visible)

def generate(scene,quick=False,subset=None):
    F.mkdir(exist_ok=True)
    sheets=[t for t in tiles(scene) if not subset or t[0] in subset]
    if not sheets:raise ValueError('no walk segments selected')
    if not quick or any(not (F/(t[0]+'.webp')).is_file() for t in sheets):
        footprints=shapely.get_parts(shapely.from_wkb((W/'buildings.wkb').read_bytes()))
        with np.load(W/'kit.npz') as kit:
            crowns=silhouettes(kit);plants=kit['instances']
        (F/'sections.txt').write_text(''.join(' '.join(map(str,row))+'\n' for row in sheets))
        with (F/'sections.txt').open('r') as src:
            sp.run([W/'plan'],cwd=R,stdin=src,check=True)
        for t in sheets:
            k,w,h,*_=t
            ppm=F/(k+'.ppm');pgm=F/(k+'.pgm')
            with Image.open(ppm) as raw:
                assert raw.size==(w,h)
                count=tint(raw,t,footprints,plants,crowns)
                im=raw.resize((w//2,h//2),Image.Resampling.LANCZOS)
                path=F/(k+'.webp')
                im.save(path,'WEBP',method=5,quality=91)
            print('Plan',k,'plants',count,'size',path.stat().st_size,flush=True)
            ppm.unlink();pgm.unlink()
    scene['plans']={}
    for k,w,h,x,y,s,z in sheets:
        url='data:image/webp;base64,'+base64.b64encode((F/(k+'.webp')).read_bytes()).decode()
        scene['plans'][k]=dict(image=url,bounds=[x,y-h/s,x+w/s,y],cut=round(z-scene['gate'],2))
    return scene['plans']
if __name__=='__main__':
    meta=json.loads((W/'profile-data.json').read_text())
    generate(meta,subset=set(sys.argv[1:]))
