"""Verify the release candidate. Both builds must use the same application and campus files."""
from pathlib import Path
import json,re,base64,sys,hashlib
root=Path(__file__).resolve().parents[1]
dist=Path(sys.argv[1]) if len(sys.argv)>1 else root/'work/dist'
host=(dist/'index.html').read_text(encoding='utf-8')
inline=(root/'榆中漫游.html').read_text(encoding='utf-8')
prefix,suffix=host.split('INLINE={};')
assert inline.startswith(prefix+'INLINE=') and inline.endswith(';'+suffix)
data=json.loads(inline[len(prefix)+7:-len(suffix)-1])
assert sorted(data.keys())==sorted(p.name for p in dist.iterdir() if p.name!='index.html')
for key,value in data.items():
    b=(dist/key).read_bytes()
    assert b==base64.b64decode(value),key
    print(key,len(b),hashlib.sha256(b).hexdigest()[:12])
print('Static and offline builds are identical.')
