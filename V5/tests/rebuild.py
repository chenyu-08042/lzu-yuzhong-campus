"""Verify the editable source set independently, with an empty work directory.

Run after building scene, route, ground and guide in V5. Tests the minimal
source set used by bundle.py, without reading the Blender file, any rendered
picture, a movie checkpoint or the bank of orchestral samples.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bundle

def check():
    # Compare compressed numerical arrays by decoded attributes (zip dates
    # are not part of an array). Check native geometry and web bytes exactly.
    arrays = ['campus.npz','kit.npz','surface.npz','walkmesh.npz']
    exact = ['world.bin','atlas.png','road_network.json','flight.npy','trajectory.txt',
             'guide.json','pack/walk.pack','walk-views/poses.json']
    for name in exact + arrays:
        if not (ROOT/'work'/name).is_file():
            raise SystemExit('Build scene, route, ground and guide first. Missing work/'+name)
    with TemporaryDirectory(prefix='campus-source-') as tmp:
        path=Path(tmp)
        for name,file in bundle.inputs(False,False).items():
            if not name.startswith(('V5/model/', 'V5/web/', 'V5/film/', 'V5/data/',
                                    'Yuzhong-Campus-3D/model/', 'V5/gallery/','V5/build.py')):
                continue
            dest=path/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(file,dest)
        project=path/'V5'
        assert not (project/'work').exists()
        env=dict(os.environ,PWD=str(project),PYTHONPATH='',PYTHONDONTWRITEBYTECODE='1')
        print('Fresh copy',project,flush=True)
        subprocess.run([sys.executable,'build.py','scene','route'],cwd=project,env=env,check=True)
        subprocess.run([sys.executable,'-c',
            'from build import build_ground, build_guide; build_ground(); build_guide()'],
            cwd=project,env=env,check=True)
        for name in exact:
            sha=bundle.sha(project/'work'/name)
            assert sha==bundle.sha(ROOT/'work'/name), (name,sha)
            print('Identical',name,sha[:16],flush=True)
        # The empty directory has no embedded viewer and no baseline V4.
        # Recover all walks directly from the rebuilt map and navigation grid.
        def paths(cwd):
            data=subprocess.check_output(['node','web/itineraries.cjs'],cwd=cwd,
                                         env=dict(env,PWD=str(cwd)))
            return json.loads(data)
        walks=paths(project)
        assert len(walks)==47 and walks==paths(ROOT)
        print('Identical itineraries',len(walks),flush=True)
        for name in arrays:
            with np.load(ROOT/'work'/name) as a,np.load(project/'work'/name) as b:
                assert a.files==b.files,name
                for key in a.files:
                    assert a[key].dtype==b[key].dtype and np.array_equal(a[key],b[key]),(name,key)
                print('Equal arrays',name,len(a.files),flush=True)
    print('Fresh source test passed.',flush=True)

if __name__=='__main__':
    check()
