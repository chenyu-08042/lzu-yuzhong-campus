"""Generate cutout textures for actual 3D branches. All silhouettes are procedural, no photo inputs."""
from common import *
from PIL import Image, ImageDraw
SIZE=384
N=SIZE*3
def leaf(d,x,y,a,l,w,level,shape):
    dx,dy=cos(a)*l,sin(a)*l
    nx,ny=-sin(a)*w,cos(a)*w
    if shape=='maple':
        row=[(0.,.0),(.115,.63),(.213,.49),(.45,.93),(.51,.641),(.615,.78),(.582,.41),(.50,.21),(.81,.285),(.77,.128),(1.,0)]
    elif shape=='ginkgo':
        row=[(.0,0),(.5,.32),(.852,.93),(.94,.75),(.913,.65),(.98,.58),(1,.38),(.98,.25),(1,.14),(.89,.05),(.85,0)]
    elif shape=='pine':
        row=[(0.,0.),(.47,.88),(.86,.34),(1.,0.)]
    elif shape=='heart':
        row=[(0.,0.),(-.048,.49),(.04,.74),(.24,.97),(.42,.89),(.69,.459),(1.,0.)]
    else:row=[(0,0),(.17,.65),(.45,.963),(.69,.831),(.88,.42),(1.,0)]
    coords=row+[(u,-v*.905) for u,v in reversed(row[1:-1])]
    def pt(t,q=0):return ((x+dx*t+nx*q)*N,(y+dy*t+ny*q)*N)
    def col(u):
        v=min(255,max(20,int(level*u)))
        return(v,v,v,255)
    d.polygon([pt(t,q) for t,q in coords],col(.904))
    d.polygon([pt(t,q) for t,q in row],col(1.024))
    if l>.031:d.line([pt(.03),pt(.76)],col(1.19),max(1,round(w*N*.063)))
def twig(d,p,q,w=1,col=126):
    d.line([(p[0]*N,p[1]*N),(q[0]*N,q[1]*N)],(col,col,col,255),max(1,round(w*N/420)))
def tile(i,seed=11):
    A=Image.new('RGBA',(N,N),(185,185,185,0))
    d=ImageDraw.Draw(A)
    R=random.Random(seed+i+511);U=R.uniform
    def pair(x,y,r,a):return x+r*cos(a),y+r*sin(a)
    if i in [0,1,2,3,8,9]:
        form={0:'heart',1:'oval',2:'ginkgo',3:'maple',8:'oval',9:'oval'}[i]
        S=.058 if i!=9 else .046
        L=[]
        for j in range(13 if i!=9 else 23):
            a=-pi*.5+U(-2.51,2.51)
            u,v=pair(.50,.55,U(.12,.334),a)
            twig(d,(.495,.67),(u,v),U(1.1,2.01),107)
            for k in range(4):
                X,Y=pair(u,v,U(.043,.167),a+U(-1.6,1.6))
                X,Y=np.clip(X,.128,.86),np.clip(Y,.136,.86)
                twig(d,(u,v),(X,Y),.85,130)
                for t in range(6):
                    s=U(.4,1.15)
                    x=u+(X-u)*s;y=v+(Y-v)*s
                    angle=atan2(Y-v,X-u)+(-1 if t%2 else 1)*U(.67,1.983)
                    r=S*U(.67,1.43)
                    if i==1:
                        for b in range(5):
                            dx,dy=pair(x,y,r*b*.186,angle)
                            L.append((dx,dy,angle+(-1 if b%2 else 1)*1.13,r*.543,.21*r,U(142,250)))
                    else:L.append((x,y,angle,r,r*U(.22,.55),U(131,255)))
        for x,y,a,r,w,g in L:
            leaf(d,x,y,a,r,w,g,form)
        if i==9:
            for k in range(600):
                a=U(0,6.28);x,y=pair(.5,.5,.383*sqrt(R.random()),a)
                leaf(d,x,y,a+U(-1,1),U(.025,.067),U(.011,.031),U(152,255),'oval')
    elif i==4:
        # Hanging willow branchlet, attachment at the upper edge.
        for j in range(11):
            x0=U(.22,.78);dr=U(-.151,.151)
            y0=U(.027,.23)
            length=U(.4,.975-y0)
            for p in range(30):
                t=p/30
                x=x0+dr*t+.018*sin(t*7+j*.33);y=y0+t*length
                if p:twig(d,prev,(x,y),.85,141)
                prev=(x,y)
                leaf(d,x,y,pi*.5+(-1 if p%2 else 1)*U(.32,1.02),U(.044,.128),U(.006,.018),U(140,255),'oval')
    elif i in (5,6):
        for j in range(6 if i==5 else 14):
            p=(.5,.94);q=(U(.18,.82),U(.13,.39))
            if j==0:q=(.51,.09)
            twig(d,p,q,3.7,95)
            for u in range(21):
                t=u/21
                x=p[0]+(q[0]-p[0])*t;y=p[1]+(q[1]-p[1])*t
                a=-pi*.5+(-1 if u%2 else 1)*U(.45,1.06)
                r=U(.086,.34)*(.931-.52*t)
                X,Y=pair(x,y,r,a)
                X=np.clip(X,.076,.92);Y=max(.051,Y)
                twig(d,(x,y),(X,Y),1.76,107)
                for k in range(17):
                    T=k/17
                    stem=(x+(X-x)*T,y+(Y-y)*T)
                    direction=a+(-1 if k%2 else 1)*U(.46,1.45)
                    g=U(101,250)
                    leaf(d,*stem,direction,U(.012,.064),U(.004,.011),g,'pine')
    elif i==7:
        # A winter silhouette is attached to the tip of a volumetric branch.
        def rec(p,a,r,g):
            q=pair(*p,r,a)
            twig(d,p,q,.72+g*.6,R.randrange(125,207))
            if g==0:return
            rec(q,a+U(-.24,.22),r*U(.58,.79),g-1)
            for s in (-1,1):
                t=U(.43,1.)
                x,y=p[0]*(1.-t)+q[0]*t,p[1]*(1-t)+q[1]*t
                rec((x,y),a+s*U(.27,.99),r*U(.48,.73),g-1)
        for j in range(4):rec((.5,.956),-pi/2+(j-1.5)*.332,U(.21,.27),4)
    elif i==10:
        for j in range(10):
            a=j*pi*.2
            leaf(d,.5,.5,a,U(.34,.456),U(.122,.203),U(174,250),'oval')
        for j in range(6):
            leaf(d,.5,.5,j*pi/3+.37,U(.22,.325),.097,U(192,250),'oval')
        d.ellipse([.395*N,.395*N,.605*N,.605*N],fill=(146,141,91,255))
        for j in range(15):
            x,y=pair(.5,.5,U(0,.099),U(0,6.28))
            d.ellipse([(x-.016)*N,(y-.016)*N,(x+.016)*N,(y+.016)*N],fill=(239,216,92,255))
    elif i in (14,15):
        for k in range(108 if i==14 else 73):
            x=U(.092,.909);s=U(-.087,.087);h=U(.169,.912)*(.31+.69*sin(pi*x))
            b=.993
            v=min(.93,max(.069,x+s))
            w=U(.0031,.0093)
            q=[(x-w,b),(.69*x+.31*v-w*.61,b-h*.61),(v,b-h),(.73*x+.27*v+w*.53,b-h*.62),(x+w,b)]
            z=R.randrange(147,250)
            d.polygon([(u*N,t*N) for u,t in q],fill=(z,z,z,255))
            twig(d,(x,b),(x+s*.36,b-h*.68),.73,min(254,z+11))
    elif i==11:
        for j in range(85 if i==15 else 46):
            x=.5+U(-.29,.29)
            p=(x,.989);q=(np.clip(x+U(-.27,.27),.09,.91),U(.082,.682))
            twig(d,p,q,1.65,R.randrange(121,196))
            for k in range(7):
                t=U(.17,.91)
                x,y=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t
                leaf(d,x,y,-pi*.5+U(-1.24,1.24),U(.064,.163),U(.005,.023),U(139,251),'pine')
    elif i in (12,13):
        leaf(d,.51,.855,-pi*.5,.792,.44,223,'maple' if i==12 else 'ginkgo')
        twig(d,(.5,.96),(.51,.77),3.7,125)
        for j in range(6):twig(d,(.51,.78),(.22+.107*j,.34-.16*sin(j/5*pi)),1.92,162)
    A=A.resize((SIZE,SIZE),Image.Resampling.LANCZOS)
    # Pad RGB under transparency; avoid dark fringes in mipmaps.
    a=np.asarray(A).copy()
    a[a[:,:,3]<5,:3]=204
    a[:3,:,3]=a[-3:,:,3]=a[:,:3,3]=a[:,-3:,3]=0
    return Image.fromarray(a)
def atlas():
    a=Image.new('RGBA',(SIZE*4,SIZE*4),(171,171,171,0))
    for i in range(16):
        a.paste(tile(i),((i%4)*SIZE,(i//4)*SIZE))
    a.save(WORK/'atlas.png')
    a.thumbnail((800,800))
    p=Image.new('RGB',a.size,(53,67,67))
    p.paste(a,mask=a.getchannel('A'))
    p.save(WORK/'atlas_preview.jpg',quality=94)
if __name__=='__main__':atlas()
