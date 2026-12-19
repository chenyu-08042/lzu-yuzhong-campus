"""Full-stream decode, packet timing, sharp transitions and sound checks. Usage: python tests/movie.py VIDEO."""
from pathlib import Path
import subprocess as sp, numpy as np,json,sys,re
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1]
def probe(f,*args):
    a=['ffprobe','-v','error',*args,'-of','json',str(f)]
    return json.loads(sp.check_output(a))
def check(f):
    source=probe(f,'-show_streams','-show_format')
    v=next(s for s in source['streams'] if s['codec_type']=='video')
    a=next(s for s in source['streams'] if s['codec_type']=='audio')
    fps=Fraction(v['r_frame_rate'])
    size=(v['width'],v['height'])
    expected=next((float(x) for x in (10,16,40) if f.stem.endswith(str(x)+'秒')),7022/60)
    n=round(expected*float(fps))
    assert Fraction(v['avg_frame_rate'])==fps
    assert int(v['nb_frames'])==n
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']=='bt709'
    assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
    assert abs(float(v['duration'])-expected)<.0005 and abs(float(a['duration'])-expected)<.024
    assert abs(float(v['start_time']))<.0005 and abs(float(a['start_time']))<.0005
    pts=probe(f,'-select_streams','v:0','-show_packets','-show_entries','packet=pts,dts,duration')['packets']
    ticks=Fraction(1,1)/Fraction(v['time_base'])/fps
    assert ticks.denominator==1
    start=[int(p['pts']) for p in pts]
    assert sorted(start)==list(range(0,int(n*ticks),int(ticks)))
    assert all(int(p['duration'])==ticks for p in pts)
    assert np.min(np.diff([int(p['dts']) for p in pts]))>0
    desc={'name':f.name,'dimensions':size,'fps':float(fps),'count':n,'seconds':expected,'bytes':f.stat().st_size,
          'audioDuration':float(a['duration']),'sampleRate':int(a['sample_rate']),'channels':a['channels'],
          'codec':v['codec_name'],'colorspace':v['color_space'],'regularTimestamps':True}
    if any(s['codec_type']=='subtitle' for s in source['streams']) or expected>=40.:
        sys.path.insert(0,str(ROOT/'film'))
        import markers
        desc.update(markers.verify(f,expected))
    print('Video and audio timestamps OK',desc,flush=True)
    # Downsample after decoding, hence every encoded frame is exercised without retaining the full film in memory.
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(f),'-an','-map','0:v:0',
         '-vf','scale=240:135:flags=area,format=gray','-threads','1','-f','rawvideo','-']
    lums=[];diff=[];devs=[];last=None
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        while True:
            b=proc.stdout.read(240*135)
            if not b:break
            assert len(b)==240*135
            p=np.frombuffer(b,'u1').astype('f4')
            lums.append(float(p.mean()));devs.append(float(p.std()))
            if last is not None:diff.append(float(np.mean(np.abs(p-last))))
            last=p
        assert proc.wait()==0
    assert len(lums)==n
    assert min(lums)>22 and max(lums)<243 and min(devs)>10
    dist=np.array(diff)
    assert (dist>0).all(),'Duplicate frame found.'
    joins=np.arange(round(float(fps)*2),n,round(float(fps)*2))
    ratios=[]
    for i in joins:
        section=dist[max(i-8,0):i+7]
        ratios.append(float(dist[i-1]/np.maximum(.28,np.median(section))))
    desc.update({'decoded':len(lums),'minimumContrast':round(min(devs),3),'meanLumaRange':[round(min(lums),2),round(max(lums),2)],
        'meanAbsoluteLumaChange':np.percentile(dist,[0,50,95,99,100]).round(4).tolist(),
        'largestChangeAt':round(float((np.argmax(dist)+1)/fps),4),'joinToLocalMedianMaxRatio':round(max(ratios or [0]),3),
        'largestJoinAt':round(float(joins[np.argmax(ratios)]/fps),3) if ratios else 0.})
    print('Decode OK, frame deltas',desc['meanAbsoluteLumaChange'],'largest join ratio',desc['joinToLocalMedianMaxRatio'],flush=True)
    stats=sp.run(['ffmpeg','-hide_banner','-nostdin','-threads','1','-i',str(f),'-vn','-af',
         'ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode('utf-8','replace')
    levels=stats[stats.rindex('Summary:'):]
    for field,tag in [('integratedLUFS','I'),('truePeakDB','Peak'),('loudnessRange','LRA')]:
        desc[field]=float(re.search(r'\b'+tag+r':\s*(-?\d+(?:\.\d+)?)',levels).group(1))
    print('Audio',desc['integratedLUFS'],'LUFS, true peak',desc['truePeakDB'],'dBTP')
    assert desc['truePeakDB']<-.05 and -21<desc['integratedLUFS']<-10
    dest=ROOT/'work/audit';dest.mkdir(exist_ok=True,parents=True)
    (dest/(f.stem+'.json')).write_text(json.dumps(desc,ensure_ascii=False,indent=1))
    np.savez(dest/(f.stem+'.npz'),brightness=lums,contrast=devs,deltas=dist,joins=joins,ratios=ratios)
    if max(ratios or [0])>2.:print('Review cut near',desc['largestJoinAt'])
    print('Verified',f.name,flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]:check(Path(name))
