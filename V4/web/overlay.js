const SPECIES=['白杨','国槐','银杏','槭树','垂柳','观花乔木','云杉','圆柏','黄杨绿篱','修剪木','紫叶灌木','金黄花带','朱红花带','粉紫花带'];
const AUTUMN=['橙黄','黄绿','金黄','朱红','赭黄','橙红','常绿','常绿','黄绿','常绿','深红'];
function project(view,x,y,z){
  const q=[x-view.eye[0],y-view.eye[1],z-view.eye[2]],d=dot(q,view.f);
  if(d<.28)return null;
  const a=dot(q,view.r)*view.sx/d,b=dot(q,view.up)*view.sy/d;
  if(Math.abs(a)>1.13||Math.abs(b)>1.13)return null;
  return [(a+1)*innerWidth*.5,(1-b)*innerHeight*.5,d];
}
class Labels{
  constructor(game){
    this.g=game;
    this.active=false;this.time=-1;
    this.nodes=[];
    for(let i=0;i<5;i++){
      const el=document.createElement('span');$('observation').append(el);this.nodes.push(el);
    }
    this.figures=[];
    this.grains=[];
    let state=953443;
    const rand=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296;};
    for(let i=0;i<2100;i++)this.grains.push([rand(),rand(),rand(),rand(),rand()]);
    this.air=$('air');this.light=this.air.getContext('2d');this.filled=false;
  }
  roofed(p,x,y,z){
    const nav=this.g.p.nav;
    const n=Math.ceil(len(x-p[0],y-p[1])/1.67);
    for(let i=1;i<n;i++){
      const t=i/n,a=mix(p[0],x,t),b=mix(p[1],y,t),c=mix(p[2],z,t);
      const h=c-nav.floor(a,b),[top,ceil]=nav.height(a,b);
      if(h<0||top>h&&(ceil>31.8||h>ceil))return true;
    }
    return false;
  }
  gather(view){
    const {local:q,population:n,species:sp}=this.g.r;
    const options=[];
    const w=innerWidth,h=innerHeight;
    for(let i=0;i<n;i++){
      const type=sp[i];if(type>13)continue;
      if(type>10&&this.g.weights[2]>.43)continue;
      const b=i*12,x=q[b],y=q[b+1],z=q[b+2]+q[b+6]*(type>=8?1.12:.605);
      const dx=x-view.eye[0],dy=y-view.eye[1];
      const distance=dx*dx+dy*dy;
      if(distance>(type<8?58*58:17*17))continue;
      const at=project(view,x,y,z);
      if(!at||at[0]<61||at[0]>w-61||at[1]<93||at[1]>h-111)continue;
      const score=Math.sqrt(distance)+Math.abs(at[0]/w-.5)*33+Math.abs(at[1]/h-.5)*11;
      options.push({x,y,z,at,type,score});
    }
    options.sort((a,b)=>a.score-b.score);
    const selected=this.figures=[];
    for(let item of options){
      if(selected.some(c=>c.type===item.type||Math.abs(c.at[0]-item.at[0])<137&&Math.abs(c.at[1]-item.at[1])<78))continue;
      if(this.roofed(view.eye,item.x,item.y,item.z))continue;
      selected.push(item);if(selected.length>=(innerWidth<620?2:5))break;
    }
  }
  update(view,t){
    const p=this.g.p;
    const goal=p.way.length?p.way[p.way.length-1]:null;
    const target=goal?project(view,...goal,p.nav.floor(...goal)+.024):null;
    $('destination').hidden=!target;
    if(target){
      $('destination').style.transform=`translate(${Math.round(target[0])}px,${Math.round(target[1])}px)`;
      $('remaining').textContent=Math.ceil(len(p.x-goal[0],p.y-goal[1]))+' m';
    }
    if(!this.active)return;
    if(t-this.time>.172||t<this.time){this.time=t;this.gather(view);}
    const season=this.g.season;
    this.nodes.forEach((el,i)=>{
      const item=this.figures[i];
      if(!item){el.hidden=true;return;}
      const {x,y,z,type}=item,a=project(view,x,y,z);
      if(!a){el.hidden=true;return;}
      const [u,v]=a;
      el.hidden=u<44||u>innerWidth-44||v<91||v>innerHeight-65;
      let state='';
      if(season===1&&AUTUMN[type])state=' · '+AUTUMN[type];
      if(season===2&&type<8)state=type<6?' · 落叶':' · 常绿';
      if(season===3&&type===5)state=' · 花期';
      el.textContent=SPECIES[type]+state;el.style.left=u.toFixed(1)+'px';el.style.top=(v-18).toFixed(1)+'px';
    });
  }
  weather(view,t){
    if(!this.g.r.cpu)return;
    const weights=this.g.weights,canvas=this.air,ctx=this.light;
    const leaves=weights[1]>weights[2],amount=leaves?ramp(.46,.91,weights[1]):ramp(.22,.78,weights[2]);
    if(!this.g.opt.particles||amount<.005||view.eye[2]>69){
      if(this.filled)ctx.clearRect(0,0,canvas.width,canvas.height);this.filled=false;return;
    }
    if(canvas.width!==innerWidth||canvas.height!==innerHeight){canvas.width=innerWidth;canvas.height=innerHeight;}
    if(this.filled)ctx.clearRect(0,0,canvas.width,canvas.height);
    this.filled=true;
    const p=view.eye,nav=this.g.p.nav;
    const cycle=(q,x,d)=>((q-x)%d+d*1.5)%d-d*.5+x;
    for(let i=0,n=leaves?157:2050;i<n;i++){
      const [a,b,c,k,r]=this.grains[i];
      const h=t*(.734+k*1.187)+a*18,amp=leaves?.561:.117;
      const x=cycle(a*27-.483*t+Math.cos(h)*amp,p[0],27);
      const y=cycle(b*27+.228*t+Math.sin(h*.9+c*8)*amp,p[1],27);
      const z=cycle(c*15-(.68+.53*r)*t,p[2],15);
      const uv=project(view,x,y,z);if(!uv)continue;
      const [u,v,d]=uv;
      if(d>13.4||z<nav.floor(x,y))continue;
      const radius=clamp((leaves?.044:.008)*(1+k)*view.sx*innerWidth*.5/d,.57,10);
      let alpha=amount*ramp(.44,1.41,d)*(1-ramp(9.1,13.5,d))*(1-ramp(6.2,7.45,Math.abs(z-p[2])));
      if(alpha<.016)continue;
      ctx.fillStyle=leaves?(k>.65?'#a84a11':k>.19?'#e5a333':'#c87617'):'#ffffff';
      ctx.globalAlpha=leaves?.85*alpha:alpha*(.31+.46*b);
      ctx.beginPath();ctx.ellipse(u,v,radius,radius*(leaves?.428:1),h*1.6,0,TAU);ctx.fill();
    }
    ctx.globalAlpha=1;
  }
}
