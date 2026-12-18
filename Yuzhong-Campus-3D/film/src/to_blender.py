"""Optional standalone or insertable camera-only project.
blender -b --factory-startup --python src/to_blender.py -- work/cameras.blend
blender -b /path/to/scene.blend --python src/to_blender.py -- out/with_cameras.blend
Never writes the input .blend. Makes one camera per independent viewpoint.
"""
from pathlib import Path
import sys,math
import bpy
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trajectory import read,frame,basis,timings,DEFAULT
def import_cameras(cfg,scene):
    if not scene.render.filepath.startswith('//'):scene.render.filepath='//camera_preview_'
    collection=bpy.data.collections.new('榆中校区 · 建筑机位 ENU')
    scene.collection.children.link(collection)
    scene.render.resolution_x=cfg['width'];scene.render.resolution_y=cfg['height']
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1.
    scene.render.resolution_percentage=100
    scene.render.fps=cfg['fps'];scene.render.fps_base=1.
    scene.frame_start=1;scene.frame_end=sum(s['frames'] for s in cfg['shots'])
    first=None; samples=0; last=None
    for k,s,start in timings(cfg):
        name='%02d %s · %s'%(k+1,s['title'],s['subtitle'])
        data=bpy.data.cameras.new(name)
        obj=bpy.data.objects.new(name,data)
        collection.objects.link(obj)
        data.sensor_width=36.;data.sensor_fit='HORIZONTAL';data.clip_start=.11;data.clip_end=5500.
        data.display_size=2.
        obj.rotation_mode='QUATERNION'
        obj['备注']='三维示意机位，局部东、北、天坐标系（米）。各镜头之间不代表连续路线。'
        obj['reference']=s['reference']
        marker=scene.timeline_markers.new(name,frame=start+1);marker.camera=obj
        if not first:first=obj
        prev=None
        for j in range(s['frames']):
            now=start+j+1
            eye,aim,fov,tilt=frame(s,j)
            r,u,d,lens,shift=basis(eye,aim,fov,tilt)
            rot=Matrix((r,u,tuple(-v for v in d))).transposed().to_quaternion()
            if prev and prev.dot(rot)<0.:rot.negate()
            prev=rot.copy()
            obj.location=eye;obj.rotation_quaternion=rot;data.lens=lens;data.shift_y=shift
            obj.keyframe_insert(data_path='location',frame=now)
            obj.keyframe_insert(data_path='rotation_quaternion',frame=now)
            data.keyframe_insert(data_path='shift_y',frame=now)
            if j in [0,s['frames']//2,s['frames']-1]:
                # Check the Blender lens and shift against the exact normalized camera centre.
                scene.frame_set(now);bpy.context.view_layer.update()
                pt=world_to_camera_view(scene,obj,Vector(aim))
                assert abs(pt.x-.5)+abs(pt.y-.5)<.0001,(name,j,pt[:])
                samples+=1
        last=obj
    scene.frame_set(1);scene.camera=first
    print('CAMPUS_CAMERA_IMPORT_OK',len(collection.objects),str(samples)+' crosschecks',scene.frame_end)
if __name__=='__main__':
    tail=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not tail:raise RuntimeError('Output path required after --')
    dst=Path(tail[0]).resolve()
    if bpy.data.filepath and dst==Path(bpy.data.filepath).resolve():raise RuntimeError('Do not overwrite the original .blend')
    if not bpy.data.filepath:bpy.ops.wm.read_factory_settings(use_empty=True)
    dst.parent.mkdir(exist_ok=True,parents=True)
    import_cameras(read(tail[1] if len(tail)>1 else DEFAULT),bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)

