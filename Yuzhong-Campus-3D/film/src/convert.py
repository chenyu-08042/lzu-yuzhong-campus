"""Compact little-endian transport. Never overwrites original meshes."""
import os, numpy as np, sys
from pathlib import Path
for path in sys.argv[1:]:
    src=Path(path)
    if not src.is_file(): raise FileNotFoundError(src)
    z=np.load(src)
    out=Path('work')/(src.stem+'.vtx')
    v=z['vertices']; f=z['faces']; col=z['colors']; mat=z['materials']
    assert np.isfinite(v).all() and f.max()<len(v) and 0<=f.min()
    assert len(mat)==len(col)==len(f)
    with open(out,'wb') as fp:
        np.array([len(v),len(f)],'<u4').tofile(fp)
        v.astype('<f4').tofile(fp);f.astype('<u4').tofile(fp)
        np.column_stack([col,mat]).astype(np.uint8).tofile(fp)
    print(out,len(v),len(f))

