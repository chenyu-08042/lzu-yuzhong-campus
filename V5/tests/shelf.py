"""Exercise the downloaded folder's relative links under an offline, encoded subdirectory."""
import mimetypes, os, re, sys
from pathlib import Path
from urllib.parse import quote, unquote
from playwright.sync_api import sync_playwright
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project/'tools'))
from compact import DEST,BASENAME,GALLERY
base='https://yuzhong.test/'+quote('萃英山下 V5')+'/'
movie='萃英山下-四季篇章-1080p60.mp4'
def exercise(browser):
    ctx=browser.new_context(viewport={'width':1366,'height':900},locale='zh-CN',offline=True,
                            reduced_motion='reduce',device_scale_factor=1)
    errors=[]
    used=[]
    def file_for(address):
        assert address.startswith(base),address[:90]
        name=unquote(address[len(base):].split('#')[0])
        assert not name.startswith('/') and '..' not in name.split('/')
        return DEST/name
    def serve(route):
        try:
            if route.request.url=='https://yuzhong.test/favicon.ico':return route.fulfill(status=204)
            file=file_for(route.request.url)
            assert file.is_file(),file
            used.append(file)
            if file.suffix=='.mp4':
                assert file==DEST/movie
                total=file.stat().st_size
                rng=route.request.headers.get('range','bytes=0-')
                start,end=re.fullmatch(r'bytes=(\d+)-(\d*)',rng).groups()
                start=int(start);end=min(int(end or total-1),start+2**21-1)
                assert 0<=start<=end<total
                with file.open('rb') as f:
                    f.seek(start)
                    content=f.read(end-start+1)
                return route.fulfill(status=206,body=content,content_type='video/mp4',
                    headers={'accept-ranges':'bytes','content-range':f'bytes {start}-{end}/{total}'})
            return route.fulfill(status=200,path=str(file),content_type=mimetypes.guess_type(file.name)[0] or 'application/octet-stream')
        except Exception as exc:
            errors.append(str(exc));route.abort()
    ctx.route('**/*',serve)
    p=ctx.new_page()
    p.set_default_timeout(120000)
    p.on('pageerror',lambda e:errors.append(str(e)))
    def visit(f):
        p.goto(base+quote(str(f.relative_to(DEST))),wait_until='domcontentloaded')
        assert not errors,errors
    if 'profiles' not in sys.argv:
        visit(DEST/BASENAME)
        arts=p.locator('#direct a').evaluate_all('aa=>aa.map(a=>a.href)')
        assert len(arts)==10 and [file_for(u) for u in arts if u.endswith('.mp4')]==[DEST/movie]
        assert all(file_for(u).is_file() for u in arts)
        visit(GALLERY/'闻欣堂比例图.html')
        p.locator('[data-map="east"]').click()
        assert p.locator('[data-part="envelope"]').count()==4
        print('10 shelf links resolved under the encoded directory',flush=True)
    visit(GALLERY/'地形与步行剖面.html')
    p.wait_for_function('typeof route!=="undefined" && layers.guide.naturalWidth>0')
    jump=p.locator('#stand').evaluate('a=>a.href')
    assert file_for(jump)==DEST/'榆中漫游.html' and '#trail=' in jump,jump
    print('Walking diagram links to the same V5 tour',flush=True)
    if 'profiles' not in sys.argv:
        visit(GALLERY/'影片漫游.html')
        p.wait_for_function('typeof cinemaSession!=="undefined"&&cinemaSession.ready&&campus.ready')
        assert p.evaluate('cinemaSession.fps')==60 and p.evaluate('cinMovie.videoHeight')==1080
        p.locator('#cinStart').click()
        p.wait_for_function('cinemaSession.displayedTime>.3')
        p.locator('#cinPlay').click()
        assert DEST/movie in used
        print('The movie viewer opened the shelf MP4 at 1080p60',flush=True)
    assert not errors,errors
    ctx.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),
                               args=['--no-sandbox','--disable-dev-shm-usage','--disable-webgl'])
    try:exercise(browser)
    finally:browser.close()
