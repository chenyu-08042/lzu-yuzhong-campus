'use strict';
const {cases,maps,hfov}=/*DATA*/;
const node=id=>document.getElementById(id);
const title=c=>c.group+' · '+c.name;
const two=i=>String(i+1).padStart(2,'0');
const DIR=['北','东北','东','东南','南','西南','西','西北'];
const compass=c=>DIR[Math.round(c.bearing/45)%8]+'　'+String(c.bearing).padStart(3,'0')+'°';
const rows=cases.map(()=>({taken:false,note:'',url:null,ticket:0,error:'',wipe:50}));
const stations=node('stations'),notes=node('notes'),check=node('done'),wipe=node('wipe');
let index=0;
const thumbs=cases.map((c,i)=>{
  const opt=document.createElement('option');
  opt.value=String(i);
  stations.add(opt);
  const button=document.createElement('button');
  button.setAttribute('aria-label',two(i)+' '+title(c));
  const img=new Image();
  img.alt='';
  img.src=c.image;
  const label=document.createElement('span');
  label.textContent=two(i)+'  '+c.group;
  button.append(img,label);
  button.onclick=()=>{
    select(i);
    window.scrollTo({top:0,behavior:'instant'});
    stations.focus({preventScroll:true});
  };
  node('thumbs').append(button);
  return button;
});
function progress(){
  const n=rows.filter(r=>r.taken).length;
  node('count').textContent=n;
  document.querySelector('progress').value=n;
  for(const [i,btn] of thumbs.entries()){
    btn.classList.toggle('ok',rows[i].taken);
    btn.setAttribute('aria-current',String(i===index));
    stations.options[i].textContent=two(i)+'　'+title(cases[i])+(rows[i].taken?' ✓':'');
  }
}
function drawMap(c){
  const m=maps[c.map],w=640,h=w*m.span[1]/m.span[0],s=w/m.span[0];
  const x=(c.eye[0]-m.origin[0])*s;
  const y=(m.origin[1]-c.eye[1])*s;
  const len=Math.min(w*.27,h*.39);
  const map=node('map'),plan=node('plan');
  plan.src=m.src;
  plan.alt=c.group+'站位示意，朝'+compass(c);
  plan.parentNode.style.setProperty('--width',Math.round(Math.min(760,330*w/h))+'px');
  map.setAttribute('viewBox',[0,0,w,h].join(' '));
  const a=hfov*Math.PI/360,b=Math.cos(a)*len,t=Math.sin(a)*len;
  map.innerHTML='<g transform="translate('+x+' '+y+') rotate('+c.bearing+')">'+
    '<path d="M0,0 L'+(-t)+','+(-b)+' A'+len+','+len+' 0 0,1 '+t+','+(-b)+'Z" fill="#dd501c" fill-opacity=".26" stroke="#ae3714" stroke-width="2" stroke-linejoin="round"/>'+
    '<path d="M0 5V-'+len+'m-8 10 8-10 8 10" fill="none" stroke="white" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'+
    '<path d="M0 5V-'+len+'m-8 10 8-10 8 10" fill="none" stroke="#b53411" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'+
    '<circle r="11" fill="#ae3213" stroke="white" stroke-width="4"/></g>';
  const dist=m.span[0]>125?50:20;
  node('scale').style.width=dist/m.span[0]*100+'%';
  node('scale').textContent=dist+' m';
}
function showPhoto(){
  const r=rows[index],present=Boolean(r.url);
  for(const id of ['photo','wipe','remove','rule']) node(id).hidden=!present;
  node('picker').textContent=present?'换照片':'选照片对照';
  node('notice').textContent=r.error||(present?'左右拖动分界线。照片按原比例显示，两侧视角可能不同。':'');
  if(present){
    node('real').src=r.url;
    wipe.value=r.wipe;
    node('pair').style.setProperty('--ratio',r.wipe+'%');
  }else node('real').removeAttribute('src');
}
function select(ix){
  index=(ix+cases.length)%cases.length;
  const c=cases[index];
  stations.value=String(index);
  node('place').textContent=title(c);
  node('view').src=c.image;
  node('view').alt='V5 模型示意　'+title(c);
  node('bearing').textContent=compass(c);
  node('compass').querySelector('svg').style.transform='rotate('+c.bearing+'deg)';
  for(const key of ['stand','what','why'])node(key).textContent=c[key];
  node('priority').textContent=index===0?'隔路地块':index===1?'球网数量与方向':index===2?'西翼地面高差':index<5?'门前空间':'路面和高差';
  notes.value=rows[index].note;
  check.checked=rows[index].taken;
  drawMap(c);showPhoto();progress();
}
check.onchange=()=>{rows[index].taken=check.checked;progress()};
notes.oninput=()=>rows[index].note=notes.value;
stations.onchange=()=>select(Number(stations.value));
node('next').onclick=()=>select(index+1);
node('prev').onclick=()=>select(index-1);
document.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||['TEXTAREA','SELECT','INPUT'].includes(e.target.tagName))return;
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
    select(index+(e.key==='ArrowRight'?1:-1));
    e.preventDefault();
  }
});
wipe.oninput=()=>{rows[index].wipe=wipe.value;node('pair').style.setProperty('--ratio',wipe.value+'%')};
node('remove').onclick=()=>{
  const r=rows[index];
  r.ticket++;
  URL.revokeObjectURL(r.url);
  r.url=null;r.error='';
  showPhoto();
};
const source=node('source');
document.querySelector('.pick').onkeydown=e=>{
  if(e.key===' '||e.key==='Enter'){e.preventDefault();source.click()}
};
source.onchange=async()=>{
  const file=source.files[0],r=rows[index];
  if(!file)return;
  source.value='';
  const ticket=++r.ticket;
  const url=URL.createObjectURL(file);
  try{
    const img=new Image();
    img.src=url;
    await img.decode();
    if(ticket!==r.ticket){URL.revokeObjectURL(url);return}
    if(r.url)URL.revokeObjectURL(r.url);
    r.url=url;r.wipe=50;r.error='';
  }catch{
    URL.revokeObjectURL(url);
    if(ticket===r.ticket)r.error='这张照片无法显示，请选 JPEG、PNG 或 WebP。';
  }
  if(r===rows[index])showPhoto();
};
const header='萃英山下 V5　榆中校区实景补拍记录';
node('save').onclick=()=>{
  const content=cases.map((c,i)=>{
    const r=rows[i];
    const label=two(i)+'  '+title(c)+'　'+compass(c);
    return label+'\n'+(r.taken?'已拍':'待拍')+'\n'+r.note.replace(/^/gm,'    ');
  }).join('\n\n');
  const a=document.createElement('a');
  a.download='榆中校区-九处补拍记录.txt';
  a.href=URL.createObjectURL(new Blob(['\ufeff'+header+'\n\n'+content+'\n'],{type:'text/plain;charset=utf-8'}));
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  node('hint').textContent='已生成文字记录。请在下载列表中确认保存，照片仍只在本页显示。';
};
const report=node('report');
node('resume').onclick=()=>report.click();
report.onchange=async()=>{
  const file=report.files[0];
  if(!file)return;
  report.value='';
  try{
    if(file.size>160000)throw Error();
    const data=(await file.text()).replace(/^\ufeff/,'').replace(/\r\n?/g,'\n').replace(/\n$/,'').split('\n\n');
    if(data.shift()!==header||data.length!==cases.length)throw Error();
    const records=data.map((text,i)=>{
      const [a,b,...lines]=text.split('\n'),c=cases[i];
      if(a!==two(i)+'  '+title(c)+'　'+compass(c)||!['已拍','待拍'].includes(b)||
        !lines.every(l=>l.startsWith('    ')))throw Error();
      const note=lines.map(l=>l.slice(4)).join('\n');
      if(note.length>1800)throw Error();
      return {taken:b==='已拍',note};
    });
    if(rows.some((r,i)=>(r.note&&r.note!==records[i].note)||(r.taken&&!records[i].taken))&&
       !confirm('读入后会覆盖本页已有文字和进度。继续吗？'))return;
    records.forEach((v,i)=>Object.assign(rows[i],v));
    select(index);
    node('hint').textContent='已读入九处文字和进度。照片请在对应机位重新选择。';
  }catch{
    node('hint').textContent='未读入。请选择这份手册导出的完整 TXT 文件。';
  }
};
select(0);
