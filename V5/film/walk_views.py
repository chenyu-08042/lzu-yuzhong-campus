"""The 32 walk-level views used for the winter survey.

Only an approximate horizontal position, target and field of view are inputs.
Images are never bundled. Each shot is composed at the height of the playable
model, including kerbs, podiums and stairs, and has an eye-clearance check.
"""
import json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
SOURCE=ROOT/'data'/'雪后走访.json'
FIRST=83

def prepare(sample):
    source=json.loads(SOURCE.read_text(encoding='utf8'))
    assert [r['id'] for r in source]==[f'FIELD-{i:02d}' for i in range(1,33)]
    actual=sample([r['xy']+[0] for r in source])
    poses=[];lines=[]
    (WORK/'walk-views').mkdir(exist_ok=True)
    for k,(r,(x,y,h,rad,*_)) in enumerate(zip(source,actual,strict=True)):
        gap=math.dist(r['xy'],(x,y))
        if gap>.05 or rad<.69:print('Check',r['id'],'snap',round(gap,3),'radius',round(rad,4),round(x,3),round(y,3))
        if gap>1.55 or rad<.69:raise ValueError((r['id'],x,y,gap,rad))
        point=[round(n,4) for n in (x,y,h)]
        tx,ty,tz=r['target']
        cam=dict(take=r['id'],name=r['name'],note=r['note'],source='field',
            p=point,target=r['target'],fov=r['hfov'],aspect=4/3,phase=2,roll=0,
            bearing=round(math.degrees(math.atan2(tx-x,ty-y))%360.,5),
            down=round(math.degrees(math.atan2(h-tz,math.hypot(tx-x,ty-y))),5))
        poses.append(cam)
        lines.append('work/walk-views/'+r['id']+'.ppm '+' '.join(map(str,point+[tx,ty,tz,r['hfov'],0,2,0]))+'\n')
    (WORK/'walk-views/poses.txt').write_text(''.join(lines))
    (WORK/'walk-views/poses.json').write_text(json.dumps(poses,ensure_ascii=False,indent=1)+'\n')
    print('Walk survey',len(poses),'frames at eye level')

def records():
    return json.loads((WORK/'walk-views/poses.json').read_text(encoding='utf8'))

def render():
    """Render model-only 4:3 proofs for the launcher with the same poses as the tour."""
    import os,subprocess
    from PIL import Image
    src=WORK/'walk-views'
    out=src/'proof'
    out.mkdir(parents=True,exist_ok=True)
    items=records()
    assert len(items)==32
    tasks=out/'views.txt'
    tasks.write_text(''.join(r['take']+'.ppm '+' '.join(map(str,[
        *r['p'],*r['target'],r['fov'],r['roll'],r['phase'],0]))+'\n' for r in items))
    w,h=1152,864
    subprocess.run([WORK/'render',WORK/'world.bin',str(w),str(h),'8',tasks.name,
                    '3',os.getenv('SURVEY_THREADS','2')],cwd=out,check=True)
    for item in items:
        f=out/(item['take']+'.ppm')
        with Image.open(f) as im:
            assert im.size==(w,h)
            im.save(f.with_suffix('.webp'),quality=89,method=5)
        f.unlink()
    print('Rendered',len(items),'eye-level views at',w,h)

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(ROOT/'web'))
    if 'render' in sys.argv:render()
    else:
        from guide import player_poses
        prepare(player_poses)
