"""Build an embeddable single file for the Blender model, with no live JSON dependencies."""
from pathlib import Path
import sys
from trajectory import read,frame,basis,timings
cfg=read()
camera=[]
for i,s,n in timings(cfg):
    j=s.get('still',s['frames']//2)
    e,a,angle,tilt=frame(s,j)
    r,u,d,lens,shift=basis(e,a,angle,tilt)
    assert 0<=j<s['frames']
    camera.append((i+1,s['id'],s['title'],s['subtitle'],int(n+j+1),tuple(e),tuple(a),r,u,d,lens,shift))
dst=Path(sys.argv[1]) if len(sys.argv)>1 else Path('work/embedded_stills.py')
dst.parent.mkdir(parents=True,exist_ok=True)
dst.write_text('''"""榆中校区 · 静态观察机位。来自 film/src/freeze_stills.py 的几何快照。"""
import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
STILLS=[
'''+''.join('    '+repr(p)+',\n' for p in camera)+''']
def add_stills(scene):
    collection=bpy.data.collections.new('榆中校区 · 建筑与道路观察机位')
    scene.collection.children.link(collection)
    scene.render.resolution_x=1920; scene.render.resolution_y=1080
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1.0
    scene.render.resolution_percentage=100
    checks=[]
    for i,sid,title,subtitle,frame_no,eye,aim,r,u,d,lens,shift in STILLS:
        name='%02d  %s · %s'%(i,title,subtitle)
        data=bpy.data.cameras.new(name)
        obj=bpy.data.objects.new(name,data)
        collection.objects.link(obj)
        data.sensor_width=36.; data.sensor_fit='HORIZONTAL'; data.clip_start=.12; data.clip_end=5500.
        data.display_size=.8 if sid!='axis' else 2.
        obj.location=eye; obj.rotation_mode='QUATERNION'
        obj.rotation_quaternion=Matrix((r,u,tuple(-v for v in d))).transposed().to_quaternion()
        data.lens=lens;data.shift_y=shift
        obj['画面']=title+' · '+subtitle
        obj['对应帧']=frame_no;obj['shot_id']=sid
        obj['备注']='短片中的独立观察机位。非连续路线，不可用于实地导航。'
        checks.append((obj,aim))
    bpy.context.view_layer.update()
    for camera,aim in checks:
        p=world_to_camera_view(scene,camera,Vector(aim))
        assert p.z>0. and abs(p.x-.5)+abs(p.y-.5)<.0001,(camera.name,p[:])
    if scene.camera is None: scene.camera=checks[0][0]
    print('CAMPUS_STILLS_OK',len(checks),'view centers')
    return collection
if __name__=='__main__':
    add_stills(bpy.context.scene)
''',encoding='utf-8')
print(dst)

