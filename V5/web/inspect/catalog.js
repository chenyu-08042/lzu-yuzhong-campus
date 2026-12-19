const viewer=(()=>{
  const $=q=>document.getElementById(q),el=k=>document.createElement(k);
  const press=(key,value)=>$(key).setAttribute('aria-pressed',String(value));
  const toggleDrawer=matchMedia('(max-width:800px), (max-height:500px)');
  const seasons='夏秋冬春',entries=RESOURCE.base,trees=RESOURCE.flora;
  const icon=n=>'<svg class="ico" aria-hidden="true"><use href="#i-'+n+'"/></svg>';
  const clean=q=>q.replace(/[\\/:*?"<>|]/g,' ').trim();
  const number=x=>x.toLocaleString('en-US');
  const pad=x=>String(x).padStart(2,'0');
  const round=x=>Number(x.toFixed(3));
  const fixedSections=[[1,'校门、群雕与主轴'],[7,'教学与公共空间'],[19,'食堂与连桥'],[23,'交通与体育'],[32,'宿舍与住宅'],[37,'地形、场地与园林']];
  const plantSections=[[1,'乔木'],[9,'绿篱与灌木'],[12,'花带、落叶与草坪']];
  let studio=null,loadError=false,plants=false,record=entries.find(q=>q.id===2);
  let season=1,ordinal=0,active=null,version=0,loading=false,toastTimer;
  const cache=new Map();
  const announce=m=>{$('alert').hidden=!m;$('alert').textContent=m;};
  const show=message=>{
    clearTimeout(toastTimer);$('toast').hidden=false;$('toast').textContent=message;
    toastTimer=setTimeout(()=>$('toast').hidden=true,2440);
  };
  function meter(meters){
    const target=meters*76;
    const unit=10**Math.floor(Math.log10(Math.max(.000001,target)));
    const length=([1,2,5].filter(n=>n*unit<=target).pop()||1)*unit;
    const text=length<.5?round(length*100)+' cm':round(length)+' m';
    $('scale').firstElementChild.textContent='约 '+text;
    $('scale').lastElementChild.style.width=Math.round(length/meters)+'px';
    $('ratio').textContent=Number(studio.zoom.toFixed(2))+'×';
  }
  function stop(){
    if(studio){studio.spin=false;press('turn',false);}
  }
  try{
    studio=new Studio($('model'));
    studio.onDraw=meter;studio.onmessage=announce;studio.onPause=stop;
  }catch(e){
    console.warn(e);
    announce('三维预览需要 WebGL 2。仍可选择和导出模型。');
    for(const q of document.querySelectorAll('.tools button,#zoom button'))q.disabled=true;
    $('scale').hidden=$('zoom').hidden=true;
  }
  function drawer(open){
    const next=!!open&&toggleDrawer.matches;
    document.body.classList.toggle('open',next);$('curtain').hidden=!next;
    $('stage').inert=next;
    $('drawer').setAttribute('aria-expanded',String(next));
    $('drawer').innerHTML=icon(next?'close':'library');
    $('drawer').setAttribute('aria-label',next?'收起目录':'打开目录');
    if(next)$('records').querySelector('[aria-current=true]')?.scrollIntoView({block:'nearest'});
  }
  toggleDrawer.addEventListener('change',()=>drawer(false));
  $('drawer').onclick=()=>drawer(!document.body.classList.contains('open'));
  $('curtain').onclick=()=>drawer(false);
  function list(){
    const filter=$('find').value.trim().toLowerCase().replace('翠英','萃英').replace('后山','萃英山');
    const tab=plants?trees:entries;
    const holder=$('records');
    const previous=holder.scrollTop;holder.replaceChildren();
    let shown=0,last='';
    tab.forEach((q,j)=>{
      const id=plants?j+1:q.id;
      const tokens=[q.name,pad(id),...(q.parts?.map(x=>x.name)||[])];
      if(!plants&&id===4)tokens.push('图书馆');
      if(!tokens.join(' ').toLowerCase().includes(filter))return;
      const category=(plants?plantSections:fixedSections).filter(([n])=>n<=id).at(-1)[1];
      if(category!==last){
        const h=el('h3');h.textContent=category;holder.appendChild(h);last=category;
      }
      const b=el('button');b.dataset.id=id;
      b.setAttribute('aria-current',String(q===record));
      const detail=el(plants?'i':'small');
      if(plants)detail.style.background=q.swatch[season];else detail.textContent=pad(id);
      const label=el('span');label.textContent=q.name;
      b.append(detail,label);b.insertAdjacentHTML('beforeend',icon('right'));
      b.onclick=()=>{
        record=q;ordinal=0;list();drawer(false);refresh(false);
      };
      holder.appendChild(b);shown++;
    });
    if(!shown){const p=el('p');p.textContent='没有匹配的名称，试试其他关键词。';holder.appendChild(p);}
    holder.scrollTop=previous;
    $('count').textContent=(filter?'找到 '+shown+' 项':(plants?trees.length+' 类 · '+RESOURCE.counts[1]+' 个样本':
      entries.length+' 组 · '+RESOURCE.counts[0]+' 个部件'));
  }
  function tab(wantPlants){
    if(plants===wantPlants)return;
    plants=wantPlants;$('find').value='';ordinal=0;
    press('fixed',!plants);press('plants',plants);
    record=plants?trees.find(q=>q.name==='银杏'):entries.find(q=>q.id===2);
    list();$('records').scrollTop=0;refresh(false);
  }
  $('find').addEventListener('input',list);
  $('find').addEventListener('keydown',e=>{
    if(e.key==='Enter')$('records').querySelector('button')?.click();
  });
  $('fixed').onclick=()=>tab(false);$('plants').onclick=()=>tab(true);
  function option(key,label){
    const o=el('option');o.value=key;o.textContent=label;$('part').appendChild(o);
  }
  function controls(){
    $('section').textContent=plants?'四季植物':'场地与地标';
    $('title').textContent=record.name;
    $('index').textContent=pad(plants?trees.indexOf(record)+1:record.id)+' / '+(plants?trees.length:entries.length);
    $('part').replaceChildren();
    $('seasons').hidden=!plants;
    $('together').hidden=plants||ordinal===0;
    if(plants){
      if(!record.types[season].length)season=record.types.findIndex(p=>p.length);
      const items=record.types[season];
      for(const b of $('seasons').children){
        b.disabled=!record.types[+b.dataset.season].length;
        b.setAttribute('aria-pressed',String(+b.dataset.season===season));
      }
      items.forEach((n,i)=>option(i,'样本 '+pad(i+1)));
      ordinal=Interval(ordinal,0,items.length-1);
      $('picker').hidden=items.length===1;
      $('part').value=ordinal;
    }else{
      option(-1,'全部部件 · '+record.parts.length);
      for(const q of record.parts)option(q.idx,q.name.startsWith('群雕人物')?q.name:pad(q.idx+1)+' · '+q.name);
      $('picker').hidden=record.parts.length<2;
      $('part').value=String(ordinal===0?-1:ordinal-1);
    }
  }
  function preserveTree(item){
    const draws=record.types.map(u=>u.find(t=>t.proto===record.types[season][ordinal].proto)||u[ordinal]).filter(Boolean);
    const b=PartModel.union(draws);
    const position=array=>array.map((v,i)=>v+item.translation[i]);
    return PartModel.extent(position(b.lo),position(b.hi));
  }
  async function openPack(key){
    if(cache.has(key)){
      const saved=cache.get(key);cache.delete(key);cache.set(key,saved);return saved;
    }
    const def=RESOURCE.packs[key];
    if(typeof DecompressionStream==='undefined')throw Error('浏览器不支持本地解压。请使用新版浏览器或直接打开组件包。');
    const b64=$('file-'+key).textContent;
    let zipped;
    if(Uint8Array.fromBase64)zipped=Uint8Array.fromBase64(b64);
    else{
      const text=atob(b64);zipped=new Uint8Array(text.length);
      for(let i=0;i<text.length;i++)zipped[i]=text.charCodeAt(i);
    }
    const read=new Blob([zipped]).stream().pipeThrough(new DecompressionStream('gzip'));
    const bytes=await new Response(read).arrayBuffer();
    if(bytes.byteLength!==def.length)throw Error('内嵌文件长度不符');
    if(self.crypto?.subtle){
      const d=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
      if([...d].map(v=>v.toString(16).padStart(2,'0')).join('')!==def.hash)throw Error('文件校验没有通过');
    }
    const model=PartModel.parse(bytes),pictures=[];
    if(studio)for(const im of model.doc.images||[]){
      const blob=new Blob([model.slice(im.bufferView)],{type:im.mimeType});
      if(self.createImageBitmap)pictures.push(await createImageBitmap(blob,{colorSpaceConversion:'none'}));
      else{
        const bitmap=new Image(),url=URL.createObjectURL(blob);
        try{bitmap.src=url;await bitmap.decode();pictures.push(bitmap);}finally{URL.revokeObjectURL(url);}
      }
    }
    const value={model,pictures,key};
    cache.set(key,value);
    while(cache.size>3){
      const first=cache.keys().next().value,old=cache.get(first);
      cache.delete(first);for(const pic of old.pictures)pic.close?.();
    }
    return value;
  }
  function switchTools(loaded){
    for(const key of ['info','download','snapshot'])$(key).disabled=!loaded||(key==='snapshot'&&!studio);
  }
  function frameObject(pack,index,retain){
    const {use,model,bounds}=active;
    const available=plants?[]:record.lenses.filter(view=>{
      if(index<0)return !view.isolated;
      if(view.id!==use[0].node.extras.component)return false;
      return view.hi.some((v,k)=>v-view.lo[k]<.91*bounds.size[k]);
    });
    const pick=$('focusView');
    pick.replaceChildren();$('focusPicker').hidden=!available.length;
    for(let j=0;j<available.length;j++)pick.add(new Option(available[j].label,j));
    pick.add(new Option(index<0?'全组视角':'完整部件',-1));
    const start=plants?[26,record.name.includes('花带')||record.name.includes('落叶')?35:11]:
      (record.id===2&&index>0?[110,9]:record.angle);
    function focus(){
      stop();
      const detail=available[+pick.value];
      const target=plants?preserveTree(use[0]):detail?PartModel.extent(detail.lo,detail.hi):null;
      studio.noFloor=!plants&&record.id===31&&!!detail;
      studio.markers=!plants&&[41,42].includes(record.id)&&!detail&&Math.max(...bounds.size)>240;
      studio.set(model,pack.pictures,use,detail?detail.angle:start,retain,target);
      // The three tall flagpoles would leave the actual bronze figures tiny.
      // Start on the group, and let Reset show the full flagpoles as well.
      if(!plants&&record.id===2&&index<0)studio.focusGroup=true;
    }
    pick.onchange=focus;
    focus();
  }
  async function refresh(retain){
    const tag=++version;
    stop();controls();loading=true;switchTools(false);
    const key=plants?RESOURCE.nurseries[season]:record.key;
    const index=plants?record.types[season][ordinal].idx:ordinal-1;
    const timer=setTimeout(()=>{if(tag===version)$('progress').hidden=false;},135);
    if(studio)announce('');
    try{
      const pack=await openPack(key);
      if(version!==tag)return;
      const model=pack.model;
      const use=index<0?model.nodes:model.nodes.filter(n=>n.i===index);
      if(!use.length)throw Error('没有找到对应的几何部件。');
      const count=use.reduce((s,n)=>s+n.count,0);
      const bounds=PartModel.union(use.map(n=>n.bounds));
      active={key,model,bounds,count,use,single:index>=0};
      $('stats').textContent=(plants?seasons[season]+'季  ·  '+(record.note.split('，')[0]):
        (index<0?use.length+' 个部件':'部件 '+pad(index+1)))+'　/　'+number(count)+' 个三角面';
      $('download').title=index<0?'下载完整组件 GLB':'只下载当前选中的'+(plants?'植物':'部件');
      switchTools(true);
      if(studio)frameObject(pack,index,retain);
    }catch(err){
      if(tag===version){
        loadError=true;announce('模型无法预览。'+err.message);console.error(err);
      }
    }finally{
      clearTimeout(timer);
      if(tag===version){$('progress').hidden=true;loading=false;}
    }
  }
  function switchSeason(n){
    if(!plants||n===season||!record.types[n].length)return;
    season=n;list();refresh(true);
  }
  for(const b of $('seasons').children)b.onclick=()=>switchSeason(+b.dataset.season);
  $('together').onclick=()=>{if(!plants){ordinal=0;refresh(false);}};
  if(studio)studio.onPart=i=>{
    if(!plants&&!loading&&ordinal===0&&record.parts.some(q=>q.idx===i)){
      ordinal=i+1;refresh(false);
    }
  };
  $('part').onchange=()=>{ordinal=+$('part').value+(plants?0:1);refresh(false);};
  function name(){
    if(plants)return record.name+'-'+seasons[season]+'-样本'+pad(ordinal+1);
    if(!active?.single)return record.name;
    return record.name+'-'+pad(ordinal)+'-'+clean(record.parts.find(p=>p.idx===active.use[0].i).name);
  }
  function put(blob,filename){
    const link=el('a'),url=URL.createObjectURL(blob);
    link.href=url;link.download=filename;
    document.body.appendChild(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  }
  function save(all=false){
    if(loading||!active)return;
    const solo=active.single&&!all;
    const bytes=solo?active.model.separate(active.use[0]):active.model.bytes;
    const filename=solo?clean(name())+'.glb':RESOURCE.packs[active.key].name;
    $('details').close();
    put(new Blob([bytes],{type:'model/gltf-binary'}),filename);
    show('已生成 '+filename+'　'+(bytes.byteLength/1048576).toFixed(2)+' MB');
  }
  $('download').onclick=$('piece').onclick=()=>save(false);
  $('entire').onclick=()=>save(true);
  $('info').onclick=()=>{
    if(!active||loading)return;
    const body=$('summary');body.replaceChildren();
    const {model,bounds,count,use,single}=active,meta=model.doc.scenes[model.doc.scene].extras;
    $('details').querySelector('h2').textContent=single&&!plants?record.parts.find(p=>p.idx===use[0].i).name:record.name;
    const grid=el('dl');body.appendChild(grid);
    const line=(key,text)=>{
      const label=el('dt'),value=el('dd');
      label.textContent=key;value.textContent=text;grid.append(label,value);
    };
    const para=text=>{const p=el('p');p.textContent=text;body.appendChild(p);};
    const [x,y,z]=bounds.size.map(round);
    line('导出内容',plants?seasons[season]+'季 · 样本 '+pad(ordinal+1):single?'所选部件':'完整组，共 '+use.length+' 个部件');
    line('包围盒','东西 '+x+' m，南北 '+z+' m，高 '+y+' m');
    line('三角面',number(count));
    const names=[...new Set(use.flatMap(n=>n.prim.map(p=>model.doc.materials[p.material].name.replace(/^\d+ · /,''))))];
    line('材质',names.join('、'));
    if(plants){
      line('季节变化',record.note);line('模型布点',number(record.count)+' 处');
      para('样本按代表性尺寸展示，原点在植物基部。树位和品种含推定，数量只描述虚拟场景。');
    }else{
      const xyz=meta.placementGLTF.map((v,i)=>round(v+(single?bounds.floor[i]:0)));
      line('整校平移',xyz.join('，')+' m');
      para('平移按 glTF 的 X、Y、Z 排列，对应模型的东、上、南。按上述数值放置，可以恢复到整校文件中的相对位置。');
      const basis=single?record.parts.filter(p=>p.idx===use[0].i):record.parts;
      const distinct=new Set();
      for(const ref of basis){
        const text=ref.basis+' · '+ref.ref+'　'+ref.note;
        if(!distinct.has(text)){para(text);distinct.add(text);}
      }
      para('地基和连接处可能延伸到地面以下。尺寸取自模型，用于数字场景组装。');
    }
    $('entire').hidden=!single;
    $('entire').querySelector('span').textContent=plants?'下载整季样本':'下载整组';
    $('piece').querySelector('span').textContent=single?(plants?'导出此株':'导出此部件'):'导出整组';
    $('details').showModal();body.scrollTop=0;
  };
  $('about').onclick=()=>$('help').showModal();
  for(const d of document.querySelectorAll('dialog')){
    d.querySelector('.close').onclick=()=>d.close();
    d.addEventListener('click',e=>{
      if(e.target!==d)return;
      const r=d.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();
    });
  }
  $('full').hidden=!document.fullscreenEnabled;
  $('full').onclick=async()=>{
    try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}
    catch{show('此浏览器未启用全屏');}
  };
  document.addEventListener('fullscreenchange',()=>{$('full').innerHTML=icon(document.fullscreenElement?'shrink':'expand');});
  if(studio){
    const s=studio;
    $('reset').onclick=$('ratio').onclick=()=>{stop();s.reset();};
    $('turn').onclick=()=>{s.spin=!s.spin;
      if(s.spin&&s.focusGroup)s.reset();
      press('turn',s.spin);s.clock=performance.now();s.schedule();};
    $('plus').onclick=()=>s.magnify(1.28);
    $('minus').onclick=()=>s.magnify(1/1.28);
    $('above').onclick=()=>{stop();s.lookUp();};
    $('lamp').onclick=()=>show(['左前光','右前光','右后光','左后光'][s.setLight()]);
    for(const key of ['clay','wire','dark'])$(key).onclick=()=>{
      s[key]=!s[key];press(key,s[key]);s.schedule();
      if(key==='dark')$('stage').classList.toggle('night',s.dark);
    };
    $('snapshot').onclick=()=>{
      if(!active||loading)return;
      stop();s.moving=false;s.render();
      const label=clean(name());
      s.canvas.toBlob(b=>b&&put(b,label+'.png'),'image/png');
    };
  }
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing||$('details').open||$('help').open)return;
    if(e.key==='Escape'){
      if(document.body.classList.contains('open'))drawer(false);
      else if(!plants&&ordinal&&e.target.tagName!=='INPUT')$('together').click();
      return;
    }
    if(e.target.tagName==='INPUT'||e.target.tagName==='SELECT')return;
    if(e.code==='Space'&&e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible'))return;
    if(e.code.match(/^Digit[1-4]$/)){switchSeason([3,0,1,2][+e.code.at(-1)-1]);return;}
    const key={KeyR:'reset',KeyW:'wire',KeyL:'lamp',KeyB:'clay',KeyP:'snapshot',Space:'turn',Equal:'plus',Minus:'minus'}[e.code];
    if(key){e.preventDefault();if(!e.repeat)$(key).click();}
    if(studio&&e.code.startsWith('Arrow')){
      e.preventDefault();stop();
      studio.rotate(e.code==='ArrowLeft'?12:e.code==='ArrowRight'?-12:0,e.code==='ArrowUp'?11:e.code==='ArrowDown'?-11:0);
    }
  });
  list();refresh(false);
  return {studio,get active(){return active;},get record(){return record;},get season(){return season;},
    get busy(){return loading;},get error(){return loadError;},get plant(){return plants;}};
})();
