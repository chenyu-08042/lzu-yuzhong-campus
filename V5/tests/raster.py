"""Check all 56 places, 57 matched views, 35 approaches, and deep links from the single-file build.

python tests/raster.py         # original HTML, in a browser with WebGL disabled
python tests/raster.py gpu     # force SwiftShader through the WebGL2 path in a test-only copy
python tests/raster.py links   # exercise the launcher fragments independently
"""
from pathlib import Path
import os,sys,json,statistics,io,base64
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
DOC=(ROOT/'榆中漫游.html').read_text()
GPU='gpu' in sys.argv
QUICK='quick' in sys.argv
OUT=ROOT/'work'/('gl-sweep' if GPU else 'cpu-sweep')
OUT.mkdir(exist_ok=True,parents=True)

CHECK=r"""async ([type,i,j,moving,save])=>{
   const c=campus,p=c.p,r=c.r;
   let a=GUIDE.places[i],label;
   let phase=(i+1)%4;
   if(type==='match'){
     a=GUIDE.views[i];p.place(a);
     p.roll=a.roll*RAD;p.fov=a.fov;phase=a.phase;label=a.take;
   }else if(type==='walk'){
     const paths=GUIDE.places.flatMap(a=>a.walks);
     const item=paths[i],line=item.line;
     let k=Math.floor((line.length-1)*[0,.5,1][j]),[x,y]=line[k];
     const [x0,y0]=line[Math.max(0,k-1)],[x1,y1]=line[Math.min(line.length-1,k+1)];
     const z=p.nav.floor(x,y)+EYE;
     p.place({pose:[x,y,z],target:[x+x1-x0,y+y1-y0,z]});
     p.pitch=-.28;label=item.name;
   }else{
     p.place(a);label=a.name;
   }
   c.phase=phase;
   const v=c.view();
   const t=performance.now();
   await c.draw(v,moving);
   let {staticCalls,staticTris,hidden,plants,billboards,packets,emptyDown,milliseconds}=r.info;
   let elapsed=performance.now()-t,w=r.canvas.width,h=r.canvas.height;
   let url=null,err=0;
   if(r.gl){const gl=r.gl;err=gl.getError();}
   if(save||emptyDown>w*h*.001)url=r.canvas.toDataURL('image/jpeg',.91);
   return {type,i,j,label,moving,staticCalls,staticTris,hidden,plants,billboards,packets,emptyDown,
           elapsed,milliseconds,w,h,url,err,eye:v.eye,phase};
}"""
def open_page(browser,fragment=''):
    page=browser.new_page(viewport={'width':720,'height':405},locale='zh-CN',reduced_motion='reduce')
    page.set_default_timeout(150000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('http*/**',lambda r:(errors.append(r.request.url),r.abort()))
    html=DOC
    if GPU:
        # Chromium SwiftShader is real WebGL2 but selected out on purpose on slower machines.
        before="if(!gpu&&'WebAssembly' in self)"
        assert html.count(before)==1
        html=html.replace(before,'if(false)')
    if fragment:page.evaluate('s=>location.hash=s',fragment)
    page.set_content(html,wait_until='load',timeout=180000)
    page.wait_for_function('campus.ready||campus.failedState')
    assert page.evaluate('campus.ready'),errors
    page.wait_for_function('!campus.r.busy&&!campus.transition&&!campus.dirty&&campus.sharp&&!document.body.classList.contains("travel")')
    device=page.evaluate('campus.r.device')
    assert page.evaluate('!!campus.r.gl')==GPU,device
    print('Renderer',device,'at',fragment,flush=True)
    return page,errors
def links(browser):
    for value in ['season=0','season=1','season=2','season=3','view=099746-07','view=FIELD-10','view=FIELD-32','trail=juyuan,0','trail=winter,129.18','view=???']:
        page,errors=open_page(browser,value)
        phase,season,key,hash=page.evaluate('[campus.phase,campus.season,campus.map.shot?.take||null,location.hash]')
        assert hash=='#'+value,hash
        if 'season' in value:assert phase==season==int(value[-1]) and key is None
        elif '???' in value:assert key is None and phase==0
        elif value.startswith('trail='):
            assert key is None and phase==season==2
            assert page.evaluate('campus.street.active && campus.p.mode==="walk"')
            assert page.locator('#trailList').input_value()==value[6:].split(',')[0]
        else:
            assert key==value[5:]
            if key.startswith('FIELD'):
                assert phase==season==2 and page.evaluate('campus.p.mode==="walk"')
                page.locator('#viewExit').click()
                assert page.evaluate('campus.p.mode==="walk"&&!campus.map.shot')
        page.close()
        assert not errors,errors
        print('Verified',value,phase,key,flush=True)
def run(browser):
    page,errors=open_page(browser)
    lengths=page.evaluate('''()=>{campus.shooting=true;
      return [GUIDE.places.length,GUIDE.views.length,GUIDE.places.flatMap(a=>a.walks).length]}''')
    assert lengths==[56,57,35],lengths
    important=[5,1,26,16,4,24,25,35,38,39,29,50]
    jobs=[('place',i,0,b) for i in (important if QUICK else range(56)) for b in (False,True)]
    if not QUICK:
        jobs.extend(('match',i,0,False) for i in range(57))
        jobs.extend(('walk',i,j,j==1) for i in range(35) for j in (0,1,2))
    findings=[]
    for n,(tag,i,j,moving) in enumerate(jobs):
        save=not moving or i in important
        p=page.evaluate(CHECK,[tag,i,j,moving,save])
        u=p.pop('url')
        if u:
            path=OUT/('%s-%02d-%d-%d.jpg'%(tag,i,j,int(moving)))
            path.write_bytes(base64.b64decode(u.split(',')[1]))
            with Image.open(path) as im:
                assert im.size==(p['w'],p['h'])
                lo,hi=im.convert('L').getextrema()
                assert hi-lo>14,p
        assert p['err']==0 and p['staticTris']>0,p
        if not GPU:
            assert p['packets']>42000
            p['missingFraction']=p['emptyDown']/(p['w']*p['h'])
        findings.append(p)
        if n%16==0 or p.get('missingFraction',0)>.0005:
            print(n,len(jobs),p['label'],p['staticTris'],'triangles',p.get('emptyDown',0),'uncovered',flush=True)
    page.close()
    assert not errors,errors
    (OUT/'checks.json').write_text(json.dumps(findings,ensure_ascii=False,indent=1))
    if not GPU:
        peak=max(findings,key=lambda p:p['missingFraction'])
        print('Most downward holes',peak)
        assert peak['missingFraction']<.0005,peak
    print('Passed',len(jobs),'real frames, moving median ms under current system load',
        round(statistics.median(x['elapsed'] for x in findings if x['moving']),1),flush=True)

with sync_playwright() as pw:
    flags=['--disable-dev-shm-usage','--no-sandbox','--enable-unsafe-swiftshader' if GPU else '--disable-webgl']
    browser=pw.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),args=flags)
    try:
        (links if 'links' in sys.argv else run)(browser)
    finally:browser.close()
