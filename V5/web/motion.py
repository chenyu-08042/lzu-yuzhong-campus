"""Surface samples and distance fields for collision tests and campus camera placement."""
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
import gzip,sys
W=Path(__file__).resolve().parents[1]/'work'
def raw():
    with (W/'walkmesh.raw').open('rb') as fp:
        w,h,r,x0,y0=np.fromfile(fp,'<i4',count=5)
        ground=np.fromfile(fp,'<i2',count=w*h).reshape(h,w)
        solids,roof,ceil=np.fromfile(fp,'u1').reshape(3,h,w)
        return (int(w),int(h),int(r),int(x0),int(y0)),ground,solids,roof,ceil
def sample(chunks,xy):
    (w,h,r,x0,y0),*layers=chunks
    ix,iy=np.rint((np.array(xy)-[x0,y0])*r).astype(int).T
    return np.stack([g[iy,ix] for g in layers],-1)
def inspect(d):
    (w,h,r,x0,y0),g,block,roof,ceil=d
    print('shape',w,h,'grade',g.min()/50,g.max()/50,'missing',(g<-5000).sum(),'solid',block.sum())
    for a,b in [((-87,-120),(-124,-120)),((169.65,-51.05),(169.2166,-40.3902)),((74,-152),(74,-306)),((711,-118),(650,-118)),
                ((48,-119),(-85,-119)),((75,-178),(-301,-185)),((448,-110),(385,-110))]:
        p=np.linspace(a,b,round(np.linalg.norm(np.subtract(a,b))*3)+1)
        q=sample(d,p)
        idx=np.where(q[:,1])[0]
        print(a,b,'rise',q[0,0]/50,q[-1,0]/50,'walls',
              [(p[part[0]].round(2).tolist(),len(part)) for part in np.split(idx,np.where(np.diff(idx)>1)[0]+1) if len(part)])
        if a[0] in [-87,169.65]:print('step z',[(round(q[i,0]/50,2),int(q[i,1])) for i in range(0,len(q),4)])
def pack(data):
    (w,h,r,x0,y0),g,solid,high,ceil=data
    # Off-campus valley walls and the distant railway are scenery. Only the constructed
    # streets, shoulders and market extend the navigation area across the valley.
    import shapely
    outer=shapely.from_wkb((W/'outer_access.wkb').read_bytes())
    shapely.prepare(outer)
    start=(1020-x0)*r
    xx=x0+np.arange(start,w)/r
    for i in range(0,h,128):
        yy=y0+np.arange(i,min(i+128,h))/r
        inside=shapely.contains_xy(outer,xx[None,:],yy[:,None])
        solid[i:i+len(yy),start:]|=(~inside).astype('u1')
    solid[g<=-5000]=1
    # A bounded distance field still gives the player a useful wall tangent when approaching obliquely.
    d=np.zeros_like(solid)
    for i in range(0,h,256):
        lo=max(0,i-16);hi=min(h,i+272)
        val=edt(~solid[lo:hi].astype(bool))
        d[i:i+256]=np.clip(np.rint(24*val[i-lo:i-lo+256]),0,255).astype('u1')
    # Decimetre-scale distance is needed at walls; centimetre-scale height follows treads.
    # Delta-encode heights along grid rows before lossless transport.
    def delta(a):return np.diff(a,axis=1,prepend=np.zeros_like(a[:,0:1]))
    # Ceilings are useful only where a covered lane is actually accessible.
    ceil[(high<=2)|(d<9)|(ceil<14)]=255
    high=np.where(high<3,0,high).astype('u1')
    raw=np.array([w,h,r,x0,y0],'<i4').tobytes()+np.ascontiguousarray(delta(g)).tobytes()+d.tobytes()+high.tobytes()+ceil.tobytes()
    zipped=gzip.compress(raw,compresslevel=6,mtime=0)
    print('Nav field',len(raw),'to',len(zipped),flush=True)
    (W/'foot.bin.gz').write_bytes(zipped)
    np.savez(W/'walkmesh.npz',g=g,d=d,roof=high,ceil=ceil,settings=np.array([w,h,r,x0,y0]))
def load():
    f=np.load(W/'walkmesh.npz')
    return tuple(int(x) for x in f['settings']),f['g'],f['d'],f['roof'],f['ceil']
if __name__=='__main__':
    a=raw();inspect(a)
    if 'test' not in sys.argv:pack(a)
