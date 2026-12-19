"""Load all 9 positions offline. Test note round trips and that photos stay on the device."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, json, math, io
from PIL import Image
R=Path(__file__).resolve().parents[1]
F=R/'previews/实景补拍手册.html'
OUT=R/'work/field-test'
OUT.mkdir(exist_ok=True,parents=True)
shots=json.loads((R/'gallery/field.json').read_text())
sample=io.BytesIO()
with Image.open(R/'work/field/04.ppm') as im:im.save(sample,'JPEG',quality=91)
def check(browser,width):
    mobile=width<800
    ctx=browser.new_context(viewport=dict(width=width,height=844 if mobile else 930),is_mobile=mobile,has_touch=mobile,
         accept_downloads=True,locale='zh-CN',offline=True)
    p=ctx.new_page();errors=[];requests=[]
    p.on('pageerror',lambda e:(errors.append(str(e)),print('JS',e,flush=True)))
    p.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('blob:','data:')) else None)
    def refresh():
        p.set_content(F.read_text(),timeout=90000)
        assert not errors,errors
        assert p.locator('#thumbs img').count()==9
    def hit(selector):
        link=p.locator(selector)
        (link.tap if mobile else link.click)()
    def ready():
        p.evaluate('async()=>{await Promise.all([view.decode(),plan.decode()])}')
        assert p.evaluate('view.complete&&view.naturalWidth===1152&&plan.complete&&plan.naturalWidth>300')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
    def snap(name):
        ready()
        p.screenshot(path=OUT/(name+'-'+str(width)+'.jpg'),type='jpeg',quality=91,full_page=True)
    def text(selector):return p.locator(selector).text_content()
    refresh()
    snap('start')
    for i,c in enumerate(shots):
        ready()
        assert c['name'] in text('#place')
        assert p.locator('#map path').count()==3
        assert p.evaluate("document.querySelector('#map').viewBox.baseVal.height>0")
        x,y=c['eye'];a,b,_=c['target']
        deg=round(math.degrees(math.atan2(a-x,b-y)))%360
        assert f'{deg:03}°' in text('#bearing')
        if i in [2,3,8] and width>360:snap('sample-'+str(i+1))
        hit('#next')
    hit('#prev')
    assert '西接段' in text('#place')
    hit('#thumbs button:first-of-type')
    label='西北角\n\n   留下台阶与近处路肩。\n<mark>现场核实</mark>\n'
    p.locator('#notes').fill(label)
    hit('#done')
    assert text('#count')=='1'
    p.set_input_files('#source',dict(name='private-测试.jpeg',mimeType='image/jpeg',buffer=sample.getvalue()))
    p.locator('#photo').wait_for(state='visible')
    p.evaluate('async()=>{await real.decode()}')
    assert p.evaluate('real.naturalWidth===1152')
    p.locator('#wipe').focus()
    p.keyboard.press('ArrowRight')
    assert p.locator('#wipe').input_value()=='51' and '门前向南' in text('#place')
    snap('split')
    p.locator('#stations').select_option('3')
    assert not p.is_visible('#photo') and '花坛' in text('#place')
    p.locator('#stations').select_option('0')
    assert p.is_visible('#photo') and p.locator('#notes').input_value()==label
    hit('#remove')
    assert not p.is_visible('#photo')
    p.set_input_files('#source',dict(name='invalid.png',mimeType='image/png',buffer=b'Invalid'))
    p.locator('#notice').filter(has_text='无法显示').wait_for()
    with p.expect_download() as dl:hit('#save')
    data=dl.value.path().read_bytes()
    assert 300<len(data)<3000 and b'private-' not in data and b'blob:' not in data
    # Fresh document and JS global environment.
    p.goto('about:blank');refresh()
    p.set_input_files('#report',dict(name='in.txt',mimeType='text/plain',buffer=data))
    p.locator('#hint').filter(has_text='已读入').wait_for()
    assert text('#count')=='1' and p.locator('#notes').input_value()==label
    assert not p.is_visible('#photo')
    p.set_input_files('#report',dict(name='bad.txt',mimeType='text/plain',buffer=data[:50]))
    p.locator('#hint').filter(has_text='未读入').wait_for()
    assert p.locator('#notes').input_value()==label
    p.locator('#next').focus()
    p.keyboard.press('ArrowRight')
    assert '西北角' in text('#place')
    assert not errors and not requests,(errors,requests)
    print(width,'px | 9 views, offline map, local images and notes OK',flush=True)
    ctx.close()
with sync_playwright() as ps:
    b=ps.chromium.launch(executable_path=os.getenv('BROWSER','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for w in [1400,390,320,830]:check(b,w)
    b.close()
