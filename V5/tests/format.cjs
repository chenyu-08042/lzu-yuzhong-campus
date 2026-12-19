// Run against a set of 30 and 60 Hz outputs or a short rehearsal MP4.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const fn=vm.runInThisContext(fs.readFileSync('web/cinema/format.js','utf8')+'\nsampleRateOf');
const cp=require('node:child_process');
(async()=>{
  for(const file of process.argv.slice(2)){
    const output=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-select_streams','v:0','-of','json','-show_streams',file]));
    const m=output.streams[0],rate=Number(m.avg_frame_rate.split('/')[0]);
    const disk={size:fs.statSync(file).size,slice(from,to){
      const fd=fs.openSync(file,'r'),bytes=Buffer.alloc(to-from);
      const n=fs.readSync(fd,bytes,0,to-from,from);fs.closeSync(fd);
      return new Blob([bytes.subarray(0,n)]);
    }};
    assert.equal(await fn(disk,+m.duration),rate);
    assert.equal(await fn(disk,+m.duration+1),0);
    console.log('Verified local video sample count',rate,file);
  }
  assert.equal(await fn(new Blob([new Uint8Array(50)]),96),0);
})().catch(e=>{console.error(e);process.exitCode=1;});
