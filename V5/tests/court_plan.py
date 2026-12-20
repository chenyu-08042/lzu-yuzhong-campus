"""Check the offline hall sheet, its two-point ruler, three scales and source fit."""
from pathlib import Path
import json,math,os
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'work'/'court'
ART.mkdir(exist_ok=True)
SRC=ROOT/'previews'/'闻欣堂比例图.html'
model=json.loads((ROOT/'data/闻欣堂放样.json').read_text())
assert model['hall']['way']==232146122 and abs(model['hall']['osmWidth']-33.178)<.002
assert len(model['hall']['pillars'])==6 and len(model['hall']['stairs'])==11
assert model['west']['marked']==False and abs(model['west']['netWidth']-6.10)<.001
assert [r['id'] for r in model['survey']]==[f'FIELD-{k:02d}' for k in range(4,11)]
east=model['east'];court=east['courts']
assert len(court)==4 and all(v['marginToFence']>.105 for v in court)
assert abs(east['noVolley']-2.1336)<.0001 and abs(east['line']-.0508)<.0001
assert abs(east['mid']-.8636)<.0001 and abs(east['end']-.9144)<.0001
for n in model['sections']:
    assert 4.42<n['gap']<4.78 if n['side']=='east' else 10.03<n['gap']<10.4
    r=next(i for i in model['roads'] if i['way']==n['way'])
    assert abs(abs(n['centre']-n['innerWalkEdge'])-r['carriageway']/2-r['pavement'])<.005
for s in model['survey']:
    assert len(s['origin'])==2 and all(map(math.isfinite,s['origin']))
for c in court:
    ox,oy=model['frame']['origin']
    q=math.radians(model['frame']['rotation_deg'])
    u,v=c['centre']
    assert math.dist(c['world'],[ox+u*math.cos(q)-v*math.sin(q),oy+u*math.sin(q)+v*math.cos(q)])<.0001
print('Checked hall, roads, surveyed poses, net and corners')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('BROWSER','/usr/bin/chromium'),headless=True,
        args=['--no-sandbox','--disable-dev-shm-usage'])
    for width in [1520,960,390,320]:
        phone=width<500
        p=b.new_page(viewport={'width':width,'height':1024 if not phone else 860},locale='zh-CN',is_mobile=phone,has_touch=phone)
        errs=[]
        p.on('pageerror',lambda e:errs.append(str(e)))
        p.route('http*/**',lambda r:(errs.append(r.request.url),r.abort()))
        p.set_content(SRC.read_text(encoding='utf-8'),wait_until='domcontentloaded')
        def hit(selector):
            loc=p.locator(selector)
            (loc.tap if phone else loc.click)()
        for section,sc,bar in [('site',500,20),('east',200,10),('west',300,12)]:
            hit('[data-map="'+section+'"]')
            assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth'),width
            assert p.evaluate('model')==model,errs
            assert p.locator('[data-part="envelope"]').count()==4
            if width in (390,1520):p.screenshot(path=ART/f'{width}-{section}.png',full_page=True)
            hit('#guide');hit('#survey')
            if width==1520:p.screenshot(path=ART/f'controls-{section}.png',full_page=True)
            hit('#safety')
            assert not p.locator('[data-part="envelope"]').count()
            hit('#safety');hit('#guide');hit('#survey')
            hit('#zoom')
            assert p.evaluate('document.querySelector("figure").scrollWidth>document.querySelector("figure").clientWidth')
            assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth'),width
            hit('#zoom')
            hit('#tape')
            p.locator('#drawing').scroll_into_view_if_needed()
            w=p.locator('#drawing').bounding_box()
            for x,y in [(.2,.2),(.7,.2)]:
                (p.touchscreen.tap if phone else p.mouse.click)(w['x']+x*w['width'],w['y']+y*w['height'])
            m=float(p.locator('#read b').inner_text().split(' ')[0])
            assert abs(m-sc*.144)<sc*.0012,(m,width,sc)
            hit('#clear');assert p.locator('#clear').is_disabled()
            p.keyboard.press('Escape')
            if width==1520:
                p.emulate_media(media='print')
                rect=p.locator('#drawing').bounding_box()
                assert abs(rect['width']*25.4/96-288)<.01 and abs(rect['height']*25.4/96-252)<.01,rect
                # Compare the full span between outside tick axes, excluding stroke ink.
                span=p.evaluate("""() => {
                    const ticks=[...document.querySelectorAll('[data-scale]')];
                    const a=ticks[0].getBBox(),b=ticks.at(-1).getBBox();
                    return (b.x+b.width-a.x)*ticks[0].getScreenCTM().a;
                }""")
                assert abs(span*25.4/96-bar*1000/sc)<.03,(span,rect,bar,sc)
                assert p.evaluate('document.body.scrollHeight*25.4/96')<277
                p.emulate_media(media='screen')
        assert not errs,errs
        print(width,'offline responsive widths, ruler, toggles and three print scales OK')
        p.close()
    b.close()
