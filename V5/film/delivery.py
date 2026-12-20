"""Export the optional SRT and standalone score for the 60 Hz film."""
import os,subprocess as sp,sys
from produce import ROOT,WORK
from markers import titles
TEMP=WORK/'encoding'
TEMP.mkdir(parents=True,exist_ok=True)
def score():
    """Tag a lossless music-only version. Preserve the 24-bit signal without re-encoding it."""
    file=ROOT/'assets/榆中回声.flac'
    file.parent.mkdir(exist_ok=True)
    src=WORK/'sound/榆中回声.flac'
    tmp=file.with_suffix('.building.flac')
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(src),'-map','0:a:0','-c:a','copy',
            '-metadata','title=榆中回声','-metadata','album=萃英山下 · 四季穿越 V5',
            '-metadata','artist=榆中校园外景重构','-metadata','genre=Instrumental',
            '-metadata','comment=原创器乐配乐。单音音源为 VS Chamber Orchestra 2 CE，CC0。录音 Sam Gossner 和 Simon Dalzell，剪辑 Elan Hickler / Soundemote。',
            str(tmp)],check=True)
    def checksum(path):
        return sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-c:a','pcm_s24le','-f','hash','-hash','SHA256','-'])
    a=checksum(tmp);assert a==checksum(src)
    os.replace(tmp,file)
    print(file,a.decode().strip())
if __name__=='__main__':
    for task in sys.argv[1:] or ['titles','score']:
        {'titles':titles,'score':score}[task]()
