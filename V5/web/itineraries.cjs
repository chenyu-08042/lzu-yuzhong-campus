// The walk graph, rather than the high-resolution comparison map, is the
// only geometric dependency for the 42 itineraries in the live player.
'use strict';
function routes(guide,roads,pilot,add){
  const places=guide.places;
  const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
  function journey(id,name,desc,keys){
    const line=[],stops=[];
    for(const k of keys){
      const stop=places[k-1],goal=stop.pose.slice(0,2);
      const path=!line.length?[goal]:pilot.route.campus(line.at(-1),goal);
      if(stop.fly||!path.length||dist(path.at(-1),goal)>.25)throw Error(name+' → '+stop.name);
      line.push(...path);
      stops.push([line.length-1,stop.name]);
    }
    add('跨区步行',id,name,desc,line,stops);
  }
  journey('west','从东门到萃英山脚','从校名墙前出发，经过至公楼东草坪、昆仑堂东侧和安亭大道西段。折线按漫游寻路计算，绕过楼体。',[2,1,4,36,50]);
  journey('north','东西两座田径场','从东区跑道到体育馆，经过闻欣堂、嘉禾苑和玉树苑，最后进入西区田径场。',[13,14,17,15,16,12]);
  journey('south','从南区公寓到教学区','从研究生公寓经紫芝苑、南操场到秦岭堂，再过中轴线前往天山堂。',[48,22,45,25,5]);
  journey('ridge','三段上山路','沿山脊步道经过山腰观景台登顶。山路是模型中设计的路线，不能用于实地登山。',[50,20,52,51]);
  journey('town','从东门到夏官营','经学府大道和过谷桥到街市。外围的路网和街面高差为概略重建。',[2,33,39,35]);
  journey('axis','穿过东门和群雕广场','从学府大道经校徽花坛南侧，绕过门墙，穿过群雕广场走到东草坪。',[33,2,29,3,1]);
  for(const [key,title,desc,reverse] of [
    ['shuzhi','树帜大道','从东向西经过至公楼北面和天山堂，沿教学区北侧的道路到贺兰堂。',true],
    ['anting','安亭大道','从教学区向西，经过南区连廊、博物馆北侧，再沿西接段上坡。',true],
    ['disheng','迪生大道','从安亭大道的岔口转向南，再沿博物馆附近的弯道向东。',false],
    ['longji','隆基大道','从东向西，经过体育馆、将军院、闻欣堂和北侧居住区。',false],
  ]){
    const found=roads.find(r=>r.name.startsWith(title));
    if(!found)throw Error(title);
    const line=reverse?found.points.slice().reverse():found.points;
    add('主干道',key,title,desc,line,[],found.width);
  }
  for(const [k,p] of places.entries()){
    for(const [j,w] of p.walks.entries()){
      const category=['走台阶','走坡道'].includes(w.name)?'楼前入口':'步行分段';
      const note=k===16&&j===2?'从礼堂门前穿过隆基大道，走入场间通道。南侧球场用途与排列为推定，待现场核实。':category==='楼前入口'?'从路旁沿'+w.name.slice(1)+'到门前平台。图上为行走脚底的连续支撑高度，网格插值会把阶缘显示为短斜线。':p.note;
      add(category,'walk-'+(k+1)+'-'+(j+1),p.name+' · '+w.name,note,w.line);
    }
  }
}
module.exports=routes;

if(require.main===module){
  const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
  process.chdir(path.resolve(__dirname,'..'));
  const code=['loader','engine','movement'].map(k=>fs.readFileSync('web/'+k+'.js','utf8')).join('\n');
  const [decode,Packet,Layer,Driver]=vm.runInThisContext(code+'\n[inflate,Pack,WalkLayer,Pilot]');
  const nav=new Layer(new Packet(decode(fs.readFileSync('work/pack/walk.pack'))));
  const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
  const guide=read('work/guide.json'),roads=read('work/road_network.json').segments;
  const collected=[];
  const q=t=>+t.toFixed(4);
  routes(guide,roads,new Driver(nav,{speed:1,fov:75}),(kind,id,name,desc,path)=>{
    const line=path.map(([x,y])=>[q(x),q(y)]).filter(([x,y],j)=>!j||Math.hypot(x-path[j-1][0],y-path[j-1][1])>.0002);
    if(line.length<2)throw Error(id+' empty');
    collected.push({kind,id,name,line});
  });
  process.stdout.write(JSON.stringify(collected));
}
