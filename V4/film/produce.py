"""Render the calibrated camera path into H.264 checkpoints with overlapping AA history.

Example, in V4 after generating the scene and compiling work/render:
    python film/produce.py render
    python film/score.py
    python film/produce.py mux
"""
from pathlib import Path
import subprocess as sp
import sys,json,os,hashlib,math,time,datetime
from tour import ROOT,WORK,FPS,FRAMES,DURATION,record,frame
WIDTH=2560
HEIGHT=1440
QUALITY=3
SAMPLES=6
CHUNK=120
MOVIE='萃英山下-四季穿越-1440p60.mp4'
MASTER=ROOT/'assets'/MOVIE
PARTS=WORK/'master'
FOLDER=ROOT.parent/'Yuzhong-Campus-3D'/'model'
CREDIT=(FOLDER/'CREDITS.txt').read_text(encoding='utf8').replace('榆中校区 · 从东门到萃英山','萃英山下 · 四季穿越')
CREDIT+='\n配乐《榆中回声》使用 VSCO 2 Community Edition 的 CC0 独立音符。录音 Sam Gossner、Simon Dalzell，剪辑 Elan Hickler / Soundemote。https://github.com/sgossner/VSCO-2-CE'
def duration(path):
    c=sp.run(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries',
        'stream=width,height,nb_frames,r_frame_rate','-of','json',str(path)],stdout=sp.PIPE)
    if c.returncode:return -1
    try:
        r=json.loads(c.stdout)['streams'][0]
        if r['width']!=WIDTH or r['height']!=HEIGHT or r['r_frame_rate']!=str(FPS)+'/1':return -1
        return int(r['nb_frames'])
    except (KeyError,ValueError,IndexError):return -1
def spans():
    for j in range(0,FRAMES,CHUNK):
        yield j,min(FRAMES,j+CHUNK),PARTS/('s%05d.mp4'%j)
def check():
    lost=[];total=0
    for j,k,path in spans():
        if path.is_file() and duration(path)==k-j:total+=k-j
        else:lost.append(j)
    print(total,'/',FRAMES,'complete;',len(lost),'remaining;',lost[:5],flush=True)
    return lost
def signature(trajectory):
    m=hashlib.sha256()
    for f in sorted((ROOT/'film').glob('*.hpp'))+[ROOT/'film'/'main.cpp',WORK/'world.bin']:
        m.update(f.read_bytes())
    m.update(trajectory.tobytes())
    m.update(str((WIDTH,HEIGHT,FPS,QUALITY,SAMPLES,CHUNK)).encode())
    return m.hexdigest()
def render(start=0,end=FRAMES):
    PARTS.mkdir(exist_ok=True)
    t,p=record()
    assert len(t)==FRAMES
    sig=signature(p);key=PARTS/'signature.txt'
    if key.is_file() and key.read_text()!=sig:
        sys.exit('Checkpoint signature changed. Pick a separate PARTS directory for a different build.')
    key.write_text(sig)
    t0=time.monotonic();total=0;threads=int(os.getenv('EMBREE_THREADS','4'))
    for j,k,path in spans():
        if j<start or j>=end:continue
        if path.exists() and duration(path)==k-j:
            print('Reusing',path.name,flush=True)
            continue
        print('Starting',j,k,'at',datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
        meta=path.with_suffix('.txt')
        # Use exactly the same predecessor rays on both sides of each checkpoint.
        with open(meta,'w') as f:
            for i in range(max(0,j-5),k):f.write(frame('/dev/null' if i<j else '-',p[i]))
        out=path.with_suffix('.partial.mp4')
        with open(path.with_suffix('.log'),'w') as log:
            args=['work/render','work/world.bin',str(WIDTH),str(HEIGHT),str(SAMPLES),str(meta),str(QUALITY),str(threads)]
            enc=['ffmpeg','-y','-nostdin','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
              '-video_size',f'{WIDTH}x{HEIGHT}','-framerate',str(FPS),'-i','pipe:0','-an',
              '-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
              '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
              '-c:v','libx264','-preset','slow','-crf','15.4','-profile:v','high','-level:v','5.1',
              '-x264-params','aq-mode=3:ref=4:deblock=-1,-1:keyint=120:min-keyint=60:scenecut=0',
              '-threads','3','-video_track_timescale','60000',str(out)]
            with sp.Popen(args,stdout=sp.PIPE,stderr=log,cwd=ROOT) as rays:
                with sp.Popen(enc,stdin=rays.stdout,stderr=log,cwd=ROOT) as codec:
                    rays.stdout.close()
                    ret=codec.wait();ret1=rays.wait()
            if ret or ret1 or duration(out)!=k-j:raise RuntimeError('Render or encoder error; inspect '+str(log.name))
        os.replace(out,path)
        total+=k-j
        sec=time.monotonic()-t0
        print('Complete',k,'of',FRAMES,'this run %.2fs/frame, %.2fh remaining'%(sec/total,(FRAMES-k)*sec/total/3600),flush=True)
def mux():
    import markers
    sources,extra=markers.flags('master')
    if check():sys.exit('Some checkpoints are incomplete')
    src=PARTS/'join.txt'
    src.write_text(''.join("file '"+f.name+"'\n" for j,k,f in spans()))
    audio=WORK/'mix.wav'
    out=MASTER.with_suffix('.partial.mp4')
    sp.run(['ffmpeg','-y','-nostdin','-v','warning','-f','concat','-safe','0','-i',str(src),'-i',str(audio),*sources,
          '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000',*extra,
          '-video_track_timescale','60000','-movflags','+faststart+use_metadata_tags','-metadata','title=萃英山下 · 四季穿越',
          '-metadata','description=兰州大学榆中校区 · 由东门到萃英山的连续航线。三维重构作品，飞行镜头为虚拟动画。',
          '-metadata','comment='+CREDIT,'-metadata','copyright='+CREDIT,'-metadata','artist=榆中校园外景重构',
          '-metadata:s:a:0','title=原创配乐 · 榆中回声',str(out)],check=True)
    assert duration(out)==FRAMES
    markers.complete(out)
    os.replace(out,MASTER)
    print(MASTER,MASTER.stat().st_size)
if __name__=='__main__':
    action=sys.argv[1] if len(sys.argv)>1 else 'check'
    if action=='check':check()
    elif action=='mux':mux()
    elif action=='render':render(*map(int,sys.argv[2:]))
    else:raise ValueError('Choose render, mux or check')
