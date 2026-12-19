"""Opening, seasonal marks and a coda for the 1080p60 release.
These graphics are native vectors and typesetting over the same rendered frames.
The intermediate master stays in work/ and is excluded from all release files.
"""
import os,sys,math,subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from album import font
import markers
from produce import MASTER,ROOT,WORK,FRAMES,FPS,CREDIT,duration
from rhythm import DURATION
ART=WORK/'titles'
DISPLAY=ROOT/'assets/萃英山下-四季篇章-1080p60.mp4'
STORY=markers.STORY
COLORS=['#cde993','#ffca6e','#bce6ff','#ffc5cf']
SUBJECTS=['兰州大学　榆中校区','中心草坪','安亭大道','萃英山']
# Fade in over the leaf change on the lawn and just before snow first
# settles on Anting Avenue. The chapter markers precede those transitions.
WINDOWS=[(.13,3.81),(20.17,23.68),(64.44,68.18),(83.36,87.65),(91.46,95.91)]
def smooth(x):
    a=np.clip(x,0.,1.)
    return a*a*(3.-2.*a)
def block(j):
    # A shallow vignette protects the white lettering against snow. All type
    # stays in the action-safe area, clear of the optional centred subtitle.
    end=j==4
    w=1032 if end else 756
    h=410
    bg=(7,23,29) if end or j==2 else (7,29,24)
    x,y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    alpha=.825*smooth((y-3)/258)*(1.-smooth((x-118)/(w-118)))
    shade=Image.new('RGBA',(w,h),bg)
    shade.putalpha(Image.fromarray(np.uint8(255*alpha)))
    k=3
    art=Image.new('RGBA',(w*k,h*k))
    brush=ImageDraw.Draw(art)
    def stroke(vertices,color,width=1.75):
        brush.line([(round(a*k),round(b*k)) for a,b in vertices],fill=color,width=round(width*k),joint='curve')
    def dot(x,y,r,color):
        brush.ellipse(((x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k),fill=color)
    def typeset(x,y,size,letters,color='#fffdf2',spacing=0,center=False):
        face=font(size*k)
        if center:x-=(face.getlength(letters)/k+(len(letters)-1)*spacing)/2
        for ch in letters:
            brush.text((round(x*k),round(y*k)),ch,fill=color,font=face,anchor='lm',stroke_width=2,stroke_fill='#05191448')
            x+=face.getlength(ch)/k+spacing
    if end:
        typeset(90,203,88,'萃英山下',spacing=15)
        typeset(98,306,27,'兰州大学榆中校区　·　三维重构',spacing=4)
        stroke([(98,116),(193,116)],'#f5da9d',2.3)
    else:
        c=COLORS[j]
        typeset(98,145,24,'0'+str(j+1),c,3)
        # Four small strokes echo the four equal-tempered phrases.
        for i in range(4):
            a=156+32*i
            stroke([(a,145),(a+24,145)],c if i==j else '#faf6db9f',5 if i==j else 2)
        typeset(92,218,78,STORY['acts'][j][1],spacing=10)
        typeset(98,309,30,SUBJECTS[j],spacing=5)
        # Seasonal botanical line icons, defined in screen space. Their scale
        # stays fixed while the view behind the lettering accelerates.
        cx,cy=316,220
        def vec(u,v):return (cx+u,cy+v)
        def polar(deg,r):
            a=math.radians(deg)
            return vec(r*math.cos(a),r*math.sin(a))
        if j==0:
            def curve(p,q,r):
                return [vec(*((1-t)**2*np.array(p)+2*t*(1-t)*np.array(q)+t*t*np.array(r))) for t in np.linspace(0,1,25)]
            stroke(curve((-15,12),(-27,-14),(20,-19)),c,2.3)
            stroke(curve((20,-19),(14,22),(-15,12)),c,2.3)
            stroke(curve((-22,22),(-10,6),(9,-9)),c,2)
            stroke([vec(-6,5),vec(-6,-5)],c)
        elif j==1:
            stroke([polar(-35,25),polar(-53,24),polar(-65,22),polar(-80,24),polar(-90,18),
                    polar(-100,24),polar(-117,23),polar(-126,25),polar(-145,24),vec(-4,6),vec(0,8),
                    vec(4,6),polar(-35,25)],c,2.3)
            for angle in (-63,-80,-100,-117):stroke([vec(0,8),polar(angle,16)],c,1.45)
            stroke([vec(0,8),vec(2,19),vec(6,24)],c,2.3)
        elif j==2:
            for a in range(30,360,60):
                stroke([vec(0,0),polar(a,24)],c,2.4)
                stroke([polar(a-21,19),polar(a,13),polar(a+21,19)],c,2.05)
            dot(cx,cy,3,c)
        else:
            for a in range(-90,270,72):
                petal=[polar(a-36,6),polar(a-29,14),polar(a-20,21),polar(a-12,23),polar(a,20),
                       polar(a+12,23),polar(a+20,21),polar(a+29,14),polar(a+36,6)]
                stroke(petal,c,2.45)
            dot(cx,cy,2.9,c)
    shade.alpha_composite(art.resize((w,h),Image.Resampling.LANCZOS))
    return shade
def artwork():
    ART.mkdir(parents=True,exist_ok=True)
    for j in range(5):block(j).save(ART/f'chapter-{j}.png')
def test():
    """Check title geometry on real frames. Use the screening when available."""
    from rhythm import station
    proof=ROOT/'previews/四季航线-样片.mp4'
    for j,(start,end) in enumerate(WINDOWS):
        t=(start+end)/2
        path=ART/f'caption-{j}.jpg'
        if proof.exists() or MASTER.exists():
            src=MASTER if MASTER.exists() else proof
            args=['ffmpeg','-v','error','-ss',str(t),'-threads','1','-i',str(src),'-frames:v','1',
                 '-vf','scale=1920:1080:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','-threads','1','-']
            pic=Image.frombytes('RGB',(1920,1080),sp.check_output(args))
        else:
            i=36*round(float(station(t))/.6)
            with Image.open(WORK/'rehearsal'/f'{i:04d}.ppm') as src:pic=src.resize((1920,1080),Image.Resampling.LANCZOS)
        layer=block(j);pic.paste(layer,(0,1080-layer.height),layer.getchannel('A'))
        pic.save(path,quality=95)
        print(path)
def composite(end=96):
    """FFmpeg framesync. Source presentation times are never changed by the overlays."""
    args=[]
    layers=['[0:v]scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:'
            'in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,'
            'format=yuv420p,setsar=1[b0]']
    n=0
    for j,(start,stop) in enumerate(WINDOWS):
        if start>=end:break
        span=stop-start
        n=j+1
        args+=['-loop','1','-framerate','60','-threads','1','-t',str(round(span+.1,4)),'-i',str(ART/f'chapter-{j}.png')]
        layers+=[
          f'[{n}:v]scale=iw:ih:out_color_matrix=bt709:out_range=tv,format=yuva420p,'
          f'fade=t=in:st=0:d=0.65:alpha=1,fade=t=out:st={span-.64:.3f}:d=0.64:alpha=1,'
          f'setpts=PTS-STARTPTS+{start:.3f}/TB[m{n}]',
          f'[b{j}][m{n}]overlay=0:H-h:eof_action=pass:repeatlast=0:format=yuv420[b{n}]']
    return args,';'.join(layers),f'[b{n}]'

def encode(demo=False):
    seconds=4 if demo else DURATION
    inputs,graph,out=composite(seconds)
    if demo:
        root=WORK/'master'
        pieces=[root/f's{index:05d}.mp4' for index in (0,120)]
        manifest=ART/'demo.txt'
        manifest.write_text(''.join("file '../master/"+p.name+"'\n" for p in pieces))
        source=['-f','concat','-safe','0','-i',str(manifest)]
        dest=ART/'demo.mp4'
    else:
        assert duration(MASTER)==FRAMES
        source=['-i',str(MASTER)]
        dest=DISPLAY
    tmp=dest.with_suffix('.partial.mp4')
    jobs=os.getenv('ENCODE_THREADS','3')
    base=['ffmpeg','-nostdin','-y','-v','error','-threads',jobs,'-filter_complex_threads','2',
          *source,*inputs,'-filter_complex',graph,'-map',out,'-fps_mode','passthrough',
          '-c:v','libx264','-threads',jobs,'-pix_fmt','yuv420p','-preset','fast' if demo else 'slow',
          '-x264-params','aq-mode=3:ref=4:deblock=-1,-1:keyint=120:min-keyint=60:scenecut=0',
          '-profile:v','high','-level:v','4.2','-b:v','7900k','-maxrate','17200k','-bufsize','30500k',
          '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
    if demo:
        sp.run(base+['-an','-video_track_timescale','60000',str(tmp)],check=True)
    else:
        opt=['-passlogfile',str(ART/'exhibit')]
        for passID in [1,2]:
            print('Exhibition cut pass',passID,flush=True)
            args=base+opt+['-pass',str(passID),'-progress',str(ART/f'encode{passID}.txt'),'-stats_period','7']
            if passID==1:
                args+=['-an','-f','null',os.devnull]
            else:
                args+=['-map','0:a:0','-c:a','copy','-map','0:s:0','-c:s','copy','-disposition:s:0','0',
                       '-map_metadata','0','-map_chapters','0','-metadata:s:s:0','language=zho',
                       '-video_track_timescale','60000','-movflags','+faststart+use_metadata_tags',
                       '-metadata','title=萃英山下 · 四季篇章 V5','-metadata','comment='+CREDIT,str(tmp)]
            sp.run(args,check=True)
        markers.complete(tmp,DURATION)
    info=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=width,height,nb_frames,r_frame_rate','-of','csv=p=0',str(tmp)],text=True)
    assert info.strip()==f'1920,1080,60/1,{seconds*60}',info
    assert tmp.stat().st_size<100*2**20
    tmp.replace(dest)
    print(dest,dest.stat().st_size)
if __name__=='__main__':
    artwork()
    if 'test' in sys.argv:test()
    elif 'demo' in sys.argv:encode(True)
    else:encode()
