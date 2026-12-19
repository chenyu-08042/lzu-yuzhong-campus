"""Optional refinement of a still camera. Always verify the rendered silhouette and foreground.
python tools/framefit.py 173139-05 --radius 60
Only writes candidate camera rows to stdout, never changes the model or original observations.
"""
from reproject import DEST,calculate,project
from scipy.optimize import least_squares
from math import cos,sin,radians,dist
import argparse,csv,sys,numpy as np

def refine(key,obs,r):
    o=obs[key].copy()
    rows=[]
    with (DEST/'控制点.csv').open(encoding='utf-8-sig') as f:
        for k,group,label,*p in list(csv.reader(f))[1:]:
            if k==key:rows.append([*map(float,p),.4 if group in ('远景','辅') else 1.])
    x=np.array(rows,dtype=float)
    p0=np.array([*o['p'],o['bearing'],o['down'],o['fov'],o['roll']])
    d=dist(o['p'],o['target'])
    def measure(p):
        o.update(p=p[:3],bearing=p[3],down=p[4],fov=p[5],roll=p[6])
        pix=np.array([project(o,pt) for pt in x[:,:3]])
        return pix-x[:,3:5]
    scale=np.array([r,r,min(14,r*.25),16.,9.,min(o['fov']*.6,15.),.35])
    def res(p):
        return np.r_[(measure(p)*(x[:,5,None]/12.)).ravel(),(p-p0)/scale]
    low,high=p0-scale*2.5,p0+scale*2.5
    low[2]=max(low[2],23.)
    low[5]=max(3.,low[5])
    p=least_squares(res,p0,bounds=(low,high),loss='soft_l1',x_scale=scale,max_nfev=500).x
    error=np.linalg.norm(measure(p),axis=1)
    a,b=np.radians(p[3:5])
    t=p[:3]+d*np.array([sin(a)*cos(b),cos(a)*cos(b),-sin(b)])
    print(key,'median %.1f > %.1f, P90 %.1f > %.1f'%(o['median'],np.median(error),o['p90'],np.percentile(error,90)),file=sys.stderr)
    print(key,' '.join(f'{v:.6f}' for v in [*p[:3],*t,p[5],p[6]]),o['phase'],0)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('keys',nargs='+')
    ap.add_argument('--radius',type=float,default=24.)
    args=ap.parse_args()
    obs=calculate()
    for key in args.keys:refine(key,obs,args.radius)
