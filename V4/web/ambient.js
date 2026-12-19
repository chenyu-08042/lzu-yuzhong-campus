// Optional local soundscape. All sources are procedurally synthesised, no media fetched.
class GardenSound{
  constructor(){this.active=false;this.stride=0;this.nextBird=0;this.volume=0;}
  async toggle(){
    if(!this.ac){
      const C=self.AudioContext||self.webkitAudioContext;
      if(!C)throw Error('音频不可用');
      const a=this.ac=new C();
      const gain=this.master=a.createGain();
      gain.gain.value=0;gain.connect(a.destination);
      const n=a.sampleRate*7;
      this.noise=a.createBuffer(2,n,a.sampleRate);
      for(let ch=0;ch<2;ch++){
        const data=this.noise.getChannelData(ch);
        for(let j=0;j<n;j++)data[j]=2*Math.random()-1;
      }
      this.wind=a.createBufferSource();this.wind.buffer=this.noise;this.wind.loop=true;
      const f=this.low=a.createBiquadFilter();f.type='lowpass';f.frequency.value=430;f.Q.value=-3;
      const g=this.breeze=a.createGain();g.gain.value=.21;this.wind.connect(f).connect(g).connect(gain);this.wind.start();
      this.leaf=a.createBufferSource();this.leaf.buffer=this.noise;this.leaf.loop=true;this.leaf.playbackRate.value=.841;
      const l=a.createBiquadFilter();l.type='bandpass';l.frequency.value=2960;l.Q.value=.78;
      const h=this.rustle=a.createGain();h.gain.value=.03;
      this.leaf.connect(l).connect(h).connect(gain);this.leaf.start(0,3.06);
    }
    await this.ac.resume();
    this.active=!this.active;
    this.updateMuted();
    return this.active;
  }
  updateMuted(){
    if(!this.ac)return;
    this.master.gain.setTargetAtTime(this.active&&!document.hidden?.73:0,this.ac.currentTime,.117);
  }
  bird(t){
    const a=this.ac,base=1920+Math.random()*1200,pan=a.createStereoPanner?.()||a.createGain();
    if(pan.pan)pan.pan.value=Math.random()*1.44-.72;
    pan.connect(this.master);
    const n=Math.random()<.32?4:2;
    for(let k=0;k<n;k++){
      const f=a.createOscillator(),g=a.createGain(),start=t+k*(n===4?.126:.244);
      const len=n===4?.116:.201,f0=base*(k%2?.88:1);
      f.type='sine';
      f.frequency.setValueAtTime(f0*.722,start);
      f.frequency.exponentialRampToValueAtTime(f0*1.19,start+len*.34);
      f.frequency.exponentialRampToValueAtTime(f0*.867,start+len*.849);
      f.frequency.exponentialRampToValueAtTime(f0*.62,start+len);
      g.gain.setValueAtTime(.00001,start);g.gain.exponentialRampToValueAtTime(.014+Math.random()*.014,start+.025);
      g.gain.exponentialRampToValueAtTime(.00001,start+len);
      f.connect(g).connect(pan);f.start(start);f.stop(start+len+.01);
    }
  }
  foot(t,frost){
    const a=this.ac,v=a.createBufferSource(),g=a.createGain(),low=a.createBiquadFilter();
    v.buffer=this.noise;v.playbackRate.value=.79+Math.random()*.19;
    low.type='lowpass';low.frequency.value=364+frost*1130+Math.random()*110;low.Q.value=-3;
    v.connect(low).connect(g).connect(this.master);
    g.gain.setValueAtTime(.001,t);g.gain.linearRampToValueAtTime(.36-frost*.09,t+.019);
    g.gain.exponentialRampToValueAtTime(.091,t+.075);g.gain.exponentialRampToValueAtTime(.001,t+.212);
    v.start(t,Math.random()*5);v.stop(t+.22);
  }
  update(pilot,weather,dt){
    if(!this.active)return;
    const t=this.ac.currentTime,frost=weather[2];
    if(this.nextBird<t){
      if(frost<.55&&pilot.z<62)this.bird(t+.041);
      this.nextBird=t+2.3+Math.random()*5;
    }
    if(t>this.volume){
      this.volume=t+.28;
      const lift=clamp((pilot.z-17)/115,0,1);
      const b=.41*Math.sin(t*1.43)+.36*Math.cos(t*.819)+.18*Math.sin(t*3.7);
      this.low.frequency.setTargetAtTime(270+130*(1+b)+134*lift-120*frost,t,.41);
      this.breeze.gain.setTargetAtTime(.186+.064*b+.146*lift+.111*frost,t,.45);
      this.rustle.gain.setTargetAtTime((1-frost)*(.022+.016*b),t,.3);
    }
    if(pilot.mode==='walk'){
      const v=len(pilot.vx,pilot.vy);
      this.stride+=dt*clamp(v*.76,0,3.15);
      if(this.stride>1){this.foot(t+.016,frost);this.stride=0;}
    }
  }
}
