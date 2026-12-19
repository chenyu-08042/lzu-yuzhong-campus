"""Downsize the finished film in two passes. The optional text track is also available as a separate SRT.
Run python film/delivery.py titles to write it without the film. A short proof of both
the encoder and the muxer can be run with 'trial' after the first five checkpoints.
"""
from pathlib import Path
import json,os,subprocess as sp,sys,time
from produce import ROOT,WORK,MASTER,CREDIT,FRAMES,FPS,PARTS,spans,duration
from tour import DURATION
STEM='萃英山下-四季穿越'
SMALL=ROOT/'assets'/(STEM+'-1080p30.mp4')
FIRST=ROOT/'previews'/'东门到群雕-10秒.mp4'
TEMP=WORK/'delivery'
TEMP.mkdir(parents=True,exist_ok=True)
import markers
from markers import titles
def first():
    items=list(spans())[:5]
    assert all(duration(p)==k-j for j,k,p in items)
    path=TEMP/'first.txt'
    path.write_text(''.join("file '../master/"+p.name+"'\n" for j,k,p in items),encoding='utf-8')
    FIRST.parent.mkdir(exist_ok=True)
    tmp=TEMP/'first.mp4'
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','concat','-safe','0','-i',str(path),
        '-i',str(WORK/'mix.wav'),'-filter:a','afade=t=out:st=9.3:d=0.7','-t','10','-c:v','copy','-c:a','aac','-b:a','256k',
        '-video_track_timescale','60000','-movflags','+faststart','-metadata','title=萃英山下 · 东门到群雕',
        '-metadata','comment='+CREDIT,str(tmp)],check=True)
    assert duration(tmp)==600
    os.replace(tmp,FIRST)
def light(trial=False):
    source=FIRST if trial else MASTER
    count=600 if trial else FRAMES
    if not source.is_file() or duration(source)!=count:
        raise RuntimeError('Full-rate source is missing or has the wrong frame count.')
    file=TEMP/'试压-10秒.mp4' if trial else SMALL
    temp=TEMP/('trial.mp4' if trial else 'light.mp4')
    log=TEMP/('trialpass' if trial else 'videopass')
    threads=os.getenv('ENCODE_THREADS','3')
    # Select the even camera samples, preserving the first pose and the exact signal length.
    filters=(r'select=not(mod(n\,2)),scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:'
             'in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p,setsar=1')
    start=time.monotonic()
    sources,extra=markers.flags('light',count/FPS)
    for turn in [1,2]:
        print('Pass',turn,'of 2',source.name,flush=True)
        base=['ffmpeg','-nostdin','-v','warning','-y','-threads',threads,'-i',str(source)]
        audio=WORK/'mix.wav'
        if turn==2:base+=['-i',str(audio),*sources]
        base+=['-map','0:v:0','-vf',filters,'-r','30','-fps_mode','cfr','-c:v','libx264','-threads',threads,
               '-profile:v','high','-level:v','4.1','-preset','slow','-b:v','6000k','-maxrate','12500k','-bufsize','22000k',
               '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
               '-x264-params','aq-mode=3:ref=4:deblock=-1,-1:keyint=90:min-keyint=30:scenecut=0',
               '-pass',str(turn),'-passlogfile',str(log)]
        if turn==1:base+=['-an','-f','null',os.devnull]
        else:
            base+=['-map','1:a:0','-c:a','aac','-b:a','192k','-ar','48000',
                   *extra,'-map_metadata:g','3:g','-video_track_timescale','60000','-movflags','+faststart+use_metadata_tags',
                   '-metadata','title=萃英山下 · 四季穿越','-metadata','artist=榆中校园外景重构',
                   '-metadata','description=兰州大学榆中校区 · 从东门到萃英山的模拟穿越机镜头。三维动画。配乐《榆中回声》。',
                   '-metadata','comment='+CREDIT,'-metadata','copyright='+CREDIT,
                   '-metadata:s:a:0','title=原创配乐 · 榆中回声']
            if trial:base+=['-af','afade=t=out:st=9.3:d=0.7','-t','10']
            base+=[str(temp)]
        sp.run(base,check=True)
        print('Elapsed %.1f s'%(time.monotonic()-start),flush=True)
    q=sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate,nb_frames',
                       '-of','json',str(temp)])
    v,a=[s for s in json.loads(q)['streams'] if s['codec_type'] in ('audio','video')]
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',count//2)
    assert a['codec_type']=='audio'
    assert temp.stat().st_size<100000000
    file.parent.mkdir(exist_ok=True)
    markers.complete(temp,count/FPS)
    os.replace(temp,file)
    print(file,file.stat().st_size,flush=True)
def score():
    """Tag a lossless music-only version. Preserve the 24-bit signal without re-encoding it."""
    file=ROOT/'assets/榆中回声.flac'
    file.parent.mkdir(exist_ok=True)
    src=WORK/'sound/榆中回声.flac'
    tmp=TEMP/'song.flac'
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(src),'-map','0:a:0','-c:a','copy',
            '-metadata','title=榆中回声','-metadata','album=萃英山下 · 四季穿越',
            '-metadata','artist=榆中校园外景重构','-metadata','genre=Instrumental',
            '-metadata','comment=原创器乐配乐。单音音源为 VS Chamber Orchestra 2 CE，CC0。录音 Sam Gossner 和 Simon Dalzell，剪辑 Elan Hickler / Soundemote。',
            str(tmp)],check=True)
    def checksum(path):
        return sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-c:a','pcm_s24le','-f','hash','-hash','SHA256','-'])
    a=checksum(tmp);assert a==checksum(src)
    os.replace(tmp,file)
    print(file,a.decode().strip())
if __name__=='__main__':
    for task in sys.argv[1:] or ['light']:
        {'trial':lambda:light(True),'light':light,'first':first,'titles':titles,'score':score}[task]()
