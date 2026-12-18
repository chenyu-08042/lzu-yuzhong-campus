"""Generates deterministic per-shot instruction lists and bottom-caption textures."""
from pathlib import Path
import argparse,json,os,sys,math,csv
import numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter
from trajectory import read,frame,timings,basis,DEFAULT
CREDIT='© OpenStreetMap contributors · Copernicus DEM'

def font_name(env,builtin):
    return Path(os.getenv(env,'/usr/share/fonts/opentype/noto/'+builtin))

def caption(cfg,s,w,h):
    # Only glyphs, their gentle shadow and a feathered bottom fade are rasterized.
    B=h//4; sc=w/1920.; upscale=2
    def px(f):return int(round(f*sc*upscale))
    serif=font_name('CAMPUS_SERIF','NotoSerifCJK-Bold.ttc')
    sans=font_name('CAMPUS_SANS','NotoSansCJK-Regular.ttc')
    def font(face,pt):return ImageFont.truetype(str(face),px(pt),index=int(os.getenv('CAMPUS_FONT_INDEX','2')))
    W,H=w*upscale,B*upscale
    layer=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    title=s['title']; subtitle=s.get('subtitle','')
    margin=px(85)
    topfont=font(serif,64 if len(title)<7 else 60)
    lowfont=font(sans,36)
    title_y=H-px(108 if subtitle else 72)
    def label(position,text,face,fill,anchor='ls'):
        box=d.textbbox(position,text,font=face,anchor=anchor)
        if min(box[:2])<0 or box[2]>=W or box[3]>=H:
            raise ValueError('Caption outside visible area: '+text)
        d.text(position,text,font=face,fill=fill,anchor=anchor)
    label((margin,title_y),title,topfont,(255,253,244,255))
    if subtitle:
        y=H-px(51)
        d.rounded_rectangle((margin+px(2),y-px(14),margin+px(46),y-px(11)),radius=px(1),fill=(246,203,114,255))
        label((margin+px(61),y),subtitle,lowfont,(255,252,242,249))
    if s.get('credit'):
        label((W-margin,H-px(52)),CREDIT,font(sans,32),(251,251,247,247),'rs')
    y=np.arange(B,dtype=np.float32).reshape(-1,1)/(B-1)
    x=np.arange(w,dtype=np.float32).reshape(1,-1)/w
    u=np.clip((x-.234)*3.75,0,1)
    emphasis=1-u*u*(3-2*u)
    if s.get('credit'): emphasis=np.maximum(emphasis,np.clip((x-.36)*3.5,0,.97))
    band=np.full((B,w,4),(15,24,36,0),np.uint8)
    band[:,:,3]=np.clip(255*(.35+.372*emphasis)*y*y*(3-2*y),0,255).astype(np.uint8)
    base=Image.fromarray(band)
    shadow=Image.new('RGBA',(W,H),(2,9,17,0))
    shadow.putalpha(layer.getchannel(3).filter(ImageFilter.GaussianBlur(px(3))).point(lambda i:i*.85))
    layer=Image.alpha_composite(shadow,layer).resize((w,B),Image.Resampling.LANCZOS)
    return Image.alpha_composite(base,layer)

def instruction(shot,j,dest,path):
    e,t,f,a=frame(shot,j)
    alpha=1.0
    return ' '.join([str(dest)]+[format(x,'.8f') for x in (*e,*t,f,a,*shot['shadow'],shot['exposure'],shot['fog'],alpha)]+[str(path)])

def main():
    P=argparse.ArgumentParser(description=__doc__)
    P.add_argument('--root',type=Path,required=True)
    P.add_argument('--w',type=int)
    P.add_argument('--h',type=int)
    P.add_argument('--views',type=Path,default=DEFAULT)
    P.add_argument('--clean',action='store_true',help='clean plates; for internal use, credit separately on public exports')
    P.add_argument('--probe',action='store_true',help='emit four comparison plates per camera')
    args=P.parse_args()
    cfg=read(args.views);w=args.w or cfg['width'];h=args.h or cfg['height']
    if w%2 or h%2:raise ValueError('Even video axes required')
    assert ' ' not in str(args.root)
    base=args.root;base.mkdir(parents=True,exist_ok=True)
    with (base/'index.tsv').open('w',encoding='utf8') as f,(base/'poses.csv').open('w',encoding='utf8') as table,(base/'probe.txt').open('w') as pr:
        C=csv.writer(table);C.writerow(['frame','shot','label','x','y','z','tx','ty','tz','hfov','tilt','lens_mm_36','shift_y'])
        for k,s,start in timings(cfg):
            key='%02d_%s'%(k+1,s['id']);total=s['frames']
            print(key,total,start,s['title'],s['subtitle'],sep='\t',file=f)
            mask=base/(key+'.rgba')
            if args.clean:mask='-'
            else:
                c=caption(cfg,s,w,h)
                mask.write_bytes(c.tobytes())
            with (base/(key+'.txt')).open('w') as line:
                for j in range(total):
                    e,t,angle,tilt=frame(s,j)
                    _,_,_,mm,shift=basis(e,t,angle,tilt)
                    C.writerow([start+j+1,s['id'],s['title']]+[format(v,'.8f') for v in (*e,*t,angle,tilt,mm,shift)])
                    print(instruction(s,j,'-',mask),file=line)
                for j in ([0,total//3,total*2//3,total-1] if args.probe else [total//2]):
                    print(instruction(s,j,base/('%s_%03d.ppm'%(key,j)),mask),file=pr)
    print(f"{len(cfg['shots'])} cameras; {sum(s['frames'] for s in cfg['shots'])} frames; {w}×{h}")
if __name__=='__main__':main()
