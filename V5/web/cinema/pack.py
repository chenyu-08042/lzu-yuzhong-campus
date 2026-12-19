"""Create the optional, portable MP4 + playable campus edition. No server required."""
from pathlib import Path
import base64,io,json,re,subprocess as sp,sys
import numpy as np
from PIL import Image
SRC=Path(__file__).resolve().parent
ROOT=SRC.parents[1]
WORK=ROOT/'work'
sys.path.insert(0,str(ROOT/'film'))
from markers import CUES,SECTIONS,DURATION,STORY
MOVIE='萃英山下-四季篇章-1080p60.mp4'
OUTPUT='影片漫游.html'
LENS=[t for _,_,t in STORY['chapters']]
def js(data):
    return json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
def image(im,w,q):
    im=im.convert('RGB')
    im.thumbnail((w,w),Image.Resampling.LANCZOS)
    b=io.BytesIO()
    im.save(b,format='WEBP',method=4,quality=q)
    return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
def still(path,t):
    stream=sp.check_output(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-ss',str(t),
        '-threads','1','-i',str(path),'-vf','scale=288:162:flags=area','-frames:v','1',
        '-f','image2pipe','-vcodec','ppm','-threads','1','-'])
    return image(Image.open(io.BytesIO(stream)),288,82)
def icon(name):
    return f'<svg class="ico" aria-hidden="true"><use href="#i-{name}"/></svg>'
def compile(mode='final'):
    # The draft targets are local rehearsals. The release always points at the final 1080p file.
    if mode=='final':
        out=ROOT
        relative='assets/'+MOVIE
        name=OUTPUT
    elif mode in ('draft','proof'):
        out=ROOT/'previews'
        relative='四季航线-样片.mp4' if mode=='proof' else '夏入秋-40秒.mp4'
        name='试映漫游.html' if mode=='proof' else '../work/cinema-draft/'+OUTPUT
        (out/name).parent.mkdir(exist_ok=True,parents=True)
    else:raise ValueError(mode)
    film=out/relative
    if mode=='draft':relative='../../previews/'+relative
    info=json.loads(sp.check_output(['ffprobe','-loglevel','error','-of','json','-select_streams','v:0',
                '-show_entries','stream=width,height,nb_frames,avg_frame_rate,duration',str(film)]))['streams'][0]
    h=info['height']
    frames=int(info['nb_frames'])
    rate=60 if mode=='final' else 30
    duration=frames/rate
    assert info['avg_frame_rate']==f'{rate}/1' and abs(float(info['duration'])-duration)<.001
    if mode!='draft':assert frames==96*rate and abs(DURATION-duration)<.001
    if mode=='final':assert h==1080
    full=np.load(WORK/'flight.npy')
    assert full.shape==(5760,8)
    # Use every original pose, including the odd samples for frame-exact handover at 60 Hz.
    doc=(ROOT/'榆中漫游.html').read_text()
    orig=re.search(r',FLIGHT=(\{.+?\}),INLINE=',doc)
    assert orig is not None and json.loads(orig.group(1))['hz']==20
    track=dict(stops=json.loads(orig.group(1))['stops'],hz=60,duration=round(len(full)/60,8),poses=full.astype('f8').round(7).tolist())
    doc=doc[:orig.start(1)]+js(track)+doc[orig.end(1):]
    poster=ROOT/'previews/4K/02-至公楼东草坪-秋.jpg'
    if not poster.exists():poster=SRC.parent/'cover.webp'
    chapters=[[t,label,still(film,min(duration-.32,LENS[i]))] for i,(t,label) in enumerate(SECTIONS) if t<duration]
    meta={'file':relative,'height':h,'fps':rate,'duration':duration,'chapters':chapters,
          'cues':[cue for cue in CUES if cue[0]<duration]}
    doc=doc.replace('<kbd>C</kbd> 打开实景机位','<kbd>Shift</kbd> + <kbd>C</kbd> 打开实景机位')
    meta['acts']=[a for a in STORY['acts'] if a[0]<duration]
    part=(SRC/'screen.html').read_text().replace('<!--TITLE-->',(SRC/'title.svg').read_text())
    if poster.parent==SRC.parent:
        part=part.replace('秋天的至公楼和东草坪','至公楼和东草坪')
    part=part.replace('<!--POSTER-->',image(Image.open(poster),1920,90))
    part=re.sub(r'\{\{([a-z]+)\}\}',lambda m:icon(m.group(1)),part)
    script=(SRC/'format.js').read_text()+'\n'+(SRC/'screen.js').read_text().replace('/*CINEMA_DATA*/',js(meta))
    css=(SRC/'screen.css').read_text()
    doc=doc.replace('</head>','<style>\n'+css+'</style>\n</head>',1)
    doc=doc.replace('<title>萃英山下 · 兰州大学榆中校区四季漫游 V5</title>','<title>萃英山下 · 影片漫游 V5</title>',1)
    doc=doc.replace('</body></html>',part+'\n<script>\n'+script+'</script>\n</body></html>')
    assert '/*CINEMA_DATA*/' not in doc and 'id="cinema"' in doc and '</script>' not in script
    dest=out/name
    temp=dest.with_suffix('.working')
    temp.write_text(doc,encoding='utf8')
    temp.replace(dest)
    print(dest,'%s chapters, %.2f MiB'%(len(chapters),dest.stat().st_size/2**20),flush=True)
if __name__=='__main__':compile(*(sys.argv[1:]))
