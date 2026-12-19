"""Read a delivered GLB with Blender in background mode and verify its scene, material links and camera."""
from pathlib import Path
import bpy,numpy as np,time,sys,json
from mathutils import Vector
from collections import Counter
file=Path(sys.argv[sys.argv.index('--')+1]).resolve()
start=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.use_global_undo=False
sc=bpy.context.scene;sc.render.fps=60
assert bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=False,import_pack_images=True,import_shading='NORMALS')=={'FINISHED'}
duration=time.monotonic()-start
print('IMPORTED',file.name,round(duration,2),'sec')
by=Counter(o.type for o in sc.objects)
assert by['CAMERA']==26,by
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
assert (active.matrix_world.translation-Vector((513,-113.25,10.621))).length<.04
print('CAMERA',active.name,tuple(active.matrix_world.translation))
assert fly.animation_data and fly.animation_data.action,'No animation'
ref=Path(__file__).resolve().parents[1]/'work/finishes/camera.npz'
with np.load(ref) as a:fp=a['p'];ori=a['r']
start,end=fly.animation_data.action.frame_range
print('RANGE',start,end,'fps',sc.render.fps)
assert abs(end-start-(len(fp)-1))<.01
for f in (0,411,1642,4725,7019):
    sc.frame_set(int(start)+f)
    err=np.max(np.abs(np.array(fly.matrix_world)[:3,3]-fp[f]))
    err2=np.max(np.abs(np.array(fly.matrix_world)[:3,:3]-ori[f]))
    print('VIEW',f,err,err2)
    assert err<.0002 and err2<.0001
print('REOPEN OK',file.name)
