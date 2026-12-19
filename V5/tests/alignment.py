"""Compare all 5760 release frames against the intermediate master, with season graphics masked.
Use master or exhibit to do a single pass. Each image corresponds to one displayed pose.
"""
from pathlib import Path
import numpy as np, json, sys, subprocess
root=Path(__file__).resolve().parents[1]
folder=root/'work/audit'
folder.mkdir(exist_ok=True,parents=True)
assets=root/'assets'
def small(movie,tag,master):
    path=next((root/'work' if master else assets).glob('*'+movie+'.mp4'))
    out=folder/(tag+'.bin')
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-an','-sn','-dn','-vf',
        'scale=160:90:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-f','rawvideo',str(out)]
    subprocess.run(cmd,check=True)
    assert out.stat().st_size==5760*160*90
    print(path.name, 'measured all 5760 positions', flush=True)
if len(sys.argv)==1 or 'master' in sys.argv:
    small('1440p60','ref',True)
if len(sys.argv)==1 or 'exhibit' in sys.argv:
    small('1080p60','exhibit',False)
    a,b=(np.memmap(folder/(tag+'.bin'),mode='r',dtype='u1').reshape((5760,-1)) for tag in ('ref','exhibit'))
    # Neighbor minima are diagnostic only. During the final nearly stationary
    # pullback, compression noise can exceed the small differences between samples.
    # The title plate occupies the bottom-left 1032 by 410 pixels at most.
    # During each overlay, compare every other pixel with a 3 pixel filter margin.
    sys.path.insert(0,str(root/'film'))
    from chapters import WINDOWS
    visible=np.ones((90,160),bool)
    visible[52:,:89]=False
    visible=visible.ravel()
    mae=[];corr=[];closest=[];masked=0
    for i in range(5760):
        has_title=any(a0-.06 <= i/60 <= a1+.06 for a0,a1 in WINDOWS)
        masked+=int(has_title)
        keep=visible if has_title else slice(None)
        im=b[i,keep].astype('f4'); ref=a[i,keep].astype('f4')
        diff=np.abs(im-ref).mean()
        mae.append(float(diff))
        ref-=ref.mean()
        tgt=im-im.mean()
        corr.append(float(np.dot(ref,tgt) / ((np.dot(ref,ref)*np.dot(tgt,tgt))**.5)))
        lo=max(i-1,0);hi=min(i+2,len(a))
        closest.append(int(np.abs(im-a[lo:hi,keep]).mean(axis=1).argmin()+lo-i))
    stats={'size':[160,90],'pairs':len(corr),'framesWithOverlayMask':masked,'correlation_min':min(corr),'lowest_at_s':round(int(np.argmin(corr))/60,3),
        'mean_error':float(np.mean(mae)), 'worst_error':max(mae),'worst_at_s':round(int(np.argmax(mae))/60,3),
        'neighbor_better':int(np.count_nonzero(closest)),'neighbor_indices':np.flatnonzero(closest).tolist()}
    print({k:v for k,v in stats.items() if k!='neighbor_indices'},flush=True)
    (folder/'cross-film.json').write_text(json.dumps(stats,indent=1))
    assert min(corr)>.97
