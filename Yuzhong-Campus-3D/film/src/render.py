"""Offline campus-only sequence. Never touches the model. All writes stay under work/ and out/."""
from pathlib import Path
import json, os, sys, subprocess as sp, hashlib, shutil, csv, argparse, time
import wave
from trajectory import read,frame,timings
BASE=Path(__file__).resolve().parents[1];os.chdir(BASE)
PY=sys.executable
cfg=read()
FPS=cfg['fps']; N=sum(s['frames'] for s in cfg['shots'])
MX=Path('../model/out/campus.npz'); LEGAL=Path('../model/CREDITS.txt')
duration=N/FPS
TITLE=cfg['name']
def log(*args):print(*args,flush=True)
def run(argv,**kw):
    return sp.run([str(k) for k in argv],check=True,**kw)
def probe(path,count=False):
    a=['ffprobe','-v','error','-of','json','-show_streams','-show_format']
    if count:a+=['-count_frames']
    a+=[str(path)]
    return json.loads(sp.check_output(a))
def signature(*files):
    x=hashlib.sha256()
    for f in files:
        with open(f,'rb') as fp:
            for b in iter(lambda:fp.read(1048576),b''):x.update(b)
    return x.hexdigest()
def stream_check(path,num,rate,width,height,audio=False,decode=False):
    a=probe(path,decode)
    videos=[s for s in a['streams'] if s['codec_type']=='video']
    assert len(videos)==1,path
    v=videos[0]
    assert (v['width'],v['height'])==(width,height),v
    assert int(v['nb_frames'])==num and v['avg_frame_rate']==f'{rate}/1', (path,v)
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p', (path,v)
    assert v['color_space']=='bt709' and v['color_primaries']=='bt709' and v['color_transfer']=='bt709', (path,v)
    if decode:assert int(v['nb_read_frames'])==num
    assert abs(float(v['duration'])-num/rate)<.0001
    if audio:
        s=[s for s in a['streams'] if s['codec_type']=='audio']
        assert len(s)==1 and s[0]['codec_name']=='aac' and int(s[0]['sample_rate'])==48000 and s[0]['channels']==2
        assert abs(float(s[0]['duration'])-duration)<.015 and abs(float(a['format']['duration'])-duration)<.016
        tags=a['format']['tags']
        assert 'openstreetmap.org/copyright' in tags['comment'].lower() and 'Copernicus' in tags['comment']
        assert tags['title']==TITLE
    if decode:
        pts=[int(p['pts'])for p in json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','json',str(path)]))['packets']]
        assert sorted(pts)==[i*(30000//rate) for i in range(num)], (path,'timestamp sequence')
def metadata():
    t=LEGAL.read_text(encoding='utf-8')
    if '秋日赶课' in t or '卧室' in t: raise RuntimeError('Resolve stale attribution header before release')
    assert 'openstreetmap.org/copyright' in t and 'DLR' in t and 'Airbus Defence' in t and 'Sentinel' in t
    return ['-metadata','title='+TITLE,'-metadata','artist=小澄','-metadata','comment='+t.strip(),
            '-metadata','description=由同一座三维校园模型分十个机位渲染。非实景拍摄，不是连续路线，也不是测量成果。']
X=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y','-threads','1','-filter_threads','1']
F=['-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000']
FAST=['-movflags','+faststart','-max_muxing_queue_size','1024']
def tracks(dest,n,rate,w,h,ffargs):
    tmp=dest.with_suffix('.partial.mp4')
    run(X+ffargs+metadata()+FAST+[tmp])
    stream_check(tmp,n,rate,w,h,True,True)
    tmp.replace(dest)
    digest=signature(dest)
    log(dest,dest.stat().st_size,digest)
    return digest
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['master','pilot','check','stills','plan'])
    ap.add_argument('--threads',type=int,default=min(6,os.cpu_count() or 3))
    ap.add_argument('--only',type=int,nargs='+',choices=range(1,len(cfg['shots'])+1),help='render a subset of numbered HD cuts before resuming')
    ap.add_argument('--no-compile',action='store_true')
    ap.add_argument('--reset',action='store_true',help='force rebuilding even completed video groups')
    opt=ap.parse_args()
    os.environ.update(R_THREADS=str(opt.threads),OMP_WAIT_POLICY='PASSIVE',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    assert os.cpu_count() and 0<opt.threads<=2*os.cpu_count()
    pilot=opt.action=='pilot'
    if pilot: w,h,ns,sd,step,quality=672,378,1,1536,3,17
    else: w,h,ns,sd,step,quality=cfg['width'],cfg['height'],4,3712,1,15
    assert FPS%step==0 and 30000%FPS==0
    rate=FPS//step
    assert all(s['frames']%step==0 for s in cfg['shots'])
    assert MX.is_file() and LEGAL.is_file(), 'Expected ../model/out/campus.npz and ../model/CREDITS.txt'
    out=Path('out'); out.mkdir(exist_ok=True)
    master=out/'yuzhong-campus_hd.mp4';mobile=out/'yuzhong-campus_mobile.mp4'
    if opt.action=='check':
        for m,width,height in ((master,w,h),(mobile,1280,720)):
            stream_check(m,N,FPS,width,height,True,True);log('OK',m,signature(m))
        return
    kind='pilot' if pilot else 'hd'
    if opt.action=='stills':kind='stills'
    d=Path('work')/('reel_'+kind);d.mkdir(parents=True,exist_ok=True)
    run([PY,'src/plan.py','--root',d,'--w',w,'--h',h]+(['--probe'] if kind=='stills' else []))
    if kind=='hd':
        shutil.copyfile(d/'poses.csv',out/'poses.csv')
        shutil.copyfile(d/'index.tsv',out/'index.tsv')
        run([PY,'src/freeze_stills.py','work/embedded_stills.py'])
    if opt.action=='plan':return
    if not opt.no_compile:run(['bash','build.sh'])
    run([PY,'src/convert.py',MX])
    mesh=Path('work/campus.vtx')
    renderer=['work/survey',mesh,w,h,ns,sd]
    if opt.action=='stills':
        run(renderer+[d/'probe.txt']);return
    # Always re-use the verified 48 kHz original stem when available. Otherwise regenerate it.
    wav=Path('work/room.wav')
    if not wav.exists():run([PY,'src/score.py',wav])
    with wave.open(str(wav)) as stem:
        assert (stem.getnchannels(),stem.getsampwidth(),stem.getnframes(),stem.getframerate())==(2,2,round(duration*48000),48000)
    common=signature(mesh,*sorted(Path('src').glob('*.hpp')),Path('src/main.cpp'),Path('build.sh'),Path('src/render.py'))
    log(kind,'triangulated transport',signature(mesh),'reel key',common)
    clips=[]; idx=0
    for line in (d/'index.tsv').read_text(encoding='utf-8').splitlines():
        key,nf,start,title,subtitle=line.split('\t')
        idx+=1; n=int(nf)//step
        path=d/(key+'.mp4');finger=d/(key+'.sha256')
        clips.append((path,n))
        if opt.only and idx not in opt.only: continue
        script=d/(key+'.txt')
        if step>1:
            rows=script.read_text().splitlines()[::step]
            script=d/(key+'-sub.txt'); script.write_text('\n'.join(rows)+'\n')
        hardkey=common+signature(script,d/(key+'.rgba'))
        if not opt.reset and path.exists() and finger.exists() and finger.read_text()==hardkey+signature(path):
            stream_check(path,n,rate,w,h);log('reuse',key); continue
        tmp=path.with_suffix('.partial.mp4')
        log(f'[{idx:02d}/{len(cfg["shots"])}] {title} {subtitle} ({n} frames)')
        cmd=X+['-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate',str(rate),'-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf',str(quality),'-g',str(2*rate),'-keyint_min',str(rate//2)]+F+[tmp]
        t0=time.time()
        with (d/(key+'.log')).open('w') as lf, sp.Popen([str(x) for x in renderer+[script]],stdout=sp.PIPE,stderr=lf) as proc:
            try:run(cmd,stdin=proc.stdout)
            finally:proc.stdout.close()
            if proc.wait():raise RuntimeError('Render failed: '+key)
        stream_check(tmp,n,rate,w,h)
        tmp.replace(path);finger.write_text(hardkey+signature(path))
        log('finished',key,round(time.time()-t0,1),'seconds',path.stat().st_size,'bytes')
    if opt.only:return
    lst=d/'parts.ffconcat'
    lst.write_text('ffconcat version 1.0\n'+''.join("file '"+p.name+"'\nduration %.6f\n"%(n/rate) for p,n in clips))
    dest=(d/'pilot.mp4') if pilot else master
    clock=30000//rate
    vf=f'setts=pts=round(PTS/{clock})*{clock}:dts=round(DTS/{clock})*{clock}:duration={clock},h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1'
    h1=tracks(dest,N//step,rate,w,h,['-f','concat','-safe','0','-i',lst,'-i',wav,'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','192k','-ar','48000','-c:v','copy','-bsf:v',vf,'-video_track_timescale','30000'])
    if pilot: return
    h2=tracks(mobile,N,FPS,1280,720,['-i',master,'-map','0:v:0','-map','0:a:0','-vf','scale=1280:720:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv','-c:a','copy','-c:v','libx264','-threads',str(min(6,opt.threads)),'-preset','medium','-crf','17','-maxrate','3860k','-bufsize','4400k','-g','60']+F)
    assert mobile.stat().st_size<20*1024*1024
    (out/'SHA256SUMS').write_text(h1+'  '+master.name+'\n'+h2+'  '+mobile.name+'\n')
if __name__=='__main__':main()
