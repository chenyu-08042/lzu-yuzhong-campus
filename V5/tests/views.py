"""Exercise all camera metadata, the field-view UI and handover to fly/walk on two form factors."""
import os,sys,math,json
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
doc=(R/'榆中漫游.html').read_text(encoding='utf8')
out=R/'work/ui'
out.mkdir(parents=True,exist_ok=True)

def check(browser,mobile):
    size={'width':390,'height':844} if mobile else {'width':1400,'height':890}
    p=browser.new_page(viewport=size,has_touch=mobile,is_mobile=mobile,locale='zh-CN')
    p.set_default_timeout(45000)
    fail=[];p.on('pageerror',lambda e:fail.append(str(e)))
    p.route('http*/**',lambda r:(fail.append(r.request.url),r.abort()))
    def shot(name):
        p.wait_for_timeout(330);p.screenshot(path=out/(('touch-' if mobile else 'desk-')+'match-'+name+'.jpg'),quality=92)
    def click(q):
        a=p.locator(q);(a.tap if mobile else a.click)()
    wait=p.wait_for_function;run=p.evaluate
    def rest():
        wait('campus.ready&&!campus.r.busy&&campus.sharp&&!campus.dirty&&!campus.transition&&!document.body.classList.contains("travel")')
    p.set_content(doc,wait_until='domcontentloaded',timeout=110000)
    wait('typeof campus!=="undefined"&&campus.ready&&document.querySelector("#intro").hidden')
    result=run("""()=>{
      if(new Set(GUIDE.views.map(v=>v.take)).size!==57)throw Error("Missing view");
      const p=new Pilot(campus.p.nav,campus.opt);
      return GUIDE.views.map((v,i)=>{
        p.place(v);p.roll=v.roll*RAD;p.fov=v.fov;
        const {f}=basis(p.yaw,p.pitch,p.roll);
        const d=v.target.map((n,k)=>n-p.eye[k]),vlen=Math.hypot(...d);
        if(!p.flightSafe(...p.eye)||f.some((a,k)=>Math.abs(a-d[k]/vlen)>1e-6)||v.slot!==(v.field?58:56)+i)throw Error(v.take);
        const fixed=JSON.stringify(p.snapshot());
        for(const dt of [.001,1/60,1/24,.185])p.advance(dt,true);
        if(fixed!==JSON.stringify(p.snapshot()))throw Error("Drift at "+v.take);
        p.keys.add("KeyW");
        if(!p.advance(.02,true))throw Error("Takeover blocked at "+v.take);
        p.place(v);
        p.land();
        if(p.nav.radius(p.x,p.y)<.45)throw Error('landing '+v.take);
        return Math.hypot(p.x-v.pose[0],p.y-v.pose[1]);
      });
    }""")
    print('Camera transforms and landings',len(result),max(result),flush=True)
    if mobile:click('#mini');click('#mapViews')
    else:p.keyboard.press('c')
    assert p.locator('#results button').count()==57
    assert run('document.getElementById("mapDialog").scrollWidth<=document.getElementById("mapDialog").clientWidth')
    click('#shotFilter [data-kind="field"]')
    assert p.locator('#results button').count()==32
    click('#shotFilter [data-kind="clip"]')
    assert p.locator('#results button').count()==25
    p.fill('#query','173139-07')
    assert p.locator('#results button').count()==1
    shot('map')
    click('#results button');rest()
    assert run('campus.map.shot.take==="173139-07"&&campus.p.fov===GUIDE.views[campus.viewIndex].fov')
    assert abs(run('document.getElementById("view").clientWidth/document.getElementById("view").clientHeight')-16/9)<.008
    shot('tian')
    click('#viewAfter');rest()
    assert run('campus.map.shot.take==="173139-08"')
    if mobile:click('#viewExit')
    else:
        p.keyboard.press('[');rest()
        assert run('campus.map.shot.take==="173139-07"')
        p.keyboard.press('3');rest()
        assert run('campus.phase===1')
        p.keyboard.press('r');rest()
        assert run('campus.phase===1.56')
        p.keyboard.down('w');wait('!campus.map.shot');p.keyboard.up('w')
    wait('!campus.map.shot&&!campus.leveling&&campus.p.mode==="fly"')
    assert run('campus.p.fov===campus.opt.fov&&campus.p.roll===0')
    click('#walk');rest()
    assert run('campus.p.mode==="walk"')
    click('#mini')
    assert p.locator('#mapInstant').get_attribute('aria-pressed')=='true'
    assert p.locator('#results button').count()==56
    click('#mapWalk');p.fill('#query','天山堂')
    wait('campus.map.plan?.id===4&&!document.getElementById("pathInfo").hidden')
    assert run('campus.map.plan.distance>1&&document.getElementById("pathLine").getAttribute("d").length>120')
    assert p.locator('#pathStats').inner_text().startswith(str(math.ceil(run('campus.map.plan.distance'))))
    shot('preview')
    click('#results button')
    wait('!campus.openPanel&&campus.p.way.length>0');shot('route')
    click('#approach button[aria-label="停止步行"]')
    wait('!campus.p.way.length')
    for ix in (49,50,51):
        run('(i)=>campus.arrive(i)',ix);rest()
        assert run('campus.map.current')==ix
    shot('lookout')
    click('#mini');click('#mapWalk');p.fill('#query','东门内侧')
    wait('campus.map.plan?.id===28')
    assert run('campus.map.plan.distance>1600')
    shot('long')
    for data in ('东门内侧','东门'):
        if data=='东门':
            p.fill('#query',data)
            wait('campus.map.plan?.id===1&&campus.map.track.length>1&&campus.map.preferred===1')
        assert '爬升' in p.locator('#pathTotals').inner_text() and '下降' in p.locator('#pathTotals').inner_text()
        assert run("""()=>{
          const map=campus.map,{id,x,y,rise,climb,descent,way}=map.plan;
          const c=map.canvas,w=c.clientWidth,h=c.clientHeight;
          const inside=([u,v])=>Math.abs(u-map.view[0])*map.scale<w/2-5&&Math.abs(v-map.view[1])*map.scale<h/2-5;
          const numbers=document.getElementById('pathTotals');
          return map.track[0]===id&&rise<-180&&Math.abs(climb-descent-rise)<1e-6&&climb>0&&
             numbers.scrollWidth<=numbers.clientWidth+1&&inside([x,y])&&way.every(inside);
        }""")
    click('#mapInstant');assert not p.locator('#pathInfo').is_visible()
    click('#mapDialog .close')
    click('#mini');click('#mapViews')
    click('#shotFilter [data-kind="field"]');p.fill('#query','雪后10')
    assert p.locator('#results button').count()==1
    click('#results button');rest()
    assert run('campus.map.shot.take==="FIELD-10"&&campus.p.mode==="walk"&&campus.phase===2')
    assert abs(run('document.getElementById("view").clientWidth/document.getElementById("view").clientHeight')-4/3)<.008
    shot('field')
    click('#viewBefore');rest()
    assert run('campus.map.shot.take==="FIELD-09"')
    click('#viewExit')
    wait('!campus.map.shot&&!campus.leveling&&campus.p.mode==="walk"')
    assert not fail,fail
    print('View selection, camera, handover, routing passed',size,flush=True)
    p.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('BROWSER','/usr/bin/chromium'),headless=True,
                         args=['--disable-dev-shm-usage','--no-sandbox','--enable-unsafe-swiftshader'])
    for mode in (False,True):
        if (mode and 'desktop' in sys.argv) or (not mode and 'mobile' in sys.argv):continue
        check(b,mode)
    b.close()
