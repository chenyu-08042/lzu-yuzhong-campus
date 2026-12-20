"""Original instrumental score and spatial wind bed for the continuous camera take.

48k stereo, integrated loudness measured after the final limiter. Notes are from the session
in notation.py. bank.py prepares the isolated CC0 orchestral notes. All ambience is procedural.
"""
from pathlib import Path
import json, math, sys, time, os
from functools import lru_cache
from collections import Counter
from dataclasses import asdict
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d,uniform_filter1d
import soundfile as sf
import pyloudnorm as pyln
from tour import WORK,ROOT,FPS,FRAMES
from notation import arrange,at
from rhythm import tc,at as shot
from bank import BANK
SR=48000
N=FRAMES*(SR//FPS);L=N/SR
TAU=np.pi*2.
rng=np.random.default_rng(490326)
STEMS=WORK/'sound'
STEMS.mkdir(exist_ok=True)
def ease(u):
    a=np.clip(u,0,1)
    return a*a*(3-2*a)
def ramp(x,a=0.,b=1.):
    return ease((x-a)/(b-a))
def pan(x):
    return np.array([np.sqrt(1.-x),np.sqrt(1.+x)],'f4')
def stereo(n=N):
    return np.zeros((n,2),'f4')
def axis(n):return np.arange(n,dtype='f4')*np.float32(1./SR)
def flt(x,f,t='lowpass',order=2):
    return signal.sosfilt(signal.butter(order,f,t,fs=SR,output='sos'),x,axis=0).astype('f4')
def noise(n,bands):
    x=flt(rng.standard_normal(n,dtype='f4'),bands,'bandpass')
    return x/(np.sqrt(np.mean(x*x))+1e-10)
def add(buf,sec,x):
    start=int(round(sec*SR));count=min(len(x),len(buf)-start)
    if count>0 and start>=0:buf[start:start+count]+=x[:count]
def save(dest,sig):
    assert np.isfinite(sig).all(),str(dest)
    sf.write(str(dest),sig,SR,subtype='FLOAT' if str(dest).endswith('.wav') else 'PCM_24')
def sig_rms(x):return float(np.sqrt(np.mean(x*x)))
def info(k,x):
    print('%-14s rms %6.2f dB · peak %6.2f dB'%(k,20*np.log10(sig_rms(x)+1e-9),20*np.log10(np.max(np.abs(x))+1.e-10)),flush=True)
def report(x,f):
    info(f,x)
    return x
class Player:
    def __init__(self):
        self.usage=Counter();self.bank={}
        data=json.loads((BANK/'index.json').read_text())
        for row in data:self.bank.setdefault(row['family'],{})[row['note']]=row
    @lru_cache(maxsize=180)
    def load(self,who,key):
        rows=self.bank[who];q=rows[key]
        x,sr=sf.read(BANK/q['file'],always_2d=True,dtype='float32')
        # Monophonic bass, wider piano and string desks. Limit stereo cancellation on phones.
        middle=x.mean(1)
        side=(x[:,0]-x[:,1])*.5
        if sig_rms(middle)<.48*sig_rms(side):
            middle=x[:,0]
        wide={'bass':.13,'drum':.18,'piano':.777,'felt':.717,'violin':.791,'viola':.74,'cello':.696,
              'cymbal':.892,'spic':.52,'harp':.683,'flute':.512,'pizz':.516}.get(who,.68)
        two=np.stack([middle+wide*side,middle-wide*side],1)
        return two,key+q['tune'],sr,q['file']
    def play(self,item):
        who=item.who;key=item.key
        sample=min(self.bank[who],key=lambda k:abs(k-key))
        x,native,sr,file=self.load(who,sample);self.usage[file]+=1
        speed=sr/SR
        if item.key>16:
            cents=rng.normal(0.,.018 if who in ('harp','spic','viola','violin','cello') else .009)
            speed*=2.**((key-native+cents)/12.)
        elif who=='drum':speed*=rng.uniform(.934,1.02)
        else:speed*=rng.uniform(.958,1.1)
        sustained=who in ('violin','cello','viola','flute','bass')
        if sustained:
            bed=item.phrase=='bed'
            attack=min(item.length*.368,.326 if bed else .102 if who=='flute' else .157)
            release=.359 if bed else .145 if who=='flute' else .204
            offset=(rng.uniform(.0,.033) if bed else rng.uniform(.213,.677)) if who!='flute' else rng.uniform(.068,.313)
        else:
            attack=.0035
            release={'felt':.46,'piano':.358,'harp':.375,'bell':.741,'click':.437,
                     'cymbal':.47,'shimmer':.639,'drum':.27,'spic':.114,'pizz':.17}.get(who,.077)
            offset=0.
        duration=min(item.length+release,(len(x)-3)/speed/SR-offset)
        count=max(1,int(duration*SR))
        idx=np.arange(count)*speed+int(offset*sr)
        if item.phrase=='reverse':
            x=x[:int(min(len(x),SR*duration*speed))][::-1].copy()
        i=np.minimum(np.floor(idx).astype('i4'),len(x)-2)
        q=np.clip(idx-i,0.,1.).astype('f4')
        v=x[i]+(x[i+1]-x[i])*q[:,None]
        t=axis(count);u=t/max(.01,duration)
        if item.phrase=='reverse':
            env=ease(t/max(.02,duration-.05))*ease((duration-t)/.061)
        else:
            env=ramp(t,0,attack)*ease((duration-t)/min(.51*duration,release))
        if sustained:
            # The desk leans into a long phrase, then backs away before the next bow.
            if item.phrase=='bed':
                env*=.697+.308*np.sin(3.105*u)
            else:
                env*=.895+.124*np.sin(4.28*u+.284)
            if who=='violin' and key>=76:env*=.91
        if who in ('felt','piano') and key>=76:env*=.827
        if who in ('spic','pizz'):env*=.903+np.exp(-t*21.)*.107
        if who=='drum':env*=1.36
        if who=='harp' and key>76:env*=.856
        scope=np.clip(item.pan+rng.normal(0.,.021),-.82,.82)
        return v*pan(scope)[None,:]*(env*item.gain)[:,None]
    def record(self,score):
        parts={'piano':('piano','felt'),'harp':('harp','bell','click'),'strings':('bass','cello','viola','violin'),
               'woodwind':('flute',),'rhythm':('spic','pizz','drum','shake','shimmer','cymbal','triangle')}
        for name,voices in parts.items():
            out=stereo()
            for note in score:
                if note.who in voices:add(out,note.start,self.play(note))
            if name=='piano':out=flt(out,8980,order=1)
            if name=='strings':out=flt(out,7420,order=1)
            if name=='woodwind':out=flt(out,6220)
            save(STEMS/(name+'.wav'),report(out,name))
        (STEMS/'samples.json').write_text(json.dumps(dict(sorted(self.usage.items())),indent=1))
def room(y,rt,start,stereo_amount=.58):
    """Diffuse hall with independent early and late arrivals. Low frequencies persist longer."""
    n=int(SR*rt*1.22);t=axis(n)
    def response():
        white=rng.standard_normal(n,dtype='f4')
        lo=flt(white,2100)
        high=flt(white,7500)-lo
        v=(lo*np.exp(-t*(6.9/rt))+.75*high*np.exp(-t*(10.96/rt)))*ease((t-start)/.042)
        v=flt(v,147,'highpass')
        v/=np.linalg.norm(v)+1e-12
        for at0,g in [(.011,.21),(.017,-.174),(.032,.208),(.043,-.137),(.071,.116),(.104,.078)]:
            v[int(SR*(at0+start+rng.uniform(-.004,.003)))]+=g*rng.uniform(.72,1.15)
        return v
    dry=y.mean(1)
    out=np.empty_like(y)
    for j in range(2):
        feed=dry*(1.-stereo_amount)+y[:,j]*stereo_amount
        out[:,j]=signal.oaconvolve(feed,response(),mode='full')[:len(y)]
    return flt(out,6840,order=1)
def compose():
    dry=stereo();send=stereo()
    for name,level,wet in [('piano',1.,.318),('harp',.962,.395),('strings',.917,.335),('woodwind',.791,.439),('rhythm',.944,.232)]:
        x,_=sf.read(STEMS/(name+'.wav'),dtype='float32')
        dry+=level*x;send+=level*wet*x
    ambience=room(send,2.36,.019)
    x=dry+ambience
    x+=.16*room(x,1.09,.004,.847)
    x=flt(x,29,'highpass')
    # Keep the central winter passage intimate but intelligible on small speakers.
    x*=np.interp(axis(N),tc([0,4,23,31,36,56,64,72,76,83,89,94,102,107,111,114,117.]),
       [1.16,1.064,.97,.968,.956,.946,.918,.959,1.025,1.188,1.127,1.041,.985,.947,.965,.872,.719])[:,None]
    save(STEMS/'music.wav',report(x,'orchestra'))

def glide():
    """Filtered air moving with the camera. The snow attenuates high-frequency foliage sounds."""
    poses=np.load(WORK/'flight.npy')
    speed=np.linalg.norm(np.gradient(poses[:,:3],axis=0),axis=1)*FPS
    speed=uniform_filter1d(speed,size=37)
    bank=np.clip(poses[:,5]/28.,-.67,.67)
    rise=np.maximum(0,np.gradient(poses[:,2])*FPS)/13.
    snow=1.-np.clip(np.abs(poses[:,-1]-2.),0.,1.)
    air=stereo()
    for j in range(2):
        amp=(.46+.54*np.clip(speed/40,0.,1.35)+.29*np.clip(rise,0.,1.))*(1.+(-1)**j*bank*.39)
        level=np.interp(np.arange(N,dtype='f4')/(SR//FPS),np.arange(FRAMES),amp)
        rustle=np.interp(np.arange(N,dtype='f4')/(SR//FPS),np.arange(FRAMES),(1.-snow*.73)*np.clip((80-poses[:,2])/68,.37,1.))
        burst=noise(N,[.19,1.48])
        floor=noise(N,[62,240])
        nearby=noise(N,[248,864])
        thin=noise(N,[1250,4640])
        air[:,j]=level*(.00568*floor+.00317*nearby+.00137*rustle*thin)*(.975+.186*np.tanh(burst))
    return air
def swing(buf,mid,width,toward,g,leaves):
    t=axis(round(SR*width));u=t/width
    x=(u-.49)*2.
    w=np.exp(-x*x*6.83)
    for j in range(2):
        low=noise(len(t),[76,446]);midair=noise(len(t),[432,1852])
        body=noise(len(t),[1160,4720])
        rush=low*.757+midair*.331+body*.113*leaves
        wj=w*np.sqrt(1.+toward*(2*j-1)*np.tanh(x*3)*.812)
        if leaves:
            grain=noise(len(t),[4.1,27.])
            rush+=body*.188*np.maximum(grain,0)*leaves
        add(buf[:,j],mid-.49*width,wj*g*rush)
def clocktone(buf,mid,key,level,pos):
    n=int(SR*5.58);t=axis(n)
    env=ramp(t,0,.011)*ease((t[-1]-t)/.346)
    wave=np.zeros(n,'f4')
    f0=440.*2**((key-69)/12.)
    # Bell hum, strike tone and slowly beating upper partials.
    for k,a,decay in [(.502,.186,1.95),(.996,.683,1.88),(1.,.265,2.124),(1.198,.288,.721),
                      (1.505,.187,1.07),(2.017,.285,.967),(2.68,.121,.752),(3.05,.052,.42),(4.106,.075,.19)]:
        wave+=a*np.sin(TAU*f0*k*t+rng.uniform(-.2,.2))*np.exp(-t/decay)
    wave+=noise(n,[1400,3900])*.085*np.exp(-t*65)
    add(buf,mid,(env*wave*level)[:,None]*pan(pos))
def sparrow(buf,start,key,pos,level,contour):
    t=axis(round(SR*rng.uniform(.083,.169)));u=t/t[-1]
    f0=key*np.interp(u,[.0,.24,.44,.78,1.],contour)
    f0+=65.*np.cos(u*27.3)
    ph=np.cumsum(f0,dtype='f8')*(TAU/SR)
    env=np.maximum(0.,np.sin(np.pi*u))**1.52
    v=env*(np.sin(ph)+.189*np.sin(2*ph)+noise(len(t),[1800,5200])*.084)
    add(buf,start,(level*v)[:,None]*pan(pos))
def passing_air(buf,mid,half):
    """Short, soft, asymmetric early reflections below the two masonry spans."""
    start=max(0,round((mid-half-.25)*SR));stop=min(N,round((mid+half+.25)*SR))
    area=buf[start:stop];n=len(area)
    gate=ease((half+.20-np.abs(axis(n)+start/SR-mid))/.28)[:,None]
    tail=flt(area.copy(),2200)
    # Only the local air bed reaches these virtual walls. The score remains
    # in the soundstage and is not passed through the reflections.
    area*=1.-.083*gate
    for lag,amount in ((.011,.28),(.021,.162),(.039,.115),(.056,.084)):
        delay=round(lag*SR)
        area[delay:]+=tail[:-delay,::-1]*gate[delay:]*amount

def surroundings():
    global rng
    rng=np.random.default_rng(558710)
    air=glide();sfx=stereo()
    # Intersect the V5 path with each arcade's transverse centre plane.
    # Search in the southern passage only, to ignore earlier northbound legs.
    positions=np.load(WORK/'flight.npy')
    def crossing(north):
        a,b=round(shot(59.5)*FPS),round(shot(64.7)*FPS)
        i=a+int(np.argmin(np.abs(positions[a:b,1]-north)))
        assert abs(positions[i,1]-north)<.6 and abs(positions[i,0]-75)<3
        return i/FPS
    arch,link=crossing(-197.7),crossing(-281.9)
    assert abs(arch-at(26))<.017 and abs(link-at(27))<.017
    print('V5 bridge crossings',arch,link,flush=True)
    for args in [(3.98,2.1,-1,.019,.48),(5.36,1.71,1,.016,.76),(9.67,1.9,1,.018,.275),
                 (14.24,2.74,-1,.013,.769),(21.62,2.8,1,.023,.17),(24.83,2.4,-1,.015,.23),
                 (29.76,2.83,1,.017,.91),(33.23,1.85,1,.014,.37),(37.30,2.15,-1,.017,1.),
                 (42.86,2.47,-1,.014,.65),(47.63,1.67,1,.018,.17),(49.06,1.61,-1,.017,.18),
                 (55.97,2.35,-1,.014,.21),(58.41,1.65,1,.015,.82),(arch,1.67,-1,.026,.054),
                 (link,1.5,1,.025,.11),(66.43,3.12,-1,.014,.28),(71.77,2.87,1,.015,.66),
                 (77.82,3.27,-1,.014,.91),(81.51,2.61,1,.013,.32),(87.63,3.08,1,.015,.13),
                 (93.03,3.89,-1,.018,0.),(103.25,4.18,1,.009,.13)]:
        mid,width,*rest=args
        if mid not in (arch,link):
            width=max(width*.64,shot(mid+width/2)-shot(mid-width/2))
            mid=shot(mid)
        swing(air,mid,width,*rest)
    # Air follows the accelerated straights, with short, low accents receding
    # just ahead of the next musical entrance.
    for mid,width,gain,side in [(13.54,1.47,.017,1),(39.62,1.12,.013,-1),
                                (62.06,1.02,.018,1),(79.56,1.45,.011,-1)]:
        swing(air,shot(mid),width,side,gain,.22)
    passing_air(air,arch,.337)
    passing_air(air,link,.292)
    for start,pos,f0,amp in [(.749,-.46,2670,.0061),(2.26,.481,2120,.0039),(15.082,-.48,2385,.00393),
           (29.62,.614,2024,.00381),(33.6,-.63,2834,.00364),(68.65,.325,1832,.00276),(108.58,.471,2157,.00347),
           (112.548,-.521,2098,.00473),(114.04,.438,2657,.0043)]:
        for k,contour in enumerate([[.73,1.1,1.19,1.05,.85],[.98,.76,.879,1.2,1.33],[1.21,1.17,.91,.77,.96]]):
            if k==2 and start>7 and start<100:continue
            sparrow(sfx,shot(start)+.207*k+rng.uniform(-.028,.03),f0,pos,amp*(1.-k*.14),contour)
    clocktone(sfx,at(8)+.05,59,.021,-.18)
    clocktone(sfx,at(9)+.064,66,.0168,-.346)
    clocktone(sfx,at(10)+.002,62,.0155,-.571)
    clocktone(sfx,at(38)+.08,64,.0068,.427)
    # On the reverse spring pass the tower reappears to camera right.
    # Resolve the three notes from the first flight on a low D as we climb past.
    clocktone(sfx,at(44,1.64),62,.0138,.316)
    sfx+=.385*room(sfx,3.2,.035)
    x=air+.9*sfx
    save(STEMS/'air.wav',report(x,'wind and birds'))
def integrated(x):
    return float(pyln.Meter(SR).integrated_loudness(x.astype('f8')))
def limit(x,ceiling=.813):
    # Smooth stereo-linked reduction acts on a 9 ms look-ahead. Never clip on either channel.
    top=maximum_filter1d(np.max(np.abs(x),axis=1),size=901)
    correction=1.-np.minimum(1.,ceiling/np.maximum(1.e-6,top))
    correction=uniform_filter1d(correction,size=397)
    release=uniform_filter1d(correction,size=2701)
    return x*(1.-np.maximum(correction,release*.84))[:,None]
def master():
    music,_=sf.read(STEMS/'music.wav',dtype='float32');air,_=sf.read(STEMS/'air.wav',dtype='float32')
    assert len(music)==len(air)==N
    raw=music+air
    t=axis(N)
    raw*=np.minimum(ease(t/.246),ease((L-t)/2.449))[:,None]
    # Mild broadband glue. The moving average is linked to avoid image shifts at the cuts in the score.
    dyn=np.sqrt(np.maximum(1.e-12,uniform_filter1d(np.mean(raw*raw,axis=1),size=17891)))
    reduction=uniform_filter1d(np.minimum(1.,(.109/dyn)**.242),size=4389)
    raw*=reduction[:,None]
    target=-15.4
    gain=10**((target-integrated(raw))/20.)
    for k in range(3):
        mix=limit(raw*gain)
        level=integrated(mix)
        gain*=10**((target-level)/20.)
        if abs(level-target)<.036:break
    assert np.max(np.abs(mix))<.878 and abs(level-target)<.15
    info('final',mix)
    print('Integrated %.2f LUFS, %d samples/channel, %.3f seconds'%(level,N,L),flush=True)
    meter=dict(rate=SR,samples=N,channels=2,lufs=level,peak=float(np.abs(mix).max()),
               lr=float(np.corrcoef(mix.T)[0,1]),rms=[],
               note='Stereo music and procedural ambience, all levels measured on the pre-AAC master.')
    for start in range(0,N,SR):
        meter['rms'].append(round(20.*np.log10(sig_rms(mix[start:start+SR])+1.e-8),3))
    (STEMS/'levels.json').write_text(json.dumps(meter,indent=1))
    temp=WORK/'mix-tmp.wav';sf.write(temp,mix,SR,subtype='PCM_24');os.replace(temp,WORK/'mix.wav')
    # Optional standalone listening copy keeps all of the original dynamics and the clean tail.
    if 'music' in sys.argv:
        only=music*gain*np.minimum(ease(t/.113),ease((L-t)/2.448))[:,None]
        save(STEMS/'榆中回声.flac',limit(only))
def main():
    t=time.monotonic();args=sys.argv[1:]
    if 'mix' not in args:
        song=arrange()
        (STEMS/'sheet.json').write_text(json.dumps([asdict(n) for n in song],indent=1))
        Player().record(song);compose()
    surroundings();master()
    print('Sound ready in %.2f s'%(time.monotonic()-t),flush=True)
if __name__=='__main__':main()
