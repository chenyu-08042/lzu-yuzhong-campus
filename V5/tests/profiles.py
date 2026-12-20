"""Exercise V5 profiles, sampling, map interaction, downloadable data and display sizes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json,sys,hashlib,math,csv
root=Path(__file__).resolve().parents[1]
file=root/'previews/地形与步行剖面.html'
out=root/'work/profile-test';out.mkdir(exist_ok=True,parents=True)
manifest=json.loads((root/'work/profile-data.json').read_text())
assert manifest['checksums']['V5']==hashlib.sha256((root/'work/pack/walk.pack').read_bytes()).hexdigest()
routes=manifest['routes']
assert len(routes)==47
assert len(list(csv.reader((root/'previews/步行剖面表.csv').read_text(encoding='utf-8-sig').splitlines())))==48
for r in routes:
    a=r['samples']
    assert 2<len(a)<=1382 and all(len(s)==(13 if r['width'] else 4) for s in a)
    assert abs(a[-1][2]-a[0][2]-r['change'])<.003
    assert all(p[2]==p[8] for p in a if r['width'])
    if r['name'].endswith('走坡道'):
        sister=next(s for s in routes if s['name']==r['name'].replace('走坡道','走台阶'))
        assert math.dist(a[-1][:3],sister['samples'][-1][:3])<.06
assert routes[0]['samples'][0][2]==0
def test(b,mobile):
    ctx=b.new_context(viewport={'width':390,'height':844} if mobile else {'width':1450,'height':920},
        is_mobile=mobile,has_touch=mobile,offline=True,locale='zh-CN',accept_downloads=True)
    p=ctx.new_page();issues=[];calls=[]
    p.on('pageerror',lambda e:(issues.append(str(e)),print('JS',e,flush=True)))
    p.on('request',lambda v:calls.append(v.url[:100]) if v.url.startswith('http') else None)
    p.set_content(file.read_text(),timeout=95000)
    assert not issues,issues
    p.wait_for_function('typeof route!=="undefined" && layers.shade.naturalWidth>0 && layers.guide.naturalWidth>0')
    def q(expr):return p.evaluate(expr)
    def click(s):
        k=p.locator(s)
        (k.tap if mobile else k.click)()
    def snap(name):
        assert q('document.body.scrollWidth<=innerWidth+1')
        p.screenshot(path=out/(('m-' if mobile else 'd-')+name+'.jpg'),type='jpeg',quality=92,full_page=True)
    p.wait_for_function('plate.naturalWidth===600')
    snap('west')
    click('#visual');assert p.locator('#render').is_visible()
    click('#back')
    click('#stations button:first-child');assert q('index')==0
    click('#stations button:last-child');assert q('index===route.samples.length-1')
    click('#animate');p.wait_for_function('playing&&index>0&&index<route.samples.length/2')
    click('#animate');assert not q('playing')
    click('#compare');assert not p.locator('#v4').is_visible()
    click('#compare')
    click('#guide');assert q('canvasMode')=='guide'
    z=q('scale');click('#in');assert q('scale')>z
    click('#locate');click('#reset');click('#shade')
    click('#groups button:nth-child(2)');snap('avenue')
    assert p.locator('#cross').is_visible()
    if not mobile:
        with p.expect_download() as r:click('#save')
        header,*samples=csv.reader(r.value.path().read_text(encoding='utf-8-sig').splitlines())
        assert len(header)==14 and len(samples)==1381
        a=p.locator('#cursor').bounding_box()
        x0,x1=q('plotBounds')
        y=a['y']+a['height']/2
        p.mouse.move(a['x']+x0+5,y);p.mouse.down();p.mouse.move(a['x']+x0+(x1-x0)*.74,y,steps=5);p.mouse.up()
        assert .73<q('index/(route.samples.length-1)')<.75
    click('#groups button:nth-child(3)')
    assert q('route.id')=='walk-5-1'
    click('#twins button:last-child');assert q('route.id')=='walk-5-2'
    def plate():
        p.wait_for_function('planImage?.naturalWidth>1100 && !document.getElementById("planPrint").disabled')
        assert q('canvasMode==="plan" && planId===route.plan && !document.getElementById("plan").hidden')
    plate();snap('ramp');click('#prev');plate();snap('stairs')
    click('#shade');assert q('canvasMode')=='shade'
    click('#guide');click('#plan');plate()
    assert q('Object.keys(TRAILS.plans).length')==15
    assert q("""routes.find(r=>r.id==='juyuan').plates.every(([t,id],i)=>{
        const r=routes.find(r=>r.id==='juyuan');
        return pins[id][0]===r.marks[i][1] && TRAILS.images[id].startsWith('data:image/webp;base64,');
    })""")
    assert q("""routes.every(r=>!r.plan||r.samples.every(([x,y,h])=>{
       const p=TRAILS.plans[r.plan],[a,b,c,d]=p.bounds;
       return x>a&&x<c&&y>b&&y<d&&h<p.cut-1.3;
    }))""")
    for dest in (['walk-25-1','walk-17-3'] if mobile else ['walk-25-1','walk-25-2','walk-26-2','walk-17-3','walk-2-2','walk-56-1']):
        p.evaluate('id=>select(routes.find(r=>r.id===id))',dest)
        plate();snap(dest)
        if not mobile:
            with p.expect_download(timeout=45000) as dl:click('#planPrint')
            assert dl.value.suggested_filename.endswith('站位与平面.png')
            to=out/(dest+'.png');dl.value.save_as(to)
            data=to.read_bytes()
            assert data[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(data[16:20],'big')==1930 and len(data)>50000
            print('Exported',dest,len(data),'bytes',flush=True)
    click('#explain');assert p.locator('#methods').is_visible();click('#close')
    for r in routes:
        p.evaluate('(value)=>select(routes.find(r=>r.id===value))',r['id'])
        assert q('route.id')==r['id'] and q('Number.isFinite(index)&&!document.body.innerText.includes("NaN")')
        p.keyboard.press('ArrowRight')
        position=p.evaluate('route.length*index/(route.samples.length-1)')
        link=p.locator('#stand').get_attribute('href')
        stem,dist=link.split(',')
        assert stem=='./榆中漫游.html#trail='+r['id'] and abs(float(dist)-position)<.00051,(link,position)
    p.evaluate("location.hash='ridge'")
    p.wait_for_function("route.id==='ridge'")
    snap('ridge')
    if not mobile:
        for w,h in [(320,640),(575,676),(701,685),(950,825),(1024,675),(1260,743)]:
            p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(120)
            assert q('document.body.scrollWidth<=innerWidth+1'),w
            if w in (320,950):snap('viewport'+str(w))
    assert not calls and not issues,(calls,issues)
    print('Profiles',len(routes),'mobile' if mobile else 'desktop','verified offline')
    ctx.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('BROWSER','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for mobile in (False,True):test(b,mobile)
    b.close()
