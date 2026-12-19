"""Scene-index a locally supplied clip and select a registered reference image per shot.

Optional analysis tool, outside the campus build. Requires ffprobe and opencv-python-headless.
Run with the source video(s) as arguments. No download, recognition service or generative fill.
"""
import argparse,json,subprocess
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
cv.setRNGSeed(5)

def timeline(path):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','frame=best_effort_timestamp_time','-of','json',str(path)]))
    pts=np.array([float(a['best_effort_timestamp_time']) for a in data['frames']])
    c=cv.VideoCapture(str(path));scores=[];prev=None
    while True:
        ok,f=c.read()
        if not ok:break
        y=cv.cvtColor(f[30:-36,90:-90],cv.COLOR_BGR2GRAY)
        small=cv.resize(y,(112,72),interpolation=cv.INTER_AREA)
        edge=cv.Laplacian(y,cv.CV_32F,ksize=3)
        sharp=float(np.mean(np.minimum(np.abs(edge),80)))
        scores.append([0 if prev is None else float(cv.absdiff(small,prev).mean()),sharp,
                       float(np.mean(small)),float(np.std(small))])
        prev=small
    c.release()
    if len(scores)!=len(pts):raise ValueError('Cannot establish frame times')
    return pts,np.array(scores)

def register(frames,index):
    base=frames[index];h,w=base.shape[:2]
    mask=np.full((h,w),255,'u1')
    # Do not use static video typography as a motion cue. Preserve caption areas as supplied.
    mask[:int(.21*h),:int(.26*w)]=0
    mask[int(.75*h):,int(.68*w):]=0
    Y=cv.cvtColor(base,cv.COLOR_BGR2GRAY)
    corners=cv.goodFeaturesToTrack(Y,650,.008,11,mask=mask,blockSize=7)
    out=base.astype('f4')*1.65
    weights=np.full((h,w,1),1.65,'f4')
    records=[]
    for idx,f in frames.items():
        if idx==index or corners is None or len(corners)<32:continue
        src=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
        pts,status,err=cv.calcOpticalFlowPyrLK(Y,src,corners,None,winSize=(21,21),maxLevel=3)
        pick=(status[:,0]==1)&(err[:,0]<20)
        if pick.sum()<24:continue
        A=pts[pick].reshape(-1,2);B=corners[pick].reshape(-1,2)
        H,inliers=cv.findHomography(A,B,cv.RANSAC,1.04,maxIters=360)
        if H is None or inliers.sum()<max(22,len(A)*.55):continue
        uv=cv.perspectiveTransform(A[None,:],H)[0]
        residual=np.median(np.linalg.norm(uv[inliers[:,0]>0]-B[inliers[:,0]>0],axis=1))
        if residual>.55:continue
        corrected=cv.warpPerspective(f,H,(w,h),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
        gap=np.max(cv.absdiff(corrected,base),axis=2).astype('f4')
        vote=np.clip(1-(gap/19.)**2,0,1)**2
        vote[mask==0]=0
        vote=vote[...,None]
        weights+=vote
        out+=corrected.astype('f4')*vote
        records.append(dict(frame=idx,inliers=int(inliers.sum()),residual_px=round(float(residual),4)))
    image=np.rint(out/weights).astype('u1')
    yc=cv.cvtColor(image,cv.COLOR_BGR2YCrCb)
    y=yc[:,:,0]
    local=cv.createCLAHE(clipLimit=1.6,tileGridSize=(10,6)).apply(y)
    contrast=cv.addWeighted(y,.78,local,.22,0)
    yc[:,:,0]=cv.addWeighted(contrast,1.31,cv.GaussianBlur(contrast,(0,0),.94),-.31,0)
    adjusted=cv.cvtColor(yc,cv.COLOR_YCrCb2BGR)
    adjusted[mask==0]=base[mask==0]
    return adjusted,records

def extract(path,folder):
    folder.mkdir(exist_ok=True,parents=True)
    if (folder/'timeline.json').is_file():
        info=json.loads((folder/'timeline.json').read_text())
        pts=np.asarray(info['pts']);scores=np.asarray(info['scores'])
    else:
        pts,scores=timeline(path)
        (folder/'timeline.json').write_text(json.dumps(dict(pts=pts.tolist(),scores=scores.tolist())))
    high=np.where(scores[:,0]>21)[0].tolist()
    high=[j for j in high if j>0 and scores[j,0]>=scores[max(j-4,0):j+5,0].max()]
    cuts=[0]+high+[len(pts)]
    picks=[];want=set()
    for a,b in zip(cuts,cuts[1:]):
        if b-a<6:continue
        # Exclude terminal fades and reject the first or last frames of a cut.
        ids=np.arange(a+max(1,int((b-a)*.12)),b-max(1,int((b-a)*.12)))
        best=ids[np.argmax(scores[ids,1]+.012*scores[ids,3]-.33*np.abs((ids-a)/(b-a)-.46))]
        ids=list(range(max(a,int(best)-3),min(b,int(best)+4)))
        picks.append((a,b,int(best),ids));want.update(ids)
    cap=cv.VideoCapture(str(path))
    atlas=[];start=0
    for i,(a,b,anchor,ids) in enumerate(picks):
        frames={}
        for j in range(start,ids[-1]+1):
            if not cap.grab():raise ValueError('Unexpected end of clip')
            if j in want:frames[j]=cap.retrieve()[1]
        start=ids[-1]+1
        image,records=register(frames,anchor)
        cv.imwrite(str(folder/('clean-%02d.png'%i)),image,[cv.IMWRITE_PNG_COMPRESSION,2])
        cv.imwrite(str(folder/('raw-%02d.png'%i)),frames[anchor],[cv.IMWRITE_PNG_COMPRESSION,2])
        rec=dict(shot=i,start=round(float(pts[a]),3),end=round(float(pts[min(b,len(pts)-1)]),3),
                 frame=anchor,time=round(float(pts[anchor]),3),registered=records)
        atlas.append(rec)
        print(folder.name,i,rec['time'],len(records),'registered frames',flush=True)
    (folder/'shots.json').write_text(json.dumps(atlas,ensure_ascii=False,indent=1))
    cap.release()

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path,nargs='+')
    ap.add_argument('--out',type=Path,default=Path('work/references'))
    args=ap.parse_args()
    for p in args.input:extract(p,args.out/p.stem.split('-')[-1])
