"""Offline integration and layout checks for the single-file 3D catalogue."""
from pathlib import Path
import json,hashlib,sys,os,base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'work/inspect'
draft='draft' in sys.argv
page=out/'draft.html' if draft else root/'模型图鉴.html'
report=json.loads((out/'export-report.json').read_text())['report']
def test(br,phone=False):
    w,h=(390,844) if phone else (1360,862)
    ctx=br.new_context(viewport={'width':w,'height':h},offline=True,locale='zh-CN',accept_downloads=True,
        has_touch=phone,is_mobile=phone,device_scale_factor=1)
    p=ctx.new_page();p.set_default_timeout(55000)
    events=[];errors=[]
    p.on('pageerror',lambda e:(errors.append(str(e)),print('error',e,flush=True)))
    p.on('request',lambda r:events.append(r.url) if r.url.startswith(('http:','https:')) else None)
    p.on('console',lambda m:print(m.type,m.text[:480],flush=True) if m.type in ('error','warning') else None)
    p.set_content(page.read_text(),wait_until='domcontentloaded',timeout=120000)
    def ready():
        p.wait_for_function('typeof viewer!=="undefined"&&!viewer.busy&&(viewer.error||!viewer.studio||viewer.studio.rendered&&!viewer.studio.moving&&!viewer.studio.framePending)')
        value=p.evaluate('()=>[viewer.error,!!viewer.studio,viewer.studio?.g.getError(),viewer.record.name,viewer.active?.count,viewer.studio?.soft]')
        assert value[0:3]==[False,True,0],value
        return value
    def shot(name):
        print(name,ready(),flush=True)
        p.screenshot(path=out/(('m-' if phone else 'd-')+name+'.jpg'),quality=92,type='jpeg')
    def click(s):
        it=p.locator(s)
        (it.tap if phone else it.click)()
    def choose(num):
        if phone:click('#drawer')
        click(f'#records button[data-id="{num}"]')
        ready()
    def download(key,model,node=None):
        with p.expect_download() as task:click(key)
        data=task.value.path().read_bytes()
        rec=next(t for t in report if t['file'].startswith(model))
        if node is not None:rec=next(t for t in rec['parts'] if t['node']==node)
        assert hashlib.sha256(data).hexdigest()==rec['sha']
        print('Exact download',task.value.suggested_filename,len(data),flush=True)
    shot('initial')
    if ('plates' in sys.argv or 'lenses' in sys.argv) and not phone:
        plates=out/'plates'
        plates.mkdir(exist_ok=True)
        def capture(filename):
            encoded=p.evaluate("""()=>{
              const surface=document.getElementById('model');
              const img=document.createElement('canvas');img.width=390;img.height=Math.round(390*surface.height/surface.width);
              const g=img.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(surface,0,0,img.width,img.height);
              return img.toDataURL('image/jpeg',.95).split(',')[1];
            }""")
            img=base64.b64decode(encoded)
            assert img.startswith(bytes.fromhex('ffd8ff')) and len(img)>1200
            (plates/filename).write_bytes(img)
        runs=[('module',p.evaluate('RESOURCE.base.length')),('plant',p.evaluate('RESOURCE.flora.length'))]
        if 'lenses' in sys.argv:
            runs=[]
            for k in p.evaluate('RESOURCE.base.filter(r=>r.lenses.some(l=>!l.isolated)).map(r=>r.id)'):
                choose(k)
                capture('module-%02d.jpg'%k)
                n=p.locator('#focusView option').count()
                print(k,n-1,'detail views',flush=True)
                assert n>1
                for r in range(n):
                    p.locator('#focusView').select_option(index=r)
                    ready()
                    capture('lens-%02d-%02d.jpg'%(k,r))
                assert p.locator('#focusView').input_value()=='-1'
        for kind,n in runs:
            if kind=='plant':click('#plants')
            for seq in range(1,n+1):
                choose(seq)
                capture(kind+'-%02d.jpg'%seq)
                if seq%8==0:print(kind,seq,'rendered',flush=True)
    elif 'quick' not in sys.argv:
        if not phone:
            download('#download','02 ·')
            # Project the upper body and ray-pick through the current camera.
            point=p.evaluate('''()=>{
              const s=viewer.studio,o=s.obj.find(x=>x.node.i===4),q=s.ray;
              const {dot,diff}=studioMath,r=s.canvas.getBoundingClientRect();
              const pt=diff(o.node.bounds.mid,viewer.active.bounds.mid).map(z=>z*s.scale);
              pt[1]+=.044;
              const vec=diff(pt,q.viewpoint),d=-dot(vec,q.back);
              return [r.left+r.width*.5*(1+dot(vec,q.side)/d/q.sx),r.top+r.height*.5*(1-dot(vec,q.top)/d/q.sy)];
            }''')
            print('Ray hit',p.evaluate('v=>visiblePart(viewer.studio,...v)',point),flush=True)
            p.mouse.click(*point)
            p.wait_for_function('viewer.active.single')
            ready()
            assert p.evaluate('viewer.active.use[0].i')==4
            click('#together');ready();assert not p.evaluate('viewer.active.single')
            p.locator('#part').select_option('4')
            shot('figure')
            download('#download','02 ·',4)
            click('#info');assert p.locator('#details').is_visible()
            assert '平移' in p.locator('#summary').inner_text()
            click('#details .close')
            click('#lamp');click('#clay');shot('clay')
            click('#wire');shot('mesh')
            click('#wire');click('#clay')
            click('#turn');p.wait_for_function('viewer.studio.spin')
            p.wait_for_timeout(500);click('#turn')
            with p.expect_download() as save:click('#snapshot')
            assert save.value.path().read_bytes()[:8]==bytes.fromhex('89504e470d0a1a0a')
            b=p.locator('#model').bounding_box();x=b['x']+b['width']*.45;y=b['y']+b['height']*.5
            p.mouse.move(x,y)
            before=p.evaluate('viewer.studio.yaw')
            p.mouse.down();p.mouse.move(x+79,y+15,steps=3);p.mouse.up()
            assert abs(p.evaluate('viewer.studio.yaw')-before)>.5
            p.mouse.down(button='right');p.mouse.move(x+159,y);p.mouse.up(button='right')
            assert abs(p.evaluate('viewer.studio.pan[0]'))>.04
            p.mouse.wheel(0,-340);p.wait_for_function('viewer.studio.zoom>1.4')
            p.keyboard.press('r');ready();assert p.evaluate('viewer.studio.zoom===1')
            for num in [3,4,5,6,8,38]:
                choose(num);shot('asset'+str(num))
            click('#above');shot('overhead')
            click('#dark');shot('night')
            click('#dark')
            p.locator('#find').fill('图书馆')
            assert p.locator('#records button').count()>=1
            p.locator('#find').fill('');click('#plants')
        else:
            click('#drawer');shot('drawer');click('#plants')
            click('#records button[data-id="3"]')
        shot('ginkgo-autumn')
        for season in [2,3,0,1]:
            click(f'#seasons button[data-season="{season}"]')
            ready();assert p.evaluate('viewer.season')==season
            if season==2:shot('ginkgo-winter')
        node=p.evaluate('viewer.active.use[0].i')
        download('#download','植物样本 · 秋',node)
        if phone:
            ch=ctx.new_cdp_session(p)
            def touches(kind,points):
                ch.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[dict(x=x,y=y,id=j) for j,(x,y) in enumerate(points)]})
            touches('touchStart',[(130,395),(258,405)])
            touches('touchMove',[(69,350),(307,452)])
            touches('touchEnd',[])
            ready();assert p.evaluate('viewer.studio.zoom>1.7')
            shot('pinch');click('#reset')
            p.set_viewport_size({'width':846,'height':390});p.wait_for_timeout(300);shot('landscape')
            p.set_viewport_size({'width':320,'height':620});p.wait_for_timeout(300);shot('narrow')
            if not draft:
                click('#drawer');click('#fixed')
                click('#records button[data-id="41"]');shot('street')
                p.locator('#focusView').select_option('-1');shot('street-wide')
                assert p.locator('#focusPicker').is_visible() and p.evaluate('viewer.studio.markers')
        else:
            choose(4);shot('maple')
            choose(7);click('#seasons [data-season="2"]');shot('spruce')
            choose(12);shot('flowers');assert p.locator('#seasons [data-season="2"]').is_disabled()
            choose(15);assert p.evaluate('viewer.season===1')
            choose(16);shot('grass')
            if 'all' in sys.argv:
                click('#fixed')
                for k in range(1,len((root/'work/components/组件装配表.csv').read_text(encoding='utf8').strip().splitlines())):
                    choose(k)
                    assert p.evaluate('viewer.active.use.length===viewer.record.parts.length')
                    if k%8==0:print('Checked',k,'groups',flush=True)
                click('#plants')
                for k in range(1,17):
                    choose(k)
                    assert p.evaluate('viewer.active.use.length===1')
    assert not events and not errors,(events,errors)
    print('Catalogue',phone,'passed, no JS errors or external network requests.',flush=True)
    ctx.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),
            args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--no-sandbox','--renderer-process-limit=2'])
    if 'phone' not in sys.argv:test(b)
    if 'desktop' not in sys.argv:test(b,True)
    b.close()
