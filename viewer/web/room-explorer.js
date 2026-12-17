import * as T from 'three';

// Bake two gently varying directional fields in room coordinates, one for
// windows and one for fixtures. Cost at draw time is independent of lamp count.
const constrained=()=>(navigator.deviceMemory||8)<=4||matchMedia('(pointer:coarse)').matches;
function lightField(city,specs){
 const shell=new T.Box3(),walls=[];
 const unit=new T.Box3(new T.Vector3(-1,-1,-1),new T.Vector3(1,1,1));
 for(const [key,x,y,z,a,,sx,sy,sz] of city.layout){
  const frame=new T.Matrix4().makeRotationZ(a).scale(new T.Vector3(sx,sy,sz)).setPosition(x,y,z);
  for(const [u,v,w,X,Y,Z,...r] of city.pieces[key].hulls){
   if(Math.min(X,Y,Z)<=0)continue;
   const transform=new T.Matrix4().set(...r.slice(0,3),u,...r.slice(3,6),v,...r.slice(6,9),w,0,0,0,1)
    .scale(new T.Vector3(X/2,Y/2,Z/2)).premultiply(frame);
   const bounds=unit.clone().applyMatrix4(transform);
   shell.union(bounds);walls.push({bounds,inverse:transform.invert().elements});
  }
 }
 for(const s of specs)shell.expandByPoint(new T.Vector3(...s.position));
 if(shell.isEmpty())shell.expandByPoint(new T.Vector3());
 shell.expandByScalar(.63);
 const span=shell.getSize(new T.Vector3()),base=shell.min;
 // Cap both the CPU work and GPU allocation on large and narrow chambers.
 const compact=constrained();
 const step=Math.max(compact ? .34 : .25,Math.cbrt(span.x*span.y*span.z/(compact?53000:105000)),...span.toArray().map(x=>x/180));
 const [nx,ny,nz]=span.toArray().map(s=>Math.ceil(s/step));
 const pitch=step/3,X=3*nx,Y=3*ny,stride=X*Y,solid=new Uint8Array(stride*3*nz);
 for(const {bounds,inverse:t} of walls){
  const [x0,y0,z0]=bounds.min.clone().sub(base).divideScalar(pitch).floor().toArray();
  const [x1,y1,z1]=bounds.max.clone().sub(base).divideScalar(pitch).ceil().toArray();
  // Give a very thin door or partition at least one voxel of thickness.
  const pad=[0,1,2].map(i=>Math.max(1,.51*pitch*Math.hypot(t[i],t[i+4],t[i+8])));
  for(let k=z0;k<z1;k++)for(let j=y0;j<y1;j++)for(let i=x0;i<x1;i++){
   const x=base.x+(i+.5)*pitch,y=base.y+(j+.5)*pitch,z=base.z+(k+.5)*pitch;
   if(Math.abs(t[0]*x+t[4]*y+t[8]*z+t[12])<=pad[0]&&
      Math.abs(t[1]*x+t[5]*y+t[9]*z+t[13])<=pad[1]&&
      Math.abs(t[2]*x+t[6]*y+t[10]*z+t[14])<=pad[2])solid[k*stride+j*X+i]=1;
  }
 }
 const count=nx*ny*nz;
 function bake(area){
  const rgb=new Float32Array(count*4),moment=new Float32Array(count*4);
  for(const s of specs){
   if(Boolean(s.direction)!==area||!(s.watts>0))continue;
   const [a,b,c]=new T.Vector3(...s.position).sub(base).divideScalar(step).toArray();
   const [u,v,w]=area?new T.Vector3(...s.direction).normalize().toArray():[0,0,0];
   const radius=Math.min(15,Math.max(6,1.6*Math.sqrt(s.watts)))/step;
   const start=a*3,middle=b*3,top=c*3;
   const power=s.watts*.078/(step*step);
   const softness=Math.max(.035,(s.size||.25)*(s.sizeY||s.size||.25)*.14)/(step*step);
   for(let k=Math.max(0,Math.floor(c-radius));k<Math.min(nz,c+radius);k++)
   for(let j=Math.max(0,Math.floor(b-radius));j<Math.min(ny,b+radius);j++)
   for(let i=Math.max(0,Math.floor(a-radius));i<Math.min(nx,a+radius);i++){
    const x=a-i-.5,y=b-j-.5,z=c-k-.5,d2=x*x+y*y+z*z;
    if(d2>=radius*radius||d2<1e-8)continue;
    const d=Math.sqrt(d2),cos=area?-(x*u+y*v+z*w)/d:1;
    if(cos<=0)continue;
    const falloff=1-(d2/(radius*radius))**2;
    const value=power*falloff*falloff*(area ? .39+1.2*cos : 1)/(d2+softness);
    if(value<.003)continue;
    // March to a probe, skipping only the emitter's own contact skin.
    const n=Math.ceil(3.25*d),dx=x*3/n,dy=y*3/n,dz=z*3/n;
    let blocked=false;
    for(let q=1;q<=n;q++){
     if(solid[((top-dz*q)|0)*stride+((middle-dy*q)|0)*X+((start-dx*q)|0)]){
      blocked=true;break;
     }
    }
    if(blocked)continue;
    const index=4*((k*ny+j)*nx+i);
    rgb[index]+=value*s.color[0];rgb[index+1]+=value*s.color[1];rgb[index+2]+=value*s.color[2];
    rgb[index+3]+=value;
    moment[index]+=value*x/d;moment[index+1]+=value*y/d;moment[index+2]+=value*z/d;
   }
  }
  function texture(data){
   let storage;
   if(typeof Float16Array!=='undefined')storage=new Uint16Array(new Float16Array(data).buffer);
   else{
    storage=new Uint16Array(data.length);
    for(let i=0;i<data.length;i++)storage[i]=T.DataUtils.toHalfFloat(data[i]);
   }
   const tex=new T.Data3DTexture(storage,nx,ny,nz);
   tex.type=T.HalfFloatType;tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
   return tex;
  }
  return [texture(rgb),texture(moment)];
 }
 const [day,sky]=bake(true),[fire,flame]=bake(false);
 const uniforms={roomDay:{value:day},roomSky:{value:sky},roomFire:{value:fire},roomFlame:{value:flame},
  roomOrigin:{value:base},roomScale:{value:new T.Vector3(1/nx,1/ny,1/nz).divideScalar(step)},roomStep:{value:step},roomGain:{value:1}};
 return {uniforms,dispose(){for(const t of [day,sky,fire,flame])t.dispose()}};
}
const lighting=`
uniform highp sampler3D roomDay,roomSky,roomFire,roomFlame;
uniform vec3 roomOrigin,roomScale;
uniform float roomStep,roomGain;
`;
const illumination=`
vec3 samplePos=cameraPosition+(.63*roomStep*nonPerturbedNormal-vViewPosition)*mat3(viewMatrix);
vec3 roomUV=(samplePos-roomOrigin)*roomScale;
for(int source=0;source<2;source++){
 vec4 energy=source==0?texture(roomDay,roomUV):texture(roomFire,roomUV);
 vec3 moment=source==0?texture(roomSky,roomUV).xyz:texture(roomFlame,roomUV).xyz;
 float weight=length(moment);
 float share=min(1.,weight/max(energy.w,.0001));
 irradiance+=roomGain*(.18+(1.-share)*.27)*energy.rgb;
 if(weight>.0001){
  IncidentLight lamp;
  lamp.direction=mat3(viewMatrix)*moment/weight;
  lamp.color=roomGain*share*energy.rgb;
  lamp.visible=true;
  RE_Direct(lamp,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
 }
}
`;
function roomMaterials(materials,field){
 return Object.entries(materials).map(([name,original])=>{
  const mat=original.clone(),compile=original.onBeforeCompile;
  mat.defines={...original.defines};
  mat.defaultAttributeValues=original.defaultAttributeValues;
  const key=original.customProgramCacheKey();
  mat.customProgramCacheKey=()=>key+'-room-probes-1'+(name==='quarry'?'-glass':'');
  mat.onBeforeCompile=(shader,renderer)=>{
   compile.call(mat,shader,renderer);
   Object.assign(shader.uniforms,field.uniforms);
   shader.fragmentShader=lighting+shader.fragmentShader.replace('#include <lights_fragment_end>',illumination+'\n#include <lights_fragment_end>');
   if(name==='quarry')shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>',
    '#include <emissivemap_fragment>\n totalEmissiveRadiance+=roomGain*diffuseColor.rgb*2.18;');
  };
  return mat;
 });
}

const label=s=>s.replace(/([a-z])([A-Z])/g,'$1 $2');
const byID=id=>document.getElementById(id);
async function load(path,signal,binary=false){
 const response=await fetch(path,{signal});
 if(!response.ok)throw new Error('Missing room data');
 return binary?response.arrayBuffer():response.json();
}

// One independent local scene at a time. The exterior owns the shared textures.
export function createRooms({geometry,materials,schedule,go,drawer,soil}){
 const catalogue=new Map();
 let local=null,request=null,markers=false,far=false,motion=null;
 function setLevel(){
  local.levels[0].visible=!far;local.levels[1].visible=far;
 }
 function preview(event){
  if(!local||far||!local.slow||!local.record.triangles[1])return;
  if(event.type==='pointermove'&&!event.buttons&&event.pointerType!=='touch')return;
  clearTimeout(motion);
  motion=setTimeout(()=>{motion=null;schedule()},135);
  schedule();
 }
 // Use an existing proxy only while actively orbiting or zooming on a slow
 // device. The manual distant view and the chosen still camera take priority.
 for(const type of ['pointermove','wheel'])byID('world')?.addEventListener(type,preview,{passive:true,capture:true});
 async function init(){
  if(!window.available.rooms)return;
  try{
   const data=await load('rooms/index.json');
   for(const record of Object.values(data)){
    if(/^[A-Za-z0-9_-]+$/.test(record.shell)&&Object.keys(record.views||{}).length)catalogue.set(record.shell,record);
   }
  }catch{ /* Optional room set unavailable. Keep the exterior accessible. */ }
  byID('rooms').hidden=!catalogue.size;
 }
 function clear(){
  clearTimeout(motion);motion=null;
  request?.abort();request=null;
  if(!local)return;
  local.scene.traverse(o=>{
   o.geometry?.dispose();
   if(o.isLineSegments)o.material.dispose();
   o.shadow?.dispose();
  });
  local.field.dispose();
  for(const m of local.shaded)m.dispose();
  local=null;
 }
 function create(record,city,views,near,distant){
  const scene=new T.Scene(),levels=[new T.Group(),new T.Group()],boxes=new T.Group();
  scene.background=new T.Color(0x141c1e);
  scene.add(...levels,boxes);
  const materialList=Object.values(materials);
  for(const name of Object.keys(city.surfaces)){
   if(!materials[name])throw new Error('Unknown room surface '+name);
  }
  const field=lightField(city,record.lights),shaded=roomMaterials(materials,field);
  // Streaming owns the map lifetime, including replacement after context loss.
  let start=0,slowFrames=0,proxy=false;
  scene.onBeforeRender=renderer=>{
   if(!renderer.getRenderTarget()){
    start=performance.now();
    // Restrict the preview to this draw. Delayed texture probes and hit tests
    // must still see the requested mesh, even when the pointer stops mid-frame.
    proxy=motion!==null&&!far;
    if(proxy){levels[0].visible=false;levels[1].visible=true}
   }
   for(let i=0;i<shaded.length;i++)for(const key of ['map','normalMap','roughnessMap'])shaded[i][key]=materialList[i][key];
  };
  scene.onAfterRender=renderer=>{
   // This is a timing hint for submission pressure. Exclude offscreen probes.
   if(local?.scene!==scene||renderer.getRenderTarget()||far)return;
   if(proxy){setLevel();proxy=false;return}
   slowFrames=performance.now()-start>45?slowFrames+1:0;
   if(slowFrames>=2)local.slow=true;
  };
  for(const [i,buffer] of [near,distant].entries()){
   const cache=new Map();
   for(const [key,x,y,z,a,section,sx,sy,sz] of city.layout){
    if(!cache.has(key)){
     const g=geometry(key,buffer,i,city);
     soil?.single(g,key,section,record.shell);
     cache.set(key,g);
    }
    const mesh=new T.Mesh(cache.get(key),shaded);
    mesh.position.set(x,y,z);mesh.rotation.z=a;mesh.scale.set(sx,sy,sz);
    mesh.name=key;mesh.castShadow=mesh.receiveShadow=true;levels[i].add(mesh);
   }
  }
  const fill=new T.HemisphereLight(0xe3efff,0xc1a583,1.02);
  fill.position.set(0,0,1);scene.add(fill);
  // Reserve markers only. Nothing is added to the exported mesh.
  for(const item of record.reserves||record.reserve||[]){
   const pos=item.position||item.centre,size=item.extent||item.size;
   if(!Array.isArray(pos)||!Array.isArray(size))continue;
   const box=new T.BoxGeometry(...size);
   const lines=new T.LineSegments(new T.EdgesGeometry(box),new T.LineBasicMaterial({color:0xffd676,toneMapped:false}));
   box.dispose();lines.name=item.role||item.use;lines.position.fromArray(pos);lines.rotation.z=pos[3]||0;
   lines.position.z+=size[2]/2;boxes.add(lines);
  }
  return {record,scene,views,levels,boxes,fill,field,shaded,slow:constrained()};
 }
 function update(neutral){
  if(!local)return;
  setLevel();local.boxes.visible=markers;
  local.fill.intensity=neutral?3:1.64;
  local.field.uniforms.roomGain.value=neutral?0:1.22;
  schedule();
 }
 async function open(shell,view,neutral){
  request?.abort();
  const record=catalogue.get(shell);
  if(!record)throw new Error('Unknown room');
  if(local?.record!==record){
   const controller=new AbortController();
   request=controller;
   const base='rooms/'+record.shell+'/atlas/';
   const data=await Promise.all(['city.json','views.json','city0.bin','city1.bin'].map(file=>load(base+file,controller.signal,file.endsWith('.bin'))));
   if(controller.signal.aborted)return;
   const next=create(record,...data);
   clear();local=next;far=markers=false;
  }
  clearTimeout(motion);motion=null;update(neutral);
  const key=Object.hasOwn(local.views,view)?view:Object.keys(local.views)[0];
  return {record,key,pose:local.views[key],views:local.views};
 }
 function panel(neutral){
  drawer.innerHTML='<div class="room-head"><small>Interiors</small><button id="dismiss" aria-label="Close rooms panel">Close</button></div><label for="shell">Choose a room</label><select id="shell"></select><div id="room-info"></div>';
  byID('dismiss').onclick=()=>byID('rooms').click();
  const select=byID('shell');
  select.add(new Option('Select an interior','',true,true));
  for(const record of catalogue.values())select.add(new Option(record.name,record.shell));
  select.onchange=()=>{if(select.value)go('room/'+select.value)};
  if(!local){
   select.previousElementSibling.remove();select.remove();
   const list=byID('room-info');
   for(const record of catalogue.values()){
    const button=document.createElement('button'),count=document.createElement('small');
    button.className='room-pick';button.textContent=record.name;
    const n=Object.keys(record.views).length;
    count.textContent=n+(n===1?' view':' views');
    button.append(count);button.onclick=()=>go('room/'+record.shell);
    list.append(button);
   }
   return;
  }
  const {record,boxes}=local;
  select.options[0].disabled=true;select.value=record.shell;
  const details=byID('room-info');
  details.innerHTML='<small>Camera</small><div id="room-views"></div><hr><small>Model</small><p id="room-stats"></p><label><input id="room-far" type="checkbox"> Distant mesh</label><label id="marker-control"><input type="checkbox" id="room-markers"> Show reserved spaces</label><p id="spaces"></p><hr><small>Exterior connection</small><p id="room-slot"></p><button id="door-view">View entrance outside</button>';
  for(const view of Object.keys(local.views)){
   const button=document.createElement('button');
   button.textContent=label(view);
   button.onclick=()=>go('room/'+record.shell+'/'+view);
   if(byID('place').value==='room/'+record.shell+'/'+view)button.setAttribute('aria-current','true');
   byID('room-views').append(button);
  }
  function refresh(){
   const count=record.triangles[Number(far)];
   byID('room-stats').textContent=count.toLocaleString()+' triangles · '+record.boxes+' collision boxes';
   byID('spaces').textContent=markers?boxes.children.map(o=>label(o.name)).join(' · '):'';
   update(neutral());
  }
  byID('room-far').checked=far;
  byID('room-far').onchange=e=>{far=e.target.checked;refresh()};
  byID('marker-control').hidden=!boxes.children.length;
  byID('room-markers').checked=markers;
  byID('room-markers').onchange=e=>{markers=e.target.checked;refresh()};
  byID('room-slot').textContent=record.slot;
  byID('door-view').onclick=()=>go('entrance/'+record.shell);
  refresh();
 }
 return {catalogue,open,init,clear,panel,update,get scene(){return local?.scene},get model(){return local?.levels[Number(far)]}};
}
