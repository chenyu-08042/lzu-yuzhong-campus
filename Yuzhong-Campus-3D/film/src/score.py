"""Original, restrained 34-second instrumental. No samples or external synthesis services.
String transients, felt resonances, side field and room response are procedural.
The HD and phone encodes both read the resulting stereo 48 kHz WAV.
"""
from pathlib import Path
import json, sys, math
import wave
import numpy as np
from scipy import signal
from trajectory import read
cfg=read()
N=sum(s['frames'] for s in cfg['shots'])
SR=48000; T=N/cfg['fps']; N=int(round(T*SR))
TAU=2*np.pi
rng=np.random.default_rng(20261213)
def clip(x):return np.clip(x,0.,1.)
def fade(v):
 x=clip(v);return x*x*(3-2*x)
def fil(x,f,type='lowpass',order=2):
 return signal.sosfilt(signal.butter(order,f,fs=SR,btype=type,output='sos'),x)
def pan(p):return np.asarray([math.sqrt(.5-.5*p),math.sqrt(.5+.5*p)])
kbd=np.zeros((N,2))
strings=np.zeros_like(kbd)
air=np.zeros_like(kbd)
f0=lambda n:440.*2**((n-69)/12.)
def add(dst,t,y,pos):
 i=round(t*SR); n=min(N-i,len(y))
 if n>0: dst[i:i+n]+=y[:n,None]*pan(pos)
def note(at,m,gain=.5,length=3.4,pos=None,style='wood'):
 f=f0(m); L=min(length,T-at); l=int(L*SR); t=np.arange(l)/SR
 if l<50:return
 if pos is None:pos=np.clip(.010*(m-60)+rng.uniform(-.09,.09),-.5,.5)
 tone=0.
 string=style=='string'
 # Slight partial detuning and length variation prevent an organ-like flat sustain.
 decay=1.4**((60-m)/14)
 for i,g in enumerate((1,.48,.21,.08,.044,.037,.012,.006) if not string else (.69,.35,.38,.18,.092,.041,.062,.039)):
  k=i+1; freq=f*k*np.sqrt(1+(k*k-1)*.000073)
  phase=TAU*freq*t
  phase+=TAU*f*k*((.000078 if string else .000038)*(1-np.exp(-t*57)))
  tau=decay*(1.63 if not string else 1.96)/(.82+k*.223+.052*k*k)
  p=rng.uniform(-.34,.34)
  tone+=g*(.62*np.sin(phase+p)+.24*np.sin(phase*1.00116+.29)+.14*np.sin(phase*.99892-.11))*np.exp(-t/tau)
 felt=fil(rng.normal(size=l),[230 if string else 113,2370 if string else 1300],'bandpass')
 y=(tone*fade(t/(.0045 if string else .0103))+.18*felt*np.exp(-t*25)*fade(t/.0028))*fade((L-t)/.29)
 add(kbd,at,gain*y,pos)
def sustain(at,duration,tones,vol,loc):
 duration=min(T-at,duration); t=np.arange(int(SR*duration))/SR
 for i,m in enumerate(tones):
  p=np.clip(loc-.27+i*.24,-.68,.68)
  v=np.zeros_like(t)
  for j in range(3):
   f=f0(m+rng.normal(0,.036))
   wobble=TAU*rng.uniform(.16,.31)*t+rng.uniform(0,TAU)
   phase=TAU*f*t+.12*np.sin(wobble)+j*1.48
   v+=(.111*np.sin(phase*3+.09)+.188*np.sin(phase*2+1.4)+.84*np.sin(phase))*(.84+.16*np.cos(wobble*1.33))
  add(strings,at,vol*v*fade(t/1.16)*fade((duration-t)/1.73)/(1.55+i*.24),p)
# 3 phrases. An open interval for the gate; an answering motif over
# the two lawns; the final phrase settles without a percussive hit.
for ix,(at,b,chord,amp) in enumerate([
 (.12,43,[50,57,59,62],.47),(3.36,40,[47,55,59,62],.40),(6.71,36,[48,55,59,64],.45),
 (9.47,38,[45,54,57,62],.42),(12.76,35,[47,54,57,62],.43),(16.64,40,[47,55,59,62],.46),
 (19.86,36,[43,52,55,62],.47),(22.82,45,[52,55,59,64],.38),(25.48,38,[45,54,57,64],.415),
 (28.41,38,[45,52,57,60],.36),(30.04,43,[50,55,59,62],.48)]):
 note(at,b,amp*.85,4.5,-.16)
 for k,m in enumerate(chord): note(at+.103+.092*k+rng.normal(0,.011),m,amp*(.61-.049*k),3.6,pos=(-.315+.183*k))
 if ix in [0,1,2,3,5,6,8,10]:
  sustain(max(0,at-.45),5.36,[chord[1],chord[2],chord[3]],.079 if ix!=10 else .094,.08)
for a,m,g in [
 (.42,71,.48),(1.21,74,.48),(2.08,78,.32),(2.94,76,.47),(4.12,74,.43),(4.88,71,.39),
 (6.45,67,.45),(7.75,64,.35),(8.55,66,.42),(9.94,69,.54),(11.14,74,.39),
 (12.40,71,.49),(13.28,69,.37),(14.11,66,.45),(15.17,62,.35),
 (16.83,71,.55),(17.52,74,.38),(18.32,76,.47),(19.14,79,.28),
 (20.12,76,.33),(20.63,74,.33),(21.64,71,.40),(22.91,69,.42),(24.33,64,.44),
 (25.69,66,.39),(26.17,69,.36),(27.05,74,.41),(28.19,69,.31),(29.31,67,.41),
 (30.43,71,.49),(30.74,74,.35),(31.09,79,.31)]:
 note(a,m,g*1.08,3.96,.17+.165*np.sin(a*.68),'string')
# An abstract, barely present diffuse bed, not location sound.
t=np.arange(N)/SR
for x in range(2):
 drift=fil(rng.normal(size=N),[107,1130],'bandpass')
 air[:,x]=.048*drift*(.74+.1*np.sin(t*.82+x)+.14*np.sin(.41*t))
def room(src):
 wet=np.zeros_like(src)
 tr=.0000208333333*np.arange(int(SR*2.2))
 for j in range(2):
  ir=fil(rng.normal(size=tr.size),[95,5100],'bandpass')*np.exp(-tr*3.91)*fade((tr-.021)/.065)
  ir=ir/np.linalg.norm(ir)*.19
  for when,lev in [(.021,.156),(.033,.10),(.063,.089),(.095,.075),(.135,.049)]:
   ir[round((when+rng.uniform(-.003,.003))*SR)]+=lev
  srcmix=.82*src[:,j]+.18*src[:,1-j]
  wet[:,j]=signal.oaconvolve(srcmix,ir,mode='full')[:N]
 return wet
mix=kbd+strings+room(kbd*.82+strings*1.22)+air
for j in range(2):
 mix[:,j]=fil(fil(mix[:,j],43,'highpass'),9800)
mix*= (fade(t/.174)*fade((T-t)/1.75))[:,None]
mix=.93*np.tanh(.538*mix)
# Vary the perspective over longer sections, not on every editorial cut.
gain_db=np.interp(t,[0,.88,3.35,5.07,7.25,9.94,12.3,15.9,18.5,20.4,23.6,26.3,28.72,30.6,32.22,T],
                    [-5.2,-3.8,-2.7,-1.3,-2.1,-3.65,-3.2,-1.7,-.76,-2.64,-4.4,-3.3,-2.2,-.33,-.84,-2.4])
mix*=.0898/np.sqrt(np.mean(mix**2))
mix*=10**(gain_db[:,None]*.05)
peak=np.max(np.abs(mix)); print('STEREO',N,round(T,4),round(np.log10(peak)*20,3),'dBfs peak')
if peak>.76:mix*=.76/peak
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('work/room.wav')
out.parent.mkdir(exist_ok=True,parents=True)
with wave.open(str(out),'wb') as w:
 w.setparams((2,2,SR,0,'NONE','not compressed'))
 w.writeframes(np.rint(mix*32767).astype('<i2').tobytes())

