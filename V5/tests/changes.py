"""Drive every comparison, keyboard shortcuts, pinch/zoom and reflow without a server."""
from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
draft='draft' in sys.argv
src=root/('work/change-draft' if draft else 'previews')/'V4与V5同机位.html'
output=root/'work/compare-test';output.mkdir(exist_ok=True,parents=True)
items=json.loads((root/'film/pairs.json').read_text())
assert len(items)==36
assert len(list((src.parent/'同机位对照图').glob('*.jpg')))==11
def exercise(browser,phone):
    ctx=browser.new_context(is_mobile=phone,has_touch=phone,offline=True,locale='zh-CN',
              viewport={'width':390,'height':844} if phone else {'width':1440,'height':900})
    p=ctx.new_page();p.set_default_timeout(45000)
    issues=[];urls=[]
    p.on('pageerror',lambda e:issues.append(str(e)))
    p.on('request',lambda q:urls.append(q.url[:160]) if q.url.startswith('http') else None)
    p.set_content(src.read_text(encoding='utf8'),wait_until='domcontentloaded',timeout=240000)
    def ready():
        p.wait_for_function('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)')
        return p.evaluate('({id:current.id,p:picks.length,h:document.body.scrollHeight,w:document.body.scrollWidth,n:four.naturalWidth,b:five.naturalWidth,mode,z,dx,ratio,large})')
    def click(sel):
        btn=p.locator(sel)
        (btn.tap if phone else btn.click)()
    def snap(name):
        d=ready()
        assert d['w']<=p.viewport_size['width']+1,d
        p.screenshot(path=output/(('m-' if phone else 'd-')+name+'.jpg'),quality=93,type='jpeg',full_page=True)
    snap('initial')
    assert ready()['p']==len(items)
    assert len(p.locator('#stops button').all())==len(items)
    rect=p.locator('#image').bounding_box()
    x,y=rect['x']+rect['width']*.49,rect['y']+rect['height']*.5
    if not phone:
        p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+rect['width']*.19,y,steps=6);p.mouse.up()
        assert abs(ready()['ratio']-.68)<.005
        p.locator('#rule').focus();p.keyboard.press('ArrowLeft');assert abs(ready()['ratio']-.64)<.005
    click('#next')
    assert ready()['id']=='02'
    click('#prev')
    click('#plus')
    assert ready()['z']>1.3
    if not phone:
        p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+55,y);p.mouse.up()
        assert ready()['dx']>49
    else:
        client=ctx.new_cdp_session(p)
        def event(kind,pts):
            client.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=[dict(x=xx,y=yy,id=n) for n,(xx,yy) in enumerate(pts)]))
        event('touchStart',[(x-41,y),(x+41,y)])
        event('touchMove',[(x-76,y),(x+76,y)])
        event('touchEnd',[])
        assert ready()['z']>2.38,ready()
    snap('zoom')
    click('#scale')
    assert ready()['z']==1
    click('#modes [data-mode="side"]')
    assert ready()['mode']=='side'
    snap('side');click('#expand')
    assert ready()['large']
    click('#modes [data-mode="new"]')
    click('#plus');click('#plus');snap('focus')
    p.keyboard.press('Escape')
    assert not ready()['large']
    p.keyboard.press('4');assert ready()['mode']=='old'
    p.keyboard.press('s');assert ready()['mode']=='split'
    click('#method');assert p.locator('#info').is_visible()
    click('#close')
    p.locator('#area').select_option('教学区')
    assert ready()['id']=='13' and ready()['p']==9
    click('#prev');assert ready()['id']=='21'
    p.locator('#area').select_option('')
    p.locator('#image').focus()
    p.keyboard.press('ArrowRight');assert ready()['id']=='22'
    for item in items:
        click('#stops button[data-id="'+item['id']+'"]')
        st=ready()
        assert st['id']==item['id'] and st['z']==1 and st['n']==st['b'] and p.locator('#subject').inner_text()==item['subject']
        if not draft:assert st['n']==1920
    p.evaluate("location.hash='16'")
    p.wait_for_function("current.id==='16'")
    if not phone:
        for w,h in [(320,650),(360,700),(620,814),(768,1024),(952,610),(1100,728),(1274,685),(1660,1004)]:
            p.set_viewport_size({'width':w,'height':h})
            assert ready()['w']<=w+1
            if w in (320,952,1274):snap('layout'+str(w))
    assert not urls and not issues,(urls,issues)
    print('Mobile' if phone else 'Desktop',len(items),'pairs rendered offline, navigation, gestures, focus view passed.',flush=True)
    ctx.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('BROWSER','/usr/bin/chromium'),args=['--disable-dev-shm-usage','--no-sandbox'])
    for ph in (False,True):exercise(browser,ph)
    browser.close()
