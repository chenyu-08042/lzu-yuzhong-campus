"""Reproject semantic ENU controls into a centred 1280x720 pinhole camera.
All inputs are small numeric tables. Neither the videos nor NumPy are needed.
The residuals describe image-plane alignment, not survey accuracy.
"""
from pathlib import Path
from math import radians,sin,cos,tan,hypot,dist,floor
from statistics import median
import sys,csv
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'film'))
from observations import records
DEST=ROOT/'data/对位'

def project(obs,xyz):
    x,y,z=(i-j for i,j in zip(xyz,obs['p']))
    a,b,c=map(radians,(obs['bearing'],obs['down'],obs['roll']))
    r=x*cos(a)-y*sin(a)
    q=x*sin(a)+y*cos(a)
    f=q*cos(b)-z*sin(b)
    assert f>0,(obs['take'],xyz)
    up=q*sin(b)+z*cos(b)
    d=640/tan(radians(obs['fov'])/2)/f
    return 640+d*(r*cos(c)+up*sin(c)),360+d*(r*sin(c)-up*cos(c))

def percentile(seq,p):
    a=sorted(seq)
    x=p*(len(a)-1);i=floor(x)
    return a[i]+(x-i)*(a[min(i+1,len(a)-1)]-a[i])

def calculate():
    poses={o['take']:o for o in records()}
    for o in poses.values():o['checks']=[]
    with (DEST/'控制点.csv').open(encoding='utf-8-sig') as f:
        stream=csv.reader(f);next(stream)
        for key,kind,name,*numbers in stream:
            x,y,z,u,v=map(float,numbers)
            a,b=project(poses[key],[x,y,z])
            e=hypot(u-a,v-b)
            poses[key]['checks'].append([name,kind,u,v,round(a,2),round(b,2),round(e,3)])
    for o in poses.values():
        err=[v[-1] for v in o['checks']]
        o.update(count=len(err),median=round(median(err),2),p90=round(percentile(err,.9),2),max=round(max(err),2))
    return poses

def summary(poses):
    lines=['| 机位 | 镜号 | 片内秒 | 主体 | 相机 E / N / U（米） | 方位 | 下俯 | 水平视角 | 对应点 | 中位差 px | P90 px |',
           '| ---: | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for i,(key,o) in enumerate(poses.items(),56):
        pos=' / '.join(f'{n:.1f}' for n in o['p'])
        lines.append(f"| {i} | {key} | {o['seconds']:.3f} | {o['name']} | {pos} | {o['bearing']:.1f}° | {o['down']:.1f}° | {o['fov']:.1f}° | {o['count']} | {o['median']:.1f} | {o['p90']:.1f} |")
    return '\n'.join(lines)

def main():
    poses=calculate()
    path=DEST/'重投影.csv'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['镜号','位置','组别','原图u','原图v','模型u','模型v','偏差_px'])
        for k,o in poses.items():
            for row in o['checks']:w.writerow([k,*row])
    total=[v[-1] for o in poses.values() for v in o['checks']]
    print(len(poses),'cameras,',len(total),'points, global median',round(median(total),3),'px')
    print(summary(poses))

if __name__=='__main__':main()
