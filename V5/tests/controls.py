"""Desktop control integration tests. Load the portable player with all external requests blocked."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,math
root=Path(__file__).resolve().parents[1]
doc=(root/'榆中漫游.html').read_text(encoding='utf8')
def run():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),
            args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--no-sandbox'])
        page=browser.new_page(viewport={'width':1240,'height':780},locale='zh-CN',reduced_motion='no-preference')
        errors=[];requests=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('http*/**',lambda route:(requests.append(route.request.url),route.abort()))
        page.set_content(doc,wait_until='load',timeout=60000)
        def wait(code):
            page.wait_for_function(code,timeout=20000)
        go=page.evaluate;k=page.keyboard;m=page.mouse
        wait('typeof campus!=="undefined"&&campus.ready&&document.getElementById("intro").hidden')
        pose=lambda:go('campus.p.snapshot()')
        before=pose()
        m.move(580,393)
        k.down('w');k.press('l')
        wait('!!document.pointerLockElement || document.getElementById("tip").innerText.includes("拖动")')
        locked=go('!!document.pointerLockElement')
        print('Pointer lock granted',locked,flush=True)
        if locked:
            assert go('campus.p.keys.has("KeyW")')
            m.move(675,355,steps=5);page.wait_for_timeout(500)
            after=pose()
            assert after[0]<before[0]-.4
            assert after[3]<before[3]-.1 and after[4]>before[4]+.044,(before,after)
            k.press('l')
            wait('!document.pointerLockElement')
        k.up('w')
        # Simulate a browser where the API exists but permission is denied.
        go('Object.defineProperty(campus.input.canvas,"requestPointerLock",{value:()=>Promise.reject(new Error("denied")),configurable:true});void 0')
        k.press('l')
        wait('document.getElementById("tip").innerText.includes("锁定鼠标")')
        a=pose()
        m.move(540,395);m.down();m.move(730,349,steps=7);m.up()
        b=pose()
        assert b[3]<a[3]-.45 and b[4]>a[4]+.081
        print('Drag fallback OK, movement degrees',round(math.degrees(b[3]-a[3]),3),flush=True)
        k.down('w')
        page.wait_for_timeout(200)
        go('dispatchEvent(new Event("blur"))')
        c=pose();page.wait_for_timeout(350)
        assert pose()[:2]==c[:2] and not go('campus.p.keys.size')
        k.up('w')
        k.press('m');wait('campus.openPanel?.id==="mapDialog"')
        search=page.locator('#query')
        for alias in ('翠英山','萃英山','后山'):
            search.fill(alias)
            assert '萃英山' in page.locator('#results').inner_text()
        search.fill('至公楼')
        page.locator('#results button').first.click()
        wait('!campus.openPanel&&campus.p.x===513')
        k.press('t');wait('campus.touring')
        k.press('Space');wait('!campus.playing')
        # Use the highest bank on the published curve, even after editorial re-timing.
        go('campus.seek(FLIGHT.poses.reduce((k,a,i,q)=>Math.abs(a[5])>Math.abs(q[k][5])?i:k,0)/FLIGHT.hz)')
        start=pose()
        assert 18.45<abs(math.degrees(start[5]))<18.47
        k.down('w')
        wait('!campus.touring&&campus.p.mode==="fly"&&!campus.leveling')
        k.up('w')
        end=pose();assert end[5]==0 and end[6]==75 and math.dist(start[:3],end[:3])>.45
        print('W takeover at peak bank OK. Distance',round(math.dist(start[:3],end[:3]),3),flush=True)
        k.press('Home');wait('campus.p.mode==="walk"&&campus.p.x===513')
        k.press('t');wait('campus.touring')
        k.press('Space');wait('!campus.playing')
        go('campus.seek(FLIGHT.poses.findIndex(a=>a[7]>1.45)/FLIGHT.hz)')
        v=go('campus.phase');assert 1.45<v<1.5
        k.press('1');wait('campus.fixed&&!campus.transition&&campus.phase===3')
        page.locator('#sync').click()
        wait('!campus.fixed&&!campus.transition')
        assert abs(go('campus.phase')-v)<.00001
        k.press('w');wait('!campus.touring&&campus.p.mode==="fly"&&!campus.transition&&!campus.leveling')
        assert go('campus.phase===1')
        assert not errors and not requests,(errors,requests)
        print('Focus, aliases, auto-weather rejoin and handover verified. Page errors',len(errors),'external requests',len(requests),flush=True)
        browser.close()
if __name__=='__main__':run()
