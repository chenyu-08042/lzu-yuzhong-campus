"""Local fixture for the release selector and automatic media retrieval. No server required."""
from pathlib import Path
import os,sys,re,zipfile,mimetypes
from urllib.parse import unquote,urlsplit
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'work/home-test'; out.mkdir(exist_ok=True)
is_bundle='bundle' in sys.argv
draft='draft' in sys.argv
package=zipfile.ZipFile(root/'萃英山下-V5-完整工程.zip') if is_bundle else None
def contents(path):
    if is_bundle:
        return package.read('萃英山下-V5-完整工程/'+path)
    if draft and path=='打开校园.html':return (out.parent/'launcher-draft'/path).read_bytes()
    if path.startswith('V5/'):return (root.parent/path).read_bytes()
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
    page.set_default_timeout(125000)
    src=contents('打开校园.html').decode('utf8')
    assert '<base href="V5/">' in src
    # Emulate an offline archive at its root. No external navigation.
    page.set_content(src.replace('<base href="V5/">','<base href="'+base+'V5/">'),wait_until='load')
    page.wait_for_function('[...document.images].every(im=>im.complete&&im.naturalWidth>0)')
    assert page.locator('a').count()>=16
    assert page.evaluate('document.baseURI')==base+'V5/'
    for w,h in [(1440,888),(1024,768),(768,1024),(390,844),(320,672)]:
        page.set_viewport_size(dict(width=w,height=h))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.evaluate('[...document.querySelectorAll(".go a")].every(a=>a.getBoundingClientRect().bottom<innerHeight)')
        if w in (1440,390,768):
            page.screenshot(path=out/f'home-{w}.jpg',quality=92,full_page=True)
    for t in '春冬秋夏':
        page.get_by_role('button',name=t+'天').click()
        page.wait_for_function('(t)=>panorama.complete&&panorama.naturalWidth>=864&&panorama.alt.startsWith(t)',arg=t)
        assert page.locator('#free').get_attribute('href').endswith('#season='+str('夏秋冬春'.index(t)))
    assert page.locator('#shot option').count()==32
    assert page.locator('#shot').input_value()=='FIELD-04'
    page.locator('#nextShot').click()
    assert page.locator('#shot').input_value()=='FIELD-05'
    page.locator('#prevShot').click()
    page.locator('#filmShots').click()
    assert page.locator('#shot option').count()==25
    urls=page.eval_on_selector_all('a','xs=>xs.map(x=>x.href)')
    if not draft:
        for u in urls:
            assert u.startswith(base+'V5/'),u
            file=unquote(urlsplit(u).path[1:])
            if package:assert package.getinfo('萃英山下-V5-完整工程/'+file).file_size>0,file
            else:assert (root.parent/file).stat().st_size>0,file
    page.locator('#nextShot').click()
    assert page.locator('#shot').input_value()=='173139-00'
    page.locator('#prevShot').click()
    assert page.locator('#shot').input_value()=='099746-07'
    page.locator('#locate').click()
    assert page.locator('#locate').get_attribute('aria-expanded')=='true'
    page.locator('#locate').click()
    import csv
    slots={r['镜号']:int(r['序号']) for r in csv.DictReader((root/'data/机位.csv').read_text(encoding='utf-8-sig').splitlines()) if r['镜号']}
    checked=set()
    for source,count in [('filmShots',25),('walkShots',32)]:
        page.locator('#'+source).click()
        assert page.locator('#shot option').count()==count
        for item in page.locator('#shot option').all():
            key=item.get_attribute('value')
            assert int(item.inner_text().split()[0])==slots[key],key
            page.locator('#shot').select_option(value=key)
            page.wait_for_function('shotPreview.complete && shotPreview.naturalWidth>=960')
            if source=='walkShots':assert page.evaluate('shotPreview.naturalWidth*3===shotPreview.naturalHeight*4')
            assert page.locator('#goShot').get_attribute('href')=='榆中漫游.html#view='+key
            assert page.evaluate('''()=>{const dot=document.querySelector('#cameraCone circle'),x=+dot.getAttribute('cx'),y=+dot.getAttribute('cy');
                return x>0&&x<spot.clientWidth&&y>0&&y<spot.clientHeight}''')
            checked.add(key)
    assert checked==set(slots)
    assert page.locator('#juyuan').get_attribute('href')=='榆中漫游.html#trail=juyuan,0'
    for key in ['#trail=winter,0','闻欣堂比例图.html','穿越航线.jpg','正片时间轴.jpg']:
        assert page.locator('a[href$="'+key+'"]').count()==1
    assert not seen and not errors,(seen,errors)
    print('57 camera links, orientations and thumbnails OK.',flush=True)
    print('Home page 320–1440, four scene changes and local links OK.',flush=True)
    if is_bundle:
        page.set_viewport_size({'width':1366,'height':768})
        film=page.get_by_text('影片漫游',exact=True).get_attribute('href')
        assert film=='影片漫游.html'
        data=contents('V5/'+film).decode()
        page.set_content(data.replace('<head>','<head><base href="'+base+'V5/">',1))
        page.wait_for_function('typeof cinemaSession!=="undefined"&&cinemaSession.ready&&campus.ready')
        assert page.evaluate('cinemaSession.fps')==60
        assert page.evaluate('document.querySelector("#cinMovie").videoHeight')==1080
        page.locator('#cinStart').click()
        page.wait_for_function('cinemaSession.displayedTime>.4')
        page.locator('#cinPlay').click()
        assert any(s.endswith('1080p60.mp4') for s in seen)
        print('Automatic relative MP4 loading and playback using byte ranges from the archive OK.',flush=True)
    assert not errors,errors
    browser.close()
if package:package.close()
