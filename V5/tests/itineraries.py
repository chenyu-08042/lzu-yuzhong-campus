"""Live two-way walk tests for the actual browser build, including touch and station links."""
from pathlib import Path
import os,sys,math
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
out=R/'work/routes';out.mkdir(exist_ok=True)
doc=(R/('work/terrain-tour.html' if 'trial' in sys.argv else '榆中漫游.html')).read_text(encoding='utf8')
def run(browser,phone):
    device='touch-' if phone else 'desk-'
    size={'width':390,'height':844} if phone else {'width':1440,'height':884}
    p=browser.new_page(viewport=size,has_touch=phone,is_mobile=phone,locale='zh-CN',reduced_motion='reduce')
    p.set_default_timeout(95000)
    errors=[]
    p.on('pageerror',lambda e:(errors.append(str(e)),print('JS',e,flush=True)))
    p.route('http*/**',lambda r:(errors.append(r.request.url),r.abort()))
    q=p.evaluate
    k=p.keyboard.press
    def click(key):
        loc=p.locator('#'+key)
        (loc.tap if phone else loc.click)()
    def stop():p.wait_for_function('campus.ready&&!campus.r.busy&&!campus.dirty&&campus.sharp&&!campus.transition')
    def pic(name,steady=True):
        if steady:stop()
        p.screenshot(path=out/(device+name+'.jpg'),quality=93)
    p.evaluate("location.hash='trail=walk-25-1,5.25'")
    p.set_content(doc,wait_until='load',timeout=160000)
    p.wait_for_function('campus.ready||campus.failedState')
    assert q('campus.ready && campus.street.active && campus.street.station===5.25'),errors
    assert p.locator('#trailList option').count()==42
    p.wait_for_timeout(720)
    pic('start')
    assert q("campus.street.trail.record.name.includes('秦岭堂')")
    x,y,z,yaw=q('campus.p.snapshot().slice(0,4)')
    assert 164<x<165 and -182<y<-180,(x,y,z,yaw)
    click('trailPlay')
    p.wait_for_function('campus.street.running && campus.street.station>6.0')
    click('trailPlay')
    stop()
    assert q('!campus.street.running&&!campus.p.way.length')
    click('trailReverse')
    p.wait_for_function('!campus.street.turn&&!campus.street.forward')
    pic('turn')
    click('trailPlay')
    p.wait_for_function('!campus.street.running')
    assert q('campus.street.station===0') and q('campus.p.z')<=z+.03
    click('trailReverse')
    p.wait_for_function('!campus.street.turn&&campus.street.forward')
    click('trailPlay')
    p.wait_for_function('!campus.street.running&&campus.street.station===campus.street.trail.length')
    pic('porch')
    assert q('campus.p.z')>z+1.4
    print(device,'Qin stairs rise',q('campus.p.z')-z,flush=True)
    for id in ['walk-25-2','west','ridge','axis','shuzhi','anting','longji','disheng','walk-26-1']:
        sel=p.locator('#trailList');sel.select_option(id)
        assert q('campus.street.trail.record.id')==id
        q("""()=>{const el=document.getElementById('trailSlide');el.value=5027;el.dispatchEvent(new Event('input'));el.dispatchEvent(new Event('change'))}""")
        assert abs(q('campus.street.station/campus.street.trail.length')-.5027)<1e-6
        stop()
        if id in ['west','ridge','walk-25-2','anting']:pic(id)
    for w,h in ([(320,620),(844,390),(584,360),(390,844)] if phone else [(768,640),(955,660),(1440,884)]):
        p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(200);stop()
        a=p.locator('#trailPanel').bounding_box()
        assert a['x']>0 and a['x']+a['width']<=w and a['y']+a['height']<h
        if phone:
            b=p.locator('#stick').bounding_box()
            assert not b or a['y']>=b['y']+b['height']-1 or a['x']>=b['x']+b['width']-1,(w,h,a,b)
        pic(str(w))
    click('trailOut')
    assert not q('campus.street.active || document.body.classList.contains("ontrail")')
    click('mini');p.wait_for_timeout(320);pic('map',False)
    click('trailMap');stop()
    assert q('campus.street.active&&!campus.openPanel')
    k('Escape')
    assert not q('campus.street.active')
    k('j');assert q('campus.street.active')
    k('Space');assert q('campus.street.running')
    k('b');p.wait_for_function('!campus.street.turn')
    k('w');assert not q('campus.street.active||campus.p.way.length')
    if phone:
        k('j');p.locator('#trailList').select_option('anting')
        click('trailPlay')
        p.wait_for_function('campus.street.station>1')
        pad=p.locator('#stick')
        a=pad.bounding_box()
        p.mouse.move(a['x']+.5*a['width'],a['y']+.27*a['height'])
        p.mouse.down()
        assert q('!campus.street.active&&!campus.p.way.length&&campus.p.pointer[1]<-.3')
        assert abs(pad.bounding_box()['y']-a['y'])<1
        origin=q('[campus.p.x,campus.p.y]')
        p.wait_for_function('([x,y])=>Math.hypot(x-campus.p.x,y-campus.p.y)>.25',arg=origin)
        p.mouse.up()
        assert q('campus.p.pointer[1]===0')
    else:
        p.emulate_media(reduced_motion='no-preference')
        k('j');p.locator('#trailList').select_option('anting')
        p.evaluate("""()=>{const c=campus.street;c.set(100);c.play();c.flip();c.toggle();
          if(!c.turn||c.turn.resume||c.running||campus.p.way.length)throw Error('pause while turning');}""")
        p.wait_for_function('!campus.street.turn')
        assert not q('campus.street.running')
        k('Space');p.wait_for_function('campus.street.station<99')
        k('b');p.wait_for_function('!campus.street.turn&&campus.street.running')
        k('w')
    k('j');k('v');assert q('!campus.street.active && campus.p.mode==="fly"')
    k('j');k('t');assert q('!campus.street.active && campus.touring')
    k('Escape');k('Home');stop()
    assert q('!campus.street.active && campus.p.mode==="walk" && campus.p.x===513')
    assert not errors,errors
    print(device,'pass',flush=True);p.close()
with sync_playwright() as pw:
    br=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),args=['--disable-dev-shm-usage','--disable-webgl','--no-sandbox'])
    if 'mobile' not in sys.argv:run(br,False)
    if 'desktop' not in sys.argv:run(br,True)
    br.close()
