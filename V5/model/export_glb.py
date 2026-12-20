"""Standalone glTF 2.0 release export. No web library is required to load the file.

Default mode uses ordinary shared mesh nodes. --gpu selects EXT_mesh_gpu_instancing.
Run model/finish.py first. Photos are not embedded. Alpha masks are generated in atlas.py.
"""
from finish import *
import argparse
AX=np.array([[1,0,0],[0,0,1],[0,-1,0]],dtype='f8')
def axis(v):
    q=np.asarray(v)[...,[0,2,1]].copy();q[...,2]*=-1
    return q
def linear_u16():
    a=np.arange(256)/255.
    return np.round(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)*65535).astype('<u2')
LINEAR=linear_u16()
class GLB:
    def __init__(self,season,gpu=False):
        self.season=season
        self.token=SEASONS[season];self.gpu=gpu
        self.meta=json.loads((SURF/'index.json').read_text(encoding='utf-8'))
        self.data=bytearray()
        self.name=f'榆中校区 · {self.token}'
        self.doc=dict(asset=dict(version='2.0',generator='Cuiying campus V5 · Yuzhong',
            copyright=self.meta['credit']),scene=0,scenes=[dict(name=self.name,nodes=[],
            extras={'season':self.token,'units':'m','axes':'east = X, north = -Z, up = Y',
                    'note':'外观与园林的三维艺术重构，非测绘成果。'})],
            accessors=[],bufferViews=[],nodes=[],meshes=[],materials=[],cameras=[],animations=[])
        self.mat_ids={};self.geometry={};self.cats={}
        self.statics=self.active=0
        self.plant_tris=self.elements=0
        self.sparse={}
        if gpu:
            self.doc.update(extensionsUsed=['EXT_mesh_gpu_instancing'],extensionsRequired=['EXT_mesh_gpu_instancing'])
    def add(self,k,item):
        items=self.doc[k]
        i=len(items);items.append(item)
        return i
    def view(self,raw,target=None):
        self.data.extend(b'\0'*(-len(self.data)%4))
        entry={'buffer':0,'byteOffset':len(self.data),'byteLength':len(raw)}
        if target:entry['target']=target
        self.data.extend(raw)
        return self.add('bufferViews',entry)
    def acc(self,a,target=None,limits=False,norm=False):
        a=np.ascontiguousarray(a)
        n=len(a);assert n>0
        b=self.view(a.tobytes(),target)
        dtype={np.dtype('<f4'):5126,np.dtype('<u4'):5125,np.dtype('<u2'):5123,np.dtype('u1'):5121}[a.dtype]
        cols=1 if a.ndim==1 else a.shape[1]
        entry=dict(bufferView=b,componentType=dtype,count=n,type='SCALAR' if cols==1 else 'VEC%d'%cols)
        if norm:entry['normalized']=True
        if limits:entry.update(min=a.reshape(n,cols).min(0).tolist(),max=a.reshape(n,cols).max(0).tolist())
        return self.add('accessors',entry)
    def setup(self):
        tex=self.view((WORK/'atlas.png').read_bytes())
        self.doc.update(images=[dict(name='叶、花、枝与草 · cutouts',mimeType='image/png',bufferView=tex)],
           samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
           textures=[dict(name='校园植物 · 1536²',source=0,sampler=0)])
    def material(self,k):
        if k in self.mat_ids:return self.mat_ids[k]
        name,rough,metal=self.meta['materials'][str(k)]
        pbr=dict(roughnessFactor=rough,metallicFactor=metal)
        item=dict(name=f'{k:02d} · '+name,pbrMetallicRoughness=pbr,doubleSided=True)
        if k in CUT:
            item.update(alphaMode='MASK',alphaCutoff=48/255 if k==FINE else 105/255)
            pbr['baseColorTexture']={'index':0}
        if k==LIGHT:item['emissiveFactor']=[.23,.172,.088]
        if k==SCREEN:item['emissiveFactor']=[.06,.04,.035]
        j=self.mat_ids[k]=self.add('materials',item)
        return j
    def node(self,name,bucket=None,**props):
        index=self.add('nodes',dict(name=name,**props))
        if bucket:self.cats.setdefault(bucket,[]).append(index)
        return index
    def mesh(self,name,parts):
        assert len(parts)>0
        return self.add('meshes',dict(name=name,primitives=parts))
    def primitive(self,k,pos,nor,faces,color,uv=None,cache=None):
        self.elements+=len(faces)
        if cache is not None and cache in self.geometry:
            a,ix=self.geometry[cache]
            attrs=a.copy()
        else:
            binary=axis(pos).astype('<f4')
            attrs={'POSITION':self.acc(binary,34962,limits=True),'NORMAL':self.acc(axis(nor).astype('<f4'),34962)}
            if uv is not None:
                uv=np.rint(np.clip(uv,0.,1.)*65535.).astype('<u2')
                attrs['TEXCOORD_0']=self.acc(uv,34962,norm=True)
            ix=self.acc(faces.ravel().astype('<u2' if len(pos)<65536 else '<u4'),34963)
            if cache is not None:self.geometry[cache]=attrs.copy(),ix
        rgba=np.empty((len(pos),4),'<u2')
        rgba[:,:3]=LINEAR[color];rgba[:,3]=65535
        # The trunks, flowers' herb and fine branches are common between canopy hue variations.
        if k in (WOOD,FINE,HERB,SPRING) and cache is not None and cache in self.sparse:
            attrs['COLOR_0']=self.sparse[cache]
        else:
            idx=attrs['COLOR_0']=self.acc(rgba,34962,norm=True)
            if k in (WOOD,FINE,HERB,SPRING) and cache is not None:self.sparse[cache]=idx
        return dict(attributes=attrs,indices=ix,material=self.material(k))
    def buildings(self):
        for entry in self.meta['groups']:
            name=entry['name'];idx=entry['id'];primitives=[]
            with np.load(SURF/f'group{idx:03d}.npz') as sets:
                for k in entry['mats']:
                    pos,faces,c,nor=[sets[z+str(k)] for z in 'vtcn']
                    primitives.append(self.primitive(k,pos,nor,faces,c[:,self.season]))
                    self.statics+=len(faces)
            mesh=self.mesh(name,primitives)
            t=axis(np.asarray(entry['origin'])).round(3)
            self.node(name,entry['cat'],mesh=mesh,translation=t.tolist(),extras={'component':idx})
    def plants(self):
        with np.load(SURF/'placed.npz') as placed:inst=placed['instances'];zones=placed['zones']
        cache={}
        for g in self.meta['plants']:
            proto=g['proto'];name=g['name'];s=g['species'];sprig=g['mats']
            species=self.meta['species'][s]
            if proto not in cache:
                cache[proto]={}
                with np.load(SURF/f'plant{proto:02d}.npz') as sets:
                    for m in sprig:
                        cache[proto][m]=[sets[tag+str(m)] if tag+str(m) in sets else None for tag in 'vtcnu']
            ids=np.array(g['ids'],dtype='i4')
            primitives=[]
            tint=np.asarray(g['tint'])
            for m in sprig:
                if not plant_visible(m,self.season,s):continue
                p,t,c,n,uv=base=cache[proto][m]
                shade=plant_colors(m,base,tint)[:,self.season]
                primitives.append(self.primitive(m,p,n,t,shade,uv,(proto,m)))
                self.plant_tris+=len(t)*len(ids)
            if not primitives:continue
            model=self.mesh(name,primitives)
            self.active+=len(ids)
            xyz=axis(inst[ids,:3]);scale=inst[ids][:,[3,5,4]]
            ang=inst[ids,6]*.5
            rotation=np.zeros((len(ids),4),'f4')
            rotation[:,1]=np.sin(ang);rotation[:,3]=np.cos(ang)
            extras={'species':species,'count':len(ids),'sRGB':g['tint'][self.season]}
            if self.gpu:
                attr={'TRANSLATION':self.acc(xyz,34962,limits=True),'ROTATION':self.acc(rotation,34962),'SCALE':self.acc(scale,34962)}
                self.node(name,g['cat'],mesh=model,extras=extras,extensions={'EXT_mesh_gpu_instancing':{'attributes':attr}})
            else:
                # Core glTF 2.0 viewers can share one mesh between all the copies without extensions.
                children=[]
                for i,j in enumerate(ids):
                    node=self.node(species+f' {j+1:05d}',mesh=model,translation=xyz[i].astype('f8').round(5).tolist(),
                        rotation=rotation[i].astype('f8').round(7).tolist(),scale=scale[i].astype('f8').round(5).tolist(),
                        extras={'zone':str(zones[j])})
                    children.append(node)
                self.node(name,g['cat'],children=children,extras=extras)

    def camera(self,name,e,r,fov,aspect=16/9,**more):
        desc=dict(yfov=2.*math.atan(math.tan(math.radians(fov)*.5)/aspect),znear=.095,zfar=11600.,aspectRatio=aspect)
        camid=self.add('cameras',dict(name=name,type='perspective',perspective=desc))
        return self.node(name,'16 · 校景机位',camera=camid,translation=e.tolist(),rotation=r.tolist(),**more)
    def cameras(self):
        for spot in self.meta['cameras']:
            name=spot['name'];position=axis(np.array(spot['p']))
            rotation=Rotation.from_matrix(AX@spot['r']).as_quat()
            fields=('take','seconds','phase','bearing','down','roll','source','note')
            more={'extras':{k:spot[k] for k in fields if k in spot}} if 'take' in spot else {}
            self.camera(name,position,rotation,spot['fov'],aspect=spot.get('aspect',16/9),**more)
        with np.load(SURF/'camera.npz') as a:
            loc=axis(a['p']).astype('<f4')
            rot=spin_continuous(AX@a['r']).astype('<f4')
        cam=self.camera('穿越机 · 东门至萃英山',loc[0],rot[0],74.)
        timeline=self.acc(np.arange(len(loc),dtype='f4')/60.,limits=True)
        samplers=[];channels=[]
        for key,poses in [('translation',loc),('rotation',rot)]:
            channels.append({'sampler':len(samplers),'target':{'node':cam,'path':key}})
            samplers.append({'input':timeline,'output':self.acc(poses),'interpolation':'LINEAR'})
        self.add('animations',dict(name='东门至萃英山 · FPV',samplers=samplers,channels=channels,
            extras={'fps':60,'frameCount':len(loc),'note':'固定水平视角 74°。可变焦距与换季曲线保留在 Blender 工程。'}))
    def finish(self):
        sc=self.doc['scenes'][0]
        for name,children in sorted(self.cats.items()):
            sc['nodes'].append(self.node(name,children=children))
        sc['extras'].update(plantInstances=self.active,staticTriangles=self.statics,plantTriangles=self.plant_tris)
        self.data.extend(b'\0'*(-len(self.data)%4))
        self.doc['buffers']=[{'byteLength':len(self.data)}]
        js=json.dumps(self.doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
        js+=b' '*(-len(js)%4)
        header=struct.pack('<4sIIII',b'glTF',2,len(js)+len(self.data)+28,len(js),0x4e4f534a)
        return header,js,struct.pack('<II',len(self.data),0x004e4942),self.data
    def export(self,directory):
        self.setup();self.buildings();self.plants();self.cameras()
        blocks=self.finish()
        directory.mkdir(exist_ok=True,parents=True)
        filename=directory/f'榆中校区-{self.token}.glb'
        temp=filename.with_suffix('.working')
        with open(temp,'wb') as out:
            for block in blocks:out.write(block)
        os.replace(temp,filename)
        print(filename.name,'GPU' if self.gpu else 'standard',self.statics,'static +',self.plant_tris,
            'plant triangles,',self.active,'instances,',len(self.doc['meshes']),'meshes,',
            len(self.doc['nodes']),'nodes, %.2f MiB'%(filename.stat().st_size/2**20),flush=True)
def main():
    p=argparse.ArgumentParser(__doc__)
    p.add_argument('seasons',type=int,nargs='*',default=[0,1,2,3])
    p.add_argument('--gpu',action='store_true',help='Write GLB with EXT_mesh_gpu_instancing for efficient rendering')
    p.add_argument('--dir',type=Path,default=None,help='Alternate destination')
    flags=p.parse_args()
    directory=flags.dir or ((WORK/'gpu') if flags.gpu else OUT)
    for k in flags.seasons:GLB(k,flags.gpu).export(directory)
if __name__=='__main__':main()
