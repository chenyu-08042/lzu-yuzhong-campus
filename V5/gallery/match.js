(()=>{
  const shots=/*CAMERAS*/,bounds=/*BOUNDS*/;
  const get=id=>document.getElementById(id);
  const box=get('match'),sel=get('shot'),spot=get('spot'),loc=get('locate'),cone=get('cameraCone');
  let index=0;
  const groups=new Map([['099746','雪景航拍'],['173139','建筑近景'],['768079','两校区秋景']]);
  for(const [prefix,name] of groups){
    const group=document.createElement('optgroup');
    group.label=prefix+' · '+name;
    for(const shot of shots.filter(s=>s.id.startsWith(prefix))){
      group.append(new Option(shot.slot+'　'+shot.place,shot.id));
    }
    sel.append(group);
  }
  function draw(){
    const [l,b,r,t]=bounds,[x,y]=shots[index].xyz,obj=shots[index];
    const w=spot.clientWidth,h=spot.clientHeight;
    if(w*h===0)return;
    const px=w*(x-l)/(r-l),py=h*(t-y)/(t-b);
    const ang=a=>Math.PI*a/180;
    const len=Math.min(.28*w,Math.max(.113*w,29));
    const a=ang(obj.bearing-obj.lens/2),d=ang(obj.bearing+obj.lens/2);
    const point=v=>[px+len*Math.sin(v),py-len*Math.cos(v)];
    cone.querySelector('path').setAttribute('d','M'+px+','+py+' L'+point(a)+' A'+len+','+len+' 0 0 1 '+point(d)+' Z');
    const dot=cone.querySelector('circle');
    dot.setAttribute('cx',px);dot.setAttribute('cy',py);
    dot.setAttribute('r',w<200?3:5);
  }
  function choose(i){
    index=(i+shots.length)%shots.length;
    const q=shots[index],dir=['北','东北','东','东南','南','西南','西','西北'][Math.round(q.bearing/45)%8];
    sel.value=q.id;
    const img=get('shotPreview');
    img.src=q.src;img.alt=q.place+'的 V5 机位渲染图';
    get('shotCaption').textContent=q.place;
    get('shotInfo').textContent=q.id+' · '+q.sec.toFixed(3)+' 秒　朝'+dir+' '+q.bearing+'°　'+(q.down>=0?'俯':'仰')+Math.abs(q.down)+'°';
    get('goShot').href='榆中漫游.html#view='+q.id;
    get('goShot').setAttribute('aria-label','从'+q.place+'的机位开始漫游');
    draw();
  }
  sel.onchange=()=>choose(shots.findIndex(s=>s.id===sel.value));
  get('prevShot').onclick=()=>choose(index-1);
  get('nextShot').onclick=()=>choose(index+1);
  loc.onclick=spot.onclick=()=>{
    const open=spot.parentNode.classList.toggle('open');
    loc.setAttribute('aria-expanded',String(open));loc.textContent=open?'收起地图':'放大地图';
    loc.setAttribute('aria-label',open?'收起机位地图':'在小地图上放大查看机位和朝向');
    draw();
  };
  new ResizeObserver(draw).observe(spot);
  box.hidden=false;
  choose(7);
})();
