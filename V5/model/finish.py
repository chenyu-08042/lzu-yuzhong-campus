"""Bake per-corner surface palettes, normals and camera bases for portable DCC assets.

The small-scale procedural lighting in film/shading.hpp is evaluated at every camera sample.
Here each vertex stores the common, direction-independent material finish in four seasons.
Surfaces remain fully relightable. The GLB files need no custom shader or external texture.
"""
from common import *
import flora
from flora import WOOD,DECIDUOUS,NEEDLE,FINE,SPRING,HEDGE,FALL,FLOWER,HERB,CORE
from scipy.spatial.transform import Rotation
from PIL import Image
from collections import Counter
SWARD=40
COLOR_MATS={k:v for k,v in enumerate(MATS)}
for i,src in enumerate([
    ('树皮与枝干',.92,0),('阔叶',.87,0),('松柏针叶',.82,0),('细枝',.89,0),('春日花枝',.87,0),
    ('绿篱叶片',.88,0),('路边落叶',.94,0),('花瓣',.85,0),('花带茎叶',.88,0),
    ('绿篱内部',.89,0),('草茎',.91,0)]):COLOR_MATS[i+30]=src
CUT={DECIDUOUS,NEEDLE,FINE,SPRING,HEDGE,FALL,FLOWER,HERB,SWARD}
SURF=WORK/'finishes'
SURF.mkdir(exist_ok=True)
VERSION='萃英山下 · 兰州大学榆中校区四季漫游 V5'
BASE_CREDIT=CREDIT.replace('榆中校区 · 从东门到萃英山',VERSION)
def normalize(a):
    m=np.linalg.norm(a,axis=-1,keepdims=True)
    return np.where(m>1e-15,a/np.maximum(1e-15,m),np.array([0,0,1],a.dtype))
def average(a,k,n):
    a=np.asarray(a)
    v=np.stack([np.bincount(k,weights=j,minlength=n) for j in a.T],-1).astype('f4')
    return v/np.maximum(1,np.bincount(k,minlength=n))[:,None].astype('f4')
def ease(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)
def ramp(a,b,x):
    return ease((x-a)/(b-a))
def blend(a,b,w):
    return a+(np.asarray(b,dtype='f4')-a)*np.asarray(w,dtype='f4')[...,None]
def sat8(c):
    return np.clip(np.rint(c*255.),0.,255.).astype('u1')
def crumble(x,y,seed=0):
    # Smooth value field. DCC versions share the same world units, slopes and light direction.
    i=np.floor(x).astype('i4')
    j=np.floor(y).astype('i4')
    a=ease(x-i);b=ease(y-j)
    def h(u,v):
        r=(u.astype('u4')*np.uint32(0x31848bab)) ^ (v.astype('u4')*np.uint32(0x71b2d63d)) ^ np.uint32(seed+7)
        r^=r>>16
        r*=np.uint32(0x7feb352d)
        r^=r>>15
        r*=np.uint32(0x846ca68b)
        r^=r>>16
        return r.astype('f4')*np.float32(1./4294967296.)
    return ((h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b).astype('f4')
def field(x,y):
    return crumble(x,y)*.56+crumble(x*2.07,y*2.07,7)*.28+crumble(x*4.13,y*4.13,24)*.16
def category(name):
    if name.startswith('18b') or name.startswith('18c'):return '05 · 坚守与奋斗'
    k=int(name[:2])
    if 50<=k<=59:return '19 · 地形衔接与台地'
    if 60<=k:return '20 · 校外街区与远景'
    if k==0:return '01 · 萃英山与盆地'
    if name.startswith(('34a','34b','34c','20b')):return '04 · 校门与教学建筑'
    if k<=2:return '02 · 道路和广场'
    if k<10:return '03 · 运动场地'
    if k<20:return '04 · 校门与教学建筑'
    if k<24:return '06 · 场馆与院落'
    if k<30:return '07 · 餐厅与连桥'
    if k in (30,34):return '08 · 学生公寓'
    if k<40:return '09 · 配套与住宅'
    return '10 · 园林与小品'
def class_for_plant(s):
    if s<=5:return '11 · 落叶乔木'
    if s<=7:return '12 · 常绿乔木'
    if s<=10:return '13 · 绿篱与造型灌木'
    if s<=13:return '14 · 花境'
    return '15 · 草地与落叶'
def local_origin(V):
    center=(V.max(0)+V.min(0))*.5
    center[2]=V[:,2].min()
    return np.round(center,1)
def surface_colors(p,n,c,ao,m):
    x,y,z=p.T;nz=n[:,2];up=ramp(.46,.86,nz)
    # V4 saves AO as a multiplicative sRGB quantity with a conservative shadow floor.
    ao=.13+.87*(ao.astype('f4')/255.)
    c=c.astype('f4')/255.
    weather=None;winter=np.array([.949,.955,.972],'f4')
    snow=up.copy()
    if m in (TERRAIN,TURF):
        a=field(x*.078,y*.085)
        b=crumble(x*.331,y*.36)
        u=field(x*1.41,y*1.41)
        g=1.+.19*(a-.49)+.11*(b-.5)+.13*(u-.5)-.019*np.cos(x*.937-y*.04+a*.274)
        c*=g[:,None]
        weather=[c*[.943,.961,.943],c*[1.169,.96,1.02],np.broadcast_to([.648,.521,.307],c.shape).copy(),c*[1.054,1.03,.966]]
        snow=ramp(.074,.89,snow*(1.+(a-.5)*1.38+(u-.5)*.67))
        tufts=.33*(a-.5)+.17*(b-.5)+.405*(u-.46)
        snow*=.207+.748*ramp(-.167,.108,tufts+.092)
        winter=np.array([.924,.947,.98])*(.953+.087*b+.066*(u-.5))[:,None]
    elif m==RIDGE:
        f=field((x+.35*y)*.063,y*.081+z*.043)
        st=crumble(z*.54,x*.088+y*.087)
        v=crumble(x*.783,y*1.08+z*.414)
        a=ramp(.23,.76,.35+f*.67-.51*(c[:,0]-c[:,1])*6.2+.27*(v-.47))
        spr=blend(c*[.94,.987,.98],[.373,.547,.252],a*.78)
        summer=blend(c*[.93,.99,.97],[.234,.378,.182],a*.68)
        light=(.718+f*.374+.181*st+.21*(v-.52))[:,None]
        weather=[q*light for q in [summer,c,np.array([.49,.413,.366]),spr]]
        snow=ramp(.14,.793,nz*.827+.92*(f-.57)+.741*(v-.527)+.426*(st-.556))
        winter=np.array([.916,.931,.962])*(.911+.177*v)[:,None]
    elif m==ROCK:
        c*=np.expand_dims(.95+.12*crumble(x*.667+y*.568,z*1.11),1)
        snow*=.81
    elif m==GLASS:
        a=y*n[:,0]-x*n[:,1]
        c*=np.expand_dims(.81+.193*crumble(np.floor(a*.479)*1.33,np.floor((z+.71)*.284)*1.06),1)
        c[c[:,1]>c[:,0]*1.275]*=[.821,1.04,1.08]
        snow*=.71
    elif m==WATER:
        winter=[.63,.824,.861]
    elif m==BRONZE:
        patina=field(x*8.53+z*3.1,y*8.76-z*2.88)
        c=blend(c,[.212,.334,.295],ramp(.456,.799,patina)*.647)
        c*=np.expand_dims(.912+.171*crumble(38*x+y,44*y+z*31.),1)
        winter=[.838,.87,.917]
        snow=ramp(.63,.99,nz)
    elif m==LEAF:
        c*=[.87,.978,.94]
        snow*=.87
    elif m==PLANTING:
        c*=.86
        snow*=.03 # Dark shrubs draw the large characters against the lit hillside.
    elif m==METAL:
        snow*=.808
    elif m in (FLAG,LIGHT,SCREEN,TYPE):snow*=0
    elif m==ROAD:
        road=c[:,0]<.52
        w=crumble(x*.139+.025*y,y*.26)
        c[road]*=[.897,.889,.88]
        from winter_road import cover
        snow*=np.where(road,cover(x,y,w,crumble,ramp),.38)
    elif m==TILE:snow*=.887+.091*crumble(x*.221,y*.151)
    elif m==SPORT:
        swept=(x>-103.)&(x<-77.)&(y>77.)&(y<127.)
        snow*=np.where(swept,.045+.115*crumble(x*.139+.025*y,y*.26),.71)
    elif m==PATH:
        c[c[:,0]>.76]*=[.974,.979,.983]
        patch=ramp(.295,.736,.59*crumble(x*.46,y*.46)+.41*crumble(2.77*x+.39*y,3.06*y))
        west=(x>-176.)&(x<-145.)&(y>78.)&(y<132.)
        snow*=np.where(west,.523+.45*patch,.115+.738*patch)
    elif m in (BRICK,CLAD,MASON):
        if m==BRICK:c*=1.025
        snow*=np.where((nz>.61)&(z<24),.79,np.where(nz<.63,.16,1.))
    if weather is None:weather=[c,c,c,c]
    weather[2]=blend(weather[2],winter,snow)
    return np.stack([sat8(k*ao[:,None]) for k in weather],1)
def normals(v,f,smooth=False):
    p=v[f]
    norm=normalize(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    if smooth:return normalize(average(np.repeat(norm,3,axis=0),f.ravel(),len(v)))[f.ravel()]
    return np.repeat(norm,3,axis=0)
def one_surface(v,f,c,ao,m):
    # Collapse exactly repeated face corners but retain hard edges, paint breaks and UV seams.
    # A few coincident faces can survive the final collapse of a bronze triangle strip.
    # Remove them here, before evaluating vertex normals, also for strict DCC importers.
    if m==BRONZE:
        _,first=np.unique(np.sort(f,axis=1),axis=0,return_index=True)
        first.sort()
        f,c,ao=f[first],c[first],ao[first]
    smooth=m in (TERRAIN,RIDGE,BRONZE)
    idx=f.ravel()
    n=normals(v,f,smooth)
    base=np.repeat(c,3,axis=0)
    if smooth:
        base=average(base,idx,len(v))[idx]
        ao=average(ao.reshape(-1,1),idx,len(v))[idx,0]
    ao=ao.ravel()
    a=np.rint(np.c_[base,ao]).astype('u1').view('<u4').ravel()
    # A packed two-word key, vertex + sRGB/AO, rounded normal.
    u=(idx.astype('u8')<<32)|a
    q=np.rint(n*4095+4095).astype('u8')
    w=q[:,0]|(q[:,1]<<13)|(q[:,2]<<26)
    data=np.ascontiguousarray(np.stack([u,w],1)).view(np.dtype('V16')).ravel()
    _,keep,rev=np.unique(data,return_index=True,return_inverse=True)
    reorder=keep.argsort()
    remap=np.empty_like(reorder);remap[reorder]=np.arange(len(reorder))
    keep=keep[reorder]
    pts=v[idx[keep]]
    colors=surface_colors(pts,n[keep],base[keep],ao[keep],m)
    return pts,remap[rev].reshape(-1,3).astype('i4'),colors,n[keep]
def load_geometry():
    raw=read_static()
    contacts=np.fromfile(WORK/'contact.bin','u1').reshape(-1,3)
    assert len(contacts)==len(raw['faces'])
    contacts=contacts[raw['groups'].argsort(kind='stable')]
    cursor=0
    for j,name,v,f,c,m in split_static(raw):
        a=contacts[cursor:cursor+len(f)];cursor+=len(f)
        part={}
        for k in np.unique(m):
            mask=(m==k)
            part[int(k)]=one_surface(v,f[mask],c[mask],a[mask],int(k))
        yield j,name,local_origin(v),part

def plant_visible(mat,k,s):
    if k==2 and s>=11:return False
    if mat==DECIDUOUS:return k!=2
    if mat==SPRING:return k==3
    if mat==FALL:return k==1
    if mat in (FLOWER,HERB,SWARD):return k!=2
    return True
def plant_base(proto):
    v,f,c,m,uv=proto
    out={}
    for mat in sorted(set(map(int,m))):
        sel=m==mat
        t=f[sel]
        # Branch tips are open. Skip zero area triangles at the last closed tip, if any.
        p=v[t]
        ok=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-12
        t=t[ok]
        if not len(t):continue
        k=t.ravel()
        base=np.repeat(c[sel][ok],3,axis=0)
        u8=np.ascontiguousarray(np.c_[base,np.zeros(len(base),'u1')]).view('<u4').ravel()
        key=(k.astype('u8')<<32)|u8
        _,keep,remap=np.unique(key,return_inverse=True,return_index=True)
        vi=k[keep]
        pts=v[vi]
        color=base[keep]
        tri=remap.reshape(-1,3).astype('i4')
        n=normals(v,t,True)[keep]
        if mat in (DECIDUOUS,NEEDLE,SPRING,HEDGE,SWARD,CORE,HERB):
            # Blend toward the canopy normal, maintaining face orientation for double-sided shading.
            rad=normalize(pts-np.array([0.,0.,.32 if mat in (HEDGE,CORE) else .544],'f4'))
            d=normalize(rad*.58+np.array([0.,0.,.67],'f4'))
            d=np.where(np.sum(d*n,axis=1,keepdims=True)<0,-d,d)
            n=normalize(n*.427+d*.734)
        out[mat]=(pts,tri,color,n,uv[vi] if mat in CUT else None)
    return out
def plant_colors(mat,base,tint):
    """Tint a linked botanical prototype. Texture luminance is in sRGB, with alpha cutout."""
    p,_,col,n,uv=base
    h=p[:,2].clip(0,1);a,b,z=p.T
    colors=[]
    for k in range(4):
        if mat==WOOD:
            c=col.astype('f4')/255.
            lum=.79+.21*ramp(0,.135,h)
            c*=lum[:,None]
            if k==2:c=blend(c,[.899,.921,.942],ramp(.376,.91,n[:,2]))
        else:
            c=np.broadcast_to(tint[k]/255.,(len(h),3)).astype('f4')
            bright=col[:,0].astype('f4')/255.
            ao=.75+.25*h
            if mat==FINE:
                c[:]=[.327,.264,.214] if k!=2 else [.412,.379,.348];ao=.92
            elif mat==FALL:
                c[:]=tint[1]/255.;ao=.84
            elif mat==SWARD:
                bright*=.78+.35*h
            elif mat==HERB:c[:]=[.33,.475,.171]
            elif mat in (FLOWER,SPRING):
                if mat==SPRING:c[:]=[1.,.83,.794]
                ao=.978;bright*=1.12
            elif mat in (NEEDLE,HEDGE,CORE) and k==2:
                if mat==CORE:ice=.78*ramp(.36,.91,h)
                else:
                    ice=ramp(.38,.97,.26*h+.345+.157*n[:,2]+.238*crumble(a*41,b*41+z*8))
                    if mat==HEDGE:ice*=ramp(.36,.91,h)
                c=blend(c,[.966,.98,1.],ice)
                if mat==CORE:bright+=ice*(.868-bright)
            bright*=1.155 if uv is not None else 1.
            c*=(bright*ao)[:,None]
        colors.append(sat8(c))
    return np.stack(colors,axis=1)
def plant_batches(inst,col,zone):
    """Within one morphology, group by all four palette colours. Preserve dark hillside lettering."""
    for s,name in enumerate(flora.SPEC):
        use=np.flatnonzero(inst[:,8]==s)
        if not len(use):continue
        for proto in np.unique(inst[use,7].astype('i4')):
            for char in (False,True):
                idx=use[(inst[use,7]==proto)&((zone[use]=='字林')==char)]
                if not len(idx):continue
                values=col[idx].reshape(len(idx),-1).astype('f4')
                values[:,3:6]*=1.5
                # Furthest point initialisation, three-dimensional canopy brightness and hue.
                n=min(len(idx),1 if len(idx)<3 else 3 if s in (6,7,8,9,10,15) else 5)
                centers=[values[len(idx)//2]]
                for _ in range(1,n):
                    d=np.min(np.sum((values[None,:,:]-np.stack(centers)[:,None,:])**2,axis=2),axis=0)
                    centers.append(values[np.argmax(d)])
                centers=np.stack(centers)
                for _ in range(8):
                    owner=np.argmin(np.sum((values[None,:,:]-centers[:,None,:])**2,axis=2),axis=0)
                    for j in range(n):
                        mask=owner==j
                        if mask.any():centers[j]=values[mask].mean(0)
                for j in range(n):
                    ids=idx[owner==j]
                    if not len(ids):continue
                    namecn=flora.SPECIES[name][0]
                    label=f'{namecn}·{proto:02d}{chr(65+j)}'+('·字林' if char else '')
                    yield label,s,int(proto),ids,np.round(col[ids].mean(0)).astype('u1')
def camera_array(eye,point,tilt):
    d=normalize(point-eye)
    right=normalize(np.cross(d,[0.,0.,1.]))
    up=np.cross(right,d)
    angle=np.radians(tilt)[...,None]
    right=right*np.cos(angle)+up*np.sin(angle)
    up=np.cross(right,d)
    return np.stack([right,up,-d],axis=-1)
def camera_track():
    p=np.load(WORK/'flight.npy').astype('f8')
    ang=np.radians(p[:,3]);el=np.radians(p[:,4])
    dirs=np.stack([-np.cos(ang)*np.cos(el),-np.sin(ang)*np.cos(el),np.sin(el)],1)
    e=p[:,:3]
    m=camera_array(e,e+dirs,p[:,5])
    return e,m,p[:,6:8]
def cameras():
    guide=json.loads((WORK/'guide.json').read_text(encoding='utf-8'))
    # Preserve the first 80 camera IDs for V5 projects and external bookmarks.
    for i,view in enumerate(guide['places'][:54]):
        label='%02d · %s'%(i+1,view['name'])
        e=np.asarray(view['pose'],dtype='f8');p=np.asarray(view['target'],dtype='f8')
        yield label,e,camera_array(e,p,np.asarray(0.)),74.
    label,eye,t,f=CAMERAS[0]
    yield '%02d · 全校鸟瞰'%55,np.asarray(eye,dtype='f8'),camera_array(np.array(eye),np.array(t),np.asarray(0.)),f
def spin_continuous(mats):
    q=Rotation.from_matrix(mats).as_quat()
    jumps=(q[:-1]*q[1:]).sum(axis=1)<0
    q[1:]*=np.cumprod(np.where(jumps,-1.,1.))[:,None]
    return q
def precompute():
    """Save the common scene in numerically simple arrays that Blender can load with its own NumPy."""
    data={'tagline':VERSION,'credit':BASE_CREDIT,'materials':COLOR_MATS,'mask':list(sorted(CUT)),
          'groups':[],'plants':[],'cameras':[],'species':[flora.SPECIES[k][0] for k in flora.SPEC]}
    for j,label,origin,piece in load_geometry():
        record=dict(id=j,name=label,cat=category(label),origin=origin.tolist(),mats=list(piece.keys()))
        record['triangles']=sum(len(p[1]) for p in piece.values())
        data['groups'].append(record)
        arrays={}
        for m,(p,t,c,n) in piece.items():
            for name,a in zip('vtcn',[p-origin,t,c,n]):arrays[name+str(m)]=a
        np.savez(SURF/f'group{j:03d}.npz',**arrays)
    kit,inst,col,labels,zone=flora.load()
    data['staticTriangles']=sum(record['triangles'] for record in data['groups'])
    data['plantCount']=len(inst)
    prototypes={i:plant_base(kit[3*i]) for i in range(len(labels))}
    for i,item in prototypes.items():
        arrays={}
        for m,b in item.items():
            for name,a in zip('vtcnu',b):
                if a is not None:arrays[name+str(m)]=a
        np.savez(SURF/f'plant{i:02d}.npz',**arrays)
    np.savez(SURF/'placed.npz',instances=inst,colors=col,zones=zone)
    ids_all=[]
    for name,s,proto,ids,tint in plant_batches(inst,col,zone):
        batch=dict(name=name,species=s,cat=class_for_plant(s),proto=proto,
                   mats=list(prototypes[proto].keys()),ids=ids.tolist(),tint=tint.tolist())
        data['plants'].append(batch)
        ids_all.extend(ids.tolist())
    assert sorted(ids_all)==list(range(len(inst)))
    for label,eye,rot,fov in cameras():
        data['cameras'].append(dict(name=label,p=eye.tolist(),r=rot.tolist(),fov=fov))
    # The film and DCC cameras use the same horizon convention, including roll.
    sys.path.append(str(ROOT/'film'))
    from observations import records
    for obs in records():
        obs.pop('params')
        label='%02d · 对位 %s · %s'%(len(data['cameras'])+1,obs['take'],obs.pop('name'))
        rot=camera_array(np.array(obs['p']),np.array(obs['target']),np.asarray(obs['roll']))
        data['cameras'].append(dict(name=label,r=rot.tolist(),**obs))
    guide=json.loads((WORK/'guide.json').read_text(encoding='utf-8'))
    for place_index,item in enumerate(guide['places'][54:],54):
        label='%02d · %s'%(len(data['cameras'])+1,item['name'])
        eye=np.asarray(item['pose'],dtype='f8')
        rot=camera_array(eye,np.asarray(item['target'],dtype='f8'),np.asarray(0.))
        data['cameras'].append(dict(name=label,p=eye.tolist(),r=rot.tolist(),fov=74.,place=place_index))
    import walk_views
    assert len(data['cameras'])+1==walk_views.FIRST
    for obs in walk_views.records():
        label='%02d · %s · %s'%(len(data['cameras'])+1,obs['take'],obs.pop('name'))
        rot=camera_array(np.array(obs['p']),np.array(obs['target']),np.asarray(0.))
        data['cameras'].append(dict(name=label,r=rot.tolist(),**obs))
    e,R,phases=camera_track()
    np.savez(SURF/'camera.npz',p=e,r=R,quat=spin_continuous(R),fov=phases[:,0],season=phases[:,1])
    save_json(SURF/'index.json',data)
    print(len(data['groups']),'named components,',len(data['plants']),'plant batches,',len(data['cameras']),'fixed viewpoints')
if __name__=='__main__':precompute()
