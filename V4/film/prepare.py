"""Convert the shared V4 meshes into a compact native ray query stream."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'model'))
from common import *
import flora
from PIL import Image
def write(dst):
    static=read_static()
    kit,inst,cols,labels,zone=flora.load()
    tex=np.asarray(Image.open(WORK/'atlas.png').convert('RGBA'),'u1')
    with open(dst,'wb') as fp:
        def part(v,f,c,m,u=None):
            fp.write(struct.pack('<II',len(v),len(f)))
            for a in [v.astype('<f4'),f.astype('<u4'),np.c_[c,m].astype('u1')]:a.tofile(fp)
            if u is not None:u.astype('<f4').tofile(fp)
        fp.write(struct.pack('<IIII',0x49525934,len(labels),len(inst),tex.shape[0]))
        part(*[static[n] for n in ('vertices','faces','colors','materials')])
        for i in range(len(labels)):part(*kit[i*3])
        inst.astype('<f4').tofile(fp);cols.tofile(fp)
        tex[:,:,[0,3]].copy().tofile(fp)
if __name__=='__main__':write(WORK/'world.bin')
