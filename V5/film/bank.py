"""Build a small, reproducible orchestral palette from CC0 notes in VS Chamber Orchestra CE.

Sam Gossner and Simon Dalzell recorded the individual notes. Elan Hickler / Soundemote
cut the samples. The upright piano was recorded by Simon Dalzell of Ivy Audio.
See film/VSCO-CC0.txt and https://github.com/sgossner/VSCO-2-CE.
Run 'python film/bank.py <path-to-vsco>' or use --fetch to get only the selected files.
"""
from pathlib import Path
import re, sys, subprocess as sp, json
import numpy as np
import soundfile as sf
import scipy.signal as signal
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
WORK=ROOT/'work'
BANK=WORK/'bank'
GIT='https://github.com/sgossner/VSCO-2-CE.git'
VERSION='440300901dfe9275fd84e0b7763af1f8443ae62e'
SELECT=BASE/'orchestra.txt'
def acquire():
    target=WORK/'vsco'
    if not (target/'.git').exists():
        sp.run(['git','clone','--no-checkout','--filter=blob:none','--depth=1',GIT,str(target)],check=True)
    sha=sp.check_output(['git','rev-parse','HEAD'],cwd=target).decode().strip()
    if sha!=VERSION:
        sp.run(['git','fetch','--depth=1','--filter=blob:none','origin',VERSION],cwd=target,check=True)
    sp.run(['git','checkout','--pathspec-from-file='+str(SELECT),VERSION],cwd=target,check=True)
    return target
def read_note(path):
    p=Path(path);base=p.name
    if 'Player_' in base:
        return ('felt' if 'dyn1' in base else 'piano'),int(base[-7:-4])*2+21
    if base.startswith('BDrum'):return 'drum',int(re.search('_v([0-9])_',base).group(1))
    for head,k in [('BellTree','shimmer'),('Triangle3-Roll','triangle'),('Triangle3-Hit','click'),('Tamb1','shake'),('cymbal','cymbal')]:
        if base.startswith(head):return k,-1
    spec=[('susvib_','cello'),('spic_','spic'),('KSHarp_','harp'),('BKCtbss_','bass'),('ViolaEns_pizz_','pizz'),
          ('ViolaEns_susvib_','viola'),('VlnEns_','violin'),('LDFlute_','flute'),('glock_medium_','bell')]
    family=next(k for head,k in spec if base.startswith(head))
    note=re.search(r'_([A-G]#?)([0-9])(\.|_)',base)
    pc=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'].index(note[1])
    n=pc+12*(int(note[2])+(1 if family=='harp' else 2))
    return family,n
def tone_offset(x,rate,m):
    freq=440.*2**((m-69)/12.)
    samples=x[:int(rate*1.5)].mean(1)
    size=2**int(np.ceil(np.log2(len(samples)*4)))
    spectrum=np.abs(np.fft.rfft(samples*np.hanning(len(samples)),size))
    weights=[];notes=[]
    for j in range(1,6):
        center=freq*j*size/rate
        lo,hi=int(center*.983),int(center*1.017)
        if lo<3 or hi>=len(spectrum):continue
        pos=np.argmax(spectrum[lo:hi])+lo
        if pos<=lo or pos>=hi-1:continue
        l,h,r=np.log(spectrum[pos-1:pos+2]+1.e-13)
        k=pos+.5*(l-r)/min(-1.e-10,l+r-2*h)
        offset=12*np.log2(k/center)
        notes.append(offset);weights.append(spectrum[pos]/j)
    if not notes:return 0.
    return np.clip(np.average(notes,weights=weights),-.265,.265)
def process(audio,rate,family,n):
    x=audio.copy()
    if x.shape[1]==1:x=np.repeat(x,2,axis=1)
    x=x[:,:2]
    fq={'bell':320,'flute':184,'pizz':80,'violin':112,'viola':81,'bass':30,'cello':47,
        'harp':57,'drum':23,'felt':39,'piano':39,'spic':60}.get(family,120)
    x=signal.sosfilt(signal.butter(2,fq,'highpass',output='sos',fs=rate),x,axis=0)
    lim={'felt':5.4,'piano':5.5,'harp':4.4,'bell':4.95,'spic':1.1,'pizz':1.23,'triangle':5.,
         'flute':4.5,'viola':5.5,'bass':6.2,'violin':5.5,'cello':6.1}.get(family,5.1)
    sustain=family in ('viola','violin','cello','bass','flute')
    block=round(rate*.004)
    cells=x[:(len(x)//block)*block].reshape(-1,block*2)
    power=np.sqrt(np.mean(cells**2,1))
    onset=int(np.flatnonzero(power>power.max()*(.14 if sustain else .036))[0])*block
    start=max(0,onset-round(rate*.014))
    x=x[start:start+int(rate*lim)]
    shift=0.
    if n>15:
        shift=tone_offset(x,rate,n)
        if sustain:shift*=.71
    block=round(rate*.064)
    cells=x[:(len(x)//block)*block].reshape(-1,block*2)
    energy=np.sqrt(np.mean(cells**2,axis=1))
    level=np.percentile(energy,74) if sustain else np.mean(np.sort(energy)[-3:])
    x*=min(.096/max(level,1e-8),.938/np.max(np.abs(x)))
    x[:int(.004*rate)]*=np.linspace(0.,1.,int(.004*rate))[:,None]
    fade=min(len(x)//3,round(.185*rate))
    x[-fade:]*=np.linspace(1.,0.,fade)[:,None]
    return x,round(float(shift),5)
def main():
    if len(sys.argv)!=2:sys.exit('Use --fetch or supply the VSCO-2-CE root directory.')
    BANK.mkdir(exist_ok=True,parents=True)
    library=acquire() if sys.argv[1]=='--fetch' else Path(sys.argv[1])
    rows=[];codes=set()
    for path in SELECT.read_text(encoding='utf-8').splitlines():
        fam,n=read_note(path)
        audio,rate=sf.read(library/path,dtype='float32',always_2d=True)
        x,delta=process(audio,rate,fam,n)
        code=f'{fam}-{n}.flac'
        assert code not in codes
        codes.add(code)
        sf.write(BANK/code,x,rate,subtype='PCM_16')
        rows.append(dict(family=fam,note=n,tune=delta,file=code,source=path))
    (BANK/'index.json').write_text(json.dumps(rows,indent=1),encoding='utf8')
    print('Prepared',len(rows),'notes, %.1f MiB'%(sum(p.stat().st_size for p in BANK.glob('*.flac'))/2**20))
if __name__=='__main__':main()
