// Compare the current camera with one local raster photo. No upload,
// catalogue, cache or persistent handle to the original file is used.
function referencePanel(game){
  const panel=$('referenceDialog'),plate=$('referencePlate'),canvas=$('referenceModel');
  const photo=$('referencePhoto'),input=$('referenceFile'),pick=$('referencePick');
  const rule=$('referenceRule'),split=$('referenceSplit'),blend=$('referenceBlend');
  const note=$('referenceStatus');
  let imageURL='',attempt=0,epoch=0,pos=.5,mixed=false,drag=null;
  function dispose(){
    ++attempt;
    if(imageURL)URL.revokeObjectURL(imageURL);
    imageURL='';input.value='';photo.removeAttribute('src');photo.hidden=true;
    pick.textContent='选择本机照片';
    panel.classList.remove('loaded','dragging');
    rule.hidden=true;split.disabled=blend.disabled=true;
  }
  function set(fraction){
    pos=Math.max(0,Math.min(1,fraction));
    plate.style.setProperty('--divider',pos*100+'%');
    photo.style.opacity=mixed?String(1-pos):'1';
    rule.classList.toggle('blend',mixed);
    rule.setAttribute('aria-label',mixed?'实拍与模型的叠加比例':'实拍与模型的分界线');
    rule.setAttribute('aria-valuenow',String(Math.round(pos*100)));
    rule.setAttribute('aria-valuetext','模型 '+Math.round(pos*100)+'%，实拍 '+(100-Math.round(pos*100))+'%');
    split.setAttribute('aria-pressed',String(!mixed));
    blend.setAttribute('aria-pressed',String(mixed));
    plate.classList.toggle('mixed',mixed);
  }
  async function load(file){
    if(!file||!panel.open)return;
    dispose();
    if(!/^image\/(jpeg|png|webp|avif)$/i.test(file.type)){
      note.textContent='请选择 JPG、PNG、WebP 或 AVIF 照片。';
      return;
    }
    const id=attempt;
    note.textContent='正在本机打开照片…';
    photo.src=imageURL=URL.createObjectURL(file);
    try{await photo.decode();}
    catch(error){
      if(id===attempt){dispose();note.textContent='未能读取这张照片，请换一张 JPG 或 PNG。';}
      return;
    }
    if(id!==attempt||!panel.open)return;
    photo.hidden=false;rule.hidden=false;split.disabled=blend.disabled=false;
    pick.textContent='更换照片';
    panel.classList.add('loaded');mixed=false;set(.5);
    const ratio=photo.naturalWidth/photo.naturalHeight;
    note.textContent=Math.abs(ratio-canvas.width/canvas.height)>.024?
      '画幅不同，照片已按原比例居中。拖动左右比较。':
      '拖动画面或按左右键比较，双击居中。';
    rule.focus({preventScroll:true});
  }
  $('referenceOpen').onclick=async()=>{
    const shot=game.map.shot;
    if(!shot||game.blocked())return;
    const seq=++epoch;
    dispose();game.open('reference');
    $('referenceLabel').textContent=shot.name;
    $('referenceID').textContent=shot.take;
    panel.classList.toggle('portraitShot',!!shot.field);
    note.textContent='拍摄角度和尺寸由模型估算。选取照片，或把照片拖入画面。';
    canvas.width=canvas.height=1;
    try{
      // For WebGL the buffer is valid in the same turn. Workers instead
      // acknowledge the completed frame before it can be read here.
      const result=game.draw(game.view(),false,true);
      if(result?.then)await result;
      if(!panel.open||epoch!==seq)return;
      const source=game.r.canvas;
      canvas.width=source.width;canvas.height=source.height;
      canvas.getContext('2d',{alpha:false}).drawImage(source,0,0);
    }catch(error){
      if(seq===epoch){panel.close();game.note('当前画面暂不可用，请稍后重试');}
    }
  };
  panel.addEventListener('close',()=>{
    ++epoch;dispose();drag=null;canvas.width=canvas.height=1;
    game.dirty=true;game.force=true;
  });
  pick.onclick=()=>input.click();
  input.onchange=()=>load(input.files?.[0]);
  panel.ondragover=e=>{e.preventDefault();panel.classList.add('dragging');};
  panel.ondragleave=e=>{if(!panel.contains(e.relatedTarget))panel.classList.remove('dragging');};
  panel.ondrop=e=>{
    e.preventDefault();panel.classList.remove('dragging');load(e.dataTransfer?.files[0]);
  };
  split.onclick=()=>{mixed=false;set(pos);};
  blend.onclick=()=>{mixed=true;set(pos);};
  function move(e){
    if(e.pointerId!==drag)return;
    const rect=plate.getBoundingClientRect();
    set((e.clientX-rect.left)/rect.width);
  }
  rule.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return;
    drag=e.pointerId;rule.setPointerCapture(drag);move(e);
  };
  rule.onpointermove=move;
  rule.onpointerup=e=>{move(e);drag=null;};
  rule.onlostpointercapture=rule.onpointercancel=()=>{drag=null;};
  rule.ondblclick=()=>set(.5);
  rule.onkeydown=e=>{
    const inc=e.shiftKey ? .1 : .01;
    const value={Home:0,End:1,ArrowLeft:pos-inc,ArrowRight:pos+inc,
      ArrowUp:pos+inc,ArrowDown:pos-inc,PageUp:pos+.1,PageDown:pos-.1,' ':.5}[e.key];
    if(typeof value==='number'){e.preventDefault();set(value);}
  };
}
