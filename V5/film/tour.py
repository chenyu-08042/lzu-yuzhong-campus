"""Continuous flight in the same ENU coordinate system used by the model.
Heading in degrees towards the south from west. Pitch positive when climbing.
Roll positive for a left bank. Keep the corners C2 even when reversing bank.
"""
import json, sys
from pathlib import Path
import numpy as np
from rhythm import BASE, FRAMES, DURATION, station, RAIL
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
FPS=60
KEY=np.array([
# t       X      Y      Z    yaw   pitch bank  FOV
 [0,    787.5, -96.3, 36.86,  4.3,-15.4, -2.,  62.],
 [1.9,  750.5, -99.8, 24.43,  6.1,-14.6,  1.,  65.],
 [3.2,  725.8,-106.9, 15.55,  4.1, -6.4,  4.,  73.],
 [4.36, 706.4,-114.2, 11.84, -1.9, -1.8, -1.,  76.],
 [5.6,   687, -118.3, 11.89, -6.4, -1.1, -8.,  82.],
 [7.2,   665, -117.1, 11.06,-11.6,   .8, -4.,  77.],
 [8.9,   642, -109.5, 10.92, -7.1,  2.1,  3.,  68.],
 [10.5,628.8, -105.2, 11.96,  1.2,   .8,  6.,  64.],
 [11.8,619.5, -104.1, 14.84,  7.1,-12.8,  4.,  74.],
 [13., 609.6, -106.8, 16.91,  6.7, -9.7, -3.,  83.],
 [13.8,  600, -108.1, 16.52,  2.6, -5.2,  0.,  86.],
 [15.4,  572, -110.2, 13.45,  2.8, -2.3,  5.,  84.],
 [17.1,  539, -115.2, 11.89,   .9,  2.8, -5.,  81.],
 [19.2,  498, -111.7, 13.26, -1.4,  6.6, -2.,  75.],
 [21.5,  453, -108.2, 19.83,  1.7, 11.1,  3.,  73.],
 [23.4,  422, -110.7, 32.79,  1.4,  9.1,  6.,  72.],
 [24.9,  402, -117.5, 44.81,-12.2,  3.6, -5.,  78.],
 [26.1,  387, -122.4, 51.84,-28.4, -8.6,-13.,  84.],
 [27.5,  367, -124.6, 53.92,-15.6,-21.1, -9.,  87.],
 [29.3,  339, -117.8, 49.65, -7.8,-28.1, -3.,  86.],
 [31.2,  307, -111.3, 42.26, -3.6,-23.9,  2.,  81.],
 [33.2,  273, -109.5, 28.43, -2.4,-13.2, -2.,  78.],
 [35.2,  237, -111.6, 21.96,-11.6, -6.4, -8.,  76.],
 [37.3,  203, -102.4, 23.85,-39.6, -3.1, -9.,  69.],
 [39.8,  169,  -79.2, 24.63,-85.8, -4.2, -3.,  74.],
 [41.6,  145,  -63.4, 22.41,-99.5, -7.6,  9.,  82.],
 [43.1,  119, -52.62, 25.7, -47.6, -7.1, 13.,  88.],
 [44.5, 90.5, -52.81, 26.4, -51.3,-12.3, -6.,  81.],
 [45.55,77.4,  -45.9, 25.8, -74.1,-16.9,-11.,  79.],
 [46.45,72.6,  -30.1, 26.8, -78.4,-20.9,-12.,  79.],
 [47.6, 64.6,   -2.7, 40.8, -57.7,-15.9,  5.,  84.],
 [49.2, 37.9,   18.6, 55.5, -21.2,-15.8, 11.,  78.],
 [51.3, -22.,   20.7, 62.1, -18.3,-19.1,  3.,  69.],
 [53.4, -78.,   6.87, 55.2, -35.8,-26.9, -9.,  72.],
 [55.4,-102., -26.02, 49.5, -71.3,-20.3,-12.,  78.],
 [56.6,-93.5, -45.73, 43.8,-126.7,-17.2, -8.,  82.],
 [58.1,-69.4, -55.52, 33.5,-141.4,-12.9,  6.,  76.],
 [59.9,-37.6, -57.76, 26.7,-102.8,-12.6,  4.,  76.],
 [61.4, -9.6, -60.52, 31.4,-137.2,-13.5,-14.,  83.],
 [63.1, 28.4, -90.47, 34.2,-184.9,-15.8,-12.,  87.],
 [65.1, 74.1,-124.25, 35.1,-209.6, -9.4, -8.,  75.],
 [67.5,120.4,-150.24, 28.9,-225.8, -6.3, -4.,  68.],
 [69.0,129.6,-165.46, 24.3,-220.7, -4.1, -5.,  75.],
 [70.3,116.1,-173.86, 19.4,-261.2, -2.1, -9.,  86.],
 [71.7, 91.6,-173.34, 17.5,-300.4,  1.6, -1.,  88.],
 [72.8, 78.6,-178.32, 16.1,-286.5,  1.2,  6.,  86.],
 [74.1, 75.7,-198.42, 15.67,-270.8, 1.6,  2.,  88.],
 [75.9, 74.9,-234.41, 16.42,-271.9, 1.3,  3.,  81.],
 [77.9, 73.3,-282.32, 15.98,-281.6, 6.1, -7.,  85.],
 [79.35, 73.2,-307.1, 23.65,-309.3, 11.8,-12.,  89.],
 [80.7, 50.7,-327.05, 43.3,-342.6,  1.3,-14.,  86.],
 [82.6,  2.4,-330.51, 59.3,-371.4,-13.1,-10.,  77.],
 [84.6, -57.,-315.63, 60.1,-381.6,-15.5, -5.,  72.],
 [86.5,-111.,-296.46, 50.6,-391.4,-13.4, -4.,  67.],
 [88.6,-159.,-267.64, 36.7,-400.2,-12.1, -6.,  72.],
 [90.4,-184.,-236.78, 41.4,-426.2,-18.5,-11.,  82.],
 [92.1,-188.,-210.12, 40.7,-466.4,-18.9,-16.,  87.],
 [93.9,-169.,-188.42, 28.5,-519.4,-11.8,-14.,  84.],
 [95.8,-124.,-184.05, 19.6,-539.1, -3.5, -1.,  77.],
 [97.8, -67.,-182.02, 17.4,-538.1,  1.6,  2.,  75.],
 [99.8, -10.,-180.01, 17.1,-534.3,  2.4, -1.,  80.],
 [101.6, 37.,-178.85, 17.9,-524.3,  3.1,  7.,  84.],
 [102.8, 62.,-177.43, 17.3,-508.2,  1.8, 13.,  85.],
 [103.9,76.8,-166.02, 16.3,-472.3,  1.6, 18.,  86.],
 [105.5,73.3,-139.03, 15.1,-415.7,  4.1, 17.,  81.],
 [107.1, 56., -121.8, 15.7,-372.3,  4.9, 12.,  77.],
 [109.1,15.5,-113.11, 16.3,-356.5,  3.9,  3.,  76.],
 [111.3, -30,-113.25, 16.6,-356.9,  7.3, -2.,  77.],
 [112.9,-66.,-119.23, 18.5,-360.2, 10.1, -3.,  80.],
 [114.6,-90.,-120.21, 25.9,-358.4, 10.9,  3.,  85.],
 [116.4,-104,-121.45, 45.8,-358.6,  2.3,  2.,  83.],
 [118.2,-102,-121.42, 76.6,-362.1, -6.1, -4.,  76.],
 [120.3, -65,-112.26,108.1,-367.4, -9.7, -6.,  70.],
 [122.6,   4, -99.45,135.5,-370.6,-10.5, -2.,  68.],
 [125.2, 107, -79.68,149.3,-369.1,-10.2,  4.,  66.],
 [127.8, 224, -73.21,161.2,-364.7,-10.5,  5.,  65.],
 [130.4, 344, -87.21,173.0,-359.9,-11.1,  3.,  65.],
 [133.0, 464,-105.27,179.4,-358.6,-11.4,  1.,  67.],
 [135.6, 582,-125.79,183.1,-360.1,-12.1,  0.,  69.],
 [138.3, 693,-140.71,185.4,-361.9,-12.7,  0.,  69.],
 [141.1, 754,-146.54,186.1,-362.7,-12.4,  0.,  67.],
 [143.,  766,-148.31,186.2,-362.9,-12.2,  0.,  66.],
],float)
def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*x*(x*(x*6.-15.)+10.)
def sample(fps=FPS):
    t=np.arange(round(DURATION*fps))/fps
    ref=np.arange(round(BASE*FPS))/FPS
    h=KEY[-1,0]*ref/BASE
    a=CubicSpline(KEY[:,0],KEY[:,1:],axis=0,bc_type='natural')(h)
    s=np.r_[[0.219]*3,[.242,.209,.255,.21]]
    # Extrapolate the entry tangent for an already moving camera. Clamping
    # the first sample introduced a visible acceleration kick in frame two.
    pad=round(FPS*1.3)
    for i,r in enumerate(s):
        head=a[0,i]+(a[1,i]-a[0,i])*np.arange(-pad,0)
        a[:,i]=gaussian_filter1d(np.r_[head,a[:,i]],FPS*r,mode='nearest')[pad:]
    # Evaluate the C2-smoothed rail at camera time. The integral controls only
    # progress, so a ramp never cuts inside a bend or slides the wet lens in space.
    q=station(t)
    a=CubicSpline(ref,a,axis=0)(q)
    # A small widening on each run into open space conveys acceleration. Keep
    # the stone sign and the geometry of the two tight archways unobstructed.
    a[:,6]+=2.6*np.maximum(0.,RAIL(t,1)-1.)*ease((q-8.25)/1.2)
    # Frame the west net, the portico and the four blue courts on the same
    # side of Longji. Counterpan over the empty former pitch without moving
    # the rail. C2 envelopes leave both the climb and the Helan dive intact.
    arc=ease((t-31.74)/2.69)*(1.-ease((t-36.50)/2.49))
    focus=ease((t-34.12)/2.16)*(1.-ease((t-36.54)/1.64))
    a[:,3]-=arc*(14.75+6.66*focus)
    a[:,4]+=arc*(.65+3.53*focus)
    a[:,6]-=arc*(6.52+3.38*focus)
    # Set the apex of the run a little lower beside Helan Hall. The vertical
    # lettering, skylights and doorway can then be read together as we bank.
    dip=ease((t-37.43)/3.74)*(1.-ease((t-41.38)/2.73))
    landing=ease((t-39.35)/1.18)*(1.-ease((t-40.63)/1.56))
    a[:,1]+=1.11*dip
    a[:,2]-=4.02*dip
    a[:,3]+=4.68*landing
    a[:,4]-=1.33*dip
    a[:,6]+=6.82*dip
    # Gain separation above the poplar crown and keep the eagle in shot.
    crown=ease((t-29.25)/.96)*(1.-ease((t-30.68)/1.12))
    a[:,2]+=.54*crown
    a[:,4]-=1.33*crown
    # The snow clears in reverse flight. Dip over the skylight and bank
    # across the tower, then climb above the avenue for the final reveal.
    ret=np.array([
        [78,-101.6,-121,40,-358.2,4.7,2.9,84.1],
        [79,-105.7,-122.1,61.2,-360.1,-2.5,-1.1,80.2],
        [80,-91.9,-118.8,89.2,-364.1,-8.1,-5.5,74.4],
        [81,-48,-105,109,-368,-11,-4,72],
        [82.25,25,-79,108,-370,-10,1,69],
        [84,131,-64,80,-368,-10.5,8,72],
        [85,197,-73,58,-365,-10,6,76],
        [86,264,-89,41.5,-362,-8,4,80],
        [86.95,329,-106,48,-359,-8,2,82],
        [87.75,381,-126,55.5,-362,-7,-2,82],
        [88.55,431,-139,74,-371,-13,-6,77],
        [89.6,498,-151,104,-369,-18,-4,73],
        [91,588,-150,145,-365,-20,2,71],
        [92.6,685,-132,182,-362,-17,2,70],
        [94,740,-115,200,-360.4,-15.55,0.8,68],
        [95,763,-106,207,-360,-15,0,67],
        [96,770,-104,209,-360,-15,0,66.5]
    ],float)
    tail=t>=78.
    run=CubicSpline(ret[:,0],ret[:,1:],axis=0,bc_type=('natural',(1,np.zeros(7))))(t[tail])
    a[tail]+=ease((t[tail]-78.)/2.1)[:,None]*(run-a[tail])
    # East lawn after clearing the tower, the aisle of trees, then the summit.
    season=ease((q-22.26)/7.32)+ease((q-74.56)/8.41)+ease((q-99.36)/10.93)
    yaw,pitch=np.radians(a[:,3:5]).T
    d=np.column_stack((-np.cos(yaw)*np.cos(pitch),-np.sin(yaw)*np.cos(pitch),np.sin(pitch)))
    return t,np.column_stack((a,season)),d
def record(fps=FPS):
    t,a,d=sample(fps)
    values=np.column_stack((a[:,:3],a[:,:3]+d*42,a[:,6],a[:,5],a[:,7],t))
    return t,values
def frame(path,row):
    return path+' '+' '.join('%.6f'%x for x in row)+'\n'
def save():
    t,p=record()
    T,a,dirs=sample()
    speed=np.linalg.norm(np.gradient(a[:,:3],axis=0),axis=1)*FPS
    acc=np.linalg.norm(np.gradient(np.gradient(a[:,:3],axis=0),axis=0),axis=1)*FPS**2
    rates=np.abs(np.gradient(a[:,3:6],axis=0))*FPS
    print('Frames',len(t),'seconds',DURATION,'m',speed.sum()/FPS,'m/s',np.percentile(speed,[0,25,50,75,100]),'peak acc',acc.max())
    print('deg/s',rates.max(axis=0),'times',T[rates.argmax(axis=0)])
    with open(WORK/'trajectory.txt','w') as out:
        for r in p:out.write(frame('-',r))
    np.save(WORK/'flight.npy',a.astype('f4'))
    with open(WORK/'flight.json','w') as out:
        json.dump(dict(fps=FPS,poses=a.round(4).tolist()),out,separators=(',',':'))
    if len(sys.argv)>1:
        stride=int(sys.argv[1])
        out=WORK/'rehearsal'
        out.mkdir(exist_ok=True)
        with open(WORK/'rehearsal.txt','w') as f:
            for j in range(0,len(t),stride):
                f.write(frame('work/rehearsal/%04d.ppm'%j,p[j]))
if __name__=='__main__':save()
