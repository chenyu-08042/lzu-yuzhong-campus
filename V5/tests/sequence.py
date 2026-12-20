"""Audit and show the latest contiguous prefix of the native master.
Run with python tests/sequence.py once or again after more checkpoints are available.
A muted still comes from the separate screening. Coloured stills always come from
finished master segments. In a full release the screening can be omitted.
"""
from pathlib import Path
import json,os,sys,subprocess as sp
import numpy as np
from PIL import Image,ImageDraw,ImageColor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'film'))
from album import font
from produce import WORK,ROOT,FRAMES,FPS,CHUNK,spans
dest=ROOT/'previews'/'正片时间轴.jpg'
proof=ROOT/'previews'/'四季航线-样片.mp4'
folder=WORK/'sequence'
w,h=480,270
paper='#f6f6f0';ink='#153a31';grey='#4b655e'
palette=['#186545','#a65214','#21547c','#a13f67']
places=[
'学府大道','东门校名石','分流树岛','群雕广场','坚守·奋斗','东草坪',
'至公楼','钟塔立面','钟面','玻璃穹顶','草坪步道','秋色初现',
'天山堂','玻璃门厅','临窗侧倾','天贺庭院','翻过屋顶','闻欣堂',
'闻欣堂两侧','贺兰堂','四格雨棚','中轴上空','秦岭堂','红柱入口',
'南区拱廊','拱下穿梭','第二道连廊','迪生大道','博物馆前','博物馆',
'掠过金顶','安亭大道','秋叶渐疏','雪落路面','中心广场','升旗区',
'昆仑堂','图书馆前','昆仑堂门额','西侧山脊','萃英山','雪中校园',
'积雪渐退','中庭回暖','掠过钟塔','回望东草坪','东区全景','萃英山下']
def frames(path,j,k):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,nb_frames,r_frame_rate,time_base,color_space:packet=pts,dts,duration',
        '-of','json',str(path)]))
    st=meta['streams'][0]
    assert (int(st['nb_frames']),st['width'],st['height'],st['r_frame_rate'],st['color_space'])==(k-j,2560,1440,'60/1','bt709')
    assert st['time_base']=='1/60000'
    rows=meta['packets']
    stamps=[int(r['pts']) for r in rows]
    assert sorted(stamps)==list(range(0,1000*(k-j),1000)),path
    assert all(int(r['duration'])==1000 for r in rows)
    assert np.min(np.diff([int(r['dts']) for r in rows]))>0

def extract(path,t,output):
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2',
        '-ss',str(t),'-i',str(path),'-map','0:v:0','-an','-frames:v','1','-vf',
        f'scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'])
    assert len(raw)==w*h*3
    picture=Image.frombytes('RGB',(w,h),raw)
    temp=output.with_suffix('.tmp')
    picture.save(temp,'PNG',compress_level=1)
    os.replace(temp,output)

def sample(j,k,path,t,live):
    cache=folder/(f'hi-{j:05d}.png' if live else f'low-{j:05d}.png')
    file=path if live else proof
    if not cache.exists() or file.stat().st_mtime_ns > cache.stat().st_mtime_ns:
        if live:frames(file,j,k)
        extract(file,(t-j/FPS) if live else t,cache)
    with Image.open(cache) as im:return im.convert('RGB')
def stamp(t):
    return '%02d′%02d″'%(t//60,t%60)
def colour(val):
    a=int(val);mix=val-a
    return tuple(round(x*(1-mix)+y*mix) for x,y in zip(ImageColor.getrgb(palette[a]),ImageColor.getrgb(palette[(a+1)%4])))

def run():
    folder.mkdir(parents=True,exist_ok=True)
    board=list(spans())
    assert len(board)==len(places)==48
    poses=np.load(WORK/'flight.npy')
    assert poses.shape==(FRAMES,8)
    done=0
    for j,k,path in board:
        if not path.is_file():break
        done=k
    full=done==FRAMES
    if not full:assert proof.exists(),'Render the screening or finish the master'
    pad=54;gap=15;cols=6;pitch=h+58;top=202
    totalw=cols*w+(cols-1)*gap+2*pad
    sheet=Image.new('RGB',(totalw,top+8*pitch+65),paper)
    d=ImageDraw.Draw(sheet)
    big,sub,main,small,fine=map(font,[55,32,25,23,19])
    right=totalw-pad
    def text(x,y,s,f=main,c=ink,anchor='lm'):
        d.text((x,y),s,font=f,fill=c,anchor=anchor)
    text(pad,59,'萃英山下   /   四季穿越时间轴',big)
    text(pad,122,'兰州大学榆中校区     ·     3.31 公里连续镜头     /     每 2 秒取一帧',main,grey)
    if full:
        text(right,59,'01′36″      ·      正片 1,920 × 1,080      ·      60 fps',sub,ink,'rm')
        text(right,122,'画面取自母版    /    高度以模型局部原点为基准',main,grey,'rm')
    else:
        text(right,59,f'正片已保存    {done:,}  /  {FRAMES:,}  帧      {100*done/FRAMES:.1f}%',sub,ink,'rm')
        text(right,122,'彩色为母版截帧    /    灰色为同一时间的 540p30 试映',main,grey,'rm')
    length=right-pad
    d.rectangle((pad,164,right,173),fill='#dae0db')
    for i in range(round(length*done/FRAMES)):
        d.line((pad+i,164,pad+i,173),fill=colour(poses[round(i*FRAMES/length),7]))
    diffs=[]
    for idx,(j,k,path) in enumerate(board):
        # Sample the same odd second from both renders.
        t=j//FPS+1
        x=pad+(idx%cols)*(w+gap);y=top+(idx//cols)*pitch
        live=k<=done
        pic=sample(j,k,path,t,live)
        if live and proof.exists():
            screen=sample(j,k,path,t,False)
            lo=lambda im:np.asarray(im.resize((96,54),Image.Resampling.BOX),dtype='f4')
            a=lo(pic);b=lo(screen)
            mae=float(np.abs(a-b).mean())
            corr=float(np.corrcoef(a.ravel(),b.ravel())[0,1])
            diffs.append({'t':t,'mae':round(mae,3),'correlation':round(corr,5)})
        if not live:
            g=pic.convert('L')
            pic=Image.blend(g.convert('RGB'),Image.new('RGB',pic.size,paper),.55)
        sheet.paste(pic,(x,y))
        c=colour(poses[t*FPS,7]) if live else '#7c8b84'
        d.rectangle((x,y+h+19,x+6,y+h+39),fill=c)
        text(x+16,y+h+28,stamp(t),small,c)
        text(x+122,y+h+27,places[idx],small,ink if live else grey)
        text(x+w-2,y+h+28,f'{poses[t*FPS,2]:.1f} m',small,grey,'rm')
    for i,s in enumerate(['盛夏入校','金秋穿楼','初雪过林','春回望山']):
        x=pad+1004+i*238
        d.line((x,122,x+36,122),fill=palette[i],width=7)
        text(x+50,122,s,main,palette[i])
    d.line((pad,sheet.height-65,right,sheet.height-65),fill='#c3cdc3',width=2)
    text(pad,sheet.height-34,'三维外景重构     /     虚拟摄影机的高度仅反映模型坐标',fine,grey)
    text(right,sheet.height-34,'© OpenStreetMap contributors    /    Copernicus DEM    /    Contains modified Copernicus Sentinel data 2026',fine,grey,'rm')
    meta={'completeFrames':done,'total':FRAMES,'comparison':diffs}
    if diffs:
        worst=max(diffs,key=lambda x:x['mae'])
        minimum=min(diffs,key=lambda x:x['correlation'])
        print('Maximum RGB MAD',worst,'lowest correlation',minimum,flush=True)
        if worst['mae']>15 or minimum['correlation']<.80:print('Review matched stills',flush=True)
    dest.parent.mkdir(exist_ok=True)
    temp=dest.with_suffix('.timeline.partial')
    sheet.save(temp,'JPEG',quality=93,subsampling=0,optimize=True)
    os.replace(temp,dest)
    (folder/'comparisons.json').write_text(json.dumps(meta,indent=1))
    print(dest,done,FRAMES,flush=True)
if __name__=='__main__':run()
