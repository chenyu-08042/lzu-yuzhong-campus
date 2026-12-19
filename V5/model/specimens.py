"""Orthographic silhouettes, directly from the four library GLBs.
blender -b --factory-startup -t 1 --python-exit-code 7 --python model/specimens.py [-- draft]
Then run python film/trees.py [draft]. See BUILD.md.
"""
from pathlib import Path
import os,sys,csv,math,json
import bpy
from mathutils import Vector,Matrix
BASE=Path(__file__).resolve().parents[1]
folder=BASE/'work'/'components'
draft='draft' in sys.argv
out=BASE/'work'/('plant-draft' if draft else 'plant-proof')
out.mkdir(parents=True,exist_ok=True)
seasons='春夏秋冬'
# Match the actual species field. The grove contains four spruce / pine
# variants before the two junipers. Never infer kinds from adjacent IDs.
desired=['白杨','国槐','银杏','槭树','垂柳','观花小乔木','云杉和松类','圆柏']
with (folder/'植物样本表.csv').open(encoding='utf-8-sig') as f:records=list(csv.DictReader(f))
names={int(a['原型']):a['种类'] for a in records}
selection=[]
for name,variant in zip(desired,[1,0,1,0,0,0,2,0]):
    candidates=sorted(p for p,v in names.items() if v==name)
    selection.append(candidates[variant])
assert len({names[p] for p in selection})==8
assert all({names[p] for p in selection}=={a['种类'] for a in records
    if a['季节']==k and int(a['原型']) in selection} for k in seasons)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.use_global_undo=False
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.render.threads_mode='FIXED'
sc.render.threads=int(os.getenv('SPECIMEN_THREADS','1'))
sc.cycles.samples=3 if draft else 14
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_min_samples=4
sc.cycles.adaptive_threshold=.025
sc.cycles.max_bounces=1
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=0
sc.cycles.transparent_max_bounces=20
sc.cycles.use_light_tree=False
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_x=(192 if draft else 576)*len(selection)
sc.render.resolution_y=208 if draft else 624
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('Studio')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs['Strength'].default_value=.9
bg.inputs['Color'].default_value=(.895,.953,1,1)
def sun(name,pos,power,color,width):
    data=bpy.data.lights.new(name,'SUN')
    data.energy=power;data.color=color;data.angle=math.radians(width)
    obj=bpy.data.objects.new(name,data)
    sc.collection.objects.link(obj)
    obj.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
sun('Key',(-5,-7,9),2.15,(1,.94,.85),11)
sun('Rim',(4,6,4),1.27,(.96,.984,1.),13)
lens=bpy.data.cameras.new('Front elevation');lens.type='ORTHO'
width=10.
lens.ortho_scale=width*len(selection)
cam=bpy.data.objects.new('Camera',lens)
sc.collection.objects.link(cam)
cam.location=(0,-90,4.7+90*math.tan(math.radians(4)))
cam.rotation_euler=(math.radians(86),0,0)
sc.camera=cam
trees={}
for k in seasons:
    existing=set(bpy.data.objects)
    assert bpy.ops.import_scene.gltf(filepath=str(folder/('植物样本 · '+k+'.glb')),merge_vertices=False,
        import_pack_images=True,import_shading='NORMALS')=={'FINISHED'}
    bpy.context.view_layer.update()
    for obj in set(bpy.data.objects)-existing:
        if obj.type!='MESH':continue
        obj.hide_render=True
        proto=obj['prototype']
        if proto not in selection:continue
        assert obj['species']==names[proto] and obj['season']==k
        m=obj.matrix_world.copy();m.translation=(0,0,0)
        m=Matrix.Rotation(math.radians(-14),4,'Z')@m
        obj.parent=None
        trees[k,proto]=(obj,m)
        assert len(obj.data.polygons)>0 and len(obj.data.materials)>0
assert len(trees)==32
# A diffuse fill in the studio simulates light transmitted through a dense canopy.
# It uses the imported surface colour, including texture and vertex colour. The mask,
# geometry, UVs and the files on disk are left untouched.
for mat in {slot.material for obj,_ in trees.values() for slot in obj.material_slots}:
    for shader in (n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'):
        colour=shader.inputs['Base Color']
        if not colour.is_linked:continue
        mat.node_tree.links.new(colour.links[0].from_socket,shader.inputs['Emission Color'])
        shader.inputs['Emission Strength'].default_value=.34 if any(n.type=='TEX_IMAGE' for n in mat.node_tree.nodes) else .14
        mat.cycles.emission_sampling='NONE'
results=[]
for j,proto in enumerate(selection):
    allpts=[]
    for season in seasons:
        obj,m=trees[season,proto]
        allpts.extend([m@v.co for v in obj.data.vertices])
    lo=[min(p[a] for p in allpts) for a in range(3)]
    hi=[max(p[a] for p in allpts) for a in range(3)]
    scale=min(8.91/(hi[2]-lo[2]),8.8/(hi[0]-lo[0]))
    center=width*(j-3.5)-.5*scale*(hi[0]+lo[0])
    for season in seasons:
        obj,m=trees[season,proto]
        obj.matrix_world=Matrix.Translation((center,0,-lo[2]*scale))@Matrix.Scale(scale,4)@m
    results.append(dict(name=names[proto],prototype=proto,height=round(hi[2]-lo[2],2),scale=round(scale,4)))
print(results)
(out/'selected.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
for k,season in enumerate(seasons):
    for (day,proto),(obj,_) in trees.items():obj.hide_render=day!=season
    sc.render.filepath=str(out/(str(k)+'.png'))
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print('DONE',season,sc.render.filepath,flush=True)
