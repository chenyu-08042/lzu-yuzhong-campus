(()=>{
  const shots=/*CAMERAS*/,bounds=/*BOUNDS*/;
  const get=id=>document.getElementById(id);
  const box=get('match'),sel=get('shot'),spot=get('spot'),loc=get('locate'),cone=get('cameraCone');
  let index=0;
  const walking=shots.filter(q=>q.id.startsWith('FIELD-'));
  const videos=shots.filter(q=>!q.id.startsWith('FIELD-'));
  const last={walk:3,film:7};
  let mode='walk',groupShots=walking;
  const groups=new Map([['099746','雪景航拍'],['173139','建筑近景'],['768079','两校区秋景']]);
  function source(type){
    mode=type;
    const walk=mode==='walk';
    groupShots=walk?walking:videos;
    box.classList.toggle('field',walk);
    get('walkShots').setAttribute('aria-pressed',String(walk));
    get('filmShots').setAttribute('aria-pressed',String(!walk));
    sel.replaceChildren();
    const add=(name,list)=>{
      const group=document.createElement('optgroup');
      group.label=name;
      for(const q of list)group.append(new Option(q.slot+'　'+q.place,q.id));
      sel.append(group);
    };
    if(walk){
      for(const [a,b,title] of [[0,3,'从菊园出发'],[3,10,'闻欣堂和两侧球场'],[10,12,'昆仑堂与中轴'],[12,20,'贺兰堂和天山堂'],[20,23,'中央草坪'],[23,32,'秦岭堂和安亭大道']])
        add(title,walking.slice(a,b));
    }else{
      for(const [prefix,name] of groups)add(name,videos.filter(s=>s.id.startsWith(prefix)));
    }
    choose(last[mode]);
  }
  function draw(){
    const [l,b,r,t]=bounds,[x,y]=groupShots[index].xyz,obj=groupShots[index];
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
    index=(i+groupShots.length)%groupShots.length;
    last[mode]=index;
    const q=groupShots[index],dir=['北','东北','东','东南','南','西南','西','西北'][Math.round(q.bearing/45)%8];
    sel.value=q.id;
    const img=get('shotPreview');
    img.src=q.src;img.alt=q.place+'的 V5 机位渲染图';
    get('shotCaption').textContent=q.place;
    get('shotInfo').textContent=q.id+(q.sec==null?'':' · '+q.sec.toFixed(3)+' 秒')+'　朝'+dir+' '+q.bearing+'°　'+(q.down>=0?'俯':'仰')+Math.abs(q.down)+'°';
    get('shotNote').textContent=q.note||'按参考影片中的楼体、道路和山脊估算镜头朝向。';
    get('goShot').href='榆中漫游.html#view='+q.id;
    get('goShot').setAttribute('aria-label','从'+q.place+'的机位开始漫游');
    draw();
  }
  sel.onchange=()=>choose(groupShots.findIndex(s=>s.id===sel.value));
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
  get('walkShots').onclick=()=>source('walk');
  get('filmShots').onclick=()=>source('film');
  source('walk');
})();
