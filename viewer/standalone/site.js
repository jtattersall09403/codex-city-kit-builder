import * as T from 'three';
import {OrbitControls} from './OrbitControls.js';
import {createTextureStream} from './texture-stream.js';

const $=id=>document.getElementById(id);
const camera=new T.PerspectiveCamera(48,1,.05,2000);
camera.up.set(0,0,1);
const controls=new OrbitControls(camera,$('world'));
controls.zoomToCursor=true;
controls.minDistance=.15;
const scene=new T.Scene(),sun=new T.DirectionalLight(0xffe2bc,2.2),ambient=new T.HemisphereLight(0xe4f2ff,0xac9475,.88);
ambient.position.set(0,0,1);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.normalBias=.035;
sun.shadow.bias=-.00015;
scene.add(sun,sun.target,ambient);
scene.background=new T.Color(0x9eb3ba);
const levels=[],parts=new Map(),materials=[],indices=new Map();
let renderer,stream,site,model,views,names,current,active,queued=false,pending=false,triangles=0;
const pretty=name=>name.replace(/_/g,' ').replace(/([a-z])([A-Z])/g,'$1 $2');
async function get(file){
 const response=await fetch(file);
 if(!response.ok)throw new Error('Missing file '+file);
 return file.endsWith('.bin')?response.arrayBuffer():response.json();
}
function status(){
 const label=pending?'Loading mesh':stream?.status();
 $('status').textContent=[site.clay?'Clay study':'',triangles.toLocaleString()+' triangles',label].filter(Boolean).join(' · ');
 if($('panel').hidden)return;
 $('geometry').textContent=site.placements.toLocaleString()+' placements · '+parts.size+' pieces · '+materials.length+' materials';
 if(!stream)return;
 const stats=stream.stats();
 $('memory').textContent=stats.allocatedMiB+' MiB of '+stats.budgetMiB+' MiB estimated map budget';
 $('files').replaceChildren(...stats.maps.filter(m=>m.width).map(m=>{
  const link=document.createElement('a');link.href=m.file;link.target='_blank';link.rel='noopener';
  const [name,channel]=m.file.split('.')[0].split('_');
  link.textContent=name+' '+(channel==='r'?'roughness':channel==='n'?'normal':'colour')+' · '+m.width+' / '+m.native+' px';
  return link;
 }));
}
function draw(){
 if(queued||!active)return;
 queued=true;
 requestAnimationFrame(()=>{
  queued=false;
  renderer.render(scene,camera);
  triangles=renderer.info.render.triangles;
  stream?.update(scene,camera,active);
  status();
 });
}
function resize(){
 renderer.setSize(innerWidth,innerHeight);
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
 draw();
}
function lamp(){
 const r=T.MathUtils.clamp(camera.position.distanceTo(controls.target)*1.15,9,450);
 sun.target.position.copy(controls.target);
 sun.position.copy(controls.target).add(new T.Vector3(-1,-1.2,2.2).multiplyScalar(r*2));
 Object.assign(sun.shadow.camera,{left:-r,right:r,bottom:-r,top:r,near:.1,far:r*12});
 sun.shadow.camera.updateProjectionMatrix();
 sun.shadow.needsUpdate=true;
}
function choose(name){
 if(!names.includes(name))name=names[0];
 const [eye,target,lens]=views[name];
 current=name;
 $('record').href='register.html?record='+encodeURIComponent('view/'+name);
 camera.position.fromArray(eye);
 controls.target.fromArray(target);
 camera.fov=T.MathUtils.radToDeg(2*Math.atan(lens<0?-lens/(2*camera.aspect*camera.position.distanceTo(controls.target)):18/(lens*Math.max(.8,camera.aspect))));
 camera.updateProjectionMatrix();controls.update();lamp();
 $('camera').value=name;
 $('location').textContent=pretty(name);
 history.replaceState(null,'','#'+encodeURIComponent(name));
 draw();
}
function fromHash(){
 try{choose(decodeURIComponent(location.hash.slice(1)))}catch{choose(names[0])}
}
function geometry(groups,buffer){
 const count=groups.reduce((n,g)=>n+g[2],0);
 const contiguous=groups.every(([,offset],i)=>!i||offset===groups[i-1][1]+32*groups[i-1][2]);
 const raw=contiguous?new Float32Array(buffer,groups[0][1],count*8):new Float32Array(count*8);
 const mesh=new T.BufferGeometry(),data=new T.InterleavedBuffer(raw,8);
 for(const [name,size,offset] of [['position',3,0],['normal',3,3],['uv',2,6]]){
  mesh.setAttribute(name,new T.InterleavedBufferAttribute(data,size,offset));
 }
 let i=0;
 for(const [material,offset,n] of groups){
  if(!contiguous)raw.set(new Float32Array(buffer,offset,n*8),i*8);
  mesh.addGroup(i,n,indices.get(material));i+=n;
 }
 return mesh;
}
async function level(index){
 if(!levels[index]){
  const buffer=await get('city'+index+'.bin');
  const group=new T.Group();
  for(const [key,transforms] of parts){
   const groups=model.pieces[key][index];
   if(!groups?.length)continue;
   const mesh=new T.InstancedMesh(geometry(groups,buffer),materials,transforms.length);
   mesh.name=key;mesh.receiveShadow=mesh.castShadow=true;
   transforms.forEach((matrix,i)=>mesh.setMatrixAt(i,matrix));
   group.add(mesh);
  }
  if(!group.children.length)throw new Error('No distant mesh available');
  levels[index]=group;scene.add(group);
 }
 if(active)active.visible=false;
 active=levels[index];active.visible=true;
 $('distance').setAttribute('aria-pressed',String(index===1));
 lamp();draw();
}
function bind(){
 $('previous').onclick=()=>choose(names[(names.indexOf(current)+names.length-1)%names.length]);
 $('next').onclick=()=>choose(names[(names.indexOf(current)+1)%names.length]);
 $('camera').onchange=e=>choose(e.target.value);
 $('reset').onclick=()=>choose(current);
 $('distance').onclick=async()=>{
  pending=true;$('distance').disabled=true;status();
  try{await level(active===levels[0]?1:0)}
  catch(error){$('progress').textContent=error.message;$('progress').hidden=false;setTimeout(()=>$('progress').hidden=true,3500)}
  finally{pending=false;$('distance').disabled=false;status()}
 };
 $('light').onclick=()=>{
  const on=$('light').getAttribute('aria-pressed')!=='true';
  $('light').setAttribute('aria-pressed',String(on));
  sun.intensity=on?1.05:2.2;ambient.intensity=on?2.1:.88;
  sun.color.setHex(on?0xffffff:0xffe2bc);
  ambient.color.setHex(on?0xffffff:0xe4f2ff);
  ambient.groundColor.setHex(on?0xd8d8d8:0xac9475);
  scene.environmentIntensity=on?0:.3;draw();
 };
 function panel(open){
  $('panel').hidden=!open;
  $('inspect').setAttribute('aria-expanded',String(open));status();
  $(open?'close':'inspect').focus();
 }
 $('inspect').onclick=()=>panel($('panel').hidden);
 $('close').onclick=()=>panel(false);
 $('world').ondblclick=e=>{
  const ray=new T.Raycaster();
  ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera);
  const hit=ray.intersectObjects(active.children)[0];
  if(hit){controls.target.copy(hit.point);controls.update();lamp();draw()}
 };
 controls.addEventListener('change',draw);
 controls.addEventListener('end',()=>{lamp();draw()});
 addEventListener('resize',resize);
 addEventListener('hashchange',fromHash);
 addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!$('panel').hidden)panel(false);
  if(e.target.tagName==='SELECT'||e.ctrlKey||e.altKey||e.metaKey)return;
  const k=e.key.toLowerCase();
  if(!['w','a','s','d','q','e'].includes(k))return;
  const v=camera.getWorldDirection(new T.Vector3());v.z=0;v.normalize();
  if(k==='a'||k==='d')v.cross(camera.up);
  if(k==='q'||k==='e')v.copy(camera.up);
  v.multiplyScalar((e.shiftKey?3:.48)*('asq'.includes(k)?-1:1));
  camera.position.add(v);controls.target.add(v);controls.update();lamp();draw();
 });
}
async function start(){
 [site,model,views]=await Promise.all(['site.json','city.json','views.json'].map(get));
 names=Object.keys(views);
 document.title=site.name+' · Site survey';$('name').textContent=site.name;
 $('numbers').textContent=site.houses+' houses · '+site.paths+' paths · '+names.length+' cameras';
 for(const key of names)$('camera').add(new Option(pretty(key),key));
 renderer=new T.WebGLRenderer({canvas:$('world'),antialias:true,powerPreference:'high-performance'});
 renderer.setPixelRatio(Math.min(1.6,devicePixelRatio));
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;sun.shadow.autoUpdate=false;
 resize();
 for(const [key,x,y,z,yaw,,sx,sy,sz] of model.layout){
  if(!parts.has(key))parts.set(key,[]);
  parts.get(key).push(new T.Matrix4().makeRotationZ(yaw).scale(new T.Vector3(sx,sy,sz)).setPosition(x,y,z));
 }
 const table={};
 for(const name of Object.keys(model.surfaces)){
  const p=site.profiles[name];
  if(!p&&!site.clay)continue;
  const material=site.clay?new T.MeshStandardMaterial({color:0xccc3b4,roughness:.84}):
   new T.MeshPhysicalMaterial({normalScale:new T.Vector2(p.normal,p.normal),roughness:1,metalness:p.metal,specularIntensity:2*p.specular});
  indices.set(name,materials.length);materials.push(material);table[name]=material;
 }
 if(!site.clay){
  stream=createTextureStream(renderer,table,draw,status);
  const {RGBELoader}=await import('./RGBELoader.js');
  new RGBELoader().load('sky.hdr',t=>{
   t.mapping=T.EquirectangularReflectionMapping;scene.environment=scene.background=t;
   scene.environmentIntensity=.3;scene.backgroundIntensity=.62;
   scene.backgroundRotation.x=scene.environmentRotation.x=Math.PI/2;draw();
  });
 }else $('maps').hidden=$('sky').hidden=true;
 await level(0);bind();fromHash();
 $('progress').hidden=true;
}
start().catch(error=>{
 console.error(error);
 $('progress').textContent='Could not load the site. '+error.message;
});
