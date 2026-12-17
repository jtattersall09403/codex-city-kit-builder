import * as T from 'three';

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
 let local=null,request=null,markers=false,far=false;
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
  request?.abort();request=null;
  if(!local)return;
  local.scene.traverse(o=>{
   o.geometry?.dispose();
   if(o.isLineSegments)o.material.dispose();
   o.shadow?.dispose();
  });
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
  for(const [i,buffer] of [near,distant].entries()){
   const cache=new Map();
   for(const [key,x,y,z,a,section,sx,sy,sz] of city.layout){
    if(!cache.has(key)){
     const g=geometry(key,buffer,i,city);
     soil?.single(g,key,section,record.shell);
     cache.set(key,g);
    }
    const mesh=new T.Mesh(cache.get(key),materialList);
    mesh.position.set(x,y,z);mesh.rotation.z=a;mesh.scale.set(sx,sy,sz);
    mesh.name=key;mesh.castShadow=mesh.receiveShadow=true;levels[i].add(mesh);
   }
  }
  const fill=new T.HemisphereLight(0xe3efff,0xc1a583,1.02);
  fill.position.set(0,0,1);scene.add(fill);
  const fixtures=new T.Group();
  scene.add(fixtures);
  for(const spec of record.lights){
   const power=spec.watts*.078;
   const light=new T.PointLight(new T.Color(...spec.color),power,Math.max(6,Math.sqrt(spec.watts)*1.6),2);
   light.position.fromArray(spec.position);fixtures.add(light);
  }
  // Reserve markers only. Nothing is added to the exported mesh.
  for(const item of record.reserves||record.reserve||[]){
   const pos=item.position||item.centre,size=item.extent||item.size;
   if(!Array.isArray(pos)||!Array.isArray(size))continue;
   const box=new T.BoxGeometry(...size);
   const lines=new T.LineSegments(new T.EdgesGeometry(box),new T.LineBasicMaterial({color:0xffd676,toneMapped:false}));
   box.dispose();lines.name=item.role||item.use;lines.position.fromArray(pos);lines.rotation.z=pos[3]||0;
   lines.position.z+=size[2]/2;boxes.add(lines);
  }
  return {record,scene,views,levels,boxes,fill,fixtures};
 }
 function update(neutral){
  if(!local)return;
  local.levels[0].visible=!far;local.levels[1].visible=far;local.boxes.visible=markers;
  local.fill.intensity=neutral?3:1.02;
  local.fixtures.visible=!neutral;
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
  update(neutral);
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
