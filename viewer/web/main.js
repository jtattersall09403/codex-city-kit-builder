import {geometryManifest,createGeometryStream,address,binary as open} from './geometry-stream.js';
import {createTextureStream} from './texture-stream.js';
import {createRooms} from './room-explorer.js';
import {createSoil} from './soil.js';
import * as T from 'three';
import {OrbitControls} from './OrbitControls.js';
import {RGBELoader} from './RGBELoader.js';
const $=id=>document.getElementById(id), drawer=$('drawer'), dest=$('place'), canvas=$('world');
const available=window.available;
$('gallery').hidden=!available.gallery;
$('routes').hidden=!available.paths;
$('review').hidden=!available.studies.length&&!available.register;
if(!available.studies.length)$('review').textContent='Register';
const scenes={Huddle:'Giovesse · at the hut doors',HighHuddle:'Giovesse · castle hamlet',RuinJoint:'Giovesse · masonry joint',FishBed:"Fish Court · scupper",CompanyBed:"Company Lane · drain",IronBed:"Jail Lane · iron cover",WheelBed:"North curtain · wheel guard",Footway:"North walk · pavement","AtCourt": "Records Court", "Writs": "Council writ board", "CourtCrest": "Hearing hall rosette", "CourtBell": "Session bell", "WardBase": "Stripped ducal pedestal", "IronDog": "Broken fixing", "WhiteStone": "Twyllbek fragments", "Recurved": "Ayleid petal collar", "LostCourt": "Plaza ruins", "CourtLeaf": "Court entrance", "CourtBay": "Portico passage",South:'The southern approach',West:'The estuary',North:'Beyond Giovesse',East:'East road',Plan:'City plan',Map:'600 m survey',StudyCity:'South gate',Street:'Blackwood Way',Court:'Governor’s court',Port:'Western docks',WatchwalkStudy:'Harbour · upper arcade',WatchwalkWalk:'Harbour · on the wall',WatchwalkEstuary:'Harbour · from the water',WatchwalkRoof:'Harbour · hip and eaves',WatchwalkOrders:'Harbour · carved capitals',WatchwalkTurn:'Harbour · tower stair',Waterline:'Quayside',Saxhleel:'Saxhleel quarter',Giovesse:'Castle Giovesse',Watch:'Gideon South Watch',Arena:'Arena',Twyllbek:'Twyllbek gardens',Lanes:'Pilgrim Lane',Hut1:'Giovesse · path house',Hut2:'Giovesse · porch house',Hut3:'Giovesse · long house',Lodge4:'Reed lodge',Reed4:'Reed threshold',Turn:'Backwater boardwalk',Track:'Walk the quay',Landing3:'Pier 3 · ascension',Lower3:'Pier 3 · descent',Coaster:'Soulrest coaster',Cabin:'Stern entrance',Board:'Boarding plank',Bow:'Carved stem',Fleet:'Harbour',Quay:'Along the quay',Shop:'Trading lane',CompanyStreet:'Toll Lane · factor’s house',BadgeSail:'Factor’s house · sail and star',ReverseBlade:'Factor’s house · reverse',BadgeCup:'Bathhouse · tankard',WaterTablet:'Water gate · reed carving',WaterClose:'Water gate · stone relief',Customs:'Customs office',Hoist:'Harbour crane',GaolHatch:'Giovesse · hatch',TwinStudy:'Visiting houseboat',Mooring1:'Backwater landing',Slip1:'Boardwalk steps',Steps:'Cloister lane',Heights:'The upper terraces',Terraces:'Waterfront elevation',Rise:'Lower flight',Climb:'Upper flight',Arc:'Corner gallery',Font:'The public basin',Chapel:'Dibellaseum',CloisterWalk:'Cloister walk',Lily:'Lily hangings',Newel:'Corner post',Finial:'Crown and rail',Lip:'Cove and lip',Joint:'Housed rail',Linen:'Linen Row',Herbs:'Herbalists Row',RowSky:'Party walls',InnerQuay:'Inner quay',CastleBank:'Castle bank',MarketTurn:'Market passage',StreetEdge:'Scriptorium',Boot:'Rain channel',RiseMerge:'Upper junction'};
function cityDestinations(){
 dest.replaceChildren();
 for(const [k,v] of Object.entries(scenes))dest.add(new Option(v,k));
}
cityDestinations();
const scene=new T.Scene(),district=new T.Group(),solo=new T.Group();
scene.add(district,solo);
const camera=new T.PerspectiveCamera(42,innerWidth/innerHeight,.08,1600);camera.up.set(0,0,1);
const controls=new OrbitControls(camera,canvas);controls.maxDistance=860;controls.minDistance=.25;controls.screenSpacePanning=true;controls.maxPolarAngle=Math.PI*.993;controls.zoomToCursor=true;
const sun=new T.DirectionalLight(0xffe3bd,2.03),fill=new T.HemisphereLight(0xe2eeff,0x997b61,1.09);
fill.position.set(0,0,1);scene.add(sun,fill,sun.target);sun.castShadow=true;
const cloud=0x9cabb4;scene.background=new T.Color(cloud);scene.fog=new T.FogExp2(cloud,.00154);
let renderer,textures,views={},model,materials={},neutral=false,display='scene',selected='Throat',queued=false,showing='',busy=true;
let stream,cityBytes,farOnly=false;
let exitView='South',selection='',navigation=0,loadDistrict,districtPromise;
const soil=createSoil(schedule);
const rooms=createRooms({geometry,materials,schedule,go,drawer,soil});
const meshes={},batches=[],keys=new Set(),base=new T.Vector3();
function schedule(){if(queued||!renderer||busy)return;queued=true;requestAnimationFrame(()=>{queued=false;refresh();const active=display==='room'?rooms.scene:scene;
 renderer.render(active,camera);textures?.update(active,camera,display==='room'?rooms.model:display==='kit'?solo:district);
 $('data').textContent=(display==='kit'?'Near mesh':Math.round(camera.position.distanceTo(controls.target))+' m to focus')+'   ·   '+renderer.info.render.triangles.toLocaleString()+' submitted triangles';updateStatus();});}
function updateStatus(){
 const status=[display==='scene'&&(farOnly?'Distant preview only':stream?.status()),textures?.status()].filter(Boolean).join(' · ');
 $('stream').textContent=status;$('stream').hidden=!status;
 const table=$('surfaces');
 if(!table||!textures||$('key').hidden)return;
 const stats=textures.stats();
 $('usage').textContent=stats.allocatedMiB+' MiB of '+stats.budgetMiB+' MiB estimated map budget';
 const links=[];
 for(const m of stats.maps.filter(m=>m.width>0).sort((a,b)=>b.width-a.width||a.file.localeCompare(b.file))){
  const a=document.createElement('a');
  a.href=address(m.file);a.target='_blank';a.rel='noopener';
  const [name,type]=m.file.split('.')[0].split('_');
  a.textContent=name+' '+(type==='r'?'roughness':type==='n'?'normal':'colour')+' · '+m.width+' / '+m.native+' px';
  links.push(a);
 }
 table.replaceChildren(...links);
}
function resize(){camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer?.setSize(innerWidth,innerHeight);schedule();}
addEventListener('resize',resize);
function lamps(){
 const radius=display==='kit'?Math.max(12,camera.position.length()):Math.max(35,Math.min(330,camera.position.distanceTo(controls.target)*.86));
 Object.assign(sun.shadow.camera,{left:-radius,right:radius,top:radius,bottom:-radius,near:.2,far:1050});sun.shadow.camera.updateProjectionMatrix();
 sun.position.copy(controls.target).add(new T.Vector3(-210,-239,405));sun.target.position.copy(controls.target);sun.shadow.needsUpdate=true;
}
function focus(p,c,lens){
 camera.near=display==='room' ? .022 : .08;camera.position.fromArray(p);controls.target.fromArray(c);
 if(camera.aspect<1&&lens>0&&display==='scene')camera.position.sub(controls.target).multiplyScalar(1.6).add(controls.target);
 camera.fov=lens<0?T.MathUtils.radToDeg(2*Math.atan(-lens/2/camera.aspect/camera.position.distanceTo(controls.target))):T.MathUtils.radToDeg(2*Math.atan(18/lens/Math.max(.8,camera.aspect)));
 camera.updateProjectionMatrix();controls.update();lamps();schedule();
}
let noticeTimer;
function notice(text){
 clearTimeout(noticeTimer);$('notice').textContent=text;$('notice').hidden=false;
 noticeTimer=setTimeout(()=>$('notice').hidden=true,4500);
}
function selectLocation(key){
 selection=key;dest.value=key;
 if(location.hash.slice(1)!==key)location.hash=key;
}
async function go(k){
 const request=++navigation;stream?.cancelKit();
 if(k==='room'&&rooms.catalogue.size)k='room/'+rooms.catalogue.keys().next().value;
 const [mode,shell,view]=k.split('/'),record=rooms.catalogue.get(shell);
 if(mode==='room'&&record&&renderer){
  if(display==='kit')display='scene';
  if(showing&&showing!=='rooms')panel();
  clearPath();$('busy').hidden=false;$('progress').textContent='Loading '+record.name;
  try{
   const result=await rooms.open(shell,view,neutral);
   if(!result||request!==navigation)return;
   stream?.clear();solo.clear();display='room';district.visible=false;solo.visible=false;
   $('still').hidden=true;$('outside').hidden=false;$('outside').textContent='Return to city';$('outside').onclick=()=>go(exitView);
   if(showing!=='rooms')$('key').hidden=true;
   $('caption').textContent=record.name+' · '+result.key.replace(/([a-z])([A-Z])/g,'$1 $2');
   dest.replaceChildren();
   for(const name of Object.keys(result.views))dest.add(new Option(name.replace(/([a-z])([A-Z])/g,'$1 $2'),'room/'+shell+'/'+name));
   selectLocation('room/'+shell+'/'+result.key);
   $('busy').hidden=true;
   if(showing==='rooms'){
    if(matchMedia('(max-width:730px)').matches){panel();$('rooms').focus()}
    else rooms.panel(()=>neutral);
   }
   focus(...result.pose);return;
  }catch(error){
   if(request!==navigation)return;
   notice('This room is unavailable. Returning to the district.');
   k=exitView;
  }
 }
 if(!Object.hasOwn(scenes,k)&&!(mode==='entrance'&&record)){
  if(mode==='room'||mode==='entrance')notice('This interior is unavailable in this survey.');
  k='South';
 }
 if(renderer&&loadDistrict&&!district.children.length){
  $('busy').hidden=false;$('progress').textContent='Loading the district';
  try{await (districtPromise??=loadDistrict())}
  catch(error){
   districtPromise=null;$('busy').hidden=true;
   notice('District data unavailable. Reload to try again.');return;
  }
  if(request!==navigation)return;
 }
 rooms.clear();solo.clear();display='scene';district.visible=true;solo.visible=false;
 $('busy').hidden=true;
 if(['kit','routes','rooms'].includes(showing))panel();
 cityDestinations();
 const entrance=mode==='entrance'&&record;
 if(entrance)dest.add(new Option(record.name+' · entrance',k));
 exitView=k;selectLocation(k);
 $('outside').hidden=!entrance;
 $('outside').textContent=entrance?'Enter room':'Return to city';
 $('outside').onclick=()=>go(entrance?'room/'+record.shell:exitView);
 $('caption').textContent=entrance?record.name+' · entrance':scenes[k];
 $('still').hidden=!available.stills.includes(k);if(!$('still').hidden)$('still').src=k+'.jpg';
 if(entrance){
  const [x,y,z,a]=record.exteriorPose,hatch=record.door==='Hatch',d=hatch?1.24:2.6;
  focus([x+d*Math.sin(a),y-d*Math.cos(a),z+1.56],[x,y,z+(hatch ? .04 : 1.14)],24);
 }else if(renderer&&views[k])focus(...views[k]);
}
$('outside').onclick=()=>go(exitView);
window.addEventListener('hashchange',()=>{if(!busy&&selection!==location.hash.slice(1))go(location.hash.slice(1))});
function move(d){let n=dest.length;go(dest.options[(dest.selectedIndex+d+n)%n].value);}
dest.onchange=()=>go(dest.value);$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
$('reset').onclick=()=>display==='kit'?piece(selected):go(dest.value);
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen?.();
$('light').onclick=()=>{neutral=!neutral;rooms.update(neutral);sun.intensity=neutral?1.07:2.03;fill.intensity=neutral?2.22:1.09;scene.fog=neutral?null:new T.FogExp2(cloud,.00154);$('light').textContent=neutral?'Neutral':'Light';$('light').classList.toggle('active',neutral);schedule()};
$('help').onclick=()=>{let t=$('key');t.hidden=!t.hidden;t.innerHTML='<small>Navigation</small><p>Drag to orbit. Right-drag or use two fingers to pan. Scroll or pinch to zoom. Double-click a surface to centre it.</p><p>Move with W A S D. Rise with E and descend with Q. Hold Shift for speed. Reset restores this view.</p><p>Light toggles neutral inspection. Kit isolates individual meshes. Rooms opens local interiors. Choose another camera below or return to the city. Studies opens the reference comparison.</p><details><summary>Surface maps</summary><p id="usage"></p><p>Loaded width / source width. Move closer for finer detail. Open a map at its original size.'+(available.mapLimit?' This copy serves maps up to '+available.mapLimit+' px.':'')+'</p><div id="surfaces"></div></details><span id="credits">Sky · Kloofendal 48d, Poly Haven · CC0</span>';updateStatus()};
function exists(k){return Boolean(model?.pieces[k]?.[0]?.length)}
async function piece(k){
 if(!exists(k)||farOnly||!district.children.length)return;
 const request=++navigation;selected=k;display='kit';district.visible=false;solo.visible=true;solo.clear();
 const mark=k.startsWith('Mark'),board=Object.values(available.boards).includes(k);
 const paired=mark||board,parts=[k];
 $('fittings').hidden=!paired;
 if(paired){
  if(mark)$('emblem').value=k;
  if(k==='MarkTopal')$('board').value='GuildBoard';
  if(board&&k!=='GuildBoard'&&$('emblem').value==='MarkTopal')$('emblem').value='';
  if(board)$('board').value=k;
  const extra=mark?$('board').value:$('emblem').value;
  if(exists(extra))parts.push(extra);
  const name=$('emblem').value.slice(4);
  $('services').textContent=available.emblems[name]?.split(' ').join(' · ')||'Plain board';
 }
 if(stream){
  $('busy').hidden=false;$('progress').textContent='Loading '+k;
  const ready=await stream.isolate(parts);
  if(request!==navigation||display!=='kit')return;
  $('busy').hidden=true;
  if(!ready){notice('Near mesh unavailable.');go(exitView);return}
 }
 for(const name of parts){
  soil.single(meshes[name],name);
  const m=new T.Mesh(meshes[name],Object.values(materials));m.castShadow=m.receiveShadow=true;solo.add(m);
 }
 const box=new T.Box3().setFromObject(solo),c=box.getCenter(new T.Vector3()),size=box.getSize(new T.Vector3()),r=size.length()*1.19;
 $('caption').textContent=k;$('stats').innerHTML='<p>'+size.toArray().map(x=>x.toFixed(2)).join(' × ')+' m</p><p>'+model.layout.filter(v=>v[0]===k).length+' placements · '+model.pieces[k].hulls.length+' collision proxies</p><small>Triangles</small><p>'+['0','1'].map((l,i)=>['Near ','Far '][i]+model.pieces[k][l].reduce((a,g)=>a+g[2]/3,0).toLocaleString()).join(' &nbsp;·&nbsp; ')+'</p>';
 focus(c.clone().add((paired?new T.Vector3(1.03,-.44,.09):new T.Vector3(.57,-1.28,.48)).multiplyScalar(r)).toArray(),c.toArray(),34);
}
function panel(k=''){
 if(k==='rooms'&&display==='kit'){
  go(exitView).then(()=>panel('rooms'));return;
 }
 if((k==='kit'||k==='routes')&&!district.children.length&&display!=='room')return;

 if(display==='room'&&['routes','kit'].includes(k)){
  go(exitView).then(()=>{if(display==='scene')panel(k)});return;
 }
 clearPath();const old=showing;showing=old===k?'':k;drawer.hidden=!showing;for(const id of ['kit','review','routes','rooms'])$(id).classList.toggle('active',showing===id);
 $('rooms').setAttribute('aria-expanded',String(showing==='rooms'));
 if(showing==='rooms'){rooms.panel(()=>neutral);return}
 if(old==='kit'&&display==='kit')go(dest.value);
 if(showing==='kit'&&model){
  drawer.innerHTML='<small>Component library</small><h2>Inspect a piece</h2><select aria-label="Piece" id="part"></select><section hidden id="fittings"><small>Board</small><select aria-label="Sign board" id="board"></select><small>Emblem</small><select aria-label="Emblem" id="emblem"></select><p id="services"></p><small>Selected part</small></section><div id="stats"></div><hr><button id="back">Return to district</button>';
  for(const [label,key] of Object.entries(available.boards))if(exists(key))$('board').add(new Option(label,key));
  $('emblem').add(new Option('Plain',''));
  for(const name of Object.keys(available.emblems))if(exists('Mark'+name))$('emblem').add(new Option(name,'Mark'+name));
  $('board').onchange=$('emblem').onchange=e=>{
   const k=e.target.value||$('board').value;$('part').value=k;piece(k);
  };
  const select=$('part');for(const key of Object.keys(model.pieces).filter(x=>exists(x)&&!x.startsWith("Lane")).sort())select.add(new Option(key,key));select.value=selected;select.onchange=()=>piece(select.value);$('back').onclick=()=>panel();piece(selected);
 }else if(showing==='review'){
  drawer.innerHTML='<a id="register" target="_blank">Field register ↗</a><h2>Visual comparisons</h2><select id="study" aria-label="Comparison"><option value="footway">Raised footway</option><option value="finial">Balcony corner</option><option value="cloister">Cloister</option><option value="house">Town house</option><option value="terraces">Roofscape over the quay</option><option value="wharf">Working quay</option><option value="shop">Trading lane</option><option value="twin">Twin hulls</option><option value="coaster">Soulrest coaster</option><option value="gate">South gate</option><option value="court">Governor’s court</option><option value="lodge">Reed lodge</option><option value="hamlet">Giovesse hamlet</option></select><p>Generated study on the left, Blender render on the right. Select a region for a 3× crop. Each pair records one iteration.</p><a id="large" target="_blank"><img id="pair" alt="Study beside measured assembly"></a><select id="grid" aria-label="Comparison region"></select><a id="zoom" target="_blank"><img id="region" alt="Magnified region"></a>';
  if(!available.studies.length)drawer.innerHTML='<a id="register" target="_blank">Open the field register ↗</a>';
  // A separately hosted survey names its register. The local atlas keeps it alongside.
  $('register').href=available.links?.register||'inspection.html';
  if(!available.register)$('register').remove();
  if(!available.studies.length)return;
  for(const option of [...$('study').options])if(!available.studies.includes(option.value))option.remove();
  for(let y=0;y<3;y++)for(let x=0;x<4;x++)$('grid').add(new Option('Region '+'ABCD'[x]+(y+1),x+'_'+y));
  $('grid').value='1_1';$('grid').onchange=$('study').onchange=()=>{let prefix='studies/'+$('study').value+'/';$('pair').src=$('large').href=prefix+'pair.jpg';$('region').src=$('zoom').href=prefix+'grid/'+$('grid').value+'.jpg'};$('grid').onchange();
 }else if(showing==='routes')pathPanel();
}
let guide=null;
function clearPath(){if(guide){scene.remove(guide);guide.geometry.dispose();guide.material.dispose();guide=null;schedule()}}
async function pathPanel(){
 drawer.innerHTML='<small>Recast · dry travel</small><h2>Inspect a route</h2><select id="route" aria-label="Destination for route"></select><select id="layer"><option value="collision">Collision shapes</option><option value="render">Visible triangles</option></select><p id="length"></p><input aria-label="Position along route" id="scrub" type="range" style="width:100%" min="0" max="100" value="0"><p>Drag the slider to follow the walk at eye height. The line is a sampled route. In-game navigation still needs verification.</p><button id="whole">Whole route</button>';
 const routes={};await Promise.all(['collision','render'].map(async key=>routes[key]=await fetch('nav-'+key+'.json').then(r=>r.json())));
 if(showing!=='routes')return;
 const sel=$('route');for(const name of Object.keys(routes.collision).sort())sel.add(new Option(name,name));sel.value='Pier 3 tip';
 function update(){
  clearPath();const entry=routes[$('layer').value][sel.value],points=entry.path.map(p=>new T.Vector3(...p));const start=entry.group==='Watch'?'Watch grounds':'South gate';
  $('length').textContent=entry.passable?start+' → '+sel.value+' · '+entry.distance+' m along grid edges':'Check required · '+entry.error+' m from nearest span';
  $('scrub').disabled=points.length<2;
  if(points.length<2){let [x,y,z]=entry.aim;focus([x+2,y-7,z+7],entry.aim,30);return}
  points.forEach(p=>p.z+=.21);
  const curve=new T.CatmullRomCurve3(points);
  guide=new T.Mesh(new T.TubeGeometry(curve,points.length*3,.109,6,false),new T.MeshBasicMaterial({color:0xffaa34,depthTest:false,toneMapped:false}));guide.renderOrder=1000;scene.add(guide);
  const box=new T.Box3().setFromPoints(points),centre=box.getCenter(new T.Vector3());
  $('whole').onclick=()=>focus(centre.clone().add(new T.Vector3(0,-1,Math.max(10,box.getSize(new T.Vector3()).length()*1.3))).toArray(),centre.toArray(),24);
  $('scrub').oninput=()=>{const t=.965*Number($('scrub').value)/100;let a=curve.getPointAt(t),b=curve.getPointAt(Math.min(1,t+Math.min(.2,3/entry.distance)));a.z+=1.4;b.z+=1.4;focus(a.toArray(),b.toArray(),25)};
  $('caption').textContent=sel.value;$('whole').onclick();
 }
 sel.onchange=$('layer').onchange=update;update()
}
$('rooms').onclick=()=>panel('rooms');
$('routes').onclick=()=>panel('routes');
$('kit').onclick=()=>panel('kit');$('review').onclick=()=>panel('review');
function stainGroups(vertices,index,groups){
 // Indexed room streams can weld a corner across two material slots.
 // Duplicate just the shared corners that require distinct pigments.
 const slots=groups.filter(([m])=>materials[m]?.userData.stain);
 if(!slots.length)return {vertices,index};
 const owner=slots.length>1&&index?new Uint16Array(vertices.length/8):null;
 const splits=[];
 let start=0,slot=0;
 for(const [mat,,n] of groups){
  if(owner&&materials[mat]?.userData.stain){
   slot++;
   const copies=new Map();
   for(let j=start;j<start+n;j++){
    const i=index[j];
    if(!owner[i])owner[i]=slot;
    if(owner[i]===slot)continue;
    if(!splits.length)index=new Uint32Array(index);
    if(!copies.has(i)){
     copies.set(i,owner.length+splits.length);
     splits.push(i);
    }
    index[j]=copies.get(i);
   }
  }
  start+=n;
 }
 if(splits.length){
  const expanded=new Float32Array(vertices.length+8*splits.length);
  expanded.set(vertices);
  splits.forEach((i,j)=>expanded.set(vertices.subarray(i*8,i*8+8),vertices.length+8*j));
  vertices=expanded;
 }
 const rgb=new Uint8Array(3*vertices.length/8).fill(255);
 start=0;
 for(const [mat,,n] of groups){
  const tint=materials[mat]?.userData.stain;
  if(tint)for(let k=start;k<start+n;k++){
   const i=index?index[k]:k;
   const u=vertices[i*8+6]*2*Math.PI,v=vertices[i*8+7]*2*Math.PI;
   const wear=tint.substrate==='freestone'?
    Math.min(1,Math.max(0,.39+.10*Math.sin(3*u+4*v)+.23*Math.sin(19*u-9*v)+.19*Math.cos(25*v+11*u)))**1.5:
    (.5-.41*Math.cos(u)-.09*Math.cos(3*u+v))**2;
   for(let j=0;j<3;j++)rgb[3*i+j]=Math.round(tint.deep[j]+(tint.worn[j]-tint.deep[j])*wear);
  }
  start+=n;
 }
 return {vertices,index,rgb};
}
function geometry(k,arr,level=0,source=model){
 const g=new T.BufferGeometry(),groups=source.pieces[k][level];
 if(!groups.length)return;
 const len=groups.reduce((n,a)=>n+a[2],0);
 const {vertices,index,rgb}=stainGroups(arr.vertices||new Float32Array(arr,groups[0][1],len*8),arr.index,groups);
 const data=new T.InterleavedBuffer(vertices,8);
 if(index)g.setIndex(new T.BufferAttribute(index,1));
 for(const [name,size,offset] of [['position',3,0],['normal',3,3],['uv',2,6]])g.setAttribute(name,new T.InterleavedBufferAttribute(data,size,offset));
 if(rgb)g.setAttribute('color',new T.BufferAttribute(rgb,3,true));
 let i=0;for(const [mat,offset,n] of groups){g.addGroup(i,n,Object.keys(materials).indexOf(k==='Water'?'tidal':mat));i+=n}
 return g
}
function refresh(){
 if(display!=='scene'||!district.visible)return;
 camera.updateMatrixWorld();
 const f=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
 const shadow=new T.Vector3(210/405,239/405,-1);
 const reach=sun.shadow.camera.right;
 const demand=new Map();
 for(const {maps,objects,key,casts} of batches){
  for(const o of objects){
   o.draw=-1;
   const {center,radius}=o.bound;
   const throwLength=Math.min(46,Math.max(0,center.z+radius+5));
   const caster=casts && center.distanceTo(controls.target)<reach*1.75+throwLength+radius;
   if(f.planes.some(p=>p.distanceToPoint(center)<-radius-1-(caster?Math.max(0,p.normal.dot(shadow))*throwLength:0)))continue;
   const distance=center.distanceTo(camera.position)-radius;
   const far=distance>(['Ivy','Creeper','Standard'].includes(key)?82:43) && !['Land','Water','Way'].includes(key);
   o.draw=far?1:0;
   if(stream&&!far){
    // Maintain all pieces lacking a distant proxy, then the nearest detail.
    demand.set(key,Math.min(demand.get(key)??Infinity,maps[1]?distance:-Infinity));
   }
  }
 }
 if(stream)stream.select([...demand.keys()].sort((a,b)=>demand.get(a)-demand.get(b)));
 for(const {maps,objects} of batches){
  const counts=[0,0];
  for(const o of objects){
   if(o.draw<0)continue;
   const i=o.draw===1||!maps[0]?1:0;
   if(maps[i]){
    soil.write(maps[i].geometry,counts[i],o.soil);
    maps[i].setMatrixAt(counts[i]++,o.mat);
   }
  }
  maps.forEach((m,i)=>{if(m){m.visible=counts[i]>0;m.count=counts[i];m.instanceMatrix.needsUpdate=true;m.boundingSphere=null}})
 }
}
async function init(){
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance'});
 renderer.setPixelRatio(Math.min(1.6,devicePixelRatio));renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;resize();
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00015;sun.shadow.normalBias=.042;sun.shadow.autoUpdate=false;
 const [raw,v]=await Promise.all([fetch('city.json').then(r=>r.arrayBuffer()),fetch('views.json').then(r=>r.json()),rooms.init(),soil.init()]);
 const m=JSON.parse(new TextDecoder().decode(raw));cityBytes=new Uint8Array(raw);model=m;views=v;
 Object.assign(views,{"WaterTablet":[[-73.58,2.05,4.23],[-77.13,2.73,4.5],39],"CompanyStreet":[[-58.99294804450079,16.9873192465492,4.58],[-65.40520382725984,15.709697161238614,4.983],25],"ReverseBlade":[[-67.68,14.7,5.34],[-65.36,15.54,5.78],37],"WaterClose":[[-75.43,3.84,4.39],[-77.13,2.6,4.57],46]});
 Object.assign(views,{Arena:[[-45,-62,22],[-43,-40,4],31],Twyllbek:[[3,-132,11],[18,-98,3],40],Lanes:[[-17,-34,4.3],[-34,-24,5],31]});
 $('progress').textContent='Setting the light';
 const response=await fetch('response.json').then(r=>r.json());
 for(const name of new Set([...Object.keys(m.surfaces),...Object.keys(response)])){
  const tint=m.surfaces[name]?.[3];
  const p=response[tint?.substrate||name];
  materials[name]=new T.MeshPhysicalMaterial({
   vertexColors:!!tint?.substrate,normalScale:new T.Vector2(p.normal,p.normal),
   // The dark wrought iron atlas includes oxidised scale. Retain a diffuse
   // response in shaded webs and collars under the browser's single sky.
   roughness:1,metalness:name==='iron' ? p.metal*.6 : p.metal,specularIntensity:2*p.specular
  });
  if(tint?.substrate)materials[name].userData.stain=tint;
 }
 if(materials.leafcards){
  materials.leafcards.side=T.DoubleSide;
  materials.leafcards.alphaTest=.5;
 }
 if(materials.ricecards){
  materials.ricecards.side=T.DoubleSide;
  materials.ricecards.alphaTest=.5;
 }
 materials.amber.emissive.setHex(0xff9949);materials.amber.emissiveIntensity=.94;
 materials.tidal=new T.MeshStandardMaterial({color:0x13292c,normalScale:new T.Vector2(.19,.14),roughness:.17,metalness:.19});
 soil.install(materials);
 textures=createTextureStream(renderer,materials,schedule,updateStatus,response);
 open('sky.hdr').then(body=>new Response(body).arrayBuffer()).then(file=>{
  const sky=new RGBELoader().parse(file),t=new T.DataTexture(sky.data,sky.width,sky.height,T.RGBAFormat,sky.type);
  Object.assign(t,{colorSpace:T.LinearSRGBColorSpace,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false,flipY:true,needsUpdate:true});
  t.mapping=T.EquirectangularReflectionMapping;scene.environment=scene.background=t;scene.environmentIntensity=.57;scene.backgroundIntensity=.63;scene.backgroundRotation.x=scene.environmentRotation.x=Math.PI/2;schedule()}).catch(error=>console.warn('Sky unavailable',error));
 loadDistrict=async()=>{
 async function binary(path){
  // A host with a file size limit serves the stream as numbered parts.
  const count=available.parts?.[path];
  if(count)return new Blob(await Promise.all(Array.from({length:count},(_,i)=>binary(path.replace(/\.bin$/,'.'+i+'.bin'))))).arrayBuffer();
  return new Response(await open(path)).arrayBuffer();
 }
 const [index,far]=await Promise.all([
  geometryManifest(m,cityBytes).catch(error=>{console.warn(error);return null}),
  binary('city1.bin')
 ]);
 const nearSize=Object.values(m.pieces).reduce((n,item)=>item[0].reduce((a,g)=>a+g[2]*32,n),0);
 // Older small surveys use the original raw stream. Never silently download
 // a gigabyte of geometry if a large survey lacks its matching web pack.
 farOnly=!index&&nearSize>=1e9;
 const buf=index||farOnly?null:await binary('city0.bin');
 if(farOnly){$('kit').hidden=true;notice('Near meshes need a matching web pack. Showing distant detail.')}
 const library=new Map(),groups=new Map();
 for(const row of m.layout){
  const k=row[0];
  if(!groups.has(k))groups.set(k,[]);
  groups.get(k).push(row);
 }
 function instance(key,g,count){
  soil.prepare(g,key,count);
  const mesh=new T.InstancedMesh(g,Object.values(materials),count);
  mesh.name=key;mesh.castShadow=!['Water','Land','Way'].includes(key);mesh.receiveShadow=true;
  mesh.visible=false;mesh.frustumCulled=false;district.add(mesh);
  return mesh;
 }
 for(const k of Object.keys(m.pieces)){
  if(!exists(k))continue;
  const geom=buf?geometry(k,buf):null;
  if(geom)meshes[k]=geom;
  const refs=groups.get(k);if(!refs?.length)continue;
  const proxy=geometry(k,far,1);
  if(!geom&&!proxy&&!index)continue;
  const maps=[geom,proxy].map(g=>g?instance(k,g,refs.length):null);
  let sphere;
  if(index){
   const b=index[k].bounds;
   sphere=new T.Box3(new T.Vector3().fromArray(b),new T.Vector3().fromArray(b,3)).getBoundingSphere(new T.Sphere());
  }else{
   const full=geom||proxy;full.computeBoundingSphere();sphere=full.boundingSphere.clone();
  }
  if(proxy){
   proxy.computeBoundingSphere();sphere.union(proxy.boundingSphere);
  }
  const objects=refs.map(([key,x,y,z,a,group,sx,sy,sz])=>{
   const mat=new T.Matrix4().makeRotationZ(a).scale(new T.Vector3(sx,sy,sz)).setPosition(x,y,z);
   return {mat,bound:sphere.clone().applyMatrix4(mat),soil:soil.profile(key,group)}
  });
  const batch={maps,objects,key:k,casts:!['Water','Land','Way'].includes(k)};
  batches.push(batch);library.set(k,batch);
 }
 if(index)stream=createGeometryStream(index,{
  attach(key,data){
   const g=geometry(key,data),batch=library.get(key);
   meshes[key]=g;
   if(batch)batch.maps[0]=instance(key,g,batch.objects.length);
  },
  detach(key){
   const batch=library.get(key),item=batch?.maps[0];
   if(item){district.remove(item);item.dispose();batch.maps[0]=null}
   meshes[key].dispose();delete meshes[key];
  },
  notify(done,first){
   if(display!=='scene')return;
   if(done)district.userData.revision=stream.stats().version;
   if(first||done){sun.shadow.needsUpdate=true;schedule()}
   else updateStatus();
  }
 });
 };
 controls.addEventListener('change',schedule);controls.addEventListener('end',()=>{lamps();schedule()});
 canvas.addEventListener('dblclick',e=>{let ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera);let r=ray.intersectObjects((display==='kit'?solo:display==='room'?rooms.model:district).children.filter(m=>m.visible))[0];if(r){controls.target.copy(r.point);controls.update();lamps();schedule()}});
 busy=false;await go(location.hash.slice(1));window.survey={renderer,controls,model,go,piece,rooms,textures,soil,get geometry(){return stream}};schedule()
}
document.addEventListener('keydown',e=>{
 if(e.target.tagName==='SELECT')return;
 if(e.key==='Escape')panel();
 let k=e.key.toLowerCase();if(!['a','s','d','w','q','e'].includes(k))return;
 let dir=new T.Vector3();camera.getWorldDirection(dir);dir.z=0;dir.normalize();
 if(k==='a'||k==='d')dir.cross(camera.up);
 if(k==='q'||k==='e')dir.copy(camera.up);
 dir.multiplyScalar((e.shiftKey?3:.48)*('asq'.includes(k)?-1:1));camera.position.add(dir);controls.target.add(dir);controls.update();lamps();schedule()
});
init().catch(err=>{console.error(err);renderer=null;canvas.hidden=true;$('soil')?.remove();$('kit').hidden=$('light').hidden=$('routes').hidden=$('rooms').hidden=true;$('busy').hidden=true;$('key').hidden=false;$('key').textContent='WebGL unavailable. Still images appear for destinations with saved renders.';go('South')})
