"""Compact local files for the standalone and hosted WebGL builds."""
from pathlib import Path
import sys, io, gzip, json, struct, base64
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'model'))
from common import *
import flora, motion
from PIL import Image
from ridge import GroundSurface
PACK=WORK/'pack'
PACK.mkdir(exist_ok=True)
def write(name,stream,compress=True):
    if hasattr(stream,'getvalue'):stream=stream.getvalue()
    b=gzip.compress(stream,compresslevel=8,mtime=0) if compress else stream
    (PACK/name).write_bytes(b)
    print(name,'%7.3f MiB from %7.2f'%(len(b)/2**20,len(stream)/2**20),flush=True)
def delta(a):
    a=np.asarray(a)
    return np.diff(a,axis=-1,prepend=np.zeros((*a.shape[:-1],1),a.dtype))
def normalize(n):
    return n/np.maximum(1.e-8,np.linalg.norm(n,axis=1,keepdims=True))
def distributed(A,n,ix):
    return np.stack([np.bincount(ix,weights=a,minlength=n) for a in A.T],-1).astype('f4')
def emit_arrays(name,descr,arrays):
    buf=io.BytesIO()
    meta=json.dumps(descr,separators=(',',':')).encode('utf8')
    meta+=b' '*(-len(meta)%4)
    buf.write(struct.pack('<I',len(meta)));buf.write(meta)
    for a in arrays:
        buf.write(np.ascontiguousarray(a).tobytes())
        buf.write(b'\0'*(-buf.tell()%4))
    write(name,buf)
def average(V,F,C,M,normals,contact):
    # Soft normals are intentional on terrain and bronze. Other pieces use flat fragment normals.
    avgNormal=np.zeros_like(V)
    avgColor=np.zeros_like(V)
    use=np.isin(M,[BRONZE,RIDGE,TERRAIN])
    cnt=np.bincount(F[use].ravel(),minlength=len(V))
    I=F[use].ravel()
    avgNormal=normalize(distributed(np.repeat(normals[use],3,axis=0),len(V),I))
    avgColor=distributed(np.repeat(C[use],3,axis=0),len(V),I)/np.maximum(1,cnt[:,None])
    avgColor=np.rint(avgColor).astype('u1')
    occ=np.rint(np.bincount(F.ravel(),weights=contact.ravel(),minlength=len(V))/
        np.maximum(1,np.bincount(F.ravel(),minlength=len(V)))).clip(0,255).astype('u1')
    return avgNormal,avgColor,occ,use
def corners(V,F,C,M):
    flags=np.ascontiguousarray(np.c_[C,M].astype('u1')).view('<u4').ravel()
    k=(F.astype('u8')<<32)|flags[:,None]
    key,remap=np.unique(k.ravel(),return_inverse=True)
    ids=(key>>32).astype('i4')
    rgba=key.astype('<u4').view('u1').reshape(-1,4)
    return ids,remap.reshape(-1,3).astype('u4'),rgba
def scene():
    d=read_static()
    V,F,C,G,M,L=[d[n] for n in ('vertices','faces','colors','groups','materials','labels')]
    contact=np.fromfile(WORK/'contact.bin','u1').reshape(-1,3)
    assert len(F)==len(contact)
    # Compact clusters and a prefix of progressively finer details per cluster.
    P=V[F];center=P.mean(1);edge=P[:,1:3]-P[:,:1]
    normal=np.cross(edge[:,0],edge[:,1])
    area=np.linalg.norm(normal,axis=1)*.5
    length=np.sqrt(np.maximum(np.sum(edge[:,0]**2,axis=1),np.sum(edge[:,1]**2,axis=1)))
    width=2*area/np.maximum(.0001,length)
    normals=normalize(normal)
    n,c,oc,smooth=average(V,F,C,M,normals,contact)
    # Simplify the implicit castings only at a distance.
    levels=np.where((area>1.35)|(width>.96)|(length>12.6),0,
        np.where((area>.168)|(width>.24)|(length>4.24),1,np.where((area>.032)|(length>1.05)|(width>.083),2,3)))
    levels[np.isin(M,[PATH,ROAD,TERRAIN,RIDGE,WATER,SPORT,FLAG])]=0
    levels[M==TYPE]=1
    levels[(M==PLANTING)&(area>1.45)]=0
    levels[(M==GLASS)&(area>.54)]=0
    statues=np.isin(G,[i for i,name in enumerate(L) if name.startswith("18c")])
    levels[statues]=3
    levels[(M==TYPE)&(area<.00031)]=2
    # Keep the stone arches and hands legible when viewed across the Zhi Gong lawns.
    clock=(np.abs(center[:,0]-379.75)<7.1)&(np.abs(center[:,1]+111)<7.1)&(center[:,2]>41.)
    arch=(np.abs(center[:,0]-388.213)<.6)&(np.abs(center[:,1]+111)<11.1)&(center[:,2]>20.4)
    # At the welcome viewpoint the thin jambs and muntins span less than one pixel.
    # Preserve both the daylight opening and its frame when grading the rest of the block.
    front=(center[:,0]>385.6)&(center[:,0]<393.4)&(np.abs(center[:,1]+111)<14.6)&(center[:,2]>7.5)
    levels[clock|arch|front]=0
    levels[(M==METAL)&(length>9.0)]=0
    C=C.copy();C[smooth]=0
    ids,tri,rgba=corners(V,F,C,M)
    ix=np.isin(rgba[:,3],[TERRAIN,RIDGE,BRONZE])
    rgba[ix,:3]=c[ids[ix]]
    mid=center[:,:2]
    ground=G==0
    cells=np.floor(mid/np.where(ground[:,None],330.,105.)).astype('i4')
    group=(cells[:,0]+100)+(cells[:,1]+100)*250+ground*65536
    # Keep the sculpture separate to avoid paying for it when it spans only a few pixels.
    group[statues]=99998
    # A reduced proxy for the figure grouping is present only when the full sculpture is culled.
    import fast_simplification as fs
    proxy=[]
    for gi,name,p,f,cc,mat in split_static(d):
        if not name.startswith('18c'):continue
        v,t=fs.simplify(p.astype('f8'),f.copy(),target_count=1390)
        no=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
        q=normalize(distributed(np.repeat(normalize(no),3,axis=0),len(v),t.ravel()))
        proxy.append((v.astype('f4'),t.astype('u4'),q))
    rank=np.argsort((group.astype('i8')<<4)+levels,kind='stable')
    big=[]
    keys,start,cnt=np.unique(group[rank],return_index=True,return_counts=True)
    for k,s,count in zip(keys,start,cnt):
        order=rank[s:s+count];x=P[order].reshape(-1,3)
        lo=x.min(0);hi=x.max(0)
        bounds=np.r_[(lo+hi)*.5,(hi-lo)*.5+.35]
        big.append([*[round(float(a),2) for a in bounds],int(3*s),*list(map(int,(np.bincount(levels[order],minlength=4)*3).cumsum())),
                    1 if k==99998 else 4 if k>=65536 else 0])
    coords=V[ids]
    nar=np.zeros((len(ids),4),'u1')
    nar[:,:3]=np.rint(127.+127.*n[ids]).astype('u1')
    nar[:,3]=oc[ids]
    t0=len(tri)*3
    T=[tri[rank]]
    for v,f,nn in proxy:
        T.append(f+len(coords))
        normals=np.rint(127.+127.*nn).astype('u1')
        coords=np.vstack((coords,v))
        nar=np.vstack((nar,np.c_[normals,np.full(len(v),221,'u1')]))
        rgba=np.vstack((rgba,np.tile(np.array([107,86,66,BRONZE],'u1'),(len(v),1))))
    idcs=np.vstack(T).ravel()
    big.append([611,-105.7,11.86,5.89,5.4,4.98,t0,*([len(idcs)-t0]*4),2])
    from simplify import fast_terrain
    chunks=[idcs];first=len(idcs)
    for bounds,t in fast_terrain(V,F[ground],ids):
        chunks.append(t.ravel())
        big.append([*[round(float(a),2) for a in bounds],first,*([t.size]*4),3])
        first+=t.size
    idcs=np.concatenate(chunks)
    # Reorder by first use, then delta-encode each coordinate plane and the triangle stream.
    _,idx,back=np.unique(idcs,return_index=True,return_inverse=True)
    order=np.argsort(idx)
    unorder=np.empty_like(order);unorder[order]=np.arange(len(order))
    order=_[order]
    idcs=unorder[back].ravel().astype('i4')
    xyz=np.rint(coords[order]*1024.).astype('<i4')
    meta=dict(v=len(xyz),i=len(idcs),clusters=big)
    print(len(xyz),'static vertices',len(big),'clusters',np.bincount(levels),flush=True)
    emit_arrays('campus.pack',meta,[delta(xyz.T),rgba[order].T,nar[order].T,delta(idcs)])
def floraKit():
    a,inst,pal,L,Z=flora.load()
    inputs=[];lens=[]
    for i,(V,F,C,M,U) in enumerate(a):
        ids,tri,rgba=corners(V,F,C,M)
        normal=normalize(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]))
        n=normalize(distributed(np.repeat(normal,3,axis=0),len(V),F.ravel()))
        P=np.rint(V[ids]*8192.).astype('<i2')
        uv=np.rint(U[ids]*65534.).astype('<u2')
        nn=np.rint(n[ids]*127.).astype('i1')
        nn=np.c_[nn,np.zeros(len(nn),'i1')]
        lens.append([len(P),tri.size])
        assert len(P)<65536
        inputs+=[P,uv,nn,rgba,tri.astype('<u2')]
    # Render batches use these unmodified instance transforms and four individual palettes.
    skin=np.loadtxt(WORK/'silhouettes.txt')
    meta=dict(protos=L.tolist(),sizes=lens,plants=len(inst),shape=skin.round(5).tolist())
    emit_arrays('grove.pack',meta,[inst.astype('<f4'),pal,*inputs])
def nav():
    settings,height,d,top,ceil=motion.load()
    w,h,r,x0,y0=settings
    # Seal only enclosed roofed spaces with no capsule-wide connection to outdoors.
    # Porches, the two raised passages and the library stair remain in the outdoor component.
    from scipy.ndimage import label,binary_dilation
    labels,n=label(d>32)
    ext=int(labels[round((-119-y0)*r),round((37-x0)*r)])
    assert ext!=0
    inside=(labels!=ext)&(labels!=0)&(top>=10)
    inside=binary_dilation(inside,iterations=1)&(labels!=ext)
    d[inside]=0;ceil[inside]=255
    lo,hi,bottom,up=-1398,1544,-536,494
    x=(lo-x0)*r;y=(bottom-y0)*r;w=(hi-lo)*r;h=(up-bottom)*r
    data=np.load(WORK/'surface.npz')
    xs,ys,g=data['xs'],data['ys'],data['z']
    terrain=GroundSurface(xs,ys,g)
    sizeH=np.zeros((h,w),'<u2')
    for i in range(0,h,128):
        n=min(128,h-i)
        a=lo+np.arange(w)/r;b=bottom+(i+np.arange(n))/r
        z=terrain(a[None,:],b[:,None])
        add=height[i+y:i+y+n,x:x+w]/50.-z
        sizeH[i:i+n]=np.where(add<.011,0,np.clip(np.rint(add*42.),0,65535)).astype('<u2')
    # A separate sparse high byte preserves the elevated deck over the ravine
    # without reducing stair precision or doubling the memory for ordinary tiles.
    layers=np.stack([sizeH.astype('u1'),d[y:y+h,x:x+w],top[y:y+h,x:x+w],
                     ceil[y:y+h,x:x+w],(sizeH>>8).astype('u1')],axis=0)
    planes=len(layers)
    from routing import network
    graph,links,cost=network(WORK,settings,d,height)
    tile=32
    tx,ty=math.ceil(w/tile),math.ceil(h/tile)
    layers=np.pad(layers,((0,0),(0,ty*tile-h),(0,tx*tile-w)),mode='edge').reshape(planes,ty,tile,tx,tile)
    layers=layers.transpose(1,3,0,2,4).reshape(ty*tx,planes,tile*tile)
    active=np.any(layers!=layers[:,:,0,None],axis=2)
    values=layers[:,:,0]
    desc=dict(w=w,h=h,r=r,x=lo,y=bottom,tile=tile,nx=tx,ny=ty,mx=len(xs),my=len(ys),planes=planes)
    desc['graph']=graph
    print('Cells',w,h,'variable blocks',active.sum(),'/',active.size)
    emit_arrays('walk.pack',desc,[xs.astype('<f4'),ys.astype('<f4'),np.rint(g*80).astype('<i2'),
        values,active.astype('u1'),layers[active].ravel(),links,cost])
def textures():
    # Packed masks stay raw data so red and green survive where summer alpha is zero.
    a=np.asarray(Image.open(WORK/'atlas.png').convert('RGBA'))
    b=np.fromfile(WORK/'silhouettes.rgba',dtype='u1').reshape(768,1536,4)
    leaf=np.stack([a[:,:,0],a[:,:,3]],-1)
    def compact(x):
        return np.where(x>=248,255,np.where(x<10,0,np.rint(x/8)*8)).clip(0,255).astype('u1')
    leaf=compact(leaf)
    b=compact(b)
    emit_arrays('leaves.pack',dict(leaf=leaf.shape[:2],canopy=b.shape[:2]),[leaf.transpose(2,0,1),b.transpose(2,0,1)])
    sky=Image.frombytes('RGB',(2048,2048),(WORK/'sky.rgb').read_bytes())
    sky.save(PACK/'horizon.jpg',quality=94,subsampling=0,optimize=True)
if __name__=='__main__':
    for job in sys.argv[1:] or ['scene','floraKit','nav','textures']:
        globals()[job]()
