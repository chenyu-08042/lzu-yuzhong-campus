"""榆中回声 / Echoes at Yuzhong. Original 48-bar cue, written against the campus flight.

Numbers in the tune are MIDI pitches, offsets and lengths in quarter notes. Nominal D major.
Tempo breathes at the clock, the stairway and the distant reveal. No sampled phrases or recordings of songs.
"""
from dataclasses import dataclass,asdict
import random
from scipy.interpolate import PchipInterpolator
import numpy as np
# (bar, frame time in seconds) – tempo map for a single continuous performance.
# The two southern skybridges land on the downbeats of bars 26 and 27.
# Use fewer accents at the glide into snow. Give the last chord space to decay.
# Keep the score independent of time-lapse playback, in particular on the avenue.
TEMPO=np.array([(0,.485),(2,4.48),(4,8.89),(6,12.68),(8,16.16),(10,19.85),
 (12,23.51),(14,27.98),(16,32.21),(18,36.15),(20,40.23),(22,43.93),
 (24,47.66),(26,51.+20/60),(27,53.+13/60),(28,54.99),(30,58.86),
 (32,63.04),(33,64.77),(34,66.91),(36,70.97),(38,75.19),(40,79.21),
 (42,83.26),(44,87.09),(46,90.74),(47,92.54),(48,94.97)])
TIME=PchipInterpolator(TEMPO[:,0]*4,TEMPO[:,1])
def at(bar,beat=0.):return float(TIME(bar*4+beat))
@dataclass
class Note:
    who:str
    start:float
    length:float
    key:int
    gain:float
    pan:float
    phrase:str=''
# Bass, cello, viola, violin, arpeggio tones from the left hand upwards.
HARMONY={
 'D':(38,50,57,66,[50,57,62,64,66,69,74,76]),
 'Ac':(37,52,57,64,[49,52,57,61,64,69,71,73]),
 'B':(35,54,59,62,[47,54,59,62,66,69,71,74]),
 'G':(31,50,59,66,[43,50,55,59,62,66,69,74]),
 'Df':(30,50,57,62,[42,50,54,57,62,64,69,74]),
 'E':(40,47,55,62,[40,47,52,55,59,62,66,71]),
 'G6':(31,50,59,64,[43,50,55,59,62,64,69,71]),
 'As':(33,52,57,62,[45,52,57,59,62,64,69,74]),
 'A':(33,52,57,61,[45,52,57,61,64,69,71,73]),
 'Da':(33,50,57,66,[45,50,57,62,64,66,69,74]),
 'Ag':(31,52,57,64,[43,52,57,61,64,69,71,73]),
 'F':(30,49,57,64,[42,49,54,57,61,64,69,73]),
 'Bd':(38,54,59,66,[50,54,59,62,66,69,71,74]),
 'Ga':(33,50,55,59,[45,50,55,59,62,67,69,74]),
 'Ae':(40,52,57,64,[40,52,57,61,64,69,71,73]),
}
CHANGES=('D Ac B G Df E G6 As  B G Da A  G6 Ag F B  E Df G As  B Da G Df  E Bd G6 A  D Ac B G  Df Ae E Ga  G Df E F  G As B G6  D Ac As D').split()
assert len(CHANGES)==48
# Independent phrase endings let the field recording-like wind surface through the rests.
# Each tuple is entry, note, duration, relative emphasis.
TUNE=[
 [(0,69,1.42,1.),(1.58,74,.69,1.08),(2.42,76,.49,.83),(3.,78,1.29,1.0)],
 [(.63,76,.75,.91),(1.52,73,.48,.81),(2.01,71,.8,.79),(2.98,69,.97,.94)],
 [(.08,66,1.29,.93),(1.55,69,.45,.72),(2.04,71,1.42,1.1),(3.53,74,.59,.95)],
 [(.47,69,1.87,.93),(2.64,66,.43,.66),(3.19,64,.62,.74)],
 [(0.,62,1.59,.93),(1.74,66,.68,.75),(2.53,69,.48,.89),(3.,74,1.,.95)],
 [(.18,76,.71,1.),(1.13,74,1.26,.92),(2.6,71,.45,.8),(3.15,67,.59,.66)],
 [(.02,69,.88,.94),(1.,71,.49,.75),(1.63,74,1.11,1.05),(3.,76,.79,.82)],
 [(0,74,1.57,1.),(1.82,73,1.39,.84),(3.48,69,.36,.75)],
 [(0,71,.94,.91),(1.,74,.46,1.),(1.56,78,1.09,1.04),(3.,76,.86,.9)],
 [(0,74,1.23,.92),(1.5,71,.58,.83),(2.2,69,.67,.78),(3.08,66,.79,.82)],
 [(0,69,1.51,1.08),(1.59,74,.53,.91),(2.19,76,.51,.91),(2.85,81,1.53,1.08)],
 [(.85,76,.95,.84),(1.94,73,1.47,.8)],
 [(0,71,1.26,1.),(1.4,74,.57,.96),(2.,76,.74,1.),(2.99,79,1.54,1.09)],
 [(.76,76,.62,.91),(1.52,73,.43,.82),(2.,69,1.47,.98),(3.58,71,.43,.71)],
 [(0,73,.83,1.),(1.,69,.54,.87),(1.74,66,.65,.82),(2.55,64,1.25,.8)],
 [(0,66,1.7,1.04),(1.98,71,1.36,.86),(3.55,69,.52,.75)],
 [(.25,67,.67,.92),(1,71,.47,.94),(1.5,74,.47,1.),(2.,76,1.25,1.04),(3.52,74,.48,.8)],
 [(0,69,1.18,.96),(1.5,66,.55,.84),(2.25,69,1.17,.97),(3.54,74,.5,.97)],
 [(0,78,1.28,1.05),(1.51,76,.62,.84),(2.35,74,.67,.91),(3.18,71,.73,.96)],
 [(.04,69,1.36,.98),(1.5,73,.5,.89),(2.05,76,1.6,1.06)],
 [(0.,78,.86,1.11),(1.04,74,.37,.82),(1.5,71,1.02,.98),(2.75,74,.53,.85),(3.49,78,.57,.92)],
 [(.04,81,1.47,1.08),(1.64,78,.51,.91),(2.26,76,1.29,.92)],
 [(0.,74,.92,1.),(1.02,71,.47,.8),(1.57,69,1.08,.77),(3.03,67,.87,.92)],
 [(.01,66,1.13,.99),(1.34,69,.58,.86),(2,74,1.42,1.05),(3.52,76,.46,.85)],
 [(0.,79,1.07,1.1),(1.31,76,.62,.98),(2.06,74,.58,.94),(2.94,71,1.,.87)],
 [(.04,74,1.,1.),(1.18,71,.59,.83),(1.94,69,1.54,.9)],
 [(.02,67,1.,1.),(1.12,71,.61,.95),(1.97,74,1.26,1.01),(3.45,76,.48,.97)],
 [(0,73,1.61,1.),(2,76,1.29,1.04),(3.46,73,.49,.74)],
 [(0,74,2.22,1.06),(2.53,69,.43,.78),(3.05,66,.97,.85)],
 [(.07,64,.92,.9),(1.57,69,.55,.89),(2.43,71,.44,.73),(3.,73,.91,.81)],
 [(0,74,1.2,.98),(1.5,71,.48,.85),(2.,69,.67,.83),(3.,66,.91,.72)],
 [(0,62,2.95,.92)],
 [(.48,69,1.47,.75),(2.11,74,.66,.97),(3.,76,.49,.74),(3.59,78,1.58,.98)],
 [(1.79,76,.72,.86),(2.7,73,1.04,.76)],
 [(.08,71,1.48,1.),(1.89,67,.54,.72),(2.69,64,1.04,.85)],
 [(.42,62,.65,.92),(1.35,59,1.58,.81),(3.47,62,.51,.68)],
 [(.06,66,1.28,.92),(1.68,69,1.02,.81),(3.04,71,1.1,.95)],
 [(.64,69,.43,.86),(1.15,66,.49,.79),(1.85,62,1.74,.85)],
 [(0.,64,1.41,.81),(1.53,67,.98,.79),(2.95,71,1.03,1.02)],
 [(.17,73,1.58,.98),(2.39,69,.94,.76),(3.43,64,.46,.71)],
 [(.12,67,.67,.92),(1,69,.49,.86),(1.51,71,.63,.94),(2.4,74,1.5,1.05)],
 [(.12,76,1.21,1.),(1.5,74,.67,.86),(2.31,73,1.44,.94)],
 [(0,71,1.39,1.),(1.59,74,.68,.87),(2.42,76,.46,.81),(3.,78,1.37,1.05)],
 [(.71,76,.68,.91),(1.5,74,.56,.87),(2.15,71,.59,.81),(3.12,69,1.14,.86)],
 [(.48,74,.77,1.),(1.48,76,.45,.88),(2,78,.83,.96),(3.,81,1.59,1.07)],
 [(.74,76,.74,.92),(1.74,73,.95,.89),(2.85,69,.64,.84)],
 [(0,74,1.54,.95),(1.72,71,.66,.8),(2.5,69,1.17,.79)],
 [(0,62,3.25,.91),(.09,66,3.28,.71),(.217,69,3.07,.82),(.533,74,3.3,1.08)]
]
assert len(TUNE)==len(CHANGES)

# Relative density follows the passage and the banked turns. A short breathing space starts the snow.
ENERGY=[.31,.35,.47,.51, .57,.53,.61,.69, .74,.78,.94,.63,
   .68,.79,.72,.76,.87,.83,.92,.96, 1.,.88,.82,.85,.91,.86,.99,.96,
   .69,.54,.46,.25, .16,.19,.20,.22, .29,.35,.41,.54,
   .64,.76,.83,.93, 1.,.82,.63,.42]
def arrange():
    score=[];rng=random.Random(246047)
    def play(who,i,beat,key,dur,amp,p=0.,mood='',offset=0.,hold=0.):
        start=at(i,beat)+offset+rng.gauss(0,.009)
        secs=at(i,beat+dur)-at(i,beat)+hold
        if start<0 or amp<=.001 or secs<.031:return
        score.append(Note(who,start,secs,key,amp*rng.uniform(.942,1.046),p,mood))
    # Sustain each voice across adjacent bars that have a common tone.
    for h,(voice,pan,gain) in enumerate([('bass',.075,.231),('cello',.207,.281),('viola',.086,.226),('violin',-.257,.19)]):
        i=0
        while i<len(CHANGES):
            key=HARMONY[CHANGES[i]][h]
            e=ENERGY[i]
            if (i==0 and h!=1) or (i<2 and h==3) or (30<=i<36 and h in (0,3)) or (i in (32,33) and h==2):
                i+=1;continue
            num=1
            if i+1<len(CHANGES) and key==HARMONY[CHANGES[i+1]][h] and abs(ENERGY[i+1]-e)<.23 and i!=46:num=2
            vol=gain*(e*.86+.168)*(1 if i!=47 else 1.39)
            play(voice,i,0,key,num*4-.13,vol,pan,'bed',-.182 if i else -.12,hold=.28)
            i+=num
    for i,(ch,phrase,e) in enumerate(zip(CHANGES,TUNE,ENERGY)):
        root,low,mid,hi,pool=HARMONY[ch]
        # The upright carries the opening. The flute and the violins inherit the phrase before its quiet return.
        for j,(beat,key,length,accent) in enumerate(phrase):
            in_snow=31<=i<=39
            raw=(.67+.31*e)*accent
            p=np.clip(.012*(key-70),-.26,.25)
            if i<8 or 28<=i<40 or i>=46:
                main='felt' if in_snow or i==0 or i==47 else 'piano'
                play(main,i,beat,key,length+.03,.72*raw,p,'song',hold=.34 if in_snow else .29)
                if i in (4,5,6,7,36,37,38,39) and length>.73:
                    play('cello',i,beat,key-12,length,.32*raw,.16,'answer',-.092,hold=.069)
                if i in (0,2,3,29,32,34,36,39) and j==0:
                    play('bell',i,beat,key+12,length+.3,.054*raw,.235,hold=.61)
                if i==47 and j in (0,3):play('harp',i,beat,key+12,3.3,.223*raw,-.31,'echo',.054,hold=.45)
            else:
                # String legato is interleaved with shorter notes at the piano and a close flute answer.
                if 12<=i<20 or i in (10,24,25):
                    play('flute',i,beat,key,length,.383*raw,.036,'song',-.073,hold=.092)
                    play('piano',i,beat,key,length,.392*raw,p,'echo',.007,hold=.19)
                    if length>=1.1:play('violin',i,beat,key,length,.236*raw,-.206,'answer',-.14,hold=.123)
                else:
                    play('violin',i,beat,key,length,.462*raw,-.158,'song',-.126,hold=.139)
                    play('piano',i,beat,key,length,.531*raw,p,'echo',.012,hold=.24)
                    if length>=.84:play('flute',i,beat,key,length,.185*raw,.21,'answer',-.09,hold=.104)
                if i in (10,14,18,20,24,26,27,42,44) and j==0:
                    play('bell',i,beat,key+12,1.7,.058*raw,.19,hold=.29)
        # Broken left hand. Longer releases model pedal only where a chord has room to breathe.
        keyboard='felt' if i<4 or i>=28 else 'piano'
        if i<46 and i not in (31,33):
            play(keyboard,i,0,pool[0],2.79,.325+.143*e,-.21,hold=.33)
        elif i==47:
            play('felt',i,0,38,3.71,.43,-.21,hold=.33)
            play('felt',i,.19,57,3.61,.28,-.11,hold=.43)
        if i not in (11,31,32,33,34,46,47):
            ix=(1,3,2) if i%3 else (1,2,4)
            for b,j in zip((.57,1.62,2.37),ix):
                if i in (3,5,29,36) and j==3:continue
                play(keyboard,i,b,pool[j],1.41,(.178+.093*e)*(1.04 if j==1 else .81),-.115,hold=.22)
        if i in (1,3,6,7,28,29,31,32,34,35,37,39,45,46):
            for j,b in enumerate((1.73,2.28,2.79,3.54)):
                if i in (31,32,37) and j%2==0:continue
                play('harp',i,b,pool[2+j],1.24,.17+.14*e,-.34,'answer',hold=.25)
        if 8<=i<28 or 40<=i<46:
            # Harp figures answer the moving strings, with an air gap on steep rolls.
            pat=([1,3,5,4,6,5,3,2],[2,4,5,6,4,2,3,4],[1,4,3,5,6,4,3,2],[3,5,4,2,3,4,5,6])[i%4]
            for j,k in enumerate(pat):
                if (i in (11,15,19,23,26,43) and j>=5) or (j in (2,4) and i%3==1):continue
                b=j*.5
                play('harp',i,b,pool[k],.87,(.215 if j%2 else .253)*e,-.31+.013*k,hold=.22)
        if 10<=i<29 and i not in (11,15,19) or 41<=i<46:
            # Offbeat bow strokes give the south arc a pulse without turning it into a march.
            for b,k,a in [(0.,0,.264),(.78,1,.179),(1.46,2,.219),(2.52,1,.215),(3.,0,.167),(3.57,1,.178)]:
                if i%4==1 and b==3.:continue
                if i%3==0 and b==.78:continue
                play('spic',i,b,pool[k],.47,a*e,.265,offset=-.028,hold=.04)
        if i in (2,4,5,6,7,9,12,13,14,16,17,20,21,22,24,25,27,28,41,43,44):
            for b,k in [(.54,2),(1.49,4),(2.5,3),(3.5,4)]:
                play('pizz',i,b,pool[k],.49,e*.262,.311,offset=-.011,hold=.084)
        if 7<=i<=29 or 40<=i<=46:
            for b,key,vol in [(0.,4 if i in (10,16,20,26,44) else 2,.416),(2.5,1,.197)]:
                if (b>0 and i%4 in (1,3)) or i in (11,28,29,46):continue
                play('drum',i,b,key,2.16,e*vol,.0,offset=-.019)
            if 12<=i<28 or 42<=i<=45:
                for b in ([.46,1.51,2.55,3.49] if i%2==0 else [.57,1.48,3.47]):
                    play('shake',i,b,-1,.414,.0165*e,.39,offset=-.052)
    for i in (3,9,15,19,25,30,39,43):
        play('cymbal',i,2.11,-1,1.97,.046 if i in (3,30,39) else .069,-.29,'reverse')
    for i in (10,16,20,26,42,44):
        play('cymbal',i,0,-1,4.36,.034 if i==16 else .049,.249)
    for i in (11,31,41):
        play('shimmer',i,.12,-1,4.25,.032 if i!=31 else .044,.46)
    for i,b in [(0,0),(7,1.28),(16,.58),(28,.13),(32,2.33),(36,1.1),(45,1.27),(47,.32)]:
        play('click',i,b,-1,1.73,.032,.391)
    for i in (9,19,29,41,46):
        # The bell-like response is deliberately behind the arrival, as heard from across a lawn.
        for k in range(5):
            play('harp',i,2.62+.22*k,HARMONY[CHANGES[i]][4][k+2],.9,.116+.033*k,-.42+.115*k,'gliss',hold=.32)
    score.sort(key=lambda note:note.start)
    return score
if __name__=='__main__':
    cue=arrange()
    from collections import Counter
    print(len(cue),'events',Counter(n.who for n in cue))
    print(cue[0],cue[-1])
