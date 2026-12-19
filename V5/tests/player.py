"""Integration and screenshot tests for the self-contained offline desktop + touch player.
Install the Python Playwright driver; set BROWSER to a local Chromium executable.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys,time,math,json
root=Path(__file__).resolve().parents[1]
doc=(root/'榆中漫游.html').read_text()
out=root/'work/ui';out.mkdir(exist_ok=True)
def main(mobile=False,full=False,quick=False):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--no-sandbox'])
        size={'width':393,'height':852} if mobile else {'width':1440,'height':884}
        ctx=browser.new_context(viewport=size,has_touch=mobile,is_mobile=mobile,device_scale_factor=1,locale='zh-CN',accept_downloads=True)
        page=ctx.new_page()
        errors=[]
        def read_error(e):
            print('error',e,flush=True);errors.append(str(e))
        page.on('console',lambda m:print('console',m.type,m.text[:245],flush=True) if m.type in ['warning','error'] else None)
        page.on('pageerror',read_error)
        def go(js):return page.evaluate(js)
        def wait(js,limit=55000):page.wait_for_function(js,timeout=limit)
        def rest():wait('campus.ready&&!campus.r.busy&&!campus.transition&&!campus.dirty&&campus.sharp')
        def click(q):
            el=page.locator(q);(el.tap if mobile else el.click)(timeout=18000)
        def shot(name,steady=True):
            if steady:rest()
            file=out/(('touch-' if mobile else 'desk-')+name+'.jpg')
            page.screenshot(path=file,quality=94,type='jpeg',timeout=20000)
        def check():
            return go('({pose:campus.p.snapshot(),time:campus.at,mode:campus.p.mode,frames:campus.framed,quality:campus.r.level,ready:campus.ready,busy:campus.r.busy})')
        page.set_content(doc,wait_until='load',timeout=144000)
        wait('typeof campus!=="undefined"&&(campus.ready||campus.failedState)')
        print('start',go('({ms:campus.startup,renderer:campus.r?.device,info:campus.r?.info,ready:campus.ready,error:document.getElementById("status").innerText})'),flush=True)
        assert go('campus.ready')
        page.wait_for_timeout(710);shot('start')
        if quick:browser.close();return
        click('#mini');page.wait_for_timeout(366);shot('map',False)
        page.locator('#query').fill('图书馆')
        assert page.locator('#results button').count()==1
        click('#results button');rest()
        checkA=check();print('library',checkA,flush=True);assert checkA['pose'][0]==-54
        click('#seasonBar button[data-season="2"]')
        rest();shot('library')
        click('#settings');page.wait_for_timeout(253);shot('settings',False)
        click('#settingsDialog .close')
        click('#how');page.wait_for_timeout(228);shot('how',False)
        click('#helpDialog .close')
        click('#home');rest()
        if mobile:touch(page,ctx,rest,shot,check,click)
        if full and not mobile:desktop(page,go,wait,rest,shot,check,click)
        assert not errors,errors
        print('verified',mobile,full,check(),flush=True)
        browser.close()
def desktop(page,go,wait,rest,shot,check,click):
    k=page.keyboard;m=page.mouse
    def hold(key,ms):
        k.down(key);page.wait_for_timeout(ms);k.up(key)
    k.press('2');rest()
    initial=check()['pose']
    hold('w',620);rest()
    after=check()['pose']
    print('walk',initial,after,flush=True)
    assert after[0]<initial[0]-.8
    m.move(700,485);m.down();m.move(976,395,steps=9);m.up();rest()
    after=check()['pose'];print('look',after,flush=True)
    assert after[3]<initial[3]-.6 and after[4]>initial[4]+.17
    k.press('Home');rest()
    k.press('v');hold('e',780);rest()
    assert check()['pose'][2]>initial[2]+3
    k.press('v');rest();assert check()['mode']=='walk'
    k.press('m');page.wait_for_timeout(300);click('[aria-label="前往安亭大道"]')
    k.press('3');rest()
    k.press('i');page.wait_for_timeout(215);shot('field')
    assert go('campus.labels.active')
    k.press('i')
    m.click(720,566)
    page.wait_for_timeout(232)
    print('click',check(),go('campus.p.way'),flush=True)
    assert go('campus.p.way.length')>0
    k.press('s');rest();assert go('campus.p.way.length')==0
    click('#tour');page.wait_for_timeout(1180)
    assert check()['time']>.55
    click('#play');rest()
    click('#pace');assert go('campus.rate')==1.5
    go('() => {const el=document.getElementById("timebar");el.value=78;el.dispatchEvent(new Event("input"))}')
    rest();assert check()['time']==78
    shot('route')
    click('#take');rest();assert check()['mode']=='fly'
    k.press('h');assert not page.locator('#hud').is_visible();k.press('h')
    click('#sound');assert go('campus.audio.active');click('#sound')
    k.press('Home');rest()
    with page.expect_download(timeout=18000) as di:click('#picture')
    d=di.value;d.save_as(out/'photo.jpg')
    assert (out/'photo.jpg').stat().st_size>100000,d.suggested_filename
    print('Saved',d.suggested_filename,flush=True)
    for w,h in [(1024,768),(800,560),(1280,720)]:
        page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(500);shot('layout-%d'%w)
def touch(page,ctx,rest,shot,check,click):
    session=ctx.new_cdp_session(page)
    def send(kind,xy):
        session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[dict(x=x,y=y,id=i) for i,(x,y) in enumerate(xy)]})
    x=page.locator('#stick').bounding_box()
    sx,sy=x['x']+x['width']*.5,x['y']+x['height']*.5
    start=check()['pose']
    send('touchStart',[(sx,sy)])
    send('touchMove',[(sx,sy-40)])
    send('touchStart',[(sx,sy-40),(230,460)])
    for a in range(1,5):send('touchMove',[(sx,sy-40),(230+a*21,460-a*6)])
    page.wait_for_timeout(450)
    send('touchEnd',[]);rest()
    end=check()['pose']
    print('touch',start,end,flush=True)
    assert end[3]<start[3]-.14 and end[0]<start[0]-.25
    click('#fly');rest();shot('air')
    page.set_viewport_size({'width':852,'height':393});page.wait_for_timeout(460);shot('landscape')
    click('#tour');page.wait_for_timeout(1000);click('#play');rest();shot('route')
if __name__=='__main__':main('mobile' in sys.argv,'full' in sys.argv,'quick' in sys.argv)
