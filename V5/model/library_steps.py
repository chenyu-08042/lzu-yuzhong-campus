"""Library threshold and cycle courts from the 173139 snow approach.

New layers stay with the library component in the editor. The storefronts
use the library frame. Parked cycles use the local grade of each wheel.
"""
from common import *
from teaching_detail import bicycle, scooter, axis
import streets

def add(m,F):
    for s in (-1,1):
        # Dark low doors between each pair of ground-floor piers.
        for j in range(7):
            x=(20.69+j*2.217)*s
            F.block(x,-4.19,-1.16,1.18,.16,1.98,'bcbfb7',CLAD)
            F.grid(x,-4.083,-1.12,1.01,1.76,1,2,'25394a','687b80',.049)
        for j in range(21):
            u=s*(16.65+j*1.291)
            F.block(u,.61,-1.29,.063,.061,1.05,'858d8e',METAL)
        for h in (-.32,-.95):F.block(s*29.57,.61,h,25.98,.062,.049,'888e8e',METAL)
        # White, leaning luminaires with four horizontal dishes.
        for k in range(2):
            p=s*(17.72+6.1*k)
            d=7.95+4.97*k
            h=-1.86-1.05*k
            F.block(p,d,h-.92,1.64,1.16,1.51,'b6b5b0',CLAD)
            F.block(p,d,h+.575,1.81,1.22,.158,'e3dfd8')
            for slide in (-.45,.45):
                F.beam((p+slide,d,h+.71),(p-s*.73,d,h+2.74),.061,'e7e8e7',7)
            F.beam((p-s*.73,d,h+2.74),(p+s*.85,d,h+4.31),.063,'e2e6df',7)
            for j in range(4):
                q=p+s*(-.63+j*.47)
                t=h+2.77+j*.47
                F.beam((q,d,t-.09),(q,d,t+.12),.22,'c1c6c4',10)
                m.col(*F.xyz(q,d,t+.12),.24,.122,'e9eeef',12,.459,METAL)
                m.col(*F.xyz(q,d,t+.243),.427,.061,'f4f9ff',12,m=LIGHT)
        r=random.Random(361+s)
        for i in range(2):
            y=-120+s*(18.03+6.72*i)
            R=Face(m,-76.88+2.*i,y,0,0.)
            w=6.26 if i==0 else 4.93
            for u in (-w,w):
                streets.pave(m,axis(R,u-.057,-1.122,u+.057,1.084),.162,'d1ae54',PATH)
            for d in (-1.06,1.06):
                streets.pave(m,axis(R,-w,d-.059,w,d+.059),.162,'d1ae54',PATH)
            for j,u in enumerate(np.arange(-w+.62,w-.25,.823)):
                if r.random()<.21: continue
                x=u+r.uniform(-.067,.071)
                d=r.uniform(-.11,.12)
                t=z(*R.xyz(x,d)[:2])+.127
                build=bicycle if (j+s+i)%3==2 else scooter
                angle=r.uniform(.96,1.432)+.5*pi*(s-1)
                build(R,x,d,t,angle,j+2*i)
        # Square parking signs. The central walk and steps stay unobstructed.
        x,y=-84.6,-120+s*16.61
        h=z(x,y)+.135
        m.col(x,y,h-.06,.057,2.74,'8e9398',8,m=METAL)
        G=Face(m,x,y,h,pi/2)
        G.block(0,0.,1.92,.63,.108,.77,'e9efed',METAL)
        G.plate(0,.065,1.96,.55,.69,'296293',METAL)
        G.block(-.121,.082,2.03,.058,.02,.514,'f1f0e6',METAL)
        for u in (2.31,2.54):G.block(0,.082,u,.23,.02,.05,'f1f0e6',METAL)
        G.block(.12,.082,2.33,.059,.02,.21,'f1f0e6',METAL)
