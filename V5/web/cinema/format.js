// The two full-HD editions have identical height and duration but different
// frame rates. Read the number of samples on the video track only. No filename
// assumptions and no need to load the mdat of the master into a JS buffer.
async function sampleRateOf(file,seconds){
  const view=async(start,len)=>new DataView(await file.slice(start,start+len).arrayBuffer());
  const name=(v,i)=>String.fromCharCode(...new Uint8Array(v.buffer,i+4,4));
  function *children(v,lo,hi){
    for(let i=lo;i+8<=hi;){
      const size=v.getUint32(i);
      if(size<8||size>hi-i)return;
      yield [name(v,i),i+8,i+size];
      i+=size;
    }
  }
  function get(v,lo,hi,tag){
    for(const a of children(v,lo,hi))if(a[0]===tag)return a.slice(1);
    throw Error('未找到 '+tag);
  }
  for(let pos=0,n=0;pos+8<=file.size&&n<72;n++){
    const header=await view(pos,16);
    let size=header.getUint32(0),head=8;
    if(size===1){size=Number(header.getBigUint64(8));head=16;}
    if(!Number.isSafeInteger(size)||size<head||size>file.size-pos)break;
    if(name(header,0)==='moov'&&size<=8*1024*1024){
      const v=await view(pos+head,size-head);
      for(const [track,lo,hi] of children(v,0,v.byteLength)){
        if(track!=='trak')continue;
        const mdia=get(v,lo,hi,'mdia'),[a,b]=get(v,...mdia,'hdlr');
        if(a+12>b||name(v,a+4)!=='vide')continue;
        const minf=get(v,...mdia,'minf'),stbl=get(v,...minf,'stbl');
        const [c,d]=get(v,...stbl,'stsz');
        if(c+12>d)return 0;
        const count=v.getUint32(c+8);
        for(const hz of [30,60])if(Math.round(seconds*hz)===count)return hz;
        return 0;
      }
    }
    pos+=size;
  }
  return 0;
}
