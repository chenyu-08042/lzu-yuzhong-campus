"""Checks and small contact sheets for the cinematography pass."""
from tour import *
from PIL import Image,ImageDraw,ImageFont
def test():
    a=np.loadtxt(WORK/'clear.txt')
    d=a[:,2];h=a[d.argmin()]
    print('Closest',h)
    g=np.load(WORK/'campus.npz')
    label=g['labels'];group=g['groups']
    plants=json.loads((WORK/'plants.json').read_text())
    idx=np.where(d<3.12)[0]
    for section in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
        if not len(section):continue
        j=section[d[section].argmin()]
        row=a[j]
        mid,id,ins=map(int,row[3:6])
        print('%04d–%04d  t %5.2f  m %4.2f'%(section[0],section[-1],row[1],row[2]),row[6:9].round(2),'to',row[9:].round(2),
              label[group[id]] if ins==-1 else str(ins)+' '+str(plants[ins-1][:5]))
def sheets(src='rehearsal',w=324,n=4,rows=7):
    pictures=(WORK/(src+'.txt')).read_text().splitlines()
    h=round(w*9/16)
    ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
    seq=n*rows
    for i in range(0,len(pictures),seq):
        a=pictures[i:i+seq]
        out=Image.new('RGB',((w+2)*n,(h+2)*((len(a)+n-1)//n)),(26,26,26))
        draw=ImageDraw.Draw(out)
        for j,p in enumerate(a):
            k=p.split()
            pic=ROOT/k[0]
            with Image.open(pic) as im:q=im.resize((w,h),Image.Resampling.LANCZOS)
            x,y=(j%n)*(w+2),(j//n)*(h+2)
            out.paste(q,(x,y))
            draw.rectangle((x,y,x+96,y+18),fill=(9,9,8))
            draw.text((x+1,y),pic.stem+'  %.2fs'%float(k[-1]),fill=(255,218,166),font=ft)
        out.save(WORK/('%s-%02d.jpg'%(src,i//seq)),quality=94)
if __name__=='__main__':
    if not sys.argv[1:] or sys.argv[1]=='check':test()
    else:sheets(sys.argv[1],*[int(x) for x in sys.argv[2:]])
