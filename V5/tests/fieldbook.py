"""Test local video index usability without sending any real frame across a network."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),
                              args=['--disable-dev-shm-usage','--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},locale='zh-CN')
    errs=[]
    page.on('pageerror',lambda e:errs.append(str(e)))
    page.route('http*/**',lambda r:(errs.append('network'),r.abort()))
    page.set_content(Path(sys.argv[1]).read_text(encoding='utf8'),wait_until='load',timeout=60000)
    page.wait_for_function('document.querySelector("#main").naturalWidth===1280&&document.querySelector("#legend").children.length>0')
    if len(sys.argv)>2:page.screenshot(path=sys.argv[2])
    assert page.locator('.card').count()==34
    page.locator('[data-filter="no"]').click()
    assert page.locator('.card').count()==9 and not page.locator('#locator').is_visible()
    page.locator('[data-filter="yes"]').click()
    assert page.locator('.card').count()==25 and page.locator('#locator').is_visible()
    if page.evaluate('D.some(d=>d.match)'):
        assert page.evaluate('D.every(d=>d.use?d.match&&d.pose?.length===10:!d.match&&!d.pose)')
        page.locator('[data-mode="pair"]').click()
        page.wait_for_function('document.getElementById("top").naturalWidth===1280')
        stage=page.locator('#stage').bounding_box()
        page.mouse.move(stage['x']+.71*stage['width'],stage['y']+.35*stage['height'])
        assert page.evaluate('Math.abs(parseFloat(document.getElementById("bar").style.left)-71)<.3')
        expected=page.evaluate('D.reduce((n,o)=>n+(o.checks?.length||0),0)')
        assert expected>=750,expected
        page.locator('.card[data-id="173139-07"]').click()
        page.locator('#measure').click()
        page.locator('#focusPoint').select_option(value='0')
        assert page.locator('#mark').is_visible() and '机房' in page.locator('#focusPoint option:checked').inner_text()
        assert page.evaluate('document.getElementById("mark").getContext("2d").getImageData(0,0,1280,720).data.some(b=>b)')
        page.locator('#measure').click()
        assert not page.locator('#mark').is_visible()
        assert page.evaluate("""()=>D.filter(d=>d.use).every(d=>{
           pick(d);return document.querySelector('#camera').textContent.includes('朝向')&&
           document.querySelector('#legend').children.length===d.pins.length&&
           d.pins.every(([n,x,y])=>x>=-565&&x<1035&&y<=416&&y>=-486);
        })""")
        page.locator('[data-filter="no"]').click()
        assert not page.locator('[data-mode="pair"]').is_visible()
        page.locator('[data-filter="yes"]').click()
    page.fill('#q','彩绘墙')
    page.locator('[data-mode="wipe"]').click()
    assert page.locator('#top').is_visible()
    page.fill('#q','')
    page.locator('[data-filter="all"]').click()
    page.evaluate("""async()=>{for(const item of D)for(const id of ['clean','raw','match','thumb']){
      if(!item[id])continue;const im=new Image();im.src=item[id];await im.decode();
      if(id!=='thumb'&&im.naturalWidth<1000)throw Error(item.id+' '+id);
    }}""")
    page.set_viewport_size({'width':390,'height':844})
    page.keyboard.press('ArrowRight')
    assert page.evaluate('document.body.scrollWidth<=innerWidth')
    assert not errs,errs
    print('OK',page.evaluate('[D.length,D.filter(d=>d.use).length,D.filter(d=>d.match).length]'))
    browser.close()
