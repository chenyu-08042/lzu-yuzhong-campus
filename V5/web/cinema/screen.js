// The player and the ordinary offline campus run in one document. Keep the
// canvas at its final size, but suspend its motion and redraws under the film.
const cinemaSession=(()=>{
  'use strict';
  const source=/*CINEMA_DATA*/;
  const screen=$('cinema'),video=$('cinMovie'),panel=$('cinPanel');
  const slider=$('cinTime'),line=$('cinLine'),sub=$('cinCaption'),status=$('cinStatus');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const isCover=()=>screen.classList.contains('cin-cover');
  const timeLabel=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
  const secs=()=>Number.isFinite(video.duration)?video.duration:source.duration;
  const endTime=()=>Math.min(FLIGHT.duration,secs());
  const chapterAt=t=>source.chapters.reduce((ix,ch,i)=>t>=ch[0]?i:ix,0);
  const curtain=b=>{screen.classList.toggle('cin-cover',b);sub.hidden=b||!captions;};
  let fadeTimer,noticeTimer,busy=false,scrubbing=false,wasPlaying=false,returnFocus=null,ready=false;
  let localRate=0,fileNumber=0;
  let fps=source.fps,localURL='',rewind=null,captions=false,frameTime=-1,holdingW=false,pendingResume=false;
  let everVisited=false,canLoad=true,attempt=0,takingFrame=-1;
  const quiet=()=>{
    if(campus.audio.ac)campus.audio.master.gain.setTargetAtTime(0,campus.audio.ac.currentTime,.044);
  };
  const ambient=campus.audio.updateMuted.bind(campus.audio);
  campus.audio.updateMuted=()=>screen.open?quiet():ambient();
  const show=(message,millis=2580)=>{
    clearTimeout(noticeTimer);
    status.hidden=!message;
    status.textContent=message||'';
    if(message&&millis)noticeTimer=setTimeout(()=>status.hidden=true,millis);
  };
  function awake(delay=2750){
    clearTimeout(fadeTimer);
    screen.classList.remove('cin-idle');
    if(screen.open&&!video.paused&&!scrubbing&&panel.hidden&&!isCover()&&!busy&&delay){
      fadeTimer=setTimeout(()=>{
        if(!video.paused&&panel.hidden&&!busy&&!scrubbing)screen.classList.add('cin-idle');
      },delay);
    }
  }
  function progress(t=video.currentTime){
    const duration=endTime(),ix=chapterAt(t),txt=timeLabel(t)+'  /  '+timeLabel(duration);
    if(!scrubbing)slider.value=t;
    slider.setAttribute('aria-valuetext',timeLabel(t)+'，'+source.chapters[ix][1]);
    line.style.setProperty('--pos',Math.min(100,100*t/duration)+'%');
    if($('cinTimes').textContent!==txt)$('cinTimes').textContent=txt;
    const label=source.chapters[ix][1];
    if($('cinSection').textContent!==label)$('cinSection').textContent=label;
    const cue=captions&&source.cues.find(([a,b])=>a<=t&&t<b);
    if(cue&&sub.textContent!==cue[2])sub.textContent=cue[2];
    sub.hidden=!cue||isCover();
  }
  function recordPresentation(now,meta){
    frameTime=meta.mediaTime;
    if(screen.open&&!scrubbing&&!busy&&!isCover()){
      if(!screen.classList.contains('cin-idle')||captions)progress(frameTime);
    }
    video.requestVideoFrameCallback(recordPresentation);
  }
  if(video.requestVideoFrameCallback)video.requestVideoFrameCallback(recordPresentation);
  function sync(){
    const label=video.ended?'重播':video.paused?'播放':'暂停';
    $('cinPlay').innerHTML=icon(video.ended?'replay':video.paused?'play':'stop');
    $('cinPlay').setAttribute('aria-label',label);
    $('cinPlay').title=label+' · 空格';
    $('cinPlay').dataset.state=video.paused?'paused':'playing';
    if(!scrubbing)progress();
    awake();
  }
  function setMute(){
    video.muted=!video.muted;
    $('cinSound').innerHTML=icon(video.muted?'mute':'audio');
    $('cinSound').setAttribute('aria-label',video.muted?'取消静音':'静音');
    $('cinSound').title=(video.muted?'取消静音':'静音')+' · M';
  }
  function setSub(){
    captions=!captions;$('cinSub').setAttribute('aria-pressed',String(captions));
    progress();
    show(captions?'已开启地标字幕':'已关闭地标字幕',1160);
  }
  function setPace(){
    const options=[1,1.25,1.5,.5,.75];
    video.playbackRate=options[(options.indexOf(video.playbackRate)+1)%options.length];
    $('cinSpeed').textContent=video.playbackRate+'×';
  }
  function jump(time){
    if(ready){
      // Chromium truncates currentTime to microseconds, while demuxers round PTS.
      // At e.g. 5233/60 an exact boundary can therefore present the picture before it.
      const t=clamp(time,0,Math.max(0,endTime()-.5/fps));
      const edge=Math.round(t*fps)/fps;
      video.currentTime=edge>0&&Math.abs(t-edge)<.000001 ? edge+.0008 : t;
    }
    progress();awake();
  }
  function step(direction){
    // While a previous seek is decoding, accumulate key presses at its target.
    const stride=60/fps;
    const from=video.seeking?Math.floor(video.currentTime*fps+.0001)*stride:currentIndex();
    video.pause();
    jump((from+direction*stride)/60);
  }
  function play(){
    if(busy||!canLoad)return;
    curtain(false);
    if(video.ended)jump(0);
    const ticket=++attempt;
    video.play().then(()=>{
      if(!screen.open||busy||ticket!==attempt)return;
      show('');awake();
    }).catch(err=>{
      if(!busy&&ticket===attempt&&err.name!=='AbortError'&&!video.error)
        show('浏览器暂停了播放，请点左下角播放键。');
    });
  }
  function toggle(){
    if(video.paused||video.ended)play();
    else{++attempt;video.pause();}
  }
  function details(){
    const h=video.videoHeight||source.height;
    fps=localRate||source.fps;
    const isOurFilm=Number.isFinite(video.duration)&&Math.abs(video.duration-source.duration)<.09&&
      [540,1080,1440].includes(h)&&video.videoWidth===Math.round(h*16/9);
    if(!isOurFilm)return missing('请选取本片配套的完整 MP4，时长或画幅与航线不匹配。');
    canLoad=ready=true;
    $('cinHeroTip').textContent='看片时点「接手飞行」，从当前镜头自由探索。';
    slider.max=endTime();
    $('cinFormat').textContent=h+'p · '+fps+' 帧';
    $('cinStart').disabled=$('cinHeroList').disabled=false;
    for(const t of video.textTracks)t.mode='disabled';
    if(rewind!=null&&rewind>0)jump(rewind);
    rewind=null;
    show('');progress();
  }
  function missing(message){
    ++attempt;ready=canLoad=false;video.pause();curtain(true);
    $('cinStart').disabled=$('cinHeroList').disabled=true;
    $('cinFormat').textContent='MP4';
    if(!panel.hidden)hideList(false);
    $('cinHeroTip').textContent='选择影片时，请打开本片配套的 MP4 文件。';
    show(message||'未能读取影片，请完整解压，或点「选择影片」载入本片 MP4。仍可直接漫游。',0);
  }
  async function chooseFile(){
    const file=$('cinPick').files[0];if(!file)return;
    const ticket=++fileNumber,prior=localURL;
    $('cinPick').value='';
    rewind=video.currentTime||0;
    video.pause();frameTime=-1;ready=canLoad=false;
    let rate=0;
    try{rate=await sampleRateOf(file,source.duration);}catch{}
    if(ticket!==fileNumber)return;
    if(!rate)return missing('所选视频的帧数或格式不匹配，请选本版配套的完整 MP4。');
    localRate=rate;
    localURL=URL.createObjectURL(file);video.src=localURL;
    if(prior)URL.revokeObjectURL(prior);
    show('正在读取本地影片…',0);
  }
  function showList(){
    if(busy||!canLoad)return;
    pendingResume=!video.paused;
    video.pause();awake();
    returnFocus=isCover()?$('cinHeroList'):$('cinList');
    for(const id of ['cinPlayer','cinHero','cinExtras'])$(id).inert=true;
    panel.hidden=false;
    const active=chapterAt(video.currentTime);
    const items=$('cinItems').children;
    for(let i=0;i<items.length;i++)items[i].setAttribute('aria-current',String(i===active));
    const act=source.acts.reduce((j,a,i)=>video.currentTime+.02>=a[0]?i:j,0);
    [...$('cinActs').children].forEach((b,i)=>b.setAttribute('aria-current',String(i===act)));
    items[active].focus({preventScroll:true});items[active].scrollIntoView({block:'nearest'});
  }
  function hideList(restore=true){
    panel.hidden=true;
    for(const id of ['cinPlayer','cinHero','cinExtras'])$(id).inert=false;
    if(restore)returnFocus?.focus({preventScroll:true});
    if(restore&&pendingResume)play();
    pendingResume=false;
  }
  function chooseChapter(i){
    hideList(false);
    screen.focus({preventScroll:true});
    jump(source.chapters[i][0]);
    if(!ready)rewind=source.chapters[i][0];
    play();
  }
  // Each season begins on the approach to a transition. The first full
  // frame of the next season is then reached in the same uncut shot.
  const colors=['#237d54','#b0611a','#386887','#a64261'];
  source.acts.forEach(([start,season,verb,description],i)=>{
    const ix=source.chapters.findIndex(a=>Math.abs(start-a[0])<.05);
    if(ix<0)throw Error('Missing season chapter');
    const btn=document.createElement('button');
    btn.style.setProperty('--act',colors[i]);
    btn.innerHTML='<strong></strong><small></small>';
    btn.querySelector('strong').textContent=season;
    btn.querySelector('small').textContent=verb+' '+timeLabel(source.chapters[ix][0]);
    btn.setAttribute('aria-label',season+' · '+verb+'。'+description);
    btn.title=description;
    btn.onclick=()=>chooseChapter(ix);
    $('cinActs').appendChild(btn);
  });
  source.chapters.forEach(([t,label,src],i)=>{
    if(i){
      const mark=document.createElement('i');mark.style.left=100*t/source.duration+'%';
      const act=source.acts.findIndex(a=>Math.abs(a[0]-t)<.05);
      if(act>0)mark.className='cin-turn';
      line.appendChild(mark);
    }
    const btn=document.createElement('button');
    btn.innerHTML='<img alt="" draggable="false"><span><small></small><b></b></span>';
    btn.querySelector('img').src=src;
    btn.querySelector('small').textContent='0'+(i+1)+'　/　'+timeLabel(t);
    btn.querySelector('b').textContent=label;
    btn.onclick=()=>chooseChapter(i);
    $('cinItems').appendChild(btn);
  });
  function usable(){
    if(campus.failedState){
      show('三维场景未能启动。请启用图形加速后刷新，影片仍可播放。',4500);
      return false;
    }
    return campus.ready;
  }
  // Use the timestamp of the last composited picture, not an extrapolated play
  // clock. A half-rate internal proof uses frames 0, 2, …, 5758 of the master.
  function indexAt(t,hz=fps){
    const stride=60/hz;
    return Math.min(Math.round(endTime()*hz)-1,Math.max(0,Math.round(t*hz)))*stride;
  }
  function currentIndex(){
    const t=video.currentTime;
    if(frameTime>=0&&Math.abs(t-frameTime)<Math.max(.13,2/fps))return indexAt(frameTime);
    return indexAt(Math.floor(t*fps+.0001)/fps);
  }
  async function leave(kind){
    if(!screen.open||busy||!panel.hidden)return;
    if(campus.failedState){usable();return;}
    if(kind==='take'&&(!ready||video.readyState<1)){show('影片正在准备，请稍后再试。');return;}
    const isFilm=kind==='take';
    busy=true;video.pause();++attempt;awake();
    try{
      if(!campus.ready){
        show('正在准备三维校园…',0);
        while(!campus.ready&&!campus.failedState)await frame();
        if(!usable())return;
      }
      show('');
      if(isFilm){
        if(video.seeking){
          const start=performance.now();
          while(video.seeking&&performance.now()-start<2200)await frame();
        }
        await frame();
        takingFrame=currentIndex();
        campus.tour();campus.togglePlay(false);campus.seek(takingFrame/60);
        campus.take();
        campus.weights=seasonWeights(campus.phase);
        campus.labels.time=-1;
        campus.map.mini();
        const result=campus.draw(campus.view(),false);
        if(result?.then)await result;
        campus.sharp=true;
      }
      if(kind==='free'&&!everVisited){
        campus.note('拖动转向，点地面行走。按 C 或点影片图标返回',3000);
      }
      if(isFilm){
        campus.note(campus.r.touch?'接手飞行 · 点步行落地，点影片图标返回':'接手飞行 · V 落地，C 回到影片',3000);
      }
      everVisited=true;
      if(isFilm&&!reduced.matches){
        screen.classList.add('cin-leaving');
        await new Promise(resolve=>setTimeout(resolve,325));
      }
      screen.close();screen.classList.remove('cin-leaving');
      campus.openPanel=null;campus.audio.updateMuted();campus.clock=performance.now();
      campus.input.release();
      if(isFilm&&holdingW)campus.p.keys.add('KeyW');
      campus.dirty=true;campus.lastMap=-1;campus.touch();
      $('view').focus({preventScroll:true});
    }catch(e){show('暂时无法切换到漫游，请重新加载页面。');console.error(e);}
    finally{busy=false;}
  }
  function enter(){
    if(busy||screen.open||campus.openPanel||campus.shooting)return;
    holdingW=false;
    campus.input?.release();campus.input?.unlock();
    if(document.body.classList.contains('clean'))campus.showHud(true);
    quiet();screen.showModal();campus.openPanel=screen;
    $('cinBack').hidden=!everVisited;
    $('cinFree').innerHTML=icon('walk')+(everVisited?'回到漫游':'直接漫游');
    $('cinFree').title=everVisited?'回到刚才的漫游位置 · C':'从至公楼东草坪出发 · C';
    progress();sync();
    if(!isCover())screen.focus({preventScroll:true});
  }
  const movie=document.createElement('button');
  movie.id='movieToggle';movie.className='glass circle';movie.title='回到影片 · C';
  movie.setAttribute('aria-label','回到影片');movie.innerHTML=icon('film');movie.onclick=enter;
  $('utilities').prepend(movie);
  const buttons={
    cinStart:()=>{screen.focus({preventScroll:true});play();},
    cinPlay:toggle,cinSound:setMute,cinSpeed:setPace,cinSub:setSub,
    cinFile:()=>$('cinPick').click(),cinFull:()=>campus.fullscreen(),
    cinList:showList,cinHeroList:showList,cinClose:()=>hideList(),
    cinBack:()=>leave('back'),cinFly:()=>leave('take'),cinFree:()=>leave('free'),
    cinHome:()=>{video.pause();curtain(true);$('cinStart').focus({preventScroll:true});}
  };
  for(const [id,fn] of Object.entries(buttons))$(id).onclick=()=>{if(!busy)fn();};
  $('cinPick').onchange=chooseFile;
  $('cinFull').hidden=!document.fullscreenEnabled;
  document.addEventListener('fullscreenchange',()=>{
    $('cinFull').innerHTML=icon(document.fullscreenElement?'shrink':'expand');
    $('cinFull').setAttribute('aria-label',document.fullscreenElement?'退出全屏':'全屏');
  });
  panel.onclick=e=>{if(e.target===panel)hideList();};
  screen.addEventListener('cancel',e=>{e.preventDefault();if(!panel.hidden)hideList();else if(!isCover()){video.pause();curtain(true);}});
  screen.addEventListener('focusin',()=>awake());
  screen.addEventListener('pointermove',e=>{if(e.pointerType==='mouse')awake();});
  screen.addEventListener('pointerleave',()=>{if(!video.paused)awake(960);});
  video.addEventListener('click',e=>{
    if(screen.classList.contains('cin-idle')||e.pointerType==='touch'&&!video.paused)awake();
    else toggle();
  });
  slider.onpointerdown=()=>{scrubbing=true;wasPlaying=!video.paused;video.pause();awake();};
  slider.oninput=()=>{jump(+slider.value);progress(+slider.value);};
  slider.onpointermove=e=>{
    if(e.pointerType!=='mouse')return;
    const r=slider.getBoundingClientRect(),x=clamp(e.clientX-r.left,0,r.width),t=endTime()*x/r.width;
    const hint=$('cinPreview');
    hint.hidden=false;
    hint.textContent=timeLabel(t)+'　'+source.chapters[chapterAt(t)][1];
    const margin=Math.min(r.width/2,hint.offsetWidth/2);
    hint.style.left=clamp(x,margin,r.width-margin)+'px';
  };
  slider.onpointerleave=()=>$('cinPreview').hidden=true;
  function releaseSlider(){
    if(!scrubbing)return;scrubbing=false;progress();
    if(wasPlaying&&!document.hidden)play();
    wasPlaying=false;
  }
  window.addEventListener('pointerup',releaseSlider,true);
  window.addEventListener('pointercancel',releaseSlider,true);
  window.addEventListener('blur',()=>{holdingW=false;scrubbing=false;});
  window.addEventListener('keyup',e=>{if(e.code==='KeyW')holdingW=false;},true);
  window.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return;
    const k=e.code;
    if(!screen.open){
      if(k==='KeyC'&&!e.shiftKey&&!e.repeat&&!campus.blocked()){
        e.preventDefault();e.stopImmediatePropagation();enter();
      }
      return;
    }
    e.stopImmediatePropagation();
    if(busy){e.preventDefault();return;}
    if(!panel.hidden){
      if(k==='Escape'||k==='KeyJ'){e.preventDefault();hideList();}
      return;
    }
    if(k==='Tab'){awake();return;}
    if(k==='Space'&&e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible'))return;
    if(k==='KeyC'){if(!e.repeat)leave('free');e.preventDefault();return;}
    if(k==='KeyJ'){if(!e.repeat)showList();e.preventDefault();return;}
    if(k==='KeyF'&&document.fullscreenEnabled){if(!e.repeat)campus.fullscreen();e.preventDefault();return;}
    if(isCover()){
      if(k==='Space'){e.preventDefault();if(!e.repeat)play();}
      return;
    }
    if(k==='KeyW'){holdingW=true;if(!e.repeat)leave('take');e.preventDefault();return;}
    const actions={
      Space:toggle,KeyK:toggle,KeyS:setSub,KeyM:setMute,Escape:buttons.cinHome,
      ArrowLeft:()=>jump(video.currentTime-5),ArrowRight:()=>jump(video.currentTime+5),
      Comma:()=>step(-1),
      Period:()=>step(1),
      Home:()=>jump(0),End:()=>jump(endTime())
    };
    if(actions[k]){
      e.preventDefault();
      if(e.repeat&&!['ArrowLeft','ArrowRight','Comma','Period'].includes(k))return;
      actions[k]();awake();
    }
  },true);
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden){holdingW=false;if(screen.open)video.pause();}
    if(screen.open)quiet();
  });
  for(const key of ['play','pause','ended'])video.addEventListener(key,sync);
  video.addEventListener('timeupdate',()=>{if(!scrubbing&&!busy&&screen.open)progress();});
  video.addEventListener('seeking',()=>frameTime=-1);
  video.addEventListener('seeked',()=>{if(!scrubbing)progress();});
  video.addEventListener('loadedmetadata',details);
  video.addEventListener('error',()=>missing());
  slider.max=source.duration;
  $('cinLength').textContent=timeLabel(source.duration);
  $('cinFormat').textContent=source.height+'p · '+source.fps+' 帧';
  // The same HTML and MP4 can be downloaded individually or restored in the full archive.
  const shelf='02 校景画册与导览/';
  const nextToGallery=location.pathname.endsWith(encodeURI('/'+shelf+'影片漫游.html'));
  video.src=nextToGallery?'../'+source.file.split('/').pop():source.file;
  enter();
  return {get frame(){return takingFrame;},get fps(){return fps;},get ready(){return ready;},
          get screen(){return screen.open;},get displayedTime(){return frameTime;},indexAt};
})();
