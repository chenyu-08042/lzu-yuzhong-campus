'use strict';
const $ = id => document.getElementById(id);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const mix=(a,b,t)=>a+(b-a)*t;
const ease=t=>t*t*(3-2*t);
const ramp=(a,b,t)=>ease(clamp((t-a)/(b-a),0,1));
const TAU=Math.PI*2, RAD=Math.PI/180;
const len=Math.hypot;
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const unit=a=>{let m=len(...a)||1;return [a[0]/m,a[1]/m,a[2]/m]};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
const bytesOf=(url)=>{
  if(INLINE[url]){
    const tmp=atob(INLINE[url]);delete INLINE[url];
    const v=new Uint8Array(tmp.length);
    for(let i=0;i<tmp.length;i++)v[i]=tmp.charCodeAt(i);
    return Promise.resolve(v);
  }
  return fetch('./'+url).then(async r=>{
    if(!r.ok)throw Error('未能读取 '+url+'（'+r.status+'）');
    return new Uint8Array(await r.arrayBuffer());
  });
};
// A small RFC 1951 fallback for browsers predating DecompressionStream. Input is the bundled model only.
function inflate(bytes){
  const tail=bytes.byteLength-4;
  const out=new Uint8Array(new DataView(bytes.buffer,bytes.byteOffset).getUint32(tail,true));
  let at=10,bits=0,count=0,write=0;
  function look(n){
    while(count<n){if(at>=bytes.length)throw Error('压缩包损坏'); bits|=bytes[at++]<<count;count+=8;}
    return bits&((1<<n)-1);
  }
  function take(n){const a=look(n);bits>>>=n;count-=n;return a}
  function make(lengths){
    const freq=new Uint16Array(16),codes=new Uint16Array(16);
    let high=1;
    for(const n of lengths)if(n){freq[n]++;high=Math.max(high,n)}
    for(let i=1;i<=15;i++)codes[i]=(codes[i-1]+freq[i-1])<<1;
    const table=new Uint32Array(1<<high);
    for(let i=0;i<lengths.length;i++){
      const size=lengths[i];if(!size)continue;
      let code=codes[size]++,p=0;
      for(let j=0;j<size;j++){p=(p<<1)|(code&1);code>>>=1;}
      for(let j=p;j<table.length;j+=1<<size)table[j]=(i<<5)+size;
    }
    return ()=>{const a=table[look(high)];if(!a)throw Error('无效的压缩序列');take(a&31);return a>>5};
  }
  const base=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
  const ext=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
  let last=0;
  while(!last){
    last=take(1);
    const kind=take(2);
    if(!kind){
      take(count%8);const n=take(16);take(16);
      for(let i=0;i<n;i++)out[write++]=take(8);
      continue;
    }
    let lit,dist;
    if(kind===1){
      lit=make(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));
      dist=make(Array(32).fill(5));
    }else if(kind===2){
      const nl=257+take(5),nd=1+take(5),nc=4+take(4);
      const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
      const tab=Array(19).fill(0),code=[];
      for(let i=0;i<nc;i++)tab[order[i]]=take(3);
      const sym=make(tab);
      while(code.length<nl+nd){
        let v=sym();if(v<16){code.push(v);continue;}
        let n=v===16?3+take(2):v===17?3+take(3):11+take(7);
        const value=v===16?code[code.length-1]:0;
        while(n--)code.push(value);
      }
      lit=make(code.slice(0,nl));dist=make(code.slice(nl));
    }else throw Error('压缩包类型错误');
    for(;;){
      const s=lit();if(s===256)break;
      if(s<256){out[write++]=s;continue;}
      const size=base[s-257]+take(ext[s-257]),d=dist(),k=(d>>1)-1;
      const off=d<4?d+1:((2+(d&1))<<k)+1+take(k);
      for(let i=0;i<size;i++){out[write]=out[write-off];write++;}
    }
  }
  if(write!==out.length)throw Error('缺少部分数据');
  return out.buffer;
}
class Pack{
  constructor(buf){
    this.buf=buf;
    const bytes=new Uint32Array(buf,0,1)[0];
    this.info=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,bytes)));
    this.p=bytes+4;
  }
  read(T,n){
    const result=new T(this.buf,this.p,n);
    this.p=(this.p+result.byteLength+3)&~3;return result;
  }
  check(){if(this.p!==this.buf.byteLength)throw Error('模型数据长度不符');}
}
async function unpack(name){
  const a=await bytesOf(name+'.pack');
  if('DecompressionStream' in self){
    const stream=new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Pack(await new Response(stream).arrayBuffer());
  }
  await frame();
  return new Pack(inflate(a));
}
class WalkLayer{
  constructor(p){
    Object.assign(this,p.info);
    this.xs=p.read(Float32Array,this.mx);this.ys=p.read(Float32Array,this.my);
    this.hmap=p.read(Int16Array,this.mx*this.my);
    this.planes=this.planes||4;
    const n=this.nx*this.ny*this.planes;
    this.val=p.read(Uint8Array,n);const use=p.read(Uint8Array,n);
    this.at=new Int32Array(n);
    let end=0;
    for(let j=0;j<n;j++){
      this.at[j]=use[j]?end:-1;
      if(use[j])end+=1024;
    }
    this.detail=p.read(Uint8Array,end);
    if(this.graph){
      const count=this.graph.nx*this.graph.ny;
      this.links=p.read(Uint8Array,count);this.cost=p.read(Uint8Array,count);
    }
    p.check();
  }
  search(a,x){
    let l=0,h=a.length-1;
    while(h>l+1){const k=(l+h)>>1;if(a[k]<=x)l=k;else h=k;}
    return l;
  }
  terrain(x,y){
    const X=this.xs,Y=this.ys,Z=this.hmap;
    const i=this.search(X,x),j=this.search(Y,y);
    const a=(x-X[i])/(X[i+1]-X[i]),b=(y-Y[j])/(Y[j+1]-Y[j]);
    const id=j*this.mx+i;
    const A=Z[id],B=Z[id+1],C=Z[id+1+this.mx],D=Z[id+this.mx];
    return (A+(B-A)*a+(D-A)*b+(C-D-B+A)*Math.min(a,b))/80;
  }
  cell(i,j,l){
    if(i<0||j<0||i>=this.w||j>=this.h)return l===3?255:0;
    const index=((i>>5)+this.nx*(j>>5))*this.planes+l;
    const p=this.at[index];
    return p<0?this.val[index]:this.detail[p+(i&31)+((j&31)<<5)];
  }
  value(x,y,l){
    const a=(x-this.x)*this.r,b=(y-this.y)*this.r;
    const i=Math.floor(a),j=Math.floor(b);
    return mix(mix(this.cell(i,j,l),this.cell(i+1,j,l),a-i),
      mix(this.cell(i,j+1,l),this.cell(i+1,j+1,l),a-i),b-j);
  }
  groundSample(i,j){
    const delta=this.cell(i,j,0)+(this.planes>4?256*this.cell(i,j,4):0);
    return this.terrain(this.x+i/this.r,this.y+j/this.r)+delta/42;
  }
  floor(x,y){
    // Decode each vertex before interpolation. A retaining wall hidden under
    // a landing must not introduce a notch when crossing that landing.
    const a=(x-this.x)*this.r,b=(y-this.y)*this.r,i=Math.floor(a),j=Math.floor(b);
    if(this.prevI!==i||this.prevJ!==j){
      this.prevI=i;this.prevJ=j;
      this.sw=this.groundSample(i,j);this.se=this.groundSample(i+1,j);
      this.nw=this.groundSample(i,j+1);this.ne=this.groundSample(i+1,j+1);
    }
    return mix(mix(this.sw,this.se,a-i),mix(this.nw,this.ne,a-i),b-j);
  }
  radius(x,y){return this.value(x,y,1)/(24*this.r);}
  height(x,y){
    const i=Math.round((x-this.x)*this.r),j=Math.round((y-this.y)*this.r);
    return [this.cell(i,j,2)*.25,this.cell(i,j,3)*.125];
  }
  safe(x,y,r=.566,allow=null){
    if(this.radius(x,y)>r&&(!allow||allow(x,y)))return [x,y];
    let best=0,where=[x,y];
    for(let j=1;j<380;j++){
      const radius=j*.281;
      for(let k=0,n=Math.min(565,10+j*3);k<n;k++){
        let a=x+radius*Math.cos(k/n*TAU),b=y+radius*Math.sin(k/n*TAU);
        if(a>1520||a< -1384||b< -529||b>488)continue;
        const d=this.radius(a,b);
        if(d>r&&d>best&&(!allow||allow(a,b))){best=d;where=[a,b];}
      }
      if(best>r)break;
    }
    if(!best&&x>1012){
      // Far camera landings return to the nearest usable stretch of road on this side of the gully.
      let nearest=Infinity;
      for(let b=-524;b<=486;b+=4)for(let a=998;a<=1520;a+=4){
        const dd=(a-x)**2+(b-y)**2;
        if(dd<nearest&&this.radius(a,b)>r&&(!allow||allow(a,b))){nearest=dd;where=[a,b];}
      }
    }
    return where;
  }
  // Staggered substeps and a wall tangent prevent both tunnelling and getting stuck on oblique walls.
  slide(x,y,dx,dy,r=.478){
    const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.125));
    dx/=n;dy/=n;
    for(let i=0;i<n;i++){
      let a=x+dx,b=y+dy;
      if(this.radius(a,b)<r){
        const e=.174;
        let u=this.radius(a+e,b)-this.radius(a-e,b),v=this.radius(a,b+e)-this.radius(a,b-e);
        let inv=1/(Math.sqrt(u*u+v*v)||1);u*=inv;v*=inv;
        let q=Math.min(0,dx*u+dy*v);
        a-=u*q;b-=v*q;
        const push=clamp(r-this.radius(a,b)+.001,0,.093);
        a+=u*push;b+=v*push;
        if(this.radius(a,b)<r-.005){
          if(this.radius(x+dx,y)>=r){a=x+dx;b=y;}
          else if(this.radius(x,y+dy)>=r){a=x;b=y+dy;}
          else continue;
        }
      }
      x=clamp(a,-1384,1520);y=clamp(b,-529,488);
    }
    return [x,y];
  }
}
