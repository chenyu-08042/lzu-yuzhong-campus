"""Remesh the individual sculpture studies, preserving fingertip and drapery relief."""
import numpy as np, hashlib
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification
from common import WORK,BRONZE,write_block

def form_shell(p,shape):
    # Bucket triangles by edge span and densely sample their barycentric patch.
    shell=np.zeros(shape,np.uint8)
    extent=np.linalg.norm(np.roll(p,-1,axis=1)-p,axis=2).max(1)
    size=np.ceil(np.log2(1+.93*extent)*2).astype(int)
    for n in np.unique(size):
        count=round(2*2**(n/2))
        uv=np.tril_indices(count+1)
        coords=np.column_stack((count-uv[0],uv[1],uv[0]-uv[1])).astype('f4')/count
        Q=p[size==n].astype('f4')
        M=max(2,800000//len(coords))
        for i in range(0,len(Q),M):
            samples=np.round(coords@Q[i:i+M]).reshape(-1,3).astype('i4')
            shell[tuple(samples.T)]=1
    # Fill enclosed pockets within overlapping pieces. Leave gaps between arms and books.
    regions,num=ndi.label(shell==0)
    shell=regions!=regions[0,0,0]
    return shell
def fuse(v,f,c,H,target):
    res=478
    spacing=H/res
    origin=v.min(0)-7*spacing
    shape=np.ceil((v.max(0)-origin)/spacing+7).astype(int)
    P=(v-origin)/spacing
    shell=form_shell(P[f],shape)
    # Blend coat seams broadly, retain sharp glasses and brows above the shoulders.
    volume=ndi.gaussian_filter(shell.astype('f4'),1.67,truncate=3.)
    hi=int(.84*res)
    volume[:,:,hi:]=ndi.gaussian_filter(shell[:,:,hi-6:].astype('f4'),.886,truncate=3.)[:,:,6:]
    parts,n=ndi.label(volume>.401)
    sizes=np.bincount(parts.ravel())[1:]
    if n>1:
        keep=sizes.argmax()+1
        mask=ndi.maximum_filter(parts==keep,3)
        volume*=mask
    del shell,parts
    a,b,_,_=marching_cubes(volume,level=.415,gradient_direction='ascent',allow_degenerate=False)
    a,b=fast_simplification.simplify(a.astype('f8'),b.astype('i4'),target_count=target,agg=5.7)
    # Orient towards the exterior after the implicit-surface conversion.
    p=a[b]
    if np.sum(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*p[:,0])<0:b=b[:,::-1].copy()
    i,j=b[:,[0,1,2,1,2,0]].ravel(),b[:,[1,2,0,0,1,2]].ravel()
    deg=np.maximum(1,np.bincount(i,minlength=len(a)))[:,None]
    def diffuse(x):
        return np.stack([np.bincount(i,weights=q[j],minlength=len(a)) for q in x.T],1)/deg
    for t in (.343,-.34,.313,-.31):a+=t*(diffuse(a)-a)
    # Fine ridges cast warmer than the green oxidation in concave parts.
    p=a[b]
    tri=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    tri=tri/(np.linalg.norm(tri,axis=1,keepdims=True)+1e-10)
    normal=np.zeros_like(a)
    for ix in b.T:np.add.at(normal,ix,tri)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)+1e-8
    k=((a-diffuse(a))*normal).sum(1)
    wear=np.clip(k*.464,-.42,.28)
    d,nearest=cKDTree(P[f].mean(1)).query(a,k=5)
    weight=1./(d+2.)**2.
    dye=(c[nearest]*weight[:,:,None]).sum(1)/weight.sum(1,keepdims=True)
    dye=diffuse(dye)*.65+dye*.35
    dye=dye*(1.0+wear[:,None]*np.array([1.17,.937,.54]))+np.clip(-wear*41.,0,14.)[:,None]*[-.2,.36,.45]
    dye=np.clip(np.rint(dye[b].mean(1)),0,255).astype('u1')
    return (a*spacing+origin).astype('f4'),b.astype('i4'),dye
def cast(m,study,H,number):
    V,F,C=np.array(study.v,'f8'),np.array(study.f,'i4'),np.asarray(study.c,'u1')
    tag=hashlib.sha256(b'cast-6'+V.tobytes()+F.tobytes()+C.tobytes()).hexdigest()[:13]
    path=WORK/f'cast-{number:02d}-{tag}.npz'
    if not path.exists():
        print('Casting bronze %d'%number,flush=True)
        v,f,c=fuse(V,F,C,H,20200 if number in (2,4,6) else 16700)
        np.savez(path,v=v,f=f,c=c)
    with np.load(path) as A:
        write_block(m,A['v'],A['f'],A['c'],BRONZE)
