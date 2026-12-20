"""Run on the unmodified V5 .blend in background mode. Never save the edited test scene."""
from pathlib import Path
import bpy, bmesh, csv, sys, math
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import cuiying_v5 as panel

ctx=bpy.context
sc=ctx.scene
panel.register()
assert panel.YUZHONG_PT_campus.poll(ctx)
assert hasattr(bpy.types,'YUZHONG_PT_campus')
op=bpy.ops.yuzhong
cfg=panel.control(sc)
assert len(panel.camera_choices(None,ctx))==114
assert len(panel.group_choices(None,ctx))==231
assert len(panel.chapters(None,ctx))==19

def phase():
    ctx.view_layer.update()
    n=bpy.data.node_groups['四时 · 材质平滑过渡'].nodes
    return next(o for o in n if o.type=='VALUE').outputs[0].default_value

for q in [3.,0.,1.,2.,1.5]:
    assert op.season(phase=q)=={'FINISHED'}
    assert abs(phase()-q)<.001 and not cfg['航线自动换季']
assert op.season(phase=-1.)=={'FINISHED'}
assert cfg['航线自动换季'] and abs(phase())<.001
for j,cam in panel.cameras(sc):
    assert op.view(choice='cam_%d'%j)=={'FINISHED'}
    assert sc.camera==cam,(sc.camera.name,cam.name)
for group in panel.PINS:
    for n,title in group:
        assert op.view(number=n)=={'FINISHED'}
        assert sc.camera.name.startswith('%02d · '%n)
assert op.view(choice='cam_63')=={'FINISHED'}
assert sc.camera['实景镜号']=='099746-07'
frame=(sc.render.resolution_x,sc.render.resolution_y)
assert op.view(choice='cam_114')=={'FINISHED'}
assert sc.camera['实景镜号']=='FIELD-32' and sc.camera['建议画幅']=='4:3'
assert frame==(sc.render.resolution_x,sc.render.resolution_y)
assert op.season(phase=sc.camera['参考季相'])=={'FINISHED'}
assert abs(phase()-sc.camera['参考季相'])<.001
lens=sc.camera.data.lens
assert op.field_format()=={'FINISHED'}
assert sc.camera.data.lens==lens and sc.render.resolution_y==round(.75*frame[0])
assert op.view(number=84)=={'FINISHED'} and panel.FIELD_CROP in sc
assert op.field_format()=={'FINISHED'} and (sc.render.resolution_x,sc.render.resolution_y)==frame
sc.render.resolution_x=1728
sc.render.resolution_y=1014
assert op.field_format()=={'FINISHED'} and sc.render.resolution_y==1296
assert op.route()=={'FINISHED'} and sc.render.resolution_y==1014 and panel.FIELD_CROP not in sc
assert op.view(number=83)=={'FINISHED'} and op.field_format()=={'FINISHED'}
sc.render.resolution_y=912
assert op.view(number=63)=={'FINISHED'} and sc.render.resolution_y==912 and panel.FIELD_CROP not in sc
sc.render.resolution_x,sc.render.resolution_y=frame
print('Optional field output, restore and independent user edits OK',flush=True)
print('Switched 114 views, 12 pin controls and matched season',flush=True)
for k,_,_,j in panel.chapters(None,ctx):
    assert op.moment(choice=k)=={'FINISHED'}
    assert sc.frame_current==j and sc.camera.name==panel.FPV and cfg['航线自动换季']
    assert abs(phase()-cfg['航线季节'])<.001
assert op.route(frame=1)=={'FINISHED'}
for i in [0,16,161,4,230]:
    assert op.group(choice='part_%d'%i)=={'FINISHED'}
    assert len(ctx.selected_objects)==1 and ctx.active_object['编号']==i
print('19 timeline markers and selection of campus components verified',flush=True)
rows=list(csv.DictReader((root/'data/植被布点.csv').open(encoding='utf-8-sig')))
seen={}
for ob in sc.objects:
    if '树种或花带' not in ob:continue
    assert ob.data.attributes['PlantID'].domain=='POINT'
    for vert,idx in zip(ob.data.vertices,ob.data.attributes['PlantID'].data,strict=True):
        j=idx.value
        assert j not in seen
        r=rows[j-1]
        assert r['序号']==str(j) and ob['树种或花带']==r['中文名']
        expected=[float(r[k]) for k in ('东向_m','北向_m','基部高程_m')]
        assert math.dist(ob.matrix_world@vert.co,expected)<.0005
        seen[j]=ob.name
assert len(seen)==len(rows)==29695
for n in (1,2,132,3957,6839,21971,29695):
    assert op.plant(number=n)=={'FINISHED'}
    assert ctx.mode=='EDIT_MESH' and ctx.active_object.name==seen[n]
    mesh=bmesh.from_edit_mesh(ctx.active_object.data)
    assert len([v for v in mesh.verts if v.select])==1
    assert mesh.select_history.active[mesh.verts.layers.int['PlantID']]==n
    bpy.ops.object.mode_set(mode='OBJECT')
assert op.plant(number=29696)=={'CANCELLED'} and ctx.mode=='OBJECT'
panel.unregister()
panel.register()
panel.unregister()
print('Plant IDs, viewport edit selection, unregister and re-registration passed',flush=True)
