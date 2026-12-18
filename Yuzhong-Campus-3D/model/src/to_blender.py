"""Run with Blender 4.3+, not plain Python. Source vertex colours are in sRGB."""
import sys,math,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Matrix,Vector
from delivery import *
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.name='兰州大学 · 榆中校区 | 从东门到萃英山'
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.0
sc['About']='校园外景的艺术复原。尺寸、色彩与附属设施并非实测。详见源文件说明。'
sc['Credits']=CREDIT
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.filepath='//yuzhong.png'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.display.shading.color_type='VERTEX'
sc.display.shading.light='STUDIO'
sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='WORLD'
sc.display.shading.curvature_ridge_factor=.62
sc.frame_start=1;sc.frame_end=1;sc.render.fps=24
world=bpy.data.worlds.new('清晨天空 | Morning sky')
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.62,.76,.97,1)
bg.inputs['Strength'].default_value=.71
sc.world=world
def collection(s):
 grp=bpy.data.collections.get(s)
 if not grp:
  grp=bpy.data.collections.new(s);sc.collection.children.link(grp)
 return grp
materials=[]
for i,(nm,r,m) in enumerate(SURFACES):
 mat=bpy.data.materials.new(nm)
 mat.use_nodes=True
 nodes=mat.node_tree.nodes; links=mat.node_tree.links
 bs=nodes.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=m;bs.inputs['Roughness'].default_value=r
 attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Palette';attr.location=(-480,246)
 links.new(attr.outputs['Color'],bs.inputs['Base Color'])
 if i==5:
  links.new(attr.outputs['Color'],bs.inputs['Emission Color'])
  bs.inputs['Emission Strength'].default_value=.92
 materials.append(mat)
# Set origins locally, without changing georeferenced world-space positions.
nobj=ntri=0
for ix,title,V,F,C,M in arrays():
 nm=title.split(' / ')[0].split(' | ')[0]
 mesh=bpy.data.meshes.new(nm);nP=len(F);nL=nP*3
 p=(V.min(0)+V.max(0))*.5
 p[2]=V[:,2].min();p=np.rint(p)
 mesh.vertices.add(len(V));mesh.vertices.foreach_set('co',(V-p).ravel())
 mesh.loops.add(nL);mesh.loops.foreach_set('vertex_index',F.ravel())
 mesh.polygons.add(nP);mesh.polygons.foreach_set('loop_start',np.arange(0,nL,3,dtype='i4'))
 mesh.update(calc_edges=True)
 matids,cls=np.unique(M,return_inverse=True)
 for k in matids:mesh.materials.append(materials[int(k)])
 mesh.polygons.foreach_set('material_index',cls.astype('i4').ravel())
 rgba=np.ones((nP,4),'f4');rgba[:,:3]=C/np.float32(255.)
 colors=mesh.color_attributes.new(name='Palette',type='BYTE_COLOR',domain='CORNER')
 colors.data.foreach_set('color_srgb',np.repeat(rgba,3,axis=0).ravel())
 mesh.color_attributes.active_color=colors
 mesh.update()
 obj=bpy.data.objects.new(nm,mesh);obj.location=Vector(p.tolist());obj['Feature']=title;obj['Group']=int(ix)
 collection(category(title)).objects.link(obj)
 nobj+=1;ntri+=nP
 if nobj%32==0:print('objects',nobj,'triangles',ntri,flush=True)
rig=collection('08 · 镜位与日光 | Camera bookmarks')
for i,(name,eye,spot,fov) in enumerate(CAMERAS):
 cam=bpy.data.cameras.new(name);cam.sensor_fit='HORIZONTAL';cam.lens=18/math.tan(math.radians(fov*.5))
 cam.clip_end=16000;cam.clip_start=.09;cam.display_size=2
 camobj=bpy.data.objects.new(name,cam);rig.objects.link(camobj)
 camobj.matrix_world=Matrix(camera_pose(eye,spot).tolist())
 if i==0:sc.camera=camobj
 if i==1:overview=camobj
lamp=bpy.data.lights.new('秋日·低角度日光','SUN')
lamp.energy=3.22;lamp.color=(1.0,.863,.667);lamp.angle=math.radians(4)
sun=bpy.data.objects.new('东南晨光 | Sun',lamp);rig.objects.link(sun)
sun.location=(526,-288,465);sun.rotation_euler=Vector((-1.0,.513,-.595)).to_track_quat('-Z','Y').to_euler()
from stills import add_stills
add_stills(sc)
t=bpy.data.texts.new('导览 · Start Here')
t.write('兰州大学 · 榆中校区｜可编辑校园外景\n\n')
t.write('场景单位：米。X 东，Y 北，Z 向上。物件按类别分组。\n')
t.write('数字键盘 0 进入全景相机，鼠标中键拖动可旋转查看。\n')
t.write('集合 08 有 12 个校园镜位，另设 10 个建筑与道路观察机位。选中相机后按 Ctrl + 数字键盘 0。\n')
t.write('实体视图使用 Palette 顶点颜色。材质和渲染视图使用同一调色。\n')
t.write('这是静态三维校园工程，不含动画剪辑时间线。模型包含示意性的纪念群雕。\n\n'+CREDIT+'\n')
bpy.context.view_layer.update()
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type!='VIEW_3D': continue
  space=a.spaces.active
  space.clip_start=.05;space.clip_end=15000
  space.lens=47
  space.overlay.show_overlays=False
  space.shading.type='SOLID';space.shading.color_type='VERTEX'
  space.shading.light='STUDIO'
  space.shading.show_cavity=True;space.shading.cavity_type='SCREEN'
  space.shading.curvature_ridge_factor=.66;space.shading.curvature_valley_factor=.51
  space.shading.background_type='VIEWPORT';space.shading.background_color=(.66,.76,.86)
  space.region_3d.view_distance=1190.
  space.region_3d.view_rotation=sc.camera.matrix_world.to_quaternion()
  space.region_3d.view_location=Vector((-44,-27,13))
  space.region_3d.view_perspective='PERSP'
target=str(OUT/'yuzhong.blend')
print('Exporting',nobj,'objects',ntri,'triangles',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True)
print('Saved',target,os.stat(target).st_size,flush=True)
