"""Export a single self-contained glTF 2.0 binary file. No plug-ins."""
from delivery import *
from math import radians,tan,atan
import struct,os

axis=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],'f8')
s=np.arange(256)/255
linear=np.rint(np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)*65535).astype('<u2')
def glb():
 buf=bytearray();views=[];acc=[];meshes=[];nodes=[];cameras=[];roots=[];mats=[];subgroups={}
 def add(arr,typ,comp,target,minmax=False,norm=False):
  arr=np.ascontiguousarray(arr)
  while len(buf)%4:buf.append(0)
  view=dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes,target=target)
  views.append(view);buf.extend(arr.tobytes())
  a=dict(bufferView=len(views)-1,componentType=comp,count=len(arr),type=typ)
  if minmax:
   a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
  if norm:a['normalized']=True
  acc.append(a);return len(acc)-1
 for name,r,m in SURFACES:
  mat=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=m,roughnessFactor=r))
  if 'lights' in name:mat['emissiveFactor']=[.26,.17,.08]
  mats.append(mat)
 for name,eye,spot,fov in CAMERAS:
  camPose=axis@camera_pose(eye,spot)
  cameras.append(dict(name=name,type='perspective',perspective=dict(yfov=2*atan(tan(radians(fov*.5))*9/16),znear=.08,zfar=16000.,aspectRatio=16/9)))
  roots.append(len(nodes))
  nodes.append(dict(name=name,camera=len(cameras)-1,matrix=camPose.T.ravel().tolist()))
 ntri=nvert=0
 for ix,name,V,F,C,M in arrays():
  kind=category(name)
  if kind not in subgroups:
   subgroups[kind]=len(nodes);roots.append(len(nodes));nodes.append(dict(name=kind,children=[]))
  pr=[]
  # Keep each feature as a single named glTF mesh, split by surface class.
  for k in np.unique(M):
   flag=(M==k);f=F[flag];c=C[flag].astype('u8')
   col=(c[:,0]<<16)|(c[:,1]<<8)|c[:,2]
   # Avoid joining successive surfaces at colour seams.
   keys=(f.ravel().astype('u8')<<24)|np.repeat(col,3)
   unique,inv=np.unique(keys,return_inverse=True)
   v=V[(unique>>24).astype(int)][:,[0,2,1]].copy();v[:,2]*=-1
   rgba=np.empty((len(unique),4),'<u2')
   for j,z in enumerate((16,8,0)):rgba[:,j]=linear[(unique>>z)&255]
   rgba[:,3]=65535
   pos=add(v.astype('<f4'),'VEC3',5126,34962,True)
   rgb=add(rgba,'VEC4',5123,34962,norm=True)
   wide=len(unique)>=65535
   idx=add(inv.ravel().astype('<u4' if wide else '<u2'),'SCALAR',5125 if wide else 5123,34963)
   # When NORMAL is absent glTF requires flat-shaded face normals, as designed.
   pr.append(dict(attributes={'POSITION':pos,'COLOR_0':rgb},indices=idx,mode=4,material=int(k)))
   ntri+=len(f);nvert+=len(unique)
  meshes.append(dict(name=name,primitives=pr))
  nodes[subgroups[kind]]['children'].append(len(nodes))
  nodes.append(dict(name=name,mesh=len(meshes)-1,extras=dict(campusGroup=int(ix))))
 while len(buf)%4:buf.append(0)
 desc=dict(asset=dict(version='2.0',generator='榆中 · mesh assembly / scripted architecture',copyright=CREDIT),scene=0,
  scenes=[dict(name='兰州大学 · 榆中校区 | Autumn',nodes=roots)],nodes=nodes,meshes=meshes,cameras=cameras,materials=mats,
  buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
 raw=json.dumps(desc,ensure_ascii=False,separators=(',',':')).encode('utf8')
 raw+=b' '*((-len(raw))%4)
 target=OUT/'yuzhong.glb'
 with target.with_suffix('.tmp.glb').open('wb') as fd:
  fd.write(struct.pack('<4sIIII',b'glTF',2,28+len(raw)+len(buf),len(raw),0x4e4f534a))
  fd.write(raw);fd.write(struct.pack('<II',len(buf),0x004e4942));fd.write(buf)
 os.replace(target.with_suffix('.tmp.glb'),target)
 print('Wrote',target.name,':',len(meshes),'meshes',nvert,'colorized vertices',ntri,'triangles',target.stat().st_size,'bytes')
if __name__=='__main__':glb()
