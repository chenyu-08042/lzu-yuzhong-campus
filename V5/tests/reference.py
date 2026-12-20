"""Compare synthetic check cards on the real single-file viewer. No private image is needed."""
from pathlib import Path
import base64,os,sys
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'work'/'local-overlay'
folder.mkdir(exist_ok=True,parents=True)
html=(ROOT/'榆中漫游.html').read_text(encoding='utf-8')
gpu='gpu' in sys.argv
if gpu:
    before="if(!gpu&&'WebAssembly' in self)"
    assert html.count(before)==1
    html=html.replace(before,'if(false)')

def check(b,mobile):
    size=(390,844) if mobile else (1440,900)
    ctx=b.new_context(viewport=dict(zip(['width','height'],size)),is_mobile=mobile,has_touch=mobile,
                      offline=True,locale='zh-CN',reduced_motion='reduce')
    p=ctx.new_page()
    # With a software WebGL driver the first shader compilation can be much
    # slower than the production WASM renderer, especially during movie export.
    p.set_default_timeout(420000 if gpu else 150000)
    issues=[]
    p.on('pageerror',lambda e:issues.append(str(e)))
    p.on('request',lambda r:issues.append(r.url[:100]) if not r.url.startswith(('blob:','data:')) else None)
    p.evaluate("""()=>{location.hash='#view=FIELD-04';window.clearedURLs=new Set();
       const revoke=URL.revokeObjectURL;
       URL.revokeObjectURL=function(url){clearedURLs.add(url);return revoke.call(URL,url)};
    }""")
    p.set_content(html,wait_until='load')
    def rest():
        p.wait_for_function('campus.ready&&!campus.openPanel&&!campus.r.busy&&campus.sharp&&!campus.transition&&!campus.dirty&&!document.body.classList.contains("travel")')
    def click(s):
        item=p.locator(s)
        (item.tap if mobile else item.click)()
    def fit():
        assert p.evaluate("""()=>{let d=referenceDialog;
           for(let el of [d,referencePlate,referencePick,referenceBlend,referenceRule]){
               let r=el.getBoundingClientRect();
               if(r.x<0||r.y<0||r.right>innerWidth+1||r.bottom>innerHeight+1)return false;
           }
           return d.scrollWidth<=d.clientWidth+1&&d.scrollHeight<=d.clientHeight+1;
        }"""),p.evaluate('[innerWidth,innerHeight,referenceDialog.clientWidth,referenceDialog.scrollWidth,referenceDialog.clientHeight,referenceDialog.scrollHeight]')
    def take(label):
        tag=('gl' if gpu else 'cpu')+('-touch-' if mobile else '-desktop-')+label
        p.screenshot(path=folder/(tag+'.jpg'),quality=91)
    rest()
    assert p.evaluate('!!campus.r.gl')==gpu
    card=base64.b64decode(p.evaluate("""()=>{
        const c=document.createElement('canvas');c.width=720;c.height=540;
        const a=c.getContext('2d');
        for(let y=0;y<9;y++)for(let x=0;x<12;x++){
          a.fillStyle=(x+y)%2?'#928667':'#b2b99e';a.fillRect(60*x,60*y,60,60);
        }
        a.fillStyle='#fff';a.font='bold 32px sans-serif';a.fillText('对照测试卡',440,290);
        return c.toDataURL('image/png').split(',')[1]
    }"""))
    for field in (True,False):
        if not field:
            p.evaluate('campus.arrive(7,true)')
            rest()
        if mobile:
            p.set_viewport_size({'width':320,'height':660})
            p.wait_for_timeout(230)
            assert p.evaluate('viewStrip.scrollWidth<=viewStrip.clientWidth+1')
        start=p.evaluate('[campus.map.shot.take,campus.p.snapshot(),campus.season]')
        click('#referenceOpen')
        p.wait_for_function('referenceDialog.open && referenceModel.width>150')
        assert p.evaluate("""()=>{
          const ctx=referenceModel.getContext('2d'),w=referenceModel.width,h=referenceModel.height;
          const v=ctx.getImageData(0,0,w,h).data;
          const levels=new Set();
          for(let i=0;i<v.length;i+=100)levels.add(v[i+1]);return levels.size>25;
        }""")
        ratio=p.evaluate('referencePlate.clientWidth/referencePlate.clientHeight')
        dims=p.evaluate('[referenceDialog.open,referenceDialog.className,referencePlate.clientWidth,referencePlate.clientHeight,referenceModel.width,referenceModel.height,campus.map.shot?.take]')
        print('Plate and canvas',dims,flush=True)
        if abs(ratio-(4/3 if field else 16/9))>=.014:
            take('frame-error')
            raise AssertionError((start,ratio,dims))
        assert abs(ratio-dims[4]/dims[5])<.017,dims
        p.locator('#referenceFile').set_input_files(dict(name='rejected.txt',mimeType='text/plain',buffer=b'Test'))
        assert p.locator('#referenceRule').is_hidden() and 'JPG' in p.locator('#referenceStatus').inner_text()
        p.locator('#referenceFile').set_input_files(dict(name='card.png',mimeType='image/png',buffer=card))
        p.wait_for_function('!referenceRule.hidden&&referencePhoto.naturalWidth===720')
        ref=p.evaluate('referencePhoto.src')
        assert ref.startswith('blob:')
        fit();take('field' if field else 'movie')
        r=p.locator('#referenceRule').bounding_box()
        x,y=r['x']+r['width']*.73,r['y']+.65*r['height']
        (p.touchscreen.tap if mobile else p.mouse.click)(x,y)
        assert abs(float(p.locator('#referenceRule').get_attribute('aria-valuenow'))-73)<=1
        click('#referenceBlend')
        p.locator('#referenceRule').press('Home')
        assert p.evaluate('referencePhoto.style.opacity==="1"')
        p.locator('#referenceRule').press('End')
        assert p.evaluate('referencePhoto.style.opacity==="0"')
        p.locator('#referenceRule').press('ArrowLeft')
        assert p.locator('#referenceRule').get_attribute('aria-valuenow')=='99'
        if mobile:
            p.set_viewport_size(dict(width=740,height=360))
            p.wait_for_timeout(240);fit()
            if field:take('landscape')
        if mobile:click('#referenceDialog .close')
        else:p.keyboard.press('Escape')
        p.wait_for_function('!referenceDialog.open && !referenceFile.value && !referencePhoto.hasAttribute("src")')
        assert p.evaluate('s=>clearedURLs.has(s)',ref)
        rest()
        end=p.evaluate('[campus.map.shot?.take,campus.p.snapshot(),campus.season]')
        assert start==end,(start,end)
    assert not issues,issues
    print('Local photo comparison verified',size,'GL' if gpu else 'CPU',flush=True)
    ctx.close()

with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),
                         args=['--disable-dev-shm-usage','--no-sandbox','--enable-unsafe-swiftshader' if gpu else '--disable-webgl'])
    try:
        if 'mobile' not in sys.argv:check(b,False)
        if 'desktop' not in sys.argv:check(b,True)
    finally:b.close()
