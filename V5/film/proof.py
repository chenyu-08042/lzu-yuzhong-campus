"""A 30 Hz screening copy for editorial checks while the final master renders.

The path is exactly the even-numbered master camera samples, with lower shading cost.
The only public film comes from the 60 Hz supersampled frames.
"""
import produce as engine
import json,sys,os,time
from pathlib import Path
from tour import ROOT,WORK,FRAMES,FPS,record,frame
import subprocess as sp
folder=WORK/'screening'
folder.mkdir(exist_ok=True)
W,H=960,540
RATE=30
N=FRAMES//2
STEP=240
def size(file):
    if not file.exists():return 0
    x=sp.run(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames,width,height',
        '-of','json','-select_streams','v:0',str(file)],stdout=sp.PIPE)
    if x.returncode:return 0
    s=json.loads(x.stdout)['streams'][0]
    return int(s['nb_frames']) if s['width']==W and s['height']==H else 0
def spans():
    return [(j,min(j+STEP,N),folder/f'c{j:04d}.mp4') for j in range(0,N,STEP)]
def build():
    t,source=record()
    sig=engine.signature(source)+f'-{W}x{H}-{RATE}-q2-2spp-{STEP}'
    key=folder/'signature.txt'
    if key.exists() and key.read_text()!=sig:
        sys.exit('Screening has a different world or camera. Archive work/screening and try again.')
    if not key.exists() and list(folder.glob('c*.mp4')):
        sys.exit('Screening has unsigned files. Archive work/screening and try again.')
    key.write_text(sig)
    a=source[::2]
    started=time.monotonic();done=0
    for j,k,file in spans():
        if size(file)==k-j:continue
        path=file.with_suffix('.txt')
        tmp=file.with_suffix('.working.mp4')
        path.write_text(''.join(frame('/dev/null' if i<j else '-',a[i]) for i in range(max(0,j-4),k)))
        with open(file.with_suffix('.log'),'w') as log:
            render=['work/render','work/world.bin',str(W),str(H),'2',str(path),'2','1']
            encode=['ffmpeg','-y','-nostdin','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
                    '-s',f'{W}x{H}','-framerate',str(RATE),'-i','-','-an','-vf',
                    'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p',
                    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                    '-c:v','libx264','-crf','16','-preset','veryfast','-threads','1',
                    '-x264-params','keyint=120:scenecut=0','-video_track_timescale','60000',str(tmp)]
            with sp.Popen(render,stdout=sp.PIPE,stderr=log,cwd=ROOT) as rays:
                with sp.Popen(encode,stdin=rays.stdout,stderr=log,cwd=ROOT) as enc:
                    rays.stdout.close()
                    code=enc.wait();other=rays.wait()
            assert not code and not other and size(tmp)==k-j
        os.replace(tmp,file)
        done+=k-j;elapsed=time.monotonic()-started
        print(k,N,'%.2fs/frame, %.1f min remaining'%(elapsed/done,(N-k)*elapsed/done/60),flush=True)
def mux(clip='mux'):
    import markers
    title,parts={
        'mux':('四季航线-样片',spans()),
        'excerpt':('夏入秋-40秒',spans()[:5]),
        'snow':('安亭初雪-16秒',spans()[7:9])
    }[clip]
    total=parts[-1][1]-parts[0][0]
    if any(size(f)!=k-j for j,k,f in parts):raise RuntimeError('Missing screening checkpoint')
    join=folder/(clip+'-list.txt');join.write_text(''.join("file '"+file.name+"'\n" for _,_,file in parts))
    src=WORK/'mix.wav'
    out=ROOT/'previews'/(title+'.mp4')
    out.parent.mkdir(exist_ok=True)
    temp=out.with_suffix('.partial.mp4')
    seek,trim=[],[]
    if clip=='snow':
        sources,extra=[],[]
        seek=['-ss',str(parts[0][0]//RATE)]
        trim=['-af','afade=t=in:st=0:d=0.67,afade=t=out:st=15:d=1','-t','16']
    else:
        sources,extra=markers.flags(clip,total/RATE)
        if clip=='excerpt':trim=['-af','afade=t=out:st=38.4:d=1.6','-t','40']
    sp.run(['ffmpeg','-nostdin','-y','-loglevel','error','-f','concat','-safe','0','-i',str(join),*seek,'-i',str(src),
       *sources,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000',*extra,*trim,
       '-movflags','+faststart+use_metadata_tags','-metadata','title=萃英山下 · 四季穿越 / '+title,
       '-metadata','comment='+engine.CREDIT,'-metadata','artist=榆中校园外景重构',str(temp)],check=True)
    assert size(temp)==total
    if clip!='snow':markers.complete(temp,total/RATE)
    os.replace(temp,out);print(out,out.stat().st_size)
if __name__=='__main__':
    if len(sys.argv)==1:build()
    else:mux(sys.argv[1])
