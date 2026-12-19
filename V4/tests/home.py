"""Local fixture for the release selector and automatic media retrieval. No server required."""
from pathlib import Path
import os,sys,re,zipfile,mimetypes
from urllib.parse import unquote,urlsplit
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'work/home-test'; out.mkdir(exist_ok=True)
is_bundle='bundle' in sys.argv
package=zipfile.ZipFile(root/'萃英山下.zip') if is_bundle else None
def contents(path):
    if is_bundle:
        return package.read('萃英山下/'+path)
    if path.startswith('V4/'):return (root.parent/path).read_bytes()
    return (root/'work'/path).read_bytes()
base='https://campus.test/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('BROWSER','/usr/bin/chromium'),headless=True,
        args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--renderer-process-limit=2'])
    ctx=browser.new_context(locale='zh-CN',offline=True,viewport={'width':1440,'height':880},device_scale_factor=1)
    errors=[];seen=[]
    def serve(r):
        if not r.request.url.startswith(base):
            errors.append(r.request.url[:180]);return r.abort()
        path=unquote(urlsplit(r.request.url).path[1:])
        if path=='favicon.ico':return r.fulfill(status=204)
        assert '..' not in path.split('/') and not path.startswith('/')
        seen.append(path)
        if path.endswith('.mp4'):
            body=contents(path);total=len(body)
            rng=r.request.headers.get('range','bytes=0-')
            m=re.match(r'bytes=(\d+)-(\d*)',rng)
            assert m
            start=int(m[1]);end=min(int(m[2] or total-1),start+2**21-1,total-1)
            return r.fulfill(status=206,body=body[start:end+1],content_type='video/mp4',
                headers={'accept-ranges':'bytes','content-range':f'bytes {start}-{end}/{total}'})
        data=contents(path)
        r.fulfill(status=200,body=data,content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
    ctx.route('**/*', serve)
    page=ctx.new_page()
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(40000)
    page.goto(base+'打开校园.html',wait_until='load')
    page.wait_for_function('[...document.images].every(im=>im.complete&&im.naturalWidth>0)')
    assert page.locator('a').count()>=16
    assert page.evaluate('document.baseURI')==base+'V4/'
    for w,h in [(1440,888),(1024,768),(768,1024),(390,844),(320,672)]:
        page.set_viewport_size(dict(width=w,height=h))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.evaluate('[...document.querySelectorAll(".go a")].every(a=>a.getBoundingClientRect().bottom<innerHeight)')
        if w in (1440,390,768):
            page.screenshot(path=out/f'home-{w}.jpg',quality=92,full_page=True)
    for t in '春冬秋夏':
        page.get_by_role('button',name=t+'天').click()
        page.wait_for_function('(t)=>panorama.complete&&panorama.naturalWidth===3840&&panorama.alt.startsWith(t)',arg=t)
    print('Home page 320–1440, four scene changes and local links OK.',flush=True)
    if is_bundle:
        page.set_viewport_size({'width':1366,'height':768})
        page.get_by_text('影片漫游',exact=True).click()
        page.wait_for_function('typeof cinemaSession!=="undefined"&&cinemaSession.ready&&campus.ready')
        assert page.evaluate('cinemaSession.fps')==30
        assert page.evaluate('document.querySelector("#cinMovie").videoHeight')==1080
        page.locator('#cinStart').click()
        page.wait_for_function('cinemaSession.displayedTime>.4')
        page.locator('#cinPlay').click()
        assert any(s.endswith('1080p30.mp4') for s in seen)
        print('Automatic relative MP4 loading and playback using byte ranges from the archive OK.',flush=True)
    assert not errors,errors
    browser.close()
if package:package.close()
