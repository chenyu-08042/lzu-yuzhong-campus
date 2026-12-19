/* Projection-matched ray selection for the static modules. The broad phase
 * works in each node's translated and scaled model space. */
function visiblePart(view,clientX,clientY){
  const q=view.ray;
  if(!q||view.obj.length<2||!view.model)return -1;
  const box=view.canvas.getBoundingClientRect();
  const u=((clientX-box.left)/box.width*2-1)*q.sx;
  const v=(1-(clientY-box.top)/box.height*2)*q.sy;
  const dir=q.back.map((n,k)=>q.side[k]*u+q.top[k]*v-n);
  let best=1e20,answer=-1;
  for(const part of view.obj){
    const org=q.viewpoint.map((x,k)=>(x-part.move[k])/part.scale[k]);
    const d=dir.map((x,k)=>x/part.scale[k]);
    const [a,b,c]=d,[ox,oy,oz]=org;
    for(const primitive of part.node.prim){
      const id=primitive.attributes.POSITION;
      const ac=view.model.doc.accessors[id];
      let near=0,far=best;
      for(let k=0;k<3;k++){
        const inv=1/(Math.abs(d[k])>1e-15?d[k]:1e-15);
        const t0=(ac.min[k]-org[k])*inv,t1=(ac.max[k]-org[k])*inv;
        near=Math.max(near,Math.min(t0,t1));
        far=Math.min(far,Math.max(t0,t1));
      }
      if(far<near)continue;
      const pos=view.model.values(id),ix=view.model.values(primitive.indices);
      for(let k=0;k<ix.length;k+=3){
        const j=3*ix[k],m=3*ix[k+1],n=3*ix[k+2];
        const x=pos[j],y=pos[j+1],z=pos[j+2];
        const ex=pos[m]-x,ey=pos[m+1]-y,ez=pos[m+2]-z;
        const fx=pos[n]-x,fy=pos[n+1]-y,fz=pos[n+2]-z;
        const px=b*fz-c*fy,py=c*fx-a*fz,pz=a*fy-b*fx;
        const det=ex*px+ey*py+ez*pz;
        if(Math.abs(det)<1e-10)continue;
        const sx=ox-x,sy=oy-y,sz=oz-z;
        const bu=(sx*px+sy*py+sz*pz)/det;
        if(bu<0||bu>1)continue;
        const nx=sy*ez-sz*ey,ny=sz*ex-sx*ez,nz=sx*ey-sy*ex;
        const bv=(a*nx+b*ny+c*nz)/det;
        if(bv<0||bu+bv>1)continue;
        const t=(fx*nx+fy*ny+fz*nz)/det;
        if(t>q.near&&t<best){best=t;answer=part.node.i;}
      }
    }
  }
  return answer;
}
