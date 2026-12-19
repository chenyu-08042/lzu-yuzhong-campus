"""Luma-only, source-timed motion-adaptive reference copies. No synthetic frames.

Run with PyAV 15, opencv-python-headless 4.12 and NumPy. Use ffmpeg and
ffprobe for AAC stream copy, timed optional subtitles and timestamps.
Provide source MP4s by their original six-digit suffix. Private output only.
"""
import argparse, subprocess as sp, re, json, tempfile, time
from pathlib import Path
import av, cv2 as cv, numpy as np
ROOT=Path(__file__).resolve().parents[1]
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)

def list_shots(path):
    groups={};key=None;number=56
    for line in path.read_text(encoding='utf8').splitlines():
        if m:=re.match(r'^## (\d{6}) · (.+)',line):
            key=m[1]
            groups[key]={'title':m[2],'shots':[]}
        if key and re.match(r'^\| [0-9]+\.[0-9]+–',line):
            duration,frame,title,_,_=[v.strip() for v in line.strip('|').split('|')]
            used='城关' not in title
            a,b=map(float,duration.split('–'))
            name=title.split(' · ')[-1]
            if '53 号楼' in name:name='闻韶楼西侧彩绘与 53 号牌（推定）'
            index=len(groups[key]['shots'])
            info=('榆中校区' if used else '城关校区')+'  ·  '+name
            location=('V5 机位 '+str(number) if used else '不纳入榆中模型')+'   /   '+key+'-%02d'%index
            groups[key]['shots'].append((a,b,info,location))
            number+=used
    return groups

def timestamp(t):
    minute,ms=divmod(round(t*1000),60000)
    return f'{minute//60:02d}:{minute%60:02d}:{ms//1000:02d},{ms%1000:03d}'

def timed(shots):
    return ''.join(f'{i}\n{timestamp(a)} --> {timestamp(b)}\n{name}\n{location}\n\n'
            for i,(a,b,name,location) in enumerate(shots,1))

def fingerprint(file,stream):
    return sp.check_output(['ffmpeg','-v','error','-i',str(file),'-map','0:'+stream+':0',
        '-codec','copy','-f','hash','-hash','sha256','-'],text=True).strip()

def info(file):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))
    stamps=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
          'packet=pts_time','-of','csv=p=0',str(file)],text=True)
    return {v['codec_type']:v for v in meta['streams']},sorted(float(s) for s in stamps.splitlines() if s.strip())

def verify(source,target,subtitles):
    a,ti=info(source);b,to=info(target)
    assert ti==to and len(ti)==int(a['video']['nb_frames']), (len(ti),len(to))
    for k in ['width','height','pix_fmt','color_range','color_space','color_primaries','color_transfer','chroma_location']:
        assert a['video'][k]==b['video'][k],(k,a['video'][k],b['video'][k])
    # VFR cut: demuxer-reported video duration may depend on the final
    # reordered DTS by up to one 30 Hz sample. Require ALL presentation
    # timestamps, including the last, to match exactly above.
    assert abs(float(a['video']['duration'])-float(b['video']['duration']))<=1/30+.00001
    assert b['subtitle']['codec_name']=='mov_text' and int(b['subtitle']['nb_frames'])>=subtitles
    assert fingerprint(source,'a')==fingerprint(target,'a')
    assert abs(float(a['audio']['start_time'])-float(b['audio']['start_time']))<.001
    sp.run(['ffmpeg','-v','error','-threads','1','-xerror','-i',str(target),'-map','0:v:0','-f','null','-'],check=True)
    return len(ti)

def mask(h,w):
    cov=np.full((h,w),255,'u1')
    # Keep the moving publisher identifiers and the edit's lettering.
    cov[:round(.23*h),:round(.26*w)]=0
    cov[round(.745*h):,round(.742*w):]=0
    return cov,cv.GaussianBlur(cov,(69,69),10).astype('f4')*(1/255)

def neighbors(ref,adjacent,cov):
    # Estimate a projective warp on sparse correspondences. Never use the
    # transform to change the source framing. Disagreeing pixels receive zero
    # weight (parallax, occlusions, leaves, figures and traffic).
    h,w=ref.shape
    corners=cv.goodFeaturesToTrack(ref,330,.009,16,mask=cov,blockSize=7)
    if corners is None or len(corners)<30:return ref,0
    weights=np.full(ref.shape,2.9,'f4')
    signal=np.zeros(ref.shape,'f4')
    hits=0
    for neighbor in adjacent:
        pts,ok,err=cv.calcOpticalFlowPyrLK(ref,neighbor,corners,None,winSize=(19,19),maxLevel=3)
        valid=(ok[:,0]==1)&(err[:,0]<14.)
        if valid.sum()<26:continue
        u=pts[valid].reshape(-1,2);v=corners[valid].reshape(-1,2)
        H,inl=cv.findHomography(u,v,cv.RANSAC,1.1,maxIters=180)
        if H is None or inl.sum()<max(24,len(u)*.61):continue
        res=np.linalg.norm(cv.perspectiveTransform(u[None],H)[0]-v,axis=1)
        if np.median(res[inl[:,0]==1])>.58:continue
        warped=cv.warpPerspective(neighbor,H,(w,h),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
        dif=cv.subtract(warped,ref,dtype=cv.CV_32F)
        diff2=dif*dif
        # A sharp edge is not a compression block. Limit both local motion
        # and the absolute intensity correction to protect lettering.
        score=cv.blur(diff2,(3,3))*(1/159.)+diff2*(1/191.)
        vote=np.maximum(1.-score,0.)**2
        weights+=vote
        signal+=vote*dif
        hits+=1
    if hits==0:return ref,0
    return ref.astype('f4')+signal/weights,hits

def edge_safe(ref,source,protect,haze):
    # Work in the original 16–235 BT.709 luma range. No RGB or chroma roundtrip.
    f=ref.astype('f4',copy=False)
    base=cv.GaussianBlur(f,(7,7),.98)
    low=cv.resize(cv.GaussianBlur(cv.resize(f,None,fx=.25,fy=.25,interpolation=cv.INTER_AREA),
                  (11,11),2.5),ref.shape[::-1],interpolation=cv.INTER_CUBIC)
    detail=f-base
    boost=np.clip(detail*.35,-3.6,3.6)
    # Compact detail boosts; preserve blacks, whites and the range of the
    # local original signal. Do not open up fades or synthesize microtextures.
    tone=np.clip((base-low)*.108,-4.5,4.5)+(f-129.)*haze
    change=np.clip(f-source+boost+tone,-9,9)
    amt=np.clip(np.minimum(f-17.,234.-f)*(1./22.),0,1)*protect
    update=np.rint(source+change*amt).astype('u1')
    return update

def encode(src,dest,shots,code,crf=15,limit=0):
    begin=time.monotonic()
    with av.open(str(src)) as input, av.open(str(dest),'w') as output:
        st=input.streams.video[0];st.thread_count=1
        h,w=st.height,st.width
        assert st.pix_fmt=='yuv420p' and (w,h)==(1280,720)
        mov=output.add_stream('libx264',rate=st.base_rate)
        mov.height=h;mov.width=w;mov.pix_fmt='yuv420p'
        mov.options={'preset':'fast','crf':str(crf),'tune':'film','threads':'1',
           'x264-params':'colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv:lookahead-threads=1'}
        mov.time_base=st.time_base;mov.codec_context.time_base=st.time_base
        mov.codec_context.thread_count=1
        # Exact PTS from each source frame. The architectural close-up clip
        # changes frame cadence near the outro.
        cov,alpha=mask(h,w);clock=st.time_base
        frames=input.decode(video=0)
        def grab():
            f=next(frames,None)
            if f is None:return None
            a=f.to_ndarray(format='yuv420p').copy()
            t=float(f.pts*clock)
            k=next((k for k,(start,end,*_) in enumerate(shots) if start-.00055<=t<end-.00055),-1)
            return f.pts,f.duration,k,a,a[:h].copy()
        prior=None;frame=grab();following=grab()
        n=0;counts=[0,0,0];changed=0;mad=0.
        while frame:
            pts,duration,key,yuv,y=frame
            if key>=0:
                adjacent=[q[-1] for q in (prior,following) if q is not None and q[2]==key]
                rec,hits=neighbors(y,adjacent,cov)
                filtered=edge_safe(rec,y,alpha,{'173139':.049,'768079':.009,'099746':.021}[code])
                correction=cv.absdiff(y,filtered)
                assert correction.max()<=9
                mad+=cv.mean(correction)[0];changed+=1;counts[hits]+=1
                yuv[:h]=filtered
            out=av.VideoFrame.from_ndarray(yuv,format='yuv420p')
            out.pts=pts;out.time_base=st.time_base;out.duration=duration
            if prior is None or prior[2]!=key:out.pict_type=av.video.frame.PictureType.I
            for packet in mov.encode(out):output.mux(packet)
            prior,frame,following=frame,following,grab()
            n+=1
            if n%150==0:print(code,n,'/',st.frames,round(time.monotonic()-begin,1),'s',flush=True)
            if limit and n>=limit:break
        for packet in mov.encode(None):output.mux(packet)
    print(code,n,'frames, processed',changed,'by 0/1/2 fitting neighbours',counts,
           'mean abs luma offset',round(mad/max(1,changed),3),'in',round(time.monotonic()-begin,2),'s',flush=True)

def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files',type=Path,nargs='+')
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--samples',type=int,default=0,help='First N frames, encoder diagnostic only')
    ap.add_argument('--verify',action='store_true')
    args=ap.parse_args()
    dest=args.out.resolve()
    if ROOT.parent in dest.parents:ap.error('Please specify a private directory outside this repository.')
    dest.mkdir(parents=True,exist_ok=True)
    groups=list_shots(ROOT/'视频辨位.md')
    for path in args.files:
        code=path.stem[-6:];row=groups[code]
        name=code+'-'+row['title']+'-辨位增强'
        target=dest/(name+'.mp4')
        sub=dest/(name+'.srt')
        if args.verify:
            print('Verified',target,verify(path,target,len(row['shots'])),'frame times')
            continue
        if args.samples:
            encode(path,dest/(code+'-test.mp4'),row['shots'],code,limit=args.samples)
            continue
        with tempfile.TemporaryDirectory(dir=dest) as scratch:
            temp=Path(scratch)
            srt=temp/'locations.srt'
            srt.write_text(timed(row['shots']),encoding='utf8')
            raw=temp/'video.mp4';result=temp/'review.mp4'
            encode(path,raw,row['shots'],code)
            sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-i',str(raw),'-i',str(path),
                    '-i',str(srt),'-map','0:v','-map','1:a:0','-map','2:s:0','-map_metadata','-1',
                    '-c','copy','-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0',
                    'handler_name=校区与 V5 机位','-metadata','title='+name,'-disposition:s:0','default',
                    '-movflags','+faststart',str(result)],check=True)
            print('Verified',code,verify(path,result,len(row['shots'])),'frame times',flush=True)
            result.replace(target);srt.replace(sub)
        print('Private review',target,target.stat().st_size,flush=True)

if __name__=='__main__':run()
