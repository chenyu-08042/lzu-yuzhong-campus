// The walk graph, rather than the high-resolution comparison map, is the
// only geometric dependency for the 47 itineraries in the live player.
'use strict';
function routes(guide,roads,pilot,add){
  const places=guide.places;
  const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
  function journey(id,name,desc,keys){
    const line=[],stops=[];
    for(const k of keys){
      const stop=typeof k==='number'?places[k-1]:k,goal=stop.pose.slice(0,2);
      const path=!line.length||stop.direct?[goal]:pilot.route.campus(line.at(-1),goal);
      if(stop.fly||!path.length||dist(path.at(-1),goal)>.25)throw Error(name+' → '+stop.name);
      line.push(...path);
      // Continue up the real treads where the journey ends on a landing.
      if(stop.approach)line.push(...stop.approach.slice(1));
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
  const steps=places[16].walks[0].line;
  // Follow the red paving in field views 02–03, across the actual west
  // turn in model/faculty_lane.py. The general graph can approach the corner
  // from anywhere but would otherwise alternate sides of this straight road.
  const [west,next]=roads.find(r=>r.name==='隆基大道').points.slice(-2).reverse();
  const heading=Math.atan2(next[1]-west[1],next[0]-west[0]),c=Math.cos(heading),s=Math.sin(heading);
  const pt=(east,offset)=>[east+offset*s,west[1]+(east-west[0])*s/c-offset*c];
  const curb=[];
  for(let k=0;k<=8;k++){
    const a=k*Math.PI/16,r=10.18-4.8;
    curb.push(pt(west[0]+(8.1-r*Math.cos(a))*c,10.18-r*Math.sin(a)));
  }
  const crossing=[pt(-194.20,4.8),pt(-193.35,4.47),pt(-193.05,3.7),
    pt(-193.05,-3.65),pt(-192.73,-4.40),pt(-191.96,-4.72)];
  journey('juyuan','出菊园，沿隆基大道到闻欣堂','从公寓前转入隆基大道西段的红砖人行道。迎面是减速带，老教工宿舍在左，低平房和温室在右。沿下坡走到斑马线，过街顺着北侧人行道走上礼堂正阶。',[
    56,{name:'隆基大道西段',pose:curb[0],approach:curb},
    {name:'老教工宿舍',pose:pt(-283,4.8),direct:true},
    {name:'通往闻欣堂的路口',pose:crossing[0],approach:crossing,direct:true},
    {name:'闻欣堂正门平台',pose:steps[2],approach:steps.slice(2),direct:true}
  ]);
  journey('winter','雪后走访 · 从羽网到砖拱','从闻欣堂西侧沿教学区向东。经过贺兰堂、两楼之间的展翅雕塑与天山堂，穿过草坪到秦岭堂，再向西走到红砖拱廊。',[55,17,26,28,5,25,7]);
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
      const note=k===16&&j>=2?(j===2?'从礼堂前往左拐，沿侧翼走到西侧露天的简易羽毛球架。':'沿东翼走到绿色围网西边，穿过两扇小门进入蓝色匹克球场。'):category==='楼前入口'?'从路旁沿'+w.name.slice(1)+'到门前平台。图上为行走脚底的连续支撑高度，网格插值会把阶缘显示为短斜线。':p.note;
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
