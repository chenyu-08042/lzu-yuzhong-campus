"""Cut paving at the actual terrain breaklines and drape all layers together."""
import numpy as np
import shapely
from mesh import ROAD, colour, mapbox_earcut
from terrain5 import design, z


def _pieces(pg, area_tol=.000015):
    parts = shapely.get_parts(pg)
    selected = (shapely.get_type_id(parts) == 3) & (shapely.area(parts) > area_tol)
    return parts[selected]


def _domain(pg, x, y):
    lo,bottom,hi,top=pg.bounds
    i0=max(0,np.searchsorted(x,lo,'right')-1)
    i1=min(len(x)-1,np.searchsorted(x,hi))
    j0=max(0,np.searchsorted(y,bottom,'right')-1)
    j1=min(len(y)-1,np.searchsorted(y,top))
    return i0,i1,j0,j1


def _cells(polygon, tol=.0010):
    """Clip in small blocks, then split nonplanar cells at their diagonal.

    A walk or crown meets its kerb precisely even on a crossfall or where
    the cut slope changes abruptly. Fast paths skip flat playing surfaces.
    """
    grade=design()[0]
    xs,ys,Z=grade.x,grade.y,grade.h
    i0,i1,j0,j1=_domain(polygon,xs,ys)
    if i0>=i1 or j0>=j1:
        return
    if i1-i0<=2 and j1-j0<=2:
        x,y,w,h=polygon.bounds
        if np.ptp(Z[j0:j1+1,i0:i1+1])<tol:
            yield _pieces(polygon)
            return
    step=15
    fast=i1-i0<=step and j1-j0<=step
    if not fast:
        shapely.prepare(polygon)
    for j in range(j0,j1,step):
        for i in range(i0,i1,step):
            a,b=min(i+step,i1),min(j+step,j1)
            if fast:
                local=polygon
            else:
                frame=shapely.box(xs[i],ys[j],xs[a],ys[b])
                if not polygon.intersects(frame):continue
                local=shapely.clip_by_rect(polygon,xs[i],ys[j],xs[a],ys[b])
                if not local.is_valid:
                    local=shapely.intersection(polygon,frame)
                if local.is_empty:continue
            g=Z[j:b+1,i:a+1]
            if np.ptp(g)<tol:
                yield _pieces(local)
                continue
            # For a cell with corner heights ABCD the largest departure
            # from the opposite triangulation is |A+C-B-D| / 2.
            jx,ix=np.mgrid[j:b,i:a]
            dl=np.abs(np.diff(np.diff(g,axis=1),axis=0))>2*tol
            x0,y0,x1,y1=xs[ix],ys[jx],xs[ix+1],ys[jx+1]
            boxes=shapely.box(x0,y0,x1,y1)
            shapely.prepare(local)
            live=shapely.intersects(local,boxes)
            if not np.any(live):continue
            shapes=boxes[live & ~dl]
            diagonal=live & dl
            if np.any(diagonal):
                a0,b0,a1,b1=[q[diagonal] for q in (x0,y0,x1,y1)]
                pts=np.stack((a0,b0,a1,b0,a1,b1,a0,b1),-1).reshape(-1,4,2)
                tris=shapely.polygons(np.vstack([pts[:,[0,1,2]],pts[:,[2,3,0]]]))
                shapes=np.r_[shapes,tris]
            cut=shapely.intersection(shapes,local)
            yield _pieces(cut)


def _triangulate(parts):
    """Bulk ring extraction avoids one Python call per terrain vertex."""
    rings,which=shapely.get_rings(parts, return_index=True)
    counts=shapely.get_num_coordinates(rings)
    xy=shapely.get_coordinates(rings)
    # GEOS closes each ring. Earcut expects the closing vertex omitted.
    keep=np.ones(len(xy),dtype=bool)
    keep[np.cumsum(counts)-1]=False
    xy=xy[keep]
    ends=np.r_[0,np.cumsum(counts-1,dtype=np.uint32)].astype(np.uint32)
    first=np.r_[0,np.flatnonzero(np.diff(which))+1,len(which)]
    simple=(np.diff(first)==1) & ((counts[first[:-1]]-1)==3)
    faces=[]
    if simple.any():
        start=ends[first[:-1][simple]]
        f=start[:,None]+np.arange(3)
        p,q,r=np.transpose(xy[f],(1,0,2))
        cw=(q[:,0]-p[:,0])*(r[:,1]-p[:,1]) < (q[:,1]-p[:,1])*(r[:,0]-p[:,0])
        f[cw]=f[cw,::-1]
        faces.append(f)
    for j in np.flatnonzero(~simple):
        a,b=first[j],first[j+1]
        base=ends[a]
        f=mapbox_earcut.triangulate_float64(xy[base:ends[b]],ends[a+1:b+1]-base)
        if len(f):
            faces.append((f+base).reshape(-1,3))
    return xy,np.vstack(faces).astype('i4') if faces else np.empty((0,3),'i4')


def pave(m,pg,top,color,mat=ROAD,tol=.0010,split=None):
    """top is an offset in metres or a vectorised offset function of x and y."""
    if pg.is_empty:return
    x0,y0,x1,y1=pg.bounds
    if not callable(top) and max(x1-x0,y1-y0)<1.2:
        h=z((x0+x1)*.5,(y0+y1)*.5)
        sag=max(abs((z(x0,y0)+z(x1,y1))*.5-h),abs((z(x0,y1)+z(x1,y0))*.5-h))
        if sag<tol*.6:
            m.roof(pg,lambda x,y:z(x,y)+top,color,mat)
            return
    # Intersections with a fixed-precision OSM polygon must not round
    # independently on either side of a terrain edge.
    area=shapely.set_precision(pg,0.)
    parts=[row for row in _cells(area,tol) if len(row)]
    if not parts:return
    parts=np.concatenate(parts)
    xy,f=_triangulate(split(parts) if split else parts)
    if not len(f):return
    x,y=xy.T
    offset=top(x,y) if callable(top) else top
    points=np.column_stack((xy,z(x,y)+offset))
    n=len(f)
    m.blocks.append((points.astype('f4'),f,np.broadcast_to(np.asarray(colour(color),'u1'),(n,3)).copy(),
                     np.full(n,m.gid,'i4'),np.full(n,mat,'u1')))


def _split(lines):
    """Line segments contained in a single terrain triangle, in source order."""
    parts=shapely.get_parts(lines)
    xy,k=shapely.get_coordinates(parts,return_index=True)
    ok=(k[:-1]==k[1:]) & (np.abs(np.diff(xy,axis=0)).sum(1)>.001)
    a,b=xy[:-1][ok],xy[1:][ok]
    v=b-a
    base=np.arange(len(a))
    indices=[base,base]
    fractions=[np.zeros(len(a)),np.ones(len(a))]
    terrain=design()[0]
    for dim,knots in enumerate((terrain.x,terrain.y)):
        u=np.searchsorted(knots,np.minimum(a[:,dim],b[:,dim]),'right')
        n=np.maximum(0,np.searchsorted(knots,np.maximum(a[:,dim],b[:,dim]))-u)
        case=np.repeat(base,n)
        i=u[case]+np.arange(len(case))-np.repeat(np.cumsum(n)-n,n)
        t=(knots[i]-a[case,dim])/v[case,dim]
        indices.append(case)
        fractions.append(t)
    edge,t=np.concatenate(indices),np.concatenate(fractions)
    order=np.lexsort((t,edge))
    path=a[edge[order]]+t[order,None]*v[edge[order]]
    take=(np.diff(edge[order])==0) & (np.abs(np.diff(path,axis=0)).sum(1)>.001)
    p,q=path[:-1][take],path[1:][take]
    # A grid quad may be twisted. Split at its SW–NE diagonal as well.
    ds=np.zeros((2,len(p)))
    for dim,knots in enumerate((terrain.x,terrain.y)):
        i=np.clip(np.searchsorted(knots,(p[:,dim]+q[:,dim])*.5),1,len(knots)-1)
        ds+=(1.-2.*dim)*(np.array([p[:,dim],q[:,dim]])-knots[i-1])/(knots[i]-knots[i-1])
    cross=ds[0]*ds[1] < -1.e-10
    split=ds[0,cross]/(ds[0,cross]-ds[1,cross])
    r=p[cross]+split[:,None]*(q[cross]-p[cross])
    count=1+cross.astype('i4')
    start,end=np.repeat(p,count,axis=0),np.repeat(q,count,axis=0)
    i=np.cumsum(count)[cross]-1
    start[i]=r
    end[i-1]=r
    return start,end


def sidewalls(m,lines,base,cap,color,mat=ROAD):
    """Both heights are offsets. Cut the face on the very same mesh as its cap."""
    if lines.is_empty:return
    a,b=_split(lines)
    ok=np.abs(b-a).sum(1)>.001
    a,b=a[ok],b[ok]
    if not len(a):return
    if not callable(base) and not callable(cap) and len(a)>1:
        # Omit redundant collinear splits on terraces and almost planar
        # stretches. Each merge must agree to half a millimetre vertically.
        for _ in range(3):
            join=np.abs(a[1:]-b[:-1]).sum(1)<1.e-7
            delta=b-a
            length=np.linalg.norm(delta,axis=1)
            unit=delta/length[:,None]
            join&=np.abs(np.diff(unit,axis=0)).sum(1)<1.e-6
            h0,h1=z(*a.T),z(*b.T)
            t=length[:-1]/(length[:-1]+length[1:])
            join&=np.abs(h1[:-1]-h0[:-1]*(1.-t)-h1[1:]*t)<.0005
            join[1::2]&=~join[::2][:len(join[1::2])]
            join[1:-1:2]&=~join[2::2]
            drop=np.flatnonzero(join)
            if not len(drop):break
            b[drop]=b[drop+1]
            keep=np.r_[True,~join]
            a,b=a[keep],b[keep]
    ends=np.vstack([a,b])
    x,y=ends.T
    h=z(x,y)
    bottom=np.column_stack((ends,h+(base(x,y) if callable(base) else base)))
    top=np.column_stack((ends,h+(cap(x,y) if callable(cap) else cap)))
    n=len(a)
    faces=(np.arange(n)[:,None]+n*np.array([1,0,2,2,3,1])).reshape(-1,3)
    m.blocks.append((np.vstack([bottom,top]).astype('f4'),faces.astype('i4'),
                     np.broadcast_to(np.asarray(colour(color),'u1'),(2*n,3)).copy(),
                     np.full(2*n,m.gid,'i4'),np.full(2*n,mat,'u1')))
