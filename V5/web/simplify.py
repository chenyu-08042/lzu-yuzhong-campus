"""Terrain topology used only in motion on slower clients. All source heights are shared."""
import numpy as np
from scipy.spatial import Delaunay

def fast_terrain(v,f,ids):
    vertices=np.arange(int(f.max())+1)
    p=v[vertices].astype('f8')
    x,y,z=p.T
    inside=(x>-825)&(x<822)&(y>-546)&(y<504)
    west=(x<-731)&(x>-1462)&(np.abs(y)<692)
    lettering=(x<-786)&(x>-1264)&((np.abs(y-217)<64)|(np.abs(y+145)<65))&(np.abs(z-123)<64)
    error=np.where(inside,.017,np.where(lettering,.531,np.where(west,1.73,4.56)))
    # Start with a sparse scaffold. Iteratively insert the worst points in each cell.
    row,col=np.searchsorted(np.unique(y),y),np.searchsorted(np.unique(x),x)
    use=((row%12==0)&(col%8==0))|((row%5==0)&(col%4==0)&inside)
    use|=((row==0)|(row==row.max()))&((col==0)|(col==col.max()))
    for k in range(16):
        pts=vertices[use]
        tri=Delaunay(p[pts,:2])
        remaining=vertices[~use]
        hit=tri.find_simplex(p[remaining,:2])
        q=tri.transform[hit]
        a,b=np.einsum('nij,nj->ni',q[:,:2],p[remaining,:2]-q[:,2]).T
        z1,z2,z3=z[pts[tri.simplices[hit]]].T
        diff=np.abs(z[remaining]-z1*a-z2*b-z3*(1-a-b))/error[remaining]
        mask=diff>1.
        if not np.any(mask):break
        # Maximum residual per face. Last tie wins.
        order=np.where(mask)[0];order=order[np.argsort(diff[order])]
        indices=np.zeros(len(tri.simplices),dtype=int)
        indices[hit[order]]=remaining[order]
        use[indices[indices>0]]=True
    print('motion surface',len(tri.simplices),'triangles, campus residual',round(float(np.max(diff[inside[remaining]]))*.017,4))
    t=pts[tri.simplices]
    # Group adjacent facets for culling and cache locality.
    centers=p[t].mean(1)
    cells=np.floor(centers[:,:2]/190).astype(int)
    key=(cells[:,0]+64)*256+cells[:,1]+64
    order=np.argsort(key,kind='stable')
    _,counts=np.unique(key,return_counts=True)
    # Values in "ids" index the original world vertices. Different colour boundaries are coincident.
    lookup=np.zeros(len(v),'u4');lookup[ids]=np.arange(len(ids),dtype='u4')
    first=0
    for n in counts:
        face=t[order[first:first+n]]
        q=p[face].reshape(-1,3)
        lo=q.min(0);hi=q.max(0)
        yield np.r_[(lo+hi)/2,(hi-lo)/2+.42],lookup[face]
        first+=n
