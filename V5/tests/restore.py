"""Offline Chromium test for the actual reconstruction pages and their saved bytes.
Run: python tests/restore.py sample|all. Reads the same files as a visitor.
"""
import hashlib,json,os,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
sys.path.insert(0,str(ROOT/'tools'))
import compact
from compact import DEST,BASENAME
key=sys.argv[1] if len(sys.argv)>1 else 'sample'
urls={'sample':WORK/'sample-assembly.html','all':DEST/BASENAME}
plans={'sample':['source'],'all':['collection','source']}
def hashfile(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),
                              args=['--disable-dev-shm-usage','--no-sandbox'])
    ctx=browser.new_context(offline=True,accept_downloads=True,locale='zh-CN',
                            viewport={'width':1366,'height':890},device_scale_factor=1)
    page=ctx.new_page()
    errs=[];external=[]
    page.on('pageerror',lambda e:errs.append(str(e)))
    uri='https://restore.test/'
    def route(req):
        if req.request.url==uri:return req.fulfill(status=200,body=urls[key].read_bytes(),content_type='text/html; charset=utf-8')
        external.append(req.request.url);req.abort()
    ctx.route('**/*',route)
    page.set_default_timeout(300000)
    page.goto(uri,wait_until='load')
    assert page.evaluate('window.isSecureContext && !!crypto.subtle')
    if key=='all':
        paths=page.locator('#direct a').evaluate_all('links=>links.map(a=>a.getAttribute("href"))')
        expected={
            '榆中漫游.html','萃英山下-四季篇章-1080p60.mp4',
            '01 模型与源码/榆中校区_三维模型与展示工程.zip','01 模型与源码/模型图鉴.html',
            '02 校景画册与导览/影片漫游.html','02 校景画册与导览/四季画册.html',
            '02 校景画册与导览/地形与步行剖面.html','02 校景画册与导览/闻欣堂比例图.html',
            '02 校景画册与导览/实景补拍手册.html','03 版本对照/V4与V5同机位.html',
        }
        assert set(paths)==expected and len(paths)==len(expected),(paths,expected)
        for p in paths:assert (DEST/p).is_file(),p
        assert len(list(DEST.rglob('*.mp4')))==1
        print('Verified all',len(paths),'direct links and the single MP4.',flush=True)
    if key=='all':
        for width in (320,390,768,893,1480):
            page.set_viewport_size(dict(width=width,height=860))
            assert page.evaluate('document.body.scrollWidth<=innerWidth+1')
            assert page.evaluate('Array.from(document.querySelectorAll("#direct a")).every(a=>a.getBoundingClientRect().left>=0&&a.getBoundingClientRect().right<=innerWidth+1)')
    for j,kind in enumerate(plans[key]):
        data=json.loads((WORK/(kind+'-assembly.json')).read_text())
        inputs=[DEST/x['folder']/x['name'] for x in data['inputs']]
        if j:page.locator('#choices button').nth(j).click()
        assert page.locator('#output').inner_text()==data['name']
        for w,h in [(1366,890),(390,844)]:
            page.set_viewport_size({'width':w,'height':h})
            assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
            page.screenshot(path=WORK/('restore-%s-%d.jpg'%(kind,w)),full_page=True,quality=93)
        print(kind,len(inputs),'inputs, size',data['size'],flush=True)
        if not page.locator('#save').is_visible():
            page.set_viewport_size({'width':1366,'height':890})
            def fill(items):
                page.locator('#files').set_input_files(items)
                page.locator('#more:enabled').wait_for(state='attached')
            with tempfile.TemporaryDirectory() as d:
                file=Path(d)/inputs[0].name
                file.write_bytes(b'partial')
                fill([file])
                assert '大小不符' in page.locator('#list').inner_text()
                with file.open('wb') as f:f.truncate(inputs[0].stat().st_size)
                fill([file])
                assert '内容不符' in page.locator('#list').inner_text()
            fill([inputs[0]])
            assert not page.locator('#save').is_visible() and '已校验' in page.locator('#summary').inner_text()
            fill(list(reversed(inputs[1:])))
        assert page.locator('#save').is_visible(),page.locator('#state').inner_text()
        with page.expect_download(timeout=300000) as handle:page.locator('#save').click()
        obj=handle.value
        assert obj.suggested_filename==data['name']
        assert obj.path().stat().st_size==data['size'] and hashfile(obj.path())==data['sha']
        print('Saved and re-read',data['name'],data['sha'],flush=True)
        obj.delete()
    assert not errs and not external,(errs,external)
    browser.close()
