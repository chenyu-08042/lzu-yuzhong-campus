"""Four movements on one uncut rail. Integrate 1/speed in path space, not frame space.
The station unit is a second of the untimed 60 Hz blocking pass. No frame interpolation
on RGB images, optical flow or audio stretching. Re-evaluate the 3-D camera instead.
"""
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
import numpy as np
BASE=7022/60
HZ=600
# A straight is a chance to gather speed. Pull up before the next doorway.
#    from, to, relative rate   (untimed path stations, exclusive upper end)
RAMPS=[
 (10.38,11.88,1.42), (11.88,15.92,2.32), (15.92,17.71,1.41),
 (18.20,21.00,.893), (21.63,23.51,1.28), (23.51,28.85,1.81),
 (28.85,30.06,1.31), (30.40,33.12,.907), (33.63,36.31,1.35),
 (38.88,41.73,1.50), (42.45,44.77,.932), (44.89,46.41,1.07),
 (47.09,48.84,.899), (49.45,52.86,1.73),
 (53.72,56.85,.915), (57.07,58.26,1.28), (60.94,63.18,2.08),
 (65.42,68.93,1.79), (70.13,72.87,.935), (73.33,76.31,1.63),
 (76.31,77.82,1.18), (78.2,81.85,2.14), (81.85,83.70,1.62),
 (85.72,88.86,1.17), (89.33,90.65,1.32), (91.08,94.65,.915),
 (95.82,97.84,1.39), (97.84,100.43,1.73), (100.43,104.12,1.33), (104.12,109.83,1.34),
 (109.83,112.57,1.13), (113.38,BASE,.925)]
ST=np.arange(round(BASE*HZ)+1,dtype=float)/HZ
RATE=np.ones(len(ST))
for start,end,gain in RAMPS:
    RATE[round(start*HZ):round(end*HZ)]=gain
RATE=gaussian_filter1d(RATE,.57*HZ,mode='nearest')
TC=np.r_[0,np.cumsum(.5/HZ*(1/RATE[1:]+1/RATE[:-1]))]
DURATION=96
FRAMES=DURATION*60
# First eight seconds are locked. Resolve a 25-ms fractional tail over the other
# 88 seconds, using a zero-slope correction at both ends. Frame and bar boundaries
# land on the same time base across 20/30/60 fps and the 48 kHz music session.
U=np.clip((ST-8.25)/(BASE-8.25),0.,1.)
TC+=(DURATION-TC[-1])*U**3*(10.-15.*U+6.*U**2)
TC[ST<=8.1]=ST[ST<=8.1]
assert np.all(np.diff(TC)>0) and abs(TC[-1]-DURATION)<1e-9
CLOCK=CubicSpline(ST,TC)
RAIL=CubicSpline(TC,ST)
def tc(t):return CLOCK(t)
def station(t):return np.where(np.asarray(t)<=8.1,t,RAIL(t))
def at(t):return float(tc(t))
