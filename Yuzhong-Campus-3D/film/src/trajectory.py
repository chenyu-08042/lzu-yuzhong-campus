"""Single camera authority for both the CPU renderer and Blender.
Ordinate: +X east, +Y north, +Z up (metres). All angles in degrees.
The eye coordinates on disk are absolute; the comments in views.json
describe the production approach. 'tilt' is a fraction of the natural
perspective tilt, the remainder delivered by optical rise / sensor shift.
No time remapping, simulated subjects, random jitter or dynamic zoom.
"""
from pathlib import Path
import json, math
ROOT=Path(__file__).resolve().parents[1]
DEFAULT=Path(__file__).with_name("views.json")

def read(path=DEFAULT):
    config=json.loads(Path(path).read_text('utf-8'))
    assert config['fps']>0 and config['width']>0 and config['height']>0
    assert len(set(s['id'] for s in config['shots']))==len(config['shots'])
    for s in config['shots']:
        assert s['frames']>=2 and 0.<s['fov']<128 and 0.<=s['tilt']<=1
        assert all(len(s[x])==3 for x in ('eye_in','eye_out','target_in','target_out'))
        assert all(math.isfinite(v) for x in ('eye_in','eye_out','target_in','target_out') for v in s[x])
    return config

def blend(a,b,t):
    return [u + (v-u)*t for u,v in zip(a,b)]

def frame(shot,j):
    t=max(0,min(1,float(j)/(shot['frames']-1)))
    # A slow grip dolly: no harsh ease at either cut.
    u=.6*t + .4*t*t*(3.-2*t)
    eye=blend(shot['eye_in'],shot['eye_out'],u)
    focus=blend(shot['target_in'],shot['target_out'],u)
    arc=shot.get('bow',[0.,0.,0.])
    pan=shot.get('pan',[0.,0.,0.])
    k=4.*u*(1.-u)
    eye=[p+h*k for p,h in zip(eye,arc)]
    focus=[p+h*k for p,h in zip(focus,pan)]
    return eye,focus,float(shot['fov']),float(shot['tilt'])

def basis(eye,focus,fov,tilt):
    """Return camera right/up/look basis, focal length mm, Blender shift_y."""
    x,y,z=[b-a for a,b in zip(eye,focus)]
    zh=z*tilt
    D=math.sqrt(x*x+y*y)
    L=math.sqrt(x*x+y*y+zh*zh)
    assert D>1e-5
    d=(x/L,y/L,zh/L)
    r=(y/D,-x/D,0.)
    u=(-x*zh/(L*D),-y*zh/(L*D),D/L)
    denom=math.tan(math.radians(fov)*.5)
    shift_y=.5*(x*u[0]+y*u[1]+z*u[2]) / ((x*d[0]+y*d[1]+z*d[2])*denom)
    return r,u,d,18./denom,shift_y

def timings(config):
    now=0
    for k,shot in enumerate(config['shots']):
        yield k,shot,now
        now+=shot['frames']

if __name__=='__main__':
    data=read()
    for k,s,n in timings(data):
        print('%02d  %04d–%04d   %5.2f–%5.2f   %s %s'%(k+1,n+1,n+s['frames'],n/data['fps'],(n+s['frames'])/data['fps'],s['title'],s.get('subtitle','')))

