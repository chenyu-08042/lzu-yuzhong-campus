"""Compare all 3511 reduced-rate frames with the master at the corresponding timestamps.
Run python tests/alignment.py to measure both films. Specify master or light for one pass.
"""
from pathlib import Path
import numpy as np, json, sys, subprocess
root=Path(__file__).resolve().parents[1]
folder=root/'work/audit'
folder.mkdir(exist_ok=True,parents=True)
assets=root/'assets'
def small(movie,tag,master):
    path=next(assets.glob('*'+movie+'.mp4'))
    out=folder/(tag+'.bin')
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-an','-sn','-dn','-vf',
        (r'select=not(mod(n\,2)),' if master else '')+'scale=160:90:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-f','rawvideo',str(out)]
    subprocess.run(cmd,check=True)
    assert out.stat().st_size==3511*160*90
    print(path.name, 'measured all 3511 positions', flush=True)
if len(sys.argv)==1 or 'master' in sys.argv:
    small('1440p60','ref',True)
if len(sys.argv)==1 or 'light' in sys.argv:
    small('1080p30','light',False)
    a,b=(np.memmap(folder/(tag+'.bin'),mode='r',dtype='u1').reshape((3511,-1)) for tag in ('ref','light'))
    # Neighbor minima are diagnostic only. During the final nearly stationary
    # pullback, compression noise can exceed the small differences between samples.
    mae=[];corr=[];closest=[]
    for i in range(3511):
        im=b[i].astype('f4'); ref=a[i].astype('f4')
        diff=np.abs(im-ref).mean()
        mae.append(float(diff))
        ref-=ref.mean()
        tgt=im-im.mean()
        corr.append(float(np.dot(ref,tgt) / ((np.dot(ref,ref)*np.dot(tgt,tgt))**.5)))
        lo=max(i-1,0);hi=min(i+2,len(a))
        closest.append(int(np.abs(im-a[lo:hi]).mean(axis=1).argmin()+lo-i))
    stats={'size':[160,90],'pairs':len(corr),'correlation_min':min(corr),'lowest_at_s':round(int(np.argmin(corr))/30,3),
        'mean_error':float(np.mean(mae)), 'worst_error':max(mae),'worst_at_s':round(int(np.argmax(mae))/30,3),
        'neighbor_better':int(np.count_nonzero(closest)),'neighbor_indices':np.flatnonzero(closest).tolist()}
    print(stats,flush=True)
    (folder/'cross-film.json').write_text(json.dumps(stats,indent=1))
    assert min(corr)>.97
