"""Offline DOM, keyboard, image and responsive checks. Use Python with Playwright installed."""
from pathlib import Path
import os,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
draft='draft' in sys.argv
file=(root/('work/draft' if draft else 'previews')/'四季画册.html')
out=root/'work'/'album-test';out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    br=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),
                          args=['--disable-dev-shm-usage','--no-sandbox'])
    for mobile in (False,True):
        size={'width':390,'height':844} if mobile else {'width':1464,'height':900}
        ctx=br.new_context(viewport=size,offline=True,is_mobile=mobile,has_touch=mobile,locale='zh-CN')
        p=ctx.new_page();errors=[];urls=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda q:urls.append(q.url[:160]))
        p.set_content(file.read_text(),timeout=215000)
        def pose():
            p.wait_for_function("document.images.length>3 && Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
            return p.evaluate("({n:page[tab],choices:two,scale:document.getElementById('divider').value,large:big,width:document.body.scrollWidth})")
        def save(name):
            assert pose()['width']<=p.viewport_size['width']+1
            p.screenshot(path=out/(('phone-' if mobile else 'desk-')+name+'.jpg'),type='jpeg',quality=94,full_page=True)
        def press(tag):
            t=p.locator(tag)
            (t.tap if mobile else t.click)()
        assert pose()['choices']==[1,2]
        save('start')
        if not mobile:
            a=p.locator('#viewer').bounding_box();x=a['x']+.5*a['width'];y=a['y']+.5*a['height']
            p.mouse.move(x,y);p.mouse.down();p.mouse.move(a['x']+.733*a['width'],y,steps=7);p.mouse.up()
            assert abs(int(pose()['scale'])-733)<4
        press('#next');assert pose()['n']==1
        press('#sideA button[data-month="3"]')
        assert pose()['choices']==[3,2]
        press('#sideB button[data-month="3"]');assert pose()['choices']==[2,3]
        press('#flip');assert pose()['choices']==[3,2]
        press('#expand');assert pose()['large']
        z0=p.evaluate('z')
        press('#in');assert p.evaluate('z')>z0
        if not mobile:
            p.mouse.move(x,y);p.mouse.down();p.mouse.move(x-50,y+20,steps=5);p.mouse.up()
            assert abs(p.evaluate('dx'))>25
        else:
            session=ctx.new_cdp_session(p)
            def fingers(event,pts):
                session.send('Input.dispatchTouchEvent',{'type':event,'touchPoints':[dict(x=u,y=v,id=i) for i,(u,v) in enumerate(pts)]})
            fingers('touchStart',[(145,345),(245,385)])
            fingers('touchMove',[(118,333),(275,387)])
            fingers('touchEnd',[])
            assert p.evaluate('z')>z0*1.41
        press('#reset');assert p.evaluate('z')==1
        press('#wideNext');assert pose()['n']==2
        if mobile:press('#in');press('#in')
        save('large')
        if not mobile:p.keyboard.press('Escape')
        else:press('#expand')
        assert not pose()['large']
        press('#single');assert pose()['n']==4
        save('detail')
        if not mobile:
            p.keyboard.press('ArrowRight');assert pose()['n']==5
            p.keyboard.press('ArrowLeft');assert pose()['n']==4
        assert p.evaluate('group.length===28 && VIEWS.length===40')
        for j in range(4,p.evaluate('group.length')):
            press(f'#stops button[data-view="{j}"]');assert pose()['n']==j
        press('#next');assert pose()['n']==4
        press('#about');assert p.locator('#info').is_visible()
        press('#info .close')
        press('#pairs')
        for j in range(4):
            press(f'#stops button[data-view="{j}"]')
            for k in range(4):
                press(f'#sideA button[data-month="{k}"]')
                cur=pose()
                assert cur['n']==j and cur['choices'][0]==k and cur['choices'][1]!=k
        for w,h in [(320,664),(393,852),(575,853),(820,540),(960,650),(1024,768),(1118,720),(1366,768),(1680,1050)]:
            p.set_viewport_size({'width':w,'height':h})
            p.wait_for_function('n=>innerWidth===n',arg=w,timeout=2000)
            assert pose()['width']<=w+1,(w,pose())
            if w in (320,960,1024,1366) and not mobile:save('layout'+str(w))
        assert not errors and not urls,(errors,urls)
        print('Verified',file.name,'mobile' if mobile else 'desktop',len(errors),'errors and',len(urls),'requests',flush=True)
        ctx.close()
    br.close()
