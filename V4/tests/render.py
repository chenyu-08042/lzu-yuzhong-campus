"""Render selected V4 film camera checks in the offline web engine for visual parity QA."""
import base64, json, os, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
work=root/'work';src=root/'web'
def offline():
    js='\n'.join((src/f'{p}.js').read_text() for p in ['loader','shaders','engine','software'])
    data={x.name:base64.b64encode(x.read_bytes()).decode() for x in sorted((work/'pack').iterdir()) if x.is_file() and x.suffix in ('.pack','.jpg')}
    profiling=os.getenv('PROFILE')
    data['fast.wasm']=base64.b64encode((work/('profile.wasm' if profiling else 'fast.wasm')).read_bytes()).decode()
    if profiling:js=js.replace("await bytesOf('fast.wasm'))","await bytesOf('fast.wasm'),{env:{now:()=>performance.now()}})").replace("this.info={staticCalls:calls","this.info={dur:[...new Int32Array(c.memory.buffer,c.stats()+28,3)],staticCalls:calls")
    return ('<!doctype html><html><meta charset="utf-8"><style>body{margin:0}canvas{width:100vw;height:100vh;display:block}</style>'
        '<canvas id="view"></canvas><script>const INLINE='+json.dumps(data)+';\n'+js+"""
        window.TEST=async function(){
          const r=window.rend=window.thread?await startSoftware(document.getElementById('view')):window.cpu?await software(document.getElementById('view')):new Viewport(document.getElementById('view'));
          let t=performance.now();
          await Promise.all([r.images(),r.buildings(),r.grove(),unpack('walk').then(p=>window.walker=new WalkLayer(p))]);
          return {time:performance.now()-t,device:r.device,loadError:r.gl?.getError()||0};
        };
        window.DRAW=async function([x,y,z,ax,ay,az,fov,roll,season,t],q){
          const r=window.rend,nav=window.walker,canvas=r.canvas,gl=r.gl;
          if(q)r.setQuality(q);
          if(!z)z=nav.floor(x,y)+1.69;
          const view=camera([x,y,z],Math.atan2(y-ay,x-ax),Math.atan2(az-z,len(y-ay,x-ax)),roll*RAD,fov,innerWidth/innerHeight);
          const start=performance.now();
          r.resize(view.aspect,!!window.walking,false);await r.render(view,t,season);
          const js=performance.now()-start;
          if(window.bench)return [js,r.info];
          const snapshot=canvas.toDataURL('image/jpeg',.94);
          return [Object.assign({js,total:performance.now()-start,error:gl?.getError()||0,floor:nav.floor(x,y),rad:nav.radius(x,y)},r.info),snapshot];
        };
        </script></html>""")
def test(inputs):
    file=work/'testview.html';file.write_text(offline(),encoding='utf8')
    checks={}
    for ff in [root/'film'/'checks.txt',root/'film'/'testangles.txt',root/'film'/'angles.txt',work/'views.txt']:
        if not ff.exists():continue
        for line in ff.read_text().splitlines():
            if not line:continue
            path,*row=line.split()
            checks[Path(path).stem]=list(map(float,row))
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv('BROWSER','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--disable-background-timer-throttling'])
        width=int(os.getenv('VWIDTH',1260))
        page=browser.new_page(viewport={'width':width,'height':round(width*.5625)})
        page.on('console',lambda m:print('console',m.text[:300],flush=True))
        page.on('pageerror',lambda e:print('pageerror',e,flush=True))
        page.set_content(file.read_text(encoding="utf8"),wait_until='load',timeout=60000)
        page.evaluate('args=>{Object.assign(window,args)}',dict(thread=bool(os.getenv('THREAD')),cpu=bool(os.getenv('CPU')),walking=bool(os.getenv('MOVING'))))
        print(page.evaluate('TEST()'),flush=True)
        if os.getenv('SPEED'):
            for code in inputs:
                print(code,page.evaluate('''async arr=>{
                  window.bench=true;window.walking=true;
                  const results=[],stats=[[],[],[]];let info;
                  for(let step=0;step<24;step++){
                    arr[0]-=.08;arr[4]-=.24;
                    const [dur,data]=await DRAW(arr);
                    results.push(Math.round(dur*10)/10);info=data;if(data.dur)stats.forEach((k,l)=>k.push(data.dur[l]/100));
                  }
                  const list=results.slice(3).sort((a,b)=>a-b);
                  return {profile:stats.map(k=>k.sort((a,b)=>a-b)[11]),first:results.slice(0,3),ms:[list[0],list[10],list[19]],...info};
                }''',checks[code]),flush=True)
            browser.close();return
        for code in inputs:
            data,img=page.evaluate('([arr,q])=>DRAW(arr,q)',[checks[code],os.getenv('QUALITY','')])
            print(code,{k:round(v,3) if isinstance(v,float) else v for k,v in data.items()},flush=True)
            (work/(('cpu-' if os.getenv('CPU') or os.getenv('THREAD') else 'web-')+code+'.jpg')).write_bytes(base64.b64decode(img.split(',')[-1]))
            assert not data['error']
        browser.close()
if __name__=='__main__':test(sys.argv[1:] or ['52','44','45','49'])
