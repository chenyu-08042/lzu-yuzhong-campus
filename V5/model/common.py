"""Shared scene conventions. Coordinates in meters east, north, up. The V3 inputs remain read-only."""
from pathlib import Path
import os, sys, json, math, random, struct
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT/'work'
OUT = ROOT/'assets'
V3 = ROOT.parent/'Yuzhong-Campus-3D/model'
for path in (WORK, OUT):
    path.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True
sys.path.insert(0,str(V3/'src'))
sys.path.insert(0,str(ROOT/'model/sitebase'))
from landmarks import Face, Model, colour, blend, tone, MASON, GLASS, WATER, LEAF, TERRAIN, LIGHT, ROAD, METAL, TYPE, SPORT
from ground import Polygon, Point, LineString, rect, pts, tri, unary_union, fields, layout, border, z, sl, topo, roadz, blendmask, shapely, ring
from math import pi, sin, cos, atan2, hypot, sqrt
from delivery import CREDIT, CAMERAS, camera_pose
from scipy.ndimage import gaussian_filter
from shapely import affinity

# Materials extending the V3 surface numbers. IDs are stable across web, film and export.
BRICK, CLAD, BRONZE, TIMBER, SOIL, PATH, SCREEN, TURF, ROCK, SNOWCAP, LITTER, FLAG, TILE, RIDGE, PLANTING = range(10,25)
MATS = [
 ('石灰石与混凝土',.72,0),('窗玻璃',.22,.38),('水面',.15,.36),('修剪绿篱',.86,0),
 ('草坪',.93,0),('灯具',.32,.08),('沥青与铺装',.88,0),('烤漆金属',.36,.52),
 ('字牌',.42,.27),('运动场地',.8,0),('红砖',.87,0),('幕墙石板',.67,0),
 ('铸铜',.43,.76),('原木',.83,0),('泥土',.97,0),('细石面砖',.8,0),
 ('显示屏',.39,.1),('草皮与绿带',.88,0),('岩石',.91,0),('积雪',.85,0),
 ('落叶',.75,0),('旗帜',.78,0),('瓦面',.68,.08),('黄土与灌丛',.95,0),('植被字',.87,0)
]
SEASONS = ['夏','秋','冬','春']
def save_json(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
def packfaces(V,F,C,G,M,L):
    good=np.empty(len(F),bool)
    for i in range(0,len(F),100000):
        q=V[F[i:i+100000]]
        good[i:i+100000]=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-7
    F,C,G,M=[k[good] for k in (F,C,G,M)]
    ids,rev=np.unique(F.ravel(),return_inverse=True)
    return dict(vertices=V[ids].astype('f4'),faces=rev.reshape(-1,3).astype('i4'),
                colors=C.astype('u1'),groups=G.astype('i4'),materials=M.astype('u1'),labels=np.array(L))
def split_static(a):
    V,F,C,G,M,L=[a[n] for n in ('vertices','faces','colors','groups','materials','labels')]
    order=G.argsort(kind='stable')
    start=0
    for j,n in enumerate(np.bincount(G)):
        if not n: continue
        ix=order[start:start+n]
        start+=n
        use,ind=np.unique(F[ix].ravel(),return_inverse=True)
        yield j,str(L[j]),V[use],ind.reshape(-1,3).astype('i4'),C[ix],M[ix]
def read_static():
    with np.load(WORK/'campus.npz',allow_pickle=False) as fs:
        return dict(fs)
def axial(x):
    return -119.1+.023*x
def pitch_for_grade(x,y):
    return float(z(x,y))
def pathpoint(pts,t):
    u=min(len(pts)-1.00001,max(0,t*(len(pts)-1)))
    return np.array(pts[int(u)])*(1-u%1)+np.array(pts[int(u)+1])*(u%1)
def write_block(m,V,F,C,matid):
    n=len(F)
    m.blocks.append((np.array(V,dtype='f4'),np.array(F,dtype='i4'),np.array(C,dtype='u1'),
                     np.full(n,m.gid,'i4'),np.broadcast_to(matid,(n,)).astype('u1')))
def ball(m,p,r,c,mat=0,n=12,h=7,ang=0):
    """Closed ellipsoid with polygon rings, axes aligned to a horizontal frame."""
    x,y,z0=p
    V=[(x,y,z0-r[2]),(x,y,z0+r[2])]
    F=[]
    for j in range(1,h):
        azi=j*pi/h
        for i in range(n):
            u=r[0]*sin(azi)*cos(i*2*pi/n)
            v=r[1]*sin(azi)*sin(i*2*pi/n)
            V.append((x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z0-r[2]*cos(azi)))
            a,b=2+n*(j-1)+i,2+n*(j-1)+(i+1)%n
            if j>1: F.extend([(a-n,b-n,b),(a-n,b,a)])
            else: F.append((0,b,a))
            if j==h-1: F.append((1,a,b))
    m.surface(V,F,c,mat)
def sweep(m,points,radii,c,mat=METAL,n=8,cap=True,facet=0):
    """Tapered polyline with parallel-transport frames and optional fluted stroke."""
    P=np.asarray(points,dtype=float)
    tangent=np.gradient(P,axis=0)
    tangent/=np.maximum(np.linalg.norm(tangent,axis=1,keepdims=True),1e-8)
    up=np.eye(3)[np.argmin(np.abs(tangent[0]))]
    a=np.arange(n)*2*pi/n
    ca,sa=np.cos(a)[:,None],np.sin(a)[:,None]
    V=[]; F=[]
    for j,(p,t,r) in enumerate(zip(P,tangent,radii)):
        u=np.cross(up,t);u/=max(1.e-8,np.linalg.norm(u));up=np.cross(t,u)
        rx,ry=(r,r) if np.isscalar(r) else r
        V.extend(p+(u*rx*ca+up*ry*sa)*(1+facet*np.cos(a*5+1.53*j)[:,None]))
        if j:
            for i in range(n):
                aa,bb=n*(j-1)+i,n*(j-1)+(i+1)%n
                F.extend([(aa,bb,bb+n),(aa,bb+n,aa+n)])
    if cap:
        l=len(V)-n
        for i in range(1,n-1): F.extend([(0,i+1,i),(l,l+i,l+i+1)])
    m.surface(V,F,c,mat)
