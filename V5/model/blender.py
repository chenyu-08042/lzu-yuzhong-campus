"""Native Blender 4.3 project: dynamic seasons, point-based vegetation, metric ENU and a matched FPV camera.

Run after finish.py and prepare_blender.py:
    blender -b -t 2 --factory-startup --python-exit-code 7 --python model/blender.py
Only standard Blender nodes, packed images and simple numeric drivers are used by the saved file.
"""
from pathlib import Path
import sys, math, os, time, json
import numpy as np
import bpy
from mathutils import Matrix,Vector,Quaternion
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work';SRC=WORK/'finishes';OUT=ROOT/'assets'
index=json.loads((SRC/'index.json').read_text(encoding='utf8'))
clock=time.monotonic()
def report(*args):print('V5 %5.1fs'%(time.monotonic()-clock),*args,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.name='萃英山下 · 兰州大学榆中校区 V5'
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.0
sc['Credits']=index['credit']
sc['指南']='先读文本「开始漫游」。移动时间线切换季节，或在 00 号控制器的自定义属性中手动调节。'
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.max_bounces=3;sc.cycles.transparent_max_bounces=36
sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2;sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.026
sc.render.resolution_x=2560;sc.render.resolution_y=1440;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.filepath='//frames/Cuiying_'
sc.render.fps=60;sc.render.fps_base=1.
sc.frame_start=1;sc.frame_end=5760;sc.frame_step=1
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.42
sc.display.shading.color_type='VERTEX';sc.display.shading.light='STUDIO'
sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='WORLD'
sc.display.shading.curvature_ridge_factor=.49;sc.display.shading.curvature_valley_factor=.77
sc.render.film_transparent=False
sc.world=bpy.data.worlds.new('四季晴空 · Yuzhong sky')
with np.load(SRC/'camera.npz') as a:track={k:a[k] for k in a.files}
nframe=len(track['p']);assert nframe==sc.frame_end
sheets={}
def folder(label):
    if label in sheets:return sheets[label]
    coll=sheets[label]=bpy.data.collections.new(label)
    sc.collection.children.link(coll)
    return coll
control_folder='00 · 季节控制与相机'
fixed_folder='16 · 取景机位'
proto_folder='17 · 植物原型'
simple_folder='18 · 视口简模'
for h in sorted(set([control_folder,fixed_folder,proto_folder,simple_folder]+[g['cat'] for g in index['groups']+index['plants']])):
    folder(h)
def object_in(label,group,data=None):
    ob=bpy.data.objects.new(label,data);folder(group).objects.link(ob)
    return ob
def animate(obj,path,values,ids=None):
    """Direct F-Curve creation keeps thousands of densely sampled keys inexpensive to edit."""
    if obj.animation_data is None:obj.animation_data_create()
    an=obj.animation_data
    if an.action is None:an.action=bpy.data.actions.new(obj.name[:26]+' · 航线')
    x=np.asarray(values)
    if x.ndim==1:x=x[:,None]
    if ids is None:ids=np.arange(len(x))
    ids=np.asarray(ids,dtype='i4')
    for j in range(x.shape[1]):
        f=an.action.fcurves.new(path,index=j)
        f.keyframe_points.add(len(ids))
        f.keyframe_points.foreach_set('co',np.column_stack((ids+1,x[ids,j])).astype('f4').ravel())
        for k in f.keyframe_points:k.interpolation='LINEAR'
        f.update()
control=object_in('00 · 时间与植被 | Seasons',control_folder)
control.empty_display_type='PLAIN_AXES';control.empty_display_size=2.4;control.location=(513,-112,8.8)
control['航线自动换季']=True
control['手动季节']=1.
control['航线季节']=0.
control['视口简化植物']=True
control.id_properties_ui('手动季节').update(min=0.,max=3.,precision=3,description='关闭自动换季后使用。0 夏，1 秋，2 冬，3 春')
control.id_properties_ui('航线季节').update(min=0.,max=3.,precision=3,description='由航线驱动。0 夏，1 秋，2 冬，3 春')
control.id_properties_ui('航线自动换季').update(description='关闭后由手动季节控制植被、天空和建筑积雪')
control.id_properties_ui('视口简化植物').update(description='视口采用低面数植被。F12 渲染始终使用精细枝叶')
weather_keys=np.unique(np.r_[0,np.flatnonzero(np.gradient(track['season'])!=0),nframe-1])
animate(control,'["航线季节"]',track['season'],weather_keys)
def driver(socket,key=None):
    f=socket.driver_add('default_value');d=f.driver
    d.type='SCRIPTED'
    pairs=[('a',key)] if key else [('a','航线自动换季'),('b','航线季节'),('c','手动季节')]
    for var,prop in pairs:
        v=d.variables.new();v.name=var;v.type='SINGLE_PROP'
        v.targets[0].id=control;v.targets[0].data_path='["'+prop+'"]'
    d.expression='a' if key else 'a*b+(1-a)*c'
def node(tree,t,x,y,label=None):
    n=tree.nodes.new(t);n.location=(x,y)
    if label:n.label=label
    return n
def wire(nt,src,dst):nt.links.new(src,dst)
def packed(path,name):
    im=bpy.data.images.load(str(path),check_existing=True);im.name=name
    im.pack();im.filepath='//embedded/'+path.name
    return im
def mixing_group():
    group=bpy.data.node_groups.new('四时 · 材质平滑过渡','ShaderNodeTree')
    for label in ['夏','秋','冬','春']:
        group.interface.new_socket(name=label,in_out='INPUT',socket_type='NodeSocketColor')
    group.interface.new_socket(name='四时',in_out='OUTPUT',socket_type='NodeSocketColor')
    inlet=node(group,'NodeGroupInput',-865,15)
    out=node(group,'NodeGroupOutput',435,80)
    value=node(group,'ShaderNodeValue',-835,449,'季节 0–3');driver(value.outputs[0])
    prior=inlet.outputs[0]
    for j in range(3):
        sub=node(group,'ShaderNodeMath',-578+j*297,457);sub.operation='SUBTRACT';sub.use_clamp=True
        sub.inputs[1].default_value=float(j);wire(group,value.outputs[0],sub.inputs[0])
        mix=node(group,'ShaderNodeMixRGB',-575+j*297,101);mix.blend_type='MIX'
        wire(group,sub.outputs[0],mix.inputs[0]);wire(group,prior,mix.inputs[1]);wire(group,inlet.outputs[j+1],mix.inputs[2])
        prior=mix.outputs[0]
    wire(group,prior,out.inputs[0])
    return group
phases=mixing_group()
atlas=packed(WORK/'atlas.png','枝叶 · 1536 × 1536')
materials={}
season_layers=['01_Summer','02_Autumn','03_Winter','04_Spring']
def shade(k):
    if k in materials:return materials[k]
    name,rough,metal=index['materials'][str(k)] if k!=41 else ('预览植被',.865,0.)
    m=materials[k]=bpy.data.materials.new(f'{k:02d} · {name}')
    m.diffuse_color=(.26,.39,.12,1.) if k>29 else (.47,.46,.428,1.)
    m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    out=node(nt,'ShaderNodeOutputMaterial',755,82)
    bs=node(nt,'ShaderNodeBsdfPrincipled',383,103)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    mix=node(nt,'ShaderNodeGroup',-572,230,'夏 · 秋 · 冬 · 春');mix.node_tree=phases
    for j,nm in enumerate(season_layers):
        attr=node(nt,'ShaderNodeVertexColor',-848,386-161*j);attr.layer_name=nm
        wire(nt,attr.outputs['Color'],mix.inputs[j])
    rgb=mix.outputs[0]
    if k in index['mask']:
        tex=node(nt,'ShaderNodeTexImage',-510,-165,'枝叶图集');tex.image=atlas;tex.interpolation='Linear';tex.extension='EXTEND'
        combine=node(nt,'ShaderNodeMixRGB',-72,191,'枝叶明暗');combine.blend_type='MULTIPLY';combine.inputs[0].default_value=1.
        wire(nt,rgb,combine.inputs[1]);wire(nt,tex.outputs['Color'],combine.inputs[2])
        rgb=combine.outputs[0]
        alpha=node(nt,'ShaderNodeMath',-61,-193,'透空轮廓');alpha.operation='GREATER_THAN'
        alpha.inputs[1].default_value=(48 if k==33 else 105)/255.
        wire(nt,tex.outputs['Alpha'],alpha.inputs[0]);wire(nt,alpha.outputs[0],bs.inputs['Alpha'])
        if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
        if k not in (33,36):
            wire(nt,rgb,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.11
    if k==5 or k==16:
        wire(nt,rgb,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.79 if k==5 else .22
    wire(nt,rgb,bs.inputs['Base Color'])
    wire(nt,bs.outputs['BSDF'],out.inputs['Surface'])
    return m
def add_attr(mesh,name,fmt,domain,prop,arr):
    attr=mesh.attributes.new(name,fmt,domain)
    attr.data.foreach_set(prop,np.ascontiguousarray(arr).ravel())
    return attr
def create_mesh(name,v,t,mats,c,domain='POINT',uv=None,life=None):
    me=bpy.data.meshes.new(name)
    nv=len(v);nt=len(t)
    me.vertices.add(nv);me.vertices.foreach_set('co',np.ascontiguousarray(v,'f4').ravel())
    me.loops.add(3*nt);me.loops.foreach_set('vertex_index',np.ascontiguousarray(t,'i4').ravel())
    me.polygons.add(nt);me.polygons.foreach_set('loop_start',np.arange(0,3*nt,3,dtype='i4'))
    me.update(calc_edges=True)
    ids,local=np.unique(mats,return_inverse=True)
    for k in ids:me.materials.append(shade(int(k)))
    me.polygons.foreach_set('material_index',local.astype('i4').ravel())
    smooth=np.isin(mats,[4,12,23,30,39,41])
    me.polygons.foreach_set('use_smooth',smooth)
    n=len(c)
    rgba=np.ones((n,4),'f4')
    for k,layer in enumerate(season_layers):
        rgba[:,:3]=c[:,k,:]*(1/255.)
        value=me.color_attributes.new(name=layer,type='BYTE_COLOR',domain=domain)
        value.data.foreach_set('color_srgb',rgba.ravel())
    me.color_attributes.active_color_index=0;me.color_attributes.render_color_index=0
    if uv is not None:
        un=me.uv_layers.new(name='LeafUV')
        coords=uv[t.ravel()].copy();coords[:,1]=1.-coords[:,1]
        un.data.foreach_set('uv',np.ascontiguousarray(coords,'f4').ravel())
    if life is not None:
        add_attr(me,'SeasonRange','FLOAT_VECTOR','FACE','vector',life)
    me.update()
    return me

def architecture():
    # Retain the original welded topology. Each face corner receives the same colour as the GLB.
    with np.load(WORK/'campus.npz') as fm:
        v=fm['vertices'];f=fm['faces'];m=fm['materials'];groups=fm['groups']
    order=groups.argsort(kind='stable')
    edges=np.r_[0,np.cumsum(np.bincount(groups))]
    total=0
    for g in index['groups']:
        i=g['id'];name=g['name']
        ix=order[edges[i]:edges[i+1]]
        geo=f[ix];mt=m[ix]
        if np.any(mt==12):
            select=np.flatnonzero(mt==12)
            _,first=np.unique(np.sort(geo[select],axis=1),axis=0,return_index=True)
            keep=mt!=12;keep[select[first]]=True
            geo=geo[keep];mt=mt[keep]
        ids,rev=np.unique(geo.ravel(),return_inverse=True)
        points=v[ids]
        tri=rev.reshape(-1,3).astype('i4')
        colors=np.empty((len(tri),3,4,3),'u1')
        with np.load(SRC/f'group{i:03d}.npz') as item:
            for k in g['mats']:
                colors[mt==k]=item['c'+str(k)][item['t'+str(k)]]
        origin=np.array(g['origin'],'f4')
        mesh=create_mesh(name,points-origin,tri,mt,colors.reshape(-1,4,3),'CORNER')
        obj=object_in(name,g['cat'],mesh);obj.location=origin
        obj['名称']=name;obj['编号']=i
        total+=len(tri)
    assert total==index['staticTriangles'],(total,index['staticTriangles'])
    report('Welded campus topology',total,'triangles')
def set_attr_node(nt,name,kind,x,y):
    a=node(nt,'GeometryNodeInputNamedAttribute',x,y,name)
    a.data_type=kind;a.inputs['Name'].default_value=name
    return a.outputs['Attribute']
def botany_tree():
    # Each template is evaluated and defoliated once. Instances share the evaluated mesh.
    nt=bpy.data.node_groups.new('校园植物 · 枝叶生长、落叶与实例','GeometryNodeTree')
    nt.is_modifier=True
    for name,kind in [('布点','NodeSocketGeometry'),('枝叶','NodeSocketObject'),('简模','NodeSocketObject')]:
        nt.interface.new_socket(name=name,in_out='INPUT',socket_type=kind)
    nt.interface.new_socket(name='植物',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    inlet=node(nt,'NodeGroupInput',-1440,712);out=node(nt,'NodeGroupOutput',916,565)
    get=node(nt,'GeometryNodeObjectInfo',-1100,453,'详细原型')
    lite=node(nt,'GeometryNodeObjectInfo',-1100,201,'简模原型')
    for j,entry in enumerate([get,lite]):
        entry.transform_space='ORIGINAL'
        entry.inputs['As Instance'].default_value=False
        wire(nt,inlet.outputs[1+j],entry.inputs['Object'])
    viewport=node(nt,'GeometryNodeIsViewport',-1396,959)
    test=node(nt,'FunctionNodeBooleanMath',-1147,920,'编辑时减少面数')
    test.operation='AND'
    wire(nt,viewport.outputs[0],test.inputs[0]);driver(test.inputs[1],'视口简化植物')
    switch=node(nt,'GeometryNodeSwitch',-828,646,'F12 使用真实枝叶')
    switch.input_type='GEOMETRY'
    wire(nt,test.outputs[0],switch.inputs['Switch'])
    wire(nt,get.outputs['Geometry'],switch.inputs['False'])
    wire(nt,lite.outputs['Geometry'],switch.inputs['True'])
    bounds=set_attr_node(nt,'SeasonRange','FLOAT_VECTOR',-990,-201)
    axes=node(nt,'ShaderNodeSeparateXYZ',-712,-205,'开始、结束、反相');wire(nt,bounds,axes.inputs[0])
    value=node(nt,'ShaderNodeValue',-759,22,'季节 0–3')
    driver(value.outputs[0])
    cond=[]
    for i,op in enumerate(['GREATER_THAN','LESS_THAN']):
        q=node(nt,'ShaderNodeMath',-479,53-i*228);q.operation=op
        wire(nt,value.outputs[0],q.inputs[0]);wire(nt,axes.outputs[i],q.inputs[1]);cond.append(q)
    inside=node(nt,'FunctionNodeBooleanMath',-234,11);inside.operation='AND'
    for j,q in enumerate(cond):wire(nt,q.outputs[0],inside.inputs[j])
    inv=node(nt,'FunctionNodeBooleanMath',-18,24,'春花、秋叶反相');inv.operation='XOR'
    wire(nt,inside.outputs[0],inv.inputs[0]);wire(nt,axes.outputs[2],inv.inputs[1])
    delete=node(nt,'GeometryNodeDeleteGeometry',185,446,'按季节修剪');delete.domain='FACE';delete.mode='ALL'
    wire(nt,switch.outputs[0],delete.inputs['Geometry']);wire(nt,inv.outputs[0],delete.inputs['Selection'])
    w=set_attr_node(nt,'TreeScale','FLOAT_VECTOR',198,-201)
    yaw=set_attr_node(nt,'Orientation','FLOAT_VECTOR',-17,219)
    rot=node(nt,'FunctionNodeEulerToRotation',200,166);wire(nt,yaw,rot.inputs[0])
    plant=node(nt,'GeometryNodeInstanceOnPoints',522,641,'逐株放置')
    wire(nt,inlet.outputs[0],plant.inputs['Points'])
    wire(nt,delete.outputs[0],plant.inputs['Instance'])
    wire(nt,rot.outputs[0],plant.inputs['Rotation']);wire(nt,w,plant.inputs['Scale'])
    wire(nt,plant.outputs[0],out.inputs[0])
    return nt
def plant():
    nt=botany_tree()
    with np.load(SRC/'placed.npz') as a:inst=a['instances'];zones=a['zones']
    src_keys=[a.identifier for a in nt.interface.items_tree if a.in_out=='INPUT']
    total=0
    for i,batch in enumerate(index['plants']):
        name=batch['name'];species=batch['species']
        templates=[]
        with np.load(SRC/f'template{i:03d}.npz') as f:
            for group,suffix,pr in [(proto_folder,' · 精细','hi_'),(simple_folder,' · 简化','lo_')]:
                if pr+'v' not in f:
                    templates.append(None);continue
                label=name+suffix
                v,t,m,c,u,life=(f[pr+k] for k in 'vtmcug')
                mesh=create_mesh(label,v,t,m,c,uv=u if pr=='hi_' else None,life=life)
                obj=object_in(label,group,mesh)
                obj.hide_render=True;templates.append(obj)
        ids=np.asarray(batch['ids'],'i4')
        n=len(ids);values=inst[ids]
        pm=bpy.data.meshes.new(name+' · 布点')
        pm.vertices.add(n);pm.vertices.foreach_set('co',np.ascontiguousarray(values[:,:3]).ravel())
        add_attr(pm,'TreeScale','FLOAT_VECTOR','POINT','vector',values[:,3:6])
        angles=np.zeros((n,3),'f4');angles[:,2]=values[:,6]
        add_attr(pm,'Orientation','FLOAT_VECTOR','POINT','vector',angles)
        add_attr(pm,'PlantID','INT','POINT','value',ids+1)
        pm.update()
        obj=object_in(name,batch['cat'],pm)
        obj['树种或花带']=index['species'][species]
        obj['株数或丛数']=n
        obj['区域']='、'.join(sorted(set(zones[ids])))
        obj['提示']='编辑模式移动顶点即可移动植株。缩放与朝向通过 TreeScale 和 Orientation 属性控制。'
        mod=obj.modifiers.new('四季 · 植物实例','NODES');mod.node_group=nt
        for prop,source in zip(src_keys[1:],templates):
            if source is not None:mod[prop]=source
        total+=n
    bpy.context.view_layer.update()
    for group in (proto_folder,simple_folder):
        grp=sheets[group];grp.hide_render=True
        for obj in grp.objects:obj.hide_set(True)
    report(total,'botanical placements in',len(index['plants']),'batches')

def lighting():
    world=sc.world;world.use_nodes=True
    nt=world.node_tree;nt.nodes.clear()
    out=node(nt,'ShaderNodeOutputWorld',696,207)
    sky=node(nt,'ShaderNodeGroup',-303,308,'四季天空');sky.node_tree=phases
    tint=node(nt,'ShaderNodeGroup',-310,18,'间接光');tint.node_tree=phases
    for j,rgb in enumerate([(.354,.481,.666),(.323,.435,.632),(.493,.599,.746),(.379,.51,.641)]):
        env=node(nt,'ShaderNodeTexEnvironment',-817,742-291*j,season_layers[j])
        env.image=packed(SRC/f'sky{j}.jpg',season_layers[j]+' · 榆中晴空')
        env.interpolation='Linear';env.projection='EQUIRECTANGULAR'
        wire(nt,env.outputs[0],sky.inputs[j])
        tint.inputs[j].default_value=(*rgb,1.)
    path=node(nt,'ShaderNodeLightPath',-313,667)
    mix=node(nt,'ShaderNodeMixRGB',42,243)
    wire(nt,path.outputs['Is Camera Ray'],mix.inputs[0])
    wire(nt,tint.outputs[0],mix.inputs[1]);wire(nt,sky.outputs[0],mix.inputs[2])
    bg=node(nt,'ShaderNodeBackground',417,206);bg.inputs['Strength'].default_value=.96
    wire(nt,mix.outputs[0],bg.inputs[0]);wire(nt,bg.outputs[0],out.inputs[0])
    light=bpy.data.lights.new('榆中 · 日光',type='SUN')
    sun=object_in('太阳 · 四季角度',control_folder,light)
    sun.location=(315,-283,315)
    sun.data.energy=3.9;sun.data.angle=math.radians(1.162);sun.rotation_mode='XYZ'
    dirs=[(.67,-.55,.839),(.78,-.48,.523),(.83,-.64,.489),(.67,-.53,.75)]
    angles=np.array([Vector(d).to_track_quat('Z','Y').to_euler('XYZ') for d in dirs])
    angles=np.unwrap(angles,axis=0)
    def keyed(obj,path,values,component=-1):
        # Use simple arithmetic drivers so manual season overrides also move the sun.
        curve=obj.driver_add(path) if component<0 else obj.driver_add(path,component)
        d=curve.driver;d.type='SCRIPTED'
        for v,k in [('a','航线自动换季'),('b','航线季节'),('c','手动季节')]:
            var=d.variables.new();var.name=v;var.type='SINGLE_PROP'
            var.targets[0].id=control;var.targets[0].data_path='["'+k+'"]'
        d.expression='%.8f'%values[0]+''.join('+(%.8f)*min(max(a*b+(1-a)*c-%d,0),1)'%(values[i+1]-values[i],i) for i in range(3))
    sunlight=np.array([[1.26,1.15,.962],[1.39,1.101,.768],[.923,.926,.948],[1.336,1.17,1.005]])
    intensity=sunlight.max(axis=1)
    keyed(light,'energy',intensity*math.pi)
    keyed(light,'angle',np.radians([.84,.97,1.57,.86]))
    for idx in range(3):
        keyed(sun,'rotation_euler',angles[:,idx],idx)
        keyed(light,'color',sunlight[:,idx]/intensity,idx)
    # The fog is a compositor operation. Do not burden the entire valley with a volume.
    bpy.context.view_layer.use_pass_mist=True;bpy.context.view_layer.use_pass_z=True
    world.mist_settings.start=25;world.mist_settings.depth=2920;world.mist_settings.falloff='LINEAR'
    sc.use_nodes=True;tree=sc.node_tree;tree.nodes.clear()
    src=node(tree,'CompositorNodeRLayers',-734,184,'渲染层')
    near=node(tree,'CompositorNodeMath',-409,-225,'保留直接可见的天空');near.operation='LESS_THAN'
    near.inputs[1].default_value=9800
    wire(tree,src.outputs['Depth'],near.inputs[0])
    cov=node(tree,'CompositorNodeMath',-211,-39);cov.operation='MULTIPLY'
    wire(tree,src.outputs['Mist'],cov.inputs[0]);wire(tree,near.outputs[0],cov.inputs[1])
    density=node(tree,'CompositorNodeMath',-14,-180);density.operation='MULTIPLY';density.inputs[1].default_value=.67
    wire(tree,cov.outputs[0],density.inputs[0])
    air=node(tree,'CompositorNodeMixRGB',245,224,'山间空气透视')
    wire(tree,density.outputs[0],air.inputs[0]);wire(tree,src.outputs['Image'],air.inputs[1])
    air.inputs[2].default_value=(.682,.775,.925,1.)
    final=node(tree,'CompositorNodeComposite',549,240);wire(tree,air.outputs[0],final.inputs[0])
def cameras():
    cam_holder=bpy.data.cameras.new('穿越机 · 变焦')
    cam_holder.sensor_width=36.;cam_holder.sensor_fit='HORIZONTAL';cam_holder.clip_start=.1;cam_holder.clip_end=12000.
    cam_holder.passepartout_alpha=1.
    cam=object_in('穿越机 · 四季航线 | FPV',control_folder,cam_holder)
    cam.rotation_mode='QUATERNION'
    animate(cam,'location',track['p'])
    animate(cam,'rotation_quaternion',track['quat'][:,[3,0,1,2]])
    animate(cam_holder,'lens',18./np.tan(np.radians(track['fov'])*.5))
    sc.camera=cam
    for entry in index['cameras']:
        label=entry['name']
        data=bpy.data.cameras.new(label)
        data.lens=18./math.tan(math.radians(entry['fov'])*.5);data.sensor_fit='HORIZONTAL';data.sensor_width=36.
        data.clip_start=.1;data.clip_end=12000;data.display_size=1.2;data.passepartout_alpha=1.
        ob=object_in(label,fixed_folder,data)
        ob.location=entry['p'];ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=Matrix(entry['r']).to_quaternion()
        if 'take' in entry:
            ob['实景镜号']=entry['take']
            if 'seconds' in entry:ob['视频秒数']=entry['seconds']
            else:
                ob['建议画幅']='4:3'
                ob['取景记录']=entry['note']
            ob['参考季相']=entry['phase']
            ob['估算方位角']=entry['bearing']
            ob['估算下俯角']=entry['down']
            ob['横滚角']=entry['roll']
    story=json.loads((ROOT/'film/story.json').read_text(encoding='utf-8'))
    assert story['frames']==nframe and story['fps']==sc.render.fps
    for sec,_,label in story['captions']:
        sc.timeline_markers.new(label,frame=round(sec*60)+1)
    report('Camera',nframe,'frames,',len(index['cameras']),'additional views')
def guide():
    data=bpy.data.texts.new('开始漫游 · Read me')
    data.write(f'''萃英山下    兰州大学榆中校区  V5
─────────────────────────────────
Blender 4.3.2 / Cycles     米制     东 X、北 Y、高程 Z

01   时间与天气
选中 00 号控制器，在物体属性面板的「自定义属性」中选择自动换季或手动季节。
0 为盛夏，1 为金秋，2 为雪冬，3 为春日。两个整数之间平滑过渡。
自动换季时，按空格或拖动时间线预览航线。全片 5,760 帧，60 帧每秒。直线加速，在入口和塔楼前收速，96 秒贯穿四季。
第 1、2,300、4,440、5,600 帧可分别查看四季。切换材质预览或按 F12 查看实际季节色。
工作台的实体模式使用夏季的顶点色。叶片显隐和落叶树的冬季枝干随时间变化。

02   编辑
建筑、运动场和园林按名称分开。群雕八个人物可以单独移动和修改。
11 至 15 号集合是布点网格。选中植物组后按 Tab，移动顶点即可调整植物位置。
每个点的 TreeScale、Orientation 和 PlantID 表示缩放、朝向及编号。
17、18 号集合中的原型默认隐藏，Alt H 可以临时显示原型，编辑完成后请再次隐藏。
关闭「视口简化植物」可查看精细枝叶。正式渲染总是采用精细几何体。
贴图均已打包。材质颜色、四季角度和换季逻辑使用 Blender 内置节点与数值驱动。

03   镜头与输出
小键盘 0 进入穿越机。16 号集合有 {len(index["cameras"])} 个固定机位，选中后按 Ctrl 加小键盘 0 切换。
名称含「对位」的 25 台相机按视频估算。自定义属性里有镜号、秒数、方位和季相。
编号 83 至 114 的 FIELD 相机依照雪后走访顺序设置。建议切换到冬季并用 4∶3 画幅查看。
切换相机时不会改动影片输出尺寸。
镜号末尾从 00 起算。季相数值 0 到 3 依次为夏、秋、冬、春，过渡期为小数。
切换固定机位不会自动改季节。机位为模型相对位置，不能作为实地拍摄坐标使用。
F12 出图。渲染动画写入相对目录 frames。更换目录前请确认磁盘空间。
随项目交付的电影采用独立光线追踪程序，光照、风雪与景深会和 Cycles 有所不同。
当前为校园外景艺术复原。尺寸、部分建筑细节与树种分布含推定，不能用于实地导航。

'''+index['credit'])
def layout():
    sc.frame_set(1)
    bpy.context.view_layer.objects.active=control;control.select_set(True)
    # Open at a familiar three-quarter view of the clock tower. Keep editing gizmos unobtrusive.
    spot=Vector((223.,-110.,19.))
    eye=Vector((585.,-271.,119.))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.clip_start=.18;view.clip_end=13500.
                view.overlay.show_overlays=False;view.show_region_ui=False
                view.show_gizmo=True;view.show_gizmo_navigate=True
                view.shading.type='SOLID';view.shading.light='STUDIO';view.shading.color_type='VERTEX'
                view.shading.show_cavity=True;view.shading.cavity_type='WORLD'
                view.shading.show_shadows=True;view.shading.show_specular_highlight=False
                view.shading.background_type='VIEWPORT';view.shading.background_color=(.49,.666,.84)
                r=view.region_3d;r.view_perspective='PERSP'
                r.view_rotation=(spot-eye).to_track_quat('-Z','Y')
                r.view_location=spot;r.view_distance=(spot-eye).length
            if area.type=='TEXT_EDITOR':
                area.spaces.active.text=bpy.data.texts['开始漫游 · Read me']
def main():
    report('Begin')
    architecture()
    plant()
    lighting()
    cameras()
    guide()
    layout()
    report('Components',len(sc.objects),'meshes',len(bpy.data.meshes),'materials',len(materials))
    assert len(bpy.data.cameras)==len(index['cameras'])+1
    assert all(im.packed_file for im in bpy.data.images if im.type=='IMAGE' and im.source=='FILE')
    OUT.mkdir(exist_ok=True)
    filename=OUT/'萃英山下-四季.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(filename),compress=True,relative_remap=False)
    report(filename,'%.2f MiB'%(filename.stat().st_size/2**20))
if __name__=='__main__':main()
