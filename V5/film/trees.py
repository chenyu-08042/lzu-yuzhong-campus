"""Compare arbor samples from the actual reusable glTF library. First run model/specimens.py in Blender."""
import csv,sys,json,collections
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from album import font
from tour import ROOT,WORK
def layout(draft=False):
    folder=WORK/('plant-draft' if draft else 'plant-proof')
    out=folder/'draft.jpg' if draft else ROOT/'previews'/'乔木四季图鉴.jpg'
    out.parent.mkdir(parents=True,exist_ok=True)
    with (ROOT/'data/植被布点.csv').open(encoding='utf-8-sig') as f:
        counter=collections.Counter(r['中文名'] for r in csv.DictReader(f))
    rows=json.loads((folder/'selected.json').read_text(encoding='utf8'))
    total=sum(counter[a['name']] for a in rows)
    leafless=sum(counter[a['name']] for a in rows[:6])
    assert len(rows)==len({a['name'] for a in rows})==8 and all(counter[a['name']]>0 for a in rows)
    assert total==11412 and leafless==5836
    s=1 if draft else 3
    w=184*s;h=round(w*13/12)
    left,pad,top,extra=82*s,30*s,132*s,90*s
    page=Image.new('RGB',(left+8*w+pad,top+h*4+extra),'#f7f6f0')
    ink='#163f36';gray='#576e63';rule='#cfd9d1'
    d=ImageDraw.Draw(page)
    title=font(30*s);sub=font(18*s);label=font(16*s);small=font(12*s)
    def text(x,y,z,face=small,color=ink,anchor='lm'):
        d.text((x,y),z,font=face,fill=color,anchor=anchor)
    right=page.width-pad
    text(pad,39*s,'萃英山下   /   乔木四季图鉴',title)
    text(right,40*s,'兰州大学榆中校区    ·    三维模型样本',sub,ink,'rm')
    d.line((pad,70*s,right,70*s),fill='#b5c6bb',width=s)
    for j,v in enumerate(rows):
        x=left+j*w+w//2
        text(x,93*s,v['name'],sub,ink,'mm')
        text(x,116*s,('落叶' if j<6 else '常绿')+'    '+format(counter[v['name']],',')+' 株',small,gray,'mm')
    stats=[]
    for i,z in enumerate('春夏秋冬'):
        y=top+i*h
        d.line((pad,y,right,y),fill=rule,width=s)
        text(pad+17*s,y+h//2,z,font(25*s),['#95566d','#326b39','#a3581d','#45678a'][i],'mm')
        with Image.open(folder/(str(i)+'.png')) as im:
            assert im.mode=='RGBA' and im.size[0]*13==im.size[1]*12*8
            assert im.size==(192*8,208) if draft else im.size==(576*8,624)
            for j,row in enumerate(rows):
                x0=im.width*j//8
                tree=im.crop((x0,0,x0+im.width//8,im.height))
                alpha=np.asarray(tree.getchannel('A'))
                assert alpha.sum()>im.width*im.height*.14
                assert max(alpha[0].max(),alpha[-1].max(),alpha[:,0].max(),alpha[:,-1].max())==0,(z,row)
                stats.append(round(alpha.mean()/255,4))
            specimen=im.resize((w*8,h),Image.Resampling.LANCZOS)
            page.paste(specimen,(left,y),specimen.getchannel('A'))
    stats=np.array(stats).reshape(4,8)
    print('Coverage by season',stats)
    assert (stats[3,:6]<stats[1,:6]*.75).all() and (stats[3,6:]>stats[1,6:]*.85).all()
    end=top+h*4
    d.line((pad,end,right,end),fill='#b5c6bb',width=s)
    text(pad,end+25*s,'每列取同一原型，固定方向与缩放。列与列之间为方便比较树形，各自缩放。',label)
    text(right,end+25*s,f'全景乔木    {total:,} 株    /    冬季落叶    {leafless:,} 株',label,ink,'rm')
    text(pad,end+57*s,'数量来自模型布点，含校外林带、萃英山坡与字林。“观花小乔木”是造型类别。实际树种、位置和数量未经现场普查。',small,gray)
    text(right,end+57*s,'V5   /   Blender Cycles   ·   glTF 2.0',small,gray,'rm')
    page.save(out,quality=95,subsampling=0,optimize=True,progressive=True)
    print(out,page.size)
if __name__=='__main__':layout('draft' in sys.argv)
