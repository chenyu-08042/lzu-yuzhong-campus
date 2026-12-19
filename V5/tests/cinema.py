"""Test playback, local media loading, and two-way handoff with actual decoded frames in Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys,math,json,io
from PIL import Image,ImageChops,ImageStat
root=Path(__file__).resolve().parents[1]
mode=next((x for x in ('draft','proof') if x in sys.argv),'final')
fps=60 if mode=='final' else 30
if mode=='final':
    file=root/'影片漫游.html'
    media=next((root/'assets').glob('*1080p60.mp4'))
elif mode=='proof':
    file=root/'previews/试映漫游.html'
    media=root/'previews/四季航线-样片.mp4'
else:
    file=root/'work/cinema-draft/影片漫游.html'
    media=root/'previews/夏入秋-40秒.mp4'
out=root/'work'/('cinema-test-'+mode);out.mkdir(exist_ok=True)
def test(browser,mobile=False):
    dims=(393,852) if mobile else (1440,840)
    ctx=browser.new_context(viewport=dict(zip(('width','height'),dims)),offline=True,device_scale_factor=1,
        has_touch=mobile,is_mobile=mobile,locale='zh-CN')
    prefix='phone-' if mobile else 'desk-'
    p=ctx.new_page();p.set_default_timeout(93000)
    trace=[];urls=[]
    p.on('pageerror',lambda e:(trace.append(str(e)),print('JS',e,flush=True)))
    p.on('request',lambda r:urls.append(r.url) if r.url.startswith(('http:','https:')) else None)
    p.on('console',lambda m:print('Chromium',m.text[:185],flush=True) if m.type=='error' else None)
    value=p.evaluate
    def shot(name):
        p.screenshot(path=out/(prefix+name+'.jpg'),quality=92)
    def wait(cond):
        p.wait_for_function(cond)
    def tap(s):
        item=p.locator(s)
        (item.tap if mobile else item.click)()
    def describe():
        return value("""()=>[campus.ready,campus.failedState,cinemaSession.ready,cinemaSession.screen,
           $('cinMovie').readyState,$('cinMovie').currentTime,$('cinMovie').videoHeight,$('cinStatus').innerText]""")
    if 'file' in sys.argv:
        p.goto(file.as_uri(),wait_until='domcontentloaded',timeout=72000)
    else:
        # For machines where the managed browser disables file navigation,
        # load the same HTML bytes, exercise the missing-file fallback, and
        # choose the actual MP4 using the page's local file input.
        p.set_content(file.read_text(),wait_until='domcontentloaded',timeout=72000)
        wait('typeof cinemaSession!=="undefined"&&$("cinMovie").error')
        assert value('$("cinStart").disabled&&!$("cinFree").disabled&&!$("cinStatus").hidden')
        p.locator('#cinPick').set_input_files(media)
        wait('cinemaSession.ready')
    wait('typeof cinemaSession!=="undefined"&&(cinemaSession.ready||$("cinMovie").error)')
    shot('cover')
    print('open',describe(),flush=True)
    wait('campus.ready||campus.failedState')
    assert value('campus.ready&&cinemaSession.ready&&cinemaSession.screen&&campus.blocked()'),describe()
    assert p.locator('#cinItems button').count()==(4 if mode=='draft' else 9)
    assert value('FLIGHT.hz===60&&FLIGHT.poses.length===5760')
    assert value('Array.from({length:Math.round($("cinMovie").duration*30)},(_,i)=>cinemaSession.indexAt(i/30,30)===2*i).every(Boolean)')
    assert value('cinemaSession.fps')==fps
    if mode!='draft':
        assert value('FLIGHT.poses.every((q,i)=>cinemaSession.indexAt(i/60,60)===i)')
    tap('#cinHeroList')
    assert p.locator('#cinActs button').count()==(2 if mode=='draft' else 4)
    shot('chapters')
    tap('#cinClose');tap('#cinStart')
    wait('$("cinMovie").currentTime>.32&&!$("cinMovie").paused')
    tap('#cinPlay')
    wait('$("cinMovie").paused')
    tap('#cinSound');tap('#cinSub');tap('#cinSpeed')
    assert value('$("cinMovie").muted&&$("cinMovie").playbackRate===1.25&&$("cinSub").getAttribute("aria-pressed")==="true"')
    loc=21.4 if mode=='draft' else 65.6 if mobile else 85.2
    p.locator('#cinTime').fill(str(loc))
    wait('!$("cinMovie").seeking&&$("cinMovie").readyState>=2&&!$("cinCaption").hidden')
    wait('cinemaSession.displayedTime>=0')
    p.wait_for_timeout(380)
    assert abs(value('cinemaSession.displayedTime')-loc)<.001
    shot('playing')
    print('stop',describe(),value('cinemaSession.displayedTime'),flush=True)
    if not mobile:
        def presented(t):
            wait('!$("cinMovie").seeking&&cinemaSession.displayedTime>=0')
            at=value('cinemaSession.displayedTime')
            assert abs(at-t)<.001,(t,at)
        for direction,delta in [('Period',1),('Period',2),('Period',3),('Comma',2),('Comma',1),('Comma',0)]:
            p.keyboard.press(direction)
            presented(loc+delta/fps)
        for direction,delta in [('Period',4),('Comma',0)]:
            for _ in range(4):p.keyboard.press(direction)
            presented(loc+delta/fps)
        p.keyboard.press('End')
        presented((round(value('$("cinMovie").duration')*fps)-1)/fps)
        p.keyboard.press('Home')
        presented(0)
        p.locator('#cinTime').fill(str(loc))
        presented(loc)
        print('Single and rapid frame steps and endpoints match actual pictures at',fps,'fps.',flush=True)
    was=value('$("cinMovie").currentTime')
    assert abs(was-loc)<.002,(loc,was)
    if mobile:
        p.set_viewport_size({'width':852,'height':393})
        shot('wide')
    def picture():
        width,height=p.viewport_size.values()
        box={'x':int(.15*width),'y':int(.31*height),'width':int(.7*width),'height':int(.36*height)}
        return Image.open(io.BytesIO(p.screenshot(clip=box))).convert('RGB')
    reference=picture()
    assert ImageStat.Stat(reference.convert('L')).stddev[0]>12
    # Record the first draw behind the paused film, before roll and FOV start to settle.
    value("""()=>{
      const draw=campus.draw.bind(campus);
      campus.draw=(...a)=>{
        if(!window.firstPose&&campus.p.mode==='fly'){
          const q=campus.p;
          window.firstPose=[q.x,q.y,q.z,q.yaw/RAD,q.pitch/RAD,q.roll/RAD,q.fov,campus.phase];
        }
        return draw(...a);
      };
    }""")
    if mobile:tap('#cinFly')
    else:p.keyboard.press('w')
    wait('!cinemaSession.screen&&campus.p.mode==="fly"&&!campus.openPanel')
    wait('!campus.leveling&&!campus.transition&&!campus.r.busy&&campus.sharp')
    frame=value('cinemaSession.frame')
    error=value('Math.max(...window.firstPose.map((x,i)=>Math.abs(x-FLIGHT.poses[cinemaSession.frame][i])))')
    print('take',frame,'pose delta',error,flush=True)
    assert frame==round(loc*60) and error<1e-5
    shot('free')
    if mobile:tap('#walk')
    else:p.keyboard.press('v')
    wait('campus.p.mode==="walk"&&!campus.r.busy&&campus.sharp')
    if not mobile:
        p.keyboard.press('Shift+c')
        wait('campus.openPanel===$("mapDialog")&&!cinemaSession.screen')
        p.keyboard.press('Escape')
        wait('!campus.openPanel')
    snapshot=value('campus.p.snapshot()')
    if mobile:tap('#movieToggle')
    else:p.keyboard.press('c')
    wait('cinemaSession.screen&&$("cinMovie").paused')
    assert abs(value('$("cinMovie").currentTime')-was)<.034
    # Check what a visitor actually sees, even after a paused video was hidden.
    for check in range(6):
        now=picture()
        assert ImageStat.Stat(now.convert('L')).mean[0]>14,'blank frame on return'
        delta=max(ImageStat.Stat(ImageChops.difference(reference,now)).mean)
        print('return',check,'mean RGB delta',delta,flush=True)
        if delta<2:break
        p.wait_for_timeout(120)
    shot('return')
    assert delta<2,delta
    tap('#cinBack')
    wait('!cinemaSession.screen')
    assert value('campus.p.snapshot()')==snapshot
    tap('#movieToggle');tap('#cinList')
    index=1 if mode=='draft' else 8 if mobile else 5
    if mobile and mode!='draft':tap('#cinActs button:last-child')
    else:tap('#cinItems button:nth-child('+str(index+1)+')')
    begin=[entry[0] for entry in json.loads((root/'film/story.json').read_text())['chapters']][index]
    wait(f'!$("cinMovie").paused&&$("cinMovie").currentTime>{begin+.05}&&!$("cinMovie").seeking')
    tap('#cinPlay')
    actual=value('$("cinMovie").currentTime')
    assert begin<=actual<begin+6,actual
    if mobile:p.set_viewport_size({'width':393,'height':852})
    tap('#cinHome')
    tap('#cinFree')
    wait('!cinemaSession.screen')
    assert value('campus.p.mode')=='walk'
    print(prefix,'chapter',actual,'local media requests',urls,'errors',trace,flush=True)
    assert not trace and not urls
    ctx.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('BROWSER','/usr/bin/chromium'),headless=True,
        args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--renderer-process-limit=2'])
    if 'phone' not in sys.argv:test(browser)
    if 'desk' not in sys.argv:test(browser,True)
    browser.close()
print('Cinema handoff checks passed.',flush=True)
