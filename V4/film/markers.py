"""Soft Chinese captions and optional player bookmarks. No lettering is burned into the movie."""
from pathlib import Path
from tour import DURATION,ROOT,WORK
import json,subprocess as sp
# One short caption per landmark. Preserve long clean sections in between.
CUES=[
 (.55,4.46,'盛夏　东门'),
 (6.30,10.94,'「坚守·奋斗」群雕'),
 (13.00,16.72,'东侧花园'),
 (17.1,21.64,'至公楼'),
 (25.50,30.34,'夏入秋　中心草坪'),
 (32.29,36.48,'天山堂'),
 (40.00,43.24,'树帜大道'),
 (45.30,49.47,'南区连廊'),
 (51.03,54.40,'迪生大道'),
 (56.68,61.91,'兰州大学博物馆'),
 (65.6,69.20,'安亭大道'),
 (72.73,77.58,'秋入冬　林荫道初雪'),
 (80.00,83.33,'中心广场'),
 (84.65,90.05,'昆仑堂'),
 (93.05,98.00,'萃英山　坡上的「兰大」'),
 (102.40,107.76,'冬尽春来'),
 (110.04,115.62,'兰州大学榆中校区'),
]
def stamp(x):
    m=round(x*1000)
    return f'{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}'
# Start chapters slightly ahead of their landmark captions.
SECTIONS=[
 (0.,'盛夏 · 东门与群雕'),
 (16.9,'至公楼'),
 (25.0,'中心草坪与天山堂'),
 (44.9,'南区连廊与迪生大道'),
 (56.3,'兰州大学博物馆'),
 (65.1,'安亭大道初雪'),
 (84.2,'昆仑堂与萃英山'),
 (101.9,'冬尽春来'),
]
def captions(seconds):
    parts=[]
    last=0.
    for i,(t0,t1,text) in enumerate(CUES):
        assert last<=t0<t1<DURATION and (t1-t0)>=2.5
        if t0>=seconds:break
        parts.extend([str(i+1),stamp(t0)+' --> '+stamp(min(t1,seconds)),text,''])
        last=t1
    return '\n'.join(parts)+'\n'
def titles():
    folder=ROOT/'data';folder.mkdir(exist_ok=True)
    file=folder/'地标字幕.srt'
    file.write_text(captions(DURATION),encoding='utf-8-sig')
    print(file,len(CUES),'cues',flush=True)
def segments(seconds):
    for i,(start,text) in enumerate(SECTIONS):
        if start>=seconds:break
        end=min(seconds,SECTIONS[i+1][0]) if i+1<len(SECTIONS) else seconds
        yield round(start*1000),round(end*1000),text
def flags(name,seconds=DURATION):
    """Inputs 0,1 are image and sound. Append text and chapter sources as inputs 2,3."""
    folder=WORK/'markers';folder.mkdir(exist_ok=True,parents=True)
    sub=folder/(name+'.srt')
    marks=folder/(name+'.ffmeta')
    sub.write_text(captions(seconds),encoding='utf-8-sig')
    lines=[';FFMETADATA1']
    for a,b,text in segments(seconds):
        lines.extend(['[CHAPTER]','TIMEBASE=1/1000',f'START={a}',f'END={b}','title='+text])
    marks.write_text('\n'.join(lines)+'\n',encoding='utf8')
    src=['-f','srt','-i',str(sub),'-f','ffmetadata','-i',str(marks)]
    extra=['-map','2:s:0','-c:s','mov_text','-disposition:s:0','0','-metadata:s:s:0','language=zho',
           '-metadata:s:s:0','handler_name=中文 · 校园地标','-map_chapters','3',
           '-metadata:s:a:0','handler_name=立体声 · 榆中回声']
    return src,extra
def verify(path,seconds=DURATION):
    q=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','s:0','-show_streams',
                                  '-show_chapters','-of','json',str(path)]))
    assert len(q['streams'])==1
    track=q['streams'][0]
    assert track['codec_name']=='mov_text' and track['tags']['language']=='zho',track
    assert track['disposition']['default']==0 and track['disposition']['forced']==0,track['disposition']
    expected=list(segments(seconds))
    assert len(q['chapters'])==len(expected)
    for chap,(a,b,text) in zip(q['chapters'],expected):
        assert abs(float(chap['start_time'])*1000-a)<=1 and abs(float(chap['end_time'])*1000-b)<=1,chap
        assert chap['tags']['title']==text,chap
    restored=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:s:0','-c:s',
                               'srt','-f','srt','-']).decode('utf-8-sig').replace('\r\n','\n')
    assert restored.strip()==captions(seconds).strip(),(restored,captions(seconds))
    cues=sum(t0<seconds for t0,t1,text in CUES)
    print('Verified',cues,'soft captions and',len(expected),'player bookmarks.',flush=True)
    return {'captions':cues,'chapters':len(expected),'subtitleDefault':False}

def default_off(path):
    """Some MOV muxers force the only subtitle track on even with -disposition 0.
    Clear only Track_enabled on that specific text tkhd. Do not touch samples, offsets,
    the chapter track, the video or the audio. Run on an unpublished temporary MP4.
    """
    import struct
    sub=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','s','-show_streams',
                                   '-of','json',str(path)]))['streams']
    assert len(sub)==1 and sub[0]['codec_name']=='mov_text'
    if not sub[0]['disposition']['default']:return
    number=int(sub[0]['id'],0)
    def atoms(file,pos,stop,name):
        while pos+8<=stop:
            file.seek(pos)
            size,kind=struct.unpack('>I4s',file.read(8))
            header=8
            if size==1:
                size=struct.unpack('>Q',file.read(8))[0];header=16
            elif not size:size=stop-pos
            assert header<=size<=stop-pos,(kind,pos,size)
            if kind==name:yield pos+header,pos+size
            pos+=size
        assert pos==stop
    with path.open('r+b') as f:
        movie,=atoms(f,0,path.stat().st_size,b'moov')
        changes=[]
        for area in atoms(f,*movie,b'trak'):
            start,end=next(atoms(f,*area,b'tkhd'))
            assert end-start>=24
            f.seek(start);head=f.read(24)
            assert head[0] in (0,1)
            id_at=20 if head[0] else 12
            if struct.unpack_from('>I',head,id_at)[0]!=number:continue
            assert head[3]&1
            changes.append((start+3,head[3]))
        (pos,bits),=changes
        f.seek(pos);f.write(bytes([bits&254]))
def complete(path,seconds=DURATION):
    default_off(path)
    verify(path,seconds)
