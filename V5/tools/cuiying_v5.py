"""Optional sidebar for 萃英山下 V5. No external files, network, preferences or load handlers.
Install this single file from Blender's Add-ons page or run it in the text editor.
The .blend works independently. Test with tests/sidebar.py.
"""
bl_info = {
    'name': '萃英山下 · 榆中校区 V5',
    'author': 'Yuzhong Campus',
    'version': (1, 1, 0),
    'blender': (4, 3, 0),
    'location': '3D View > Sidebar > 榆中',
    'description': '四季切换、航线、实景对位、部件与植物定位',
    'category': '3D View',
}

from array import array
from math import sqrt
import bpy
import bmesh
from bpy.props import EnumProperty, IntProperty, FloatProperty

CONTROL = '00 · 时间与植被 | Seasons'
FPV = '穿越机 · 四季航线 | FPV'
SEASONS = [('春', 3.), ('夏', 0.), ('秋', 1.), ('冬', 2.)]
PINS = [
    [(2, '东门'), (30, '校徽花坛'), (29, '门内')],
    [(17, '闻欣堂'), (27, '匹克球场'), (81, '简易羽网')],
    [(28, '天贺庭院'), (82, '菊园'), (55, '鸟瞰')],
    [(5, '天山堂'), (25, '秦岭堂'), (26, '贺兰堂')],
]
# Keep every dynamic enum string alive for the duration of the add-on. Blender may
# otherwise keep a pointer to the temporary Python string used by its search menu.
_labels = {}


def control(scene):
    obj = scene.objects.get(CONTROL)
    if obj is not None and all(k in obj for k in ['航线自动换季','航线季节','手动季节','视口简化植物']):
        return obj
    return None


def named(key, title, detail, number):
    value = (key, title, detail, number)
    return _labels.setdefault(value, value)


def cameras(scene):
    for cam in scene.objects:
        if cam.type != 'CAMERA' or cam.name == FPV:
            continue
        code, _, text = cam.name.partition(' · ')
        if code.isdecimal() and text:
            yield int(code), cam


def camera_choices(self, context):
    if not context:
        return []
    return [named('cam_%d'%n, cam.name, '从此机位看校园', n)
            for n,cam in sorted(cameras(context.scene),key=lambda q:q[0])]


def group_choices(self, context):
    if not context:
        return []
    pieces = sorted(((o['编号'],o) for o in context.scene.objects
                     if o.type=='MESH' and '编号' in o), key=lambda q:q[0])
    return [named('part_%d'%i, '%03d   %s'%(i,ob.get('名称',ob.name)), '选中部件并居中显示',i)
            for i,ob in pieces]


def chapters(self, context):
    if not context:
        return []
    sc = context.scene
    marks = sorted(sc.timeline_markers,key=lambda m:m.frame)
    fps = sc.render.fps/sc.render.fps_base
    return [named('frame_%d'%m.frame, '%05.2f s   %s'%((m.frame-1)/fps,m.name), '返回航线并自动换季',m.frame)
            for m in marks]


def locate_plant(scene, number):
    # Do not rely on frame order, object order, instance order or global selection.
    for group in scene.objects:
        if group.type!='MESH' or '树种或花带' not in group:
            continue
        values = group.data.attributes.get('PlantID')
        if values is None or values.domain!='POINT' or values.data_type!='INT':
            continue
        ids = array('i',[0])*len(values.data)
        values.data.foreach_get('value',ids)
        if number in ids:
            return group,ids.index(number)
    return None,None


def space(context):
    current = context.space_data
    return current if current and current.type=='VIEW_3D' else None


FIELD_CROP = '_cuiying_field_resolution'


def restore_output(scene):
    """Restore only a height we still own. Preserve subsequent render edits."""
    if FIELD_CROP not in scene:
        return
    old=scene[FIELD_CROP]
    r=scene.render
    if (r.resolution_x,r.resolution_y)==(old[0],old[2]):
        r.resolution_y=old[1]
    del scene[FIELD_CROP]


def look(context, cam):
    if cam.get('建议画幅')!='4:3':
        restore_output(context.scene)
    context.scene.camera = cam
    view = space(context)
    if view and view.region_3d:
        view.camera = cam
        view.region_3d.view_perspective = 'CAMERA'
        # Fit the *displayed border* in the free space left of the sidebar.
        # The camera sensor, lens, render crop and animation remain unchanged.
        w,h=context.area.width,context.area.height
        margins={r.type:r.width for r in context.area.regions if r.type in {'UI','TOOLS'}}
        right=margins.get('UI',0) if view.show_region_ui else 0
        left=margins.get('TOOLS',0) if view.show_region_toolbar else 0
        render=context.scene.render
        ratio=render.resolution_x*render.pixel_aspect_x/(render.resolution_y*render.pixel_aspect_y)
        fit=max(.22,min(1.,.89*min(max(1,w-right-left),max(1,h-100)*ratio)/max(w,h,1)))
        view.region_3d.view_camera_zoom=50*(2*sqrt(fit)-sqrt(2))
        view.region_3d.view_camera_offset=(max(-.25,min(.25,(right-left)/(4*fit*max(w,1)))),0.)
        context.area.tag_redraw()


def focus(context, obj, vertex=None):
    for old in tuple(context.selected_objects):
        old.select_set(False)
    obj.select_set(True)
    context.view_layer.objects.active = obj
    if vertex is not None:
        bpy.ops.object.mode_set(mode='EDIT')
        mesh = bmesh.from_edit_mesh(obj.data)
        mesh.verts.ensure_lookup_table()
        context.tool_settings.mesh_select_mode = (True,False,False)
        mesh.select_history.clear()
        for v in mesh.verts:
            v.select_set(v.index == vertex)
        mesh.select_history.add(mesh.verts[vertex])
        bmesh.update_edit_mesh(obj.data,loop_triangles=False,destructive=False)
    view = space(context)
    if not view or not view.region_3d or bpy.app.background:
        return
    # The presentation viewport starts with its overlays off. A selected
    # contour or vertex must be visible before the visitor begins editing.
    view.overlay.show_overlays=True
    rv = view.region_3d
    if rv.view_perspective=='CAMERA':
        rv.view_perspective='PERSP'
    if vertex is not None:
        v=mesh.verts[vertex]
        size=mesh.verts.layers.float_vector.get('TreeScale')
        h=max(1.,abs(v[size].z)) if size else 2.
        center=obj.matrix_world @ v.co
        center.z+=.46*h
        rv.view_location=center
        rv.view_distance=max(4.,h*2.35)
    else:
        region = next((r for r in context.area.regions if r.type=='WINDOW'),None)
        if region:
            with context.temp_override(area=context.area,region=region):
                if bpy.ops.view3d.view_selected.poll():
                    bpy.ops.view3d.view_selected(use_all_regions=False)


def available(context, obj):
    return (obj is not None and not obj.hide_select and obj.name in context.view_layer.objects
            and obj.visible_get(view_layer=context.view_layer,viewport=space(context)))


class CampusOperator:
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls,context):
        return context.scene is not None and control(context.scene) is not None

    def fail(self,message):
        self.report({'WARNING'},message)
        return {'CANCELLED'}


class Popup:
    bl_property='choice'

    def invoke(self,context,event):
        context.window_manager.invoke_search_popup(self)
        return {'RUNNING_MODAL'}


class YUZHONG_OT_season(CampusOperator,bpy.types.Operator):
    bl_idname='yuzhong.season'
    bl_label='选择季节'
    bl_description='将季节固定在此值，或恢复按航线自动换季'
    phase: FloatProperty(name='季相', default=-1.,min=-1.,max=3.)

    def execute(self,context):
        cfg=control(context.scene)
        if self.phase>=0:
            cfg['手动季节']=float(self.phase)
        cfg['航线自动换季']=self.phase<0
        cfg.update_tag()
        context.view_layer.update()
        return {'FINISHED'}


class YUZHONG_OT_format(CampusOperator,bpy.types.Operator):
    bl_idname='yuzhong.field_format'
    bl_label='匹配走访画幅'
    bl_description='按当前宽度和像素比例调整输出高度，切回其他机位时还原，保留镜头和动画'

    def execute(self,context):
        sc=context.scene
        if FIELD_CROP in sc:
            restore_output(sc)
        elif sc.camera and sc.camera.get('建议画幅')=='4:3':
            r=sc.render
            target=round(.75*r.resolution_x*r.pixel_aspect_x/r.pixel_aspect_y)
            limits=r.bl_rna.properties['resolution_y']
            if not limits.hard_min<=target<=limits.hard_max:
                return self.fail('高度超出允许范围，请先调整宽度或像素比例')
            sc[FIELD_CROP]=[r.resolution_x,r.resolution_y,target]
            r.resolution_y=target
        else:
            return self.fail('请先选择走访机位 83 至 114')
        if sc.camera:
            look(context,sc.camera)
        return {'FINISHED'}


class YUZHONG_OT_view(Popup,CampusOperator,bpy.types.Operator):
    bl_idname='yuzhong.view'
    bl_label='查找机位'
    bl_description='按楼名、编号或视频镜号搜索固定机位，保留当前季节'
    choice: EnumProperty(name='机位',items=camera_choices)
    number: IntProperty(default=0,options={'HIDDEN'})

    def execute(self,context):
        n=self.number or (int(self.choice.split('_')[1]) if self.choice else 0)
        cam=next((o for i,o in cameras(context.scene) if i==n),None)
        if cam is None:
            return self.fail('没有找到该机位，请检查名称前的编号')
        look(context,cam)
        return {'FINISHED'}

    def invoke(self,context,event):
        if self.number:
            return self.execute(context)
        return super().invoke(context,event)


class YUZHONG_OT_route(CampusOperator,bpy.types.Operator):
    bl_idname='yuzhong.route'
    bl_label='返回穿越航线'
    bl_description='切到动画相机，按当前帧自动换季'
    frame: IntProperty(default=0,min=0,options={'HIDDEN'})

    def execute(self,context):
        sc=context.scene
        cam=sc.objects.get(FPV)
        if cam is None or cam.type!='CAMERA':
            return self.fail('未找到穿越机')
        cfg=control(sc)
        cfg['航线自动换季']=True
        cfg.update_tag()
        if self.frame:sc.frame_set(self.frame)
        look(context,cam)
        context.view_layer.update()
        return {'FINISHED'}


class YUZHONG_OT_moment(Popup,CampusOperator,bpy.types.Operator):
    bl_idname='yuzhong.moment'
    bl_label='按地标跳转航线'
    bl_description='在时间线的地标标记中选择一个，切回动画相机和自动换季'
    choice: EnumProperty(name='地标',items=chapters)

    def execute(self,context):
        if not self.choice:
            return self.fail('没有可用的时间线标记')
        return bpy.ops.yuzhong.route(frame=int(self.choice.split('_')[1]))


class SelectionOperator(CampusOperator):
    @classmethod
    def poll(cls,context):
        return context.mode=='OBJECT' and super().poll(context)


class YUZHONG_OT_group(Popup,SelectionOperator,bpy.types.Operator):
    bl_idname='yuzhong.group'
    bl_label='查找校园部件'
    bl_description='输入楼名、部位或部件表编号，选中并居中显示'
    choice: EnumProperty(name='部件',items=group_choices)

    def execute(self,context):
        if not self.choice:return self.fail('请选择部件')
        n=int(self.choice.split('_')[1])
        ob=next((o for o in context.scene.objects if o.type=='MESH' and o.get('编号')==n),None)
        if not available(context,ob):
            return self.fail('未找到可选部件，请先打开相应集合并退出局部视图')
        focus(context,ob)
        return {'FINISHED'}


class YUZHONG_OT_plant(SelectionOperator,bpy.types.Operator):
    bl_idname='yuzhong.plant'
    bl_label='按布点序号选一株'
    bl_description='使用植被布点表的序号，选中该顶点并进入编辑模式'
    number: IntProperty(name='布点序号',min=1,default=1)

    def invoke(self,context,event):
        return context.window_manager.invoke_props_dialog(self,width=280)

    def execute(self,context):
        ob,i=locate_plant(context.scene,self.number)
        if not available(context,ob) or not ob.is_editable or not ob.data.is_editable:
            return self.fail('请核对序号，确认布点网格可见、可编辑')
        focus(context,ob,i)
        self.report({'INFO'},'%d · %s，按 G 移动，Tab 返回物体模式'%(self.number,ob['树种或花带']))
        return {'FINISHED'}


class YUZHONG_PT_campus(bpy.types.Panel):
    bl_label='萃英山下  ·  V5'
    bl_idname='YUZHONG_PT_campus'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='榆中'

    @classmethod
    def poll(cls,context):
        return context.scene is not None and control(context.scene) is not None

    def draw(self,context):
        ui=self.layout
        sc=context.scene
        cfg=control(sc)
        auto=cfg['航线自动换季']
        value=cfg['航线季节'] if auto else cfg['手动季节']
        col=ui.column(align=True)
        col.label(text='季相  %.2f'%value,icon='WORLD')
        row=col.row(align=True)
        row.scale_y=1.24
        for title,phase in SEASONS:
            row.operator('yuzhong.season',text=title,depress=not auto and abs(phase-value)<.001).phase=phase
        col.operator('yuzhong.season',text='跟随航线换季',icon='TIME',depress=auto).phase=-1.
        if not auto:
            col.prop(cfg,'["手动季节"]',text='过渡',slider=True)
        row=col.row(align=True)
        row.prop(cfg,'["视口简化植物"]',text='简化植物')
        row.prop(context.space_data.overlay,'show_overlays',text='叠加层')
        ui.separator()
        box=ui.box()
        box.label(text=sc.camera.name if sc.camera else '选择机位',icon='CAMERA_DATA')
        col=box.column(align=True)
        for pins in PINS:
            row=col.row(align=True)
            for n,title in pins:
                active=sc.camera and sc.camera.name.startswith('%02d · '%n)
                row.operator('yuzhong.view',text=title,depress=bool(active)).number=n
        box.operator('yuzhong.view',text='搜索楼名或镜号',icon='VIEWZOOM')
        if sc.camera and '实景镜号' in sc.camera:
            shot=sc.camera['实景镜号']
            if '视频秒数' in sc.camera:
                box.label(text='%s   %.2f 秒'%(shot,sc.camera['视频秒数']))
            else:
                box.label(text=shot+'   走访  ·  冬季  ·  4∶3')
            box.operator('yuzhong.season',text='采用参考季相',icon='IMAGE_DATA').phase=sc.camera['参考季相']
        if FIELD_CROP in sc:
            box.operator('yuzhong.field_format',text='恢复输出画幅',icon='LOOP_BACK')
        elif sc.camera and sc.camera.get('建议画幅')=='4:3':
            box.operator('yuzhong.field_format',text='匹配 4∶3 画幅',icon='IMAGE_PLANE')
        col=ui.column(align=True)
        col.operator('yuzhong.route',icon='OUTLINER_OB_CAMERA')
        col.operator('yuzhong.moment',text='按地标跳转',icon='MARKER')
        ui.separator()
        ui.label(text='编辑与定位',icon='EDITMODE_HLT')
        col=ui.column(align=True)
        col.operator('yuzhong.group',text='搜索建筑与部件',icon='OBJECT_DATA')
        col.operator('yuzhong.plant',text='按序号定位植株',icon='PARTICLES')
        obj=context.active_object
        if obj and '编号' in obj:
            ui.label(text='部件表  ·  %03d'%obj['编号'])
            ui.label(text=obj.get('名称',obj.name))
            ui.label(text='宽 %.1f   深 %.1f   高 %.1f m'%tuple(obj.dimensions))
        if obj and '树种或花带' in obj:
            ui.label(text='%s  ·  %d 个点'%(obj['树种或花带'],len(obj.data.vertices)))
        if context.mode=='EDIT_MESH':
            if obj and '树种或花带' in obj:
                bm=bmesh.from_edit_mesh(obj.data)
                pt=bm.select_history.active
                ids=bm.verts.layers.int.get('PlantID')
                if ids and isinstance(pt,bmesh.types.BMVert):
                    co=obj.matrix_world @ pt.co
                    ui.label(text='植被序号   %d'%pt[ids])
                    ui.label(text='东 %.2f   北 %.2f   高 %.2f'%tuple(co))
                if context.space_data.shading.type=='SOLID':
                    ui.prop(context.space_data.shading,'show_xray',text='透视被遮挡的布点')
            ui.label(text='G 移动　Tab 返回物体模式',icon='INFO')


classes=(YUZHONG_OT_season,YUZHONG_OT_format,YUZHONG_OT_view,YUZHONG_OT_route,YUZHONG_OT_moment,
         YUZHONG_OT_group,YUZHONG_OT_plant,YUZHONG_PT_campus)


def register():
    for kls in classes:
        bpy.utils.register_class(kls)


def unregister():
    for kls in reversed(classes):
        bpy.utils.unregister_class(kls)
    _labels.clear()


if __name__=='__main__':
    register()
