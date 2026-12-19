"""Prepare packed skies, editable plant templates and low-cost solid views for Blender."""
from finish import *
from scipy.spatial import ConvexHull
def skies():
    source=np.fromfile(WORK/'sky.rgb','u1').reshape(4,512,2048,3).astype('f4')
    ground=np.array([[.184,.188,.142],[.239,.177,.123],[.275,.321,.377],[.211,.201,.158]],'f4')
    for k,name in enumerate(SEASONS):
        # The environment node samples longitude with the opposite sign to the rendering camera.
        sky=(source[k,::-1,::-1]/184.)**2
        a=ramp(0.,.21,np.arange(512,dtype='f4')/512.)
        low=(1.-a[:,None,None])*sky[[-1]]+a[:,None,None]*ground[k]
        pixels=np.concatenate([sky,low],axis=0)
        # Cover the sun with a separate animated directional light. The sky here is LDR.
        pixels=sat8(1.055*np.clip(pixels,0,1)**(1./2.4)-.055)
        Image.fromarray(pixels).save(SURF/f'sky{k}.jpg',quality=97,subsampling=0,optimize=True)
def lobes(pts,count):
    # Divide the leaf groups into compact puffs. This geometry is only for the workbench.
    a=pts[::max(1,len(pts)//2440)]
    centers=[a[len(a)//2]]
    for j in range(1,count):
        d=np.min(np.sum((a[None,:,:]-np.stack(centers)[:,None,:])**2,axis=2),axis=0)
        centers.append(a[np.argmax(d)])
    centers=np.stack(centers)
    for j in range(7):
        group=np.argmin(np.sum((a[None,:,:]-centers[:,None,:])**2,axis=2),axis=0)
        for k in range(count):
            if (group==k).any():centers[k]=a[group==k].mean(0)
    for k in range(count):
        q=a[group==k]
        if len(q)>5:yield q
def hull(pts,gain=1.02):
    # Bound the solid silhouette by extremal vertices in 26 sampled directions.
    axes=np.mgrid[-1:2,-1:2,-1:2].reshape(3,-1)
    hits=np.unique((pts@axes).argmax(axis=0))
    q=pts[hits]
    q=pts.mean(0)+(q-pts.mean(0))*gain
    if len(q)<4 or np.linalg.matrix_rank(q-q.mean(0))<3:return None
    a=ConvexHull(q)
    tri=a.simplices.copy()
    p=q[tri];cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    inside=np.sum(cross*a.equations[:,:3],axis=1)<0
    tri[inside]=tri[inside][:,[1,0,2]]
    return q,tri
def canopy(proxy,tint,s):
    output=[]
    if WOOD in proxy and s<=10:
        v,f,c,n,u=base=proxy[WOOD]
        output.append((v,f,plant_colors(WOOD,base,tint),None,WOOD))
    if s<=5:
        p=proxy[DECIDUOUS][0]
        canopies=list(lobes(p,7 if s!=4 else 12))
        season=DECIDUOUS
    elif s<=7:
        p=proxy[NEEDLE][0];levels=np.linspace(p[:,2].min(),p[:,2].max()+1e-5,6)
        canopies=[p[(p[:,2]>=a-.05)&(p[:,2]<=b+.05)] for a,b in zip(levels[:-1],levels[1:])]
        season=NEEDLE
    elif s<=10:
        p=proxy[CORE][0];canopies=[p];season=HEDGE
    elif s<=13:
        p=proxy[FLOWER][0];canopies=[p];season=FLOWER
    else:return output
    for i,q in enumerate(canopies):
        if len(q)<5:continue
        pair=hull(q,.92 if s==4 else 1.05)
        if not pair:continue
        v,f=pair
        h=v[:,2].clip(0.,1.)
        lum=.827+.173*h+.071*sin(4.2*i)
        color=np.tile(tint.astype('f4')/255.,(len(v),1,1))*lum[:,None,None]
        if s in (6,7,8,9,10):
            color[:,2]=blend(color[:,2],[.89,.925,.952],ramp(.17,.98,h)*.82)
        output.append((v,f,sat8(color),None,season))
    return output
def tagged(parts,proto,solid):
    V=[];T=[];C=[];U=[];M=[];G=[]
    n=0
    rng=np.random.default_rng(1708+int(proto)*317)
    for v,t,c,uv,m in parts:
        count=len(t)
        life=np.tile(np.array([4,4,0],'f4'),(count,1))
        # Two triangles per card. Each branch sheds and regrows as one group.
        noise=np.repeat(rng.random((count+1)//2),2)[:count]
        if m==DECIDUOUS:
            lo=.04+.70*noise
            life[:,0]=1.+lo;life[:,1]=3.-lo
        elif m==SPRING:
            life[:,0]=2.04+noise*.77;life[:,1]=4.;life[:,2]=1.
        elif m==FALL:
            life[:,0]=.28+noise*.49;life[:,1]=1.72-noise*.49;life[:,2]=1.
        elif m in (HERB,FLOWER,SWARD) or (m==WOOD and proto==23):
            lo=.07+.41*noise
            life[:,0]=1.+lo;life[:,1]=3.-lo
        V.append(v);T.append(t+n);C.append(c);U.append(uv if uv is not None else np.zeros((len(v),2),'f4'))
        M.append(np.full(len(t),m if (not solid or m==WOOD) else 41,'u1'))
        G.append(life)
        n+=len(v)
    if not V:return {}
    return dict(v=np.vstack(V).astype('f4'),t=np.vstack(T).astype('i4'),c=np.vstack(C),u=np.vstack(U).astype('f4'),
                m=np.concatenate(M),g=np.vstack(G).astype('f4'))
def main():
    skies()
    data=json.loads((SURF/'index.json').read_text())
    kit,inst,col,labels,zone=flora.load()
    full=[plant_base(k) for k in kit[0::3]]
    coarse=[plant_base(k) for k in kit[2::3]]
    total=np.zeros(2,'i8')
    for i,g in enumerate(data['plants']):
        proto=g['proto'];tint=np.asarray(g['tint'])
        allparts=[]
        for m,base in full[proto].items():
            p,t,raw,n,uv=base
            allparts.append((p,t,plant_colors(m,base,tint),uv,m))
        hi=tagged(allparts,proto,False)
        lo=tagged(canopy(coarse[proto],tint,g['species']),proto,True)
        a={'hi_'+k:v for k,v in hi.items()}
        a.update({'lo_'+k:v for k,v in lo.items()})
        total+=len(g['ids'])*np.array([len(hi['t']),len(lo.get('t',()))])
        np.savez(SURF/f'template{i:03d}.npz',**a)
    print('Viewport plant triangles',total[1],'render',total[0])
if __name__=='__main__':main()
