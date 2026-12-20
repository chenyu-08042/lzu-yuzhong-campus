"""Re-open the packaged .blend. Verify camera matrices, variable lighting, foliage and packed textures."""
import bpy,sys,time,json,os
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sc=bpy.context.scene;layers=bpy.context.view_layer
cfg=bpy.data.objects['00 · 时间与植被 | Seasons']
sky=bpy.data.node_groups['四时 · 材质平滑过渡']
sun=bpy.data.objects['太阳 · 四季角度']
cam=sc.camera
assert sc.render.fps==60 and sc.frame_end==5760
meta=json.loads((root/'work/finishes/index.json').read_text(encoding='utf8'))
assert len(bpy.data.cameras)==len(meta['cameras'])+1 and len(meta['cameras'])==114
# Moving a visitor spawn for clearance must move its exported camera too.
places=json.loads((root/'work/guide.json').read_text(encoding='utf8'))['places']
fixed={int(o.name.split(' · ')[0]):o for o in sc.objects if o.type=='CAMERA' and o!=cam}
assert len(fixed)==len(meta['cameras'])
for i,v in enumerate(meta['cameras']):
    m=fixed[i+1]
    if i<54 or 'place' in v:
        place=places[v.get('place',i)]
        assert v['p']==place['pose'], (v['name'],'Rebuild finish after guide')
        d=np.array(place['target'])-v['p']
        assert np.allclose(d/np.linalg.norm(d),-np.array(v['r'])[:,2],atol=1.e-6)
    assert np.max(np.abs(np.array(m.matrix_world)[:3,3]-v['p']))<.0002, m.name
    assert np.max(np.abs(np.array(m.matrix_world)[:3,:3]-v['r']))<.00002, m.name
    assert abs(m.data.lens-18/np.tan(np.radians(v['fov'])*.5))<.0001, m.name
print('CHECKED',len(places),'stops and',len(fixed),'fixed cameras')
matched=[v for v in meta['cameras'] if 'take' in v]
assert len(matched)==57 and sum('seconds' in v for v in matched)==25
for v in matched:
    m=next(o for o in sc.objects if o.type=='CAMERA' and o.get('实景镜号')==v['take'])
    if 'seconds' in v:assert abs(m['视频秒数']-v['seconds'])<.0001
    else:assert m['建议画幅']=='4:3' and m['取景记录']==v['note'] and '视频秒数' not in m
    assert m['实景镜号'] in m.name and m['参考季相']==v['phase']
assert sum(1 for im in bpy.data.images if im.packed_file)==5
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.type=='IMAGE')
n_static=sum(len(ob.data.polygons) for ob in sc.objects if '编号' in ob)
placements=sum(len(ob.data.vertices) for ob in sc.objects if '株数或丛数' in ob)
assert n_static==meta['staticTriangles'] and placements==meta['plantCount']
assert n_static>1262937 and placements>20000
print('SCENE',cam.name,n_static,placements)
steps=[]
with np.load(root/'work/finishes/camera.npz') as track:
    pos,R,fov,weather=[track[n] for n in ('p','r','fov','season')]
def update():
    cfg.update_tag();layers.update()
    return next(n for n in sky.nodes if n.type=='VALUE').outputs[0].default_value
def census():
    deps=bpy.context.evaluated_depsgraph_get()
    count=0;tris=0;first=None
    for entry in deps.object_instances:
        if entry.is_instance:
            count+=1;ob=entry.object
            if ob.type=='MESH':tris+=len(ob.data.polygons)
            if first is None:first=(ob.name,tuple(entry.matrix_world.translation))
    print('EVALUATED',count, 'plant triangles',tris, 'first',first,flush=True)
    return (count,tris)
for fr in [1,916,1251,2200,3887,4411,5099,5510,5760]:
    sc.frame_set(fr);k=fr-1
    phase=update()
    err=np.max(np.abs(np.asarray(cam.matrix_world)[:3,3]-pos[k]))
    rot=np.max(np.abs(np.asarray(cam.matrix_world)[:3,:3]-R[k]))
    focal=abs(cam.data.lens-18/np.tan(np.radians(fov[k])*.5))
    print('CHECK',fr,phase,'errors',err,rot,focal,'light',sun.data.energy,flush=True)
    assert err<.00015 and rot<1.e-5 and focal<.00005 and abs(weather[k]-phase)<.00001
    assert abs(cfg['航线季节']-phase)<.00001
    if fr in (1,4411):steps.append(census())
assert steps[0][0]>=8352 and steps[0][1]>1500000,steps
assert steps[1][1]<steps[0][1]
cfg['航线自动换季']=False
for k,light in enumerate([1.26,1.39,.948,1.336]):
    cfg['手动季节']=float(k);phase=update()
    assert abs(phase-k)<.00001 and abs(sun.data.energy-np.pi*light)<.0001
    assert not any(not drv.is_valid for item in (sky,sun,sun.data) for drv in item.animation_data.drivers)
cfg['视口简化植物']=False;cfg['手动季节']=1.;update()
count,detail=census();assert count==placements and detail>35000000
cfg['手动季节']=2.;update()
count,winter=census();assert winter<detail and winter>25000000
print('BLEND OK',flush=True)
if '--' in sys.argv:
    folder=root/'work/audit';folder.mkdir(exist_ok=True,parents=True)
    sc.render.resolution_x=int(os.getenv('CHECK_WIDTH',896));sc.render.resolution_y=sc.render.resolution_x*9//16;sc.render.resolution_percentage=100
    sc.cycles.samples=int(os.getenv('CHECK_SAMPLES',5));sc.cycles.max_bounces=2;sc.cycles.use_denoising=False
    sc.render.image_settings.file_format='PNG'
    for arg in sys.argv[sys.argv.index('--')+1:]:
        number,at=map(int,arg.split(','))
        if number==0:
            sc.camera=cam;cfg['航线自动换季']=True;sc.frame_set(at)
        else:
            sc.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('%02d · '%number))
            cfg['航线自动换季']=False;cfg['手动季节']=float(at)
        sc.render.resolution_y=sc.render.resolution_x*(12 if sc.camera.get('建议画幅')=='4:3' else 9)//16
        cfg['视口简化植物']=True;update()
        sc.render.filepath=str(folder/('cycles-%02d-%d.png'%(number,at)))
        r=bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in r
        print('FINISHED',arg,flush=True)
