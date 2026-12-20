"""Read a delivered GLB with Blender in background mode and verify its scene, material links and camera."""
from pathlib import Path
import bpy,numpy as np,time,sys,json
from mathutils import Vector
from collections import Counter
file=(Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else
      Path(__file__).resolve().parents[1]/'assets/榆中校区-秋.glb')
start=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.use_global_undo=False
sc=bpy.context.scene;sc.render.fps=60
assert bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=False,import_pack_images=True,import_shading='NORMALS')=={'FINISHED'}
duration=time.monotonic()-start
print('IMPORTED',file.name,round(duration,2),'sec')
by=Counter(o.type for o in sc.objects)
meta=json.loads((Path(__file__).resolve().parents[1]/'work/finishes/index.json').read_text(encoding='utf8'))
assert by['CAMERA']==len(meta['cameras'])+1,by
assert len(bpy.data.images)>=1
assert any(im.size[0]==1536 and im.size[1]==1536 for im in bpy.data.images)
assert len(bpy.data.materials)>18
print('OBJECTS',by,'meshes',len(bpy.data.meshes),'materials',len(bpy.data.materials))
counts=Counter(o.data.name for o in sc.objects if o.type=='MESH')
tri=sum(len(bpy.data.meshes[k].polygons)*num for k,num in counts.items())
raw=file.open('rb')
raw.seek(12);size=int.from_bytes(raw.read(4),'little');raw.seek(20)
stats=json.loads(raw.read(size))['scenes'][0]['extras'];raw.close()
assert tri==stats['staticTriangles']+stats['plantTriangles'],tri
print('TRIANGLES',tri)
assert max(counts.values())>100
assert len([o for o in sc.objects if '群雕人物' in o.name])==8
cams=[o for o in sc.objects if o.type=='CAMERA']
fly=next(o for o in cams if '穿越机' in o.name)
active=next(o for o in cams if '01 · 至公楼' in o.name)
assert (active.matrix_world.translation-Vector(meta['cameras'][0]['p'])).length<.0002
fixed=[c for c in meta['cameras'] if 'take' in c]
assert len(fixed)==57 and sum('seconds' in v for v in fixed)==25
for c in fixed:
    ob=next(ob for ob in cams if c['take'] in ob.name)
    assert max(abs(np.asarray(ob.matrix_world)[:3,3]-c['p']))<.0002
    assert np.max(abs(np.asarray(ob.matrix_world)[:3,:3]-c['r']))<.0001
print('CAMERA',active.name,tuple(active.matrix_world.translation))
assert fly.animation_data and fly.animation_data.action,'No animation'
ref=Path(__file__).resolve().parents[1]/'work/finishes/camera.npz'
with np.load(ref) as a:fp=a['p'];ori=a['r']
start,end=fly.animation_data.action.frame_range
print('RANGE',start,end,'fps',sc.render.fps)
assert abs(end-start-(len(fp)-1))<.01
for f in (0,411,1280,1642,3140,3893,4725,5134,len(fp)-1):
    sc.frame_set(int(start)+f)
    err=np.max(np.abs(np.array(fly.matrix_world)[:3,3]-fp[f]))
    err2=np.max(np.abs(np.array(fly.matrix_world)[:3,:3]-ori[f]))
    print('VIEW',f,err,err2)
    assert err<.0002 and err2<.0001
print('REOPEN OK',file.name)
