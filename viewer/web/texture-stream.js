import * as T from 'three';

// Probe only after a camera change. Depth testing identifies the visible surfaces.
// UV derivatives measure the projected size of a complete texture tile in pixels.
const vertexShader=`
varying vec2 tile;
void main(){
 tile=uv;
 vec4 p=vec4(position,1.);
 #ifdef USE_INSTANCING
 p=instanceMatrix*p;
 #endif
 gl_Position=projectionMatrix*modelViewMatrix*p;
}`;
const fragmentShader=`
uniform float id;
uniform vec2 ratio;
varying vec2 tile;
void main(){
 vec2 x=dFdx(tile)*ratio.x,y=dFdy(tile)*ratio.y;
 float footprint=max(1.e-7,min(length(x),length(y)));
 gl_FragColor=vec4(id,clamp(-log2(footprint)*12.,0.,255.),0.,255.)/255.;
}`;

const colors={map:[163,140,113,255],normalMap:[128,128,255,255],roughnessMap:[185,185,185,255]};
const mib=1024*1024;
const bytes=n=>Math.ceil(n*n*4*4/3); // RGBA8 and mip chain
const sizeFor=p=>Math.max(256,2**Math.ceil(Math.log2(p)));
function placeholder(slot,name,preview){
 if(slot==='map'&&preview){
  const texture=new T.DataTexture(preview.pixels,preview.size,preview.size);
  texture.flipY=true;texture.colorSpace=T.SRGBColorSpace;
  texture.wrapS=texture.wrapT=T.RepeatWrapping;
  texture.minFilter=T.LinearMipmapLinearFilter;texture.magFilter=T.LinearFilter;
  texture.generateMipmaps=true;texture.needsUpdate=true;return texture;
 }
 const empty=(name==='leafcards'||name==='ricecards')&&slot==='map';
 const t=new T.DataTexture(new Uint8Array(empty?[0,0,0,0]:colors[slot]),1,1);
 if(slot==='map')t.colorSpace=T.SRGBColorSpace;
 t.needsUpdate=true;return t;
}
function webpWidth(header){
 // All project textures are square. Read the actual resource dimensions before
 // decoding so a future larger map needs no change to a hardcoded size table.
 const b=new DataView(header),type=b.getUint32(12);
 if(type===0x56503858)return (b.getUint32(24,true)&0xffffff)+1;
 if(type===0x5650384c)return (b.getUint16(21,true)&0x3fff)+1;
 if(type===0x56503820)return b.getUint16(26,true)&0x3fff;
 throw new Error('Unsupported WebP header');
}
export function createTextureStream(renderer,materials,schedule,updateStatus,response={},assetBase=''){
 const compact=(navigator.deviceMemory||8)<=4||matchMedia('(pointer:coarse)').matches;
 const budget=(compact?224:448)*mib;
 const ratio=new T.Vector2(),size=new T.Vector2();
 const probe=new T.WebGLRenderTarget(192,128,{minFilter:T.NearestFilter,magFilter:T.NearestFilter});
 const pixels=new Uint8Array(192*128*4);
 const entries=[],probes=[],values=Object.values(materials);
 for(const [index,[name,material]] of Object.entries(materials).entries()){
  probes.push(new T.ShaderMaterial({vertexShader,fragmentShader,uniforms:{id:{value:index+1},ratio:{value:ratio}},side:material.side}));
  if(material.userData?.stain)continue;
  for(const [slot,suffix] of [['map',''],['normalMap','_n'],['roughnessMap','_r']]){
   if(name==='tidal'&&slot!=='normalMap')continue;
   const repeat=name==='tidal'?[250,187]:name==='silt'&&slot!=='map'?[245,245]:[1,1];
   const file=(name==='tidal'?'wash':name)+suffix+'.webp';
   material[slot]=placeholder(slot,name,material.userData?.preview);
   const hint=response[name==='tidal'?'wash':name]?.mapSizes?.[file];
   entries.push({name,material,index,slot,repeat,file,native:Number.isInteger(hint)&&hint>0?hint:0,width:0,target:0,busy:false,error:false});
  }
 }
 // Stained cuts use a single resident copy of the substrate maps.
 const aliases=[];
 for(const [i,m] of values.entries()){
  if(!m.userData?.stain)continue;
  const carrier=materials[m.userData.stain.substrate];
  if(!carrier)throw new Error('Missing stain substrate');
  aliases.push([i,values.indexOf(carrier)]);
  for(const slot of ['map','normalMap','roughnessMap'])
   Object.defineProperty(m,slot,{get:()=>carrier[slot],configurable:true});
 }
 let signature='',timer,active=0,lost=false,epoch=0,pending=false,finished=0,total=0,slow=false;
 function release(entry){
  entry.material[entry.slot].dispose();
  entry.material[entry.slot]=placeholder(entry.slot,entry.name,entry.material.userData?.preview);
  entry.width=0;
 }
 async function load(entry){
  const generation=epoch;
  const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),45000);
  let blob;
  try{
   const path=assetBase+entry.file;
   const response=await fetch(globalThis.available?.assets?.[path]||path,{signal:controller.signal,cache:entry.retry?'reload':'default'});
   if(!response.ok)throw new Error('Texture unavailable '+entry.file);
   blob=await response.blob();
  }finally{clearTimeout(timeout)}
  const native=webpWidth(await blob.slice(0,32).arrayBuffer());
  if(generation!==epoch||lost)return;
  if(native!==(entry.native||4096))rebalance=true;
  entry.native=native;
  const width=Math.min(entry.target,entry.native,renderer.capabilities.maxTextureSize);
  if(!width||lost||generation!==epoch||width===entry.width)return;
  const options={imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'};
  // Chromium's high-quality resize can undersample small motifs and normals.
  // Medium filters the footprint before GPU mips. Native uploads stay untouched.
  if(width<entry.native)Object.assign(options,{resizeWidth:width,resizeHeight:width,resizeQuality:'medium'});
  const bitmap=await createImageBitmap(blob,options);
  try{
   if(lost||generation!==epoch||width!==Math.min(entry.target,entry.native,renderer.capabilities.maxTextureSize))return;
   const texture=new T.Texture(bitmap);
   texture.wrapS=texture.wrapT=T.RepeatWrapping;texture.repeat.set(...entry.repeat);
   texture.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());
   texture.flipY=false;texture.name=entry.file;
   if(entry.slot==='map')texture.colorSpace=T.SRGBColorSpace;
   texture.needsUpdate=true;
   renderer.initTexture(texture);
   // GPU owns this mip chain. Drop all decoded CPU pixels after upload.
   texture.image={width,height:width};
   entry.material[entry.slot].dispose();entry.material[entry.slot]=texture;
   entry.width=width;
  }finally{bitmap.close()}
 }
 let lastDemand,rebalance=false;
 function pump(){
  if(lost)return;
  const queue=entries.filter(e=>!e.error&&!e.busy&&e.target&&e.width!==Math.min(e.target,e.native||Infinity,renderer.capabilities.maxTextureSize));
  queue.sort((a,b)=>Number(b.slot==='map')-Number(a.slot==='map')||b.priority-a.priority);
  for(const entry of queue){
   if(active>=2)break;
   active++;entry.busy=true;
   // A material rebake can temporarily expose an incomplete resource.
   (async()=>{
    for(entry.retry=0;entry.retry<3;entry.retry++){
     if(!entry.target||lost)return;
     try{await load(entry);return}
     catch(error){
      if(entry.retry===2)throw error;
      await new Promise(resolve=>setTimeout(resolve,420*(entry.retry+1)));
     }
    }
   })().catch(error=>{entry.error=true;console.warn('Unable to load '+entry.file,error)}).finally(()=>{
    entry.busy=false;active--;
    if(!active&&rebalance&&lastDemand&&!lost&&!pending){
     // Reconcile unlisted or stale dimensions with headers. Reuse the
     // existing probe so an idle view settles exactly like the next frame.
     plan(...lastDemand);
    }else pump();
    // Batch updates. A city frame can submit millions of triangles.
    finished++;
    if(active&&finished%4===0)updateStatus();
    if(!active||finished===Math.ceil(total/3)||(!slow&&(finished===5||finished===Math.ceil(total*.72))))schedule();
   });
  }
 }
 function plan(counts,span,visible){
  lastDemand=[counts,span,visible];rebalance=false;
  for(const [alias,base] of aliases)if(visible.has(alias)){
   visible.add(base);
   counts[base]=Math.max(counts[base],counts[alias]);span[base]=Math.max(span[base],span[alias]);
  }
  const wanted=[];
  for(const e of entries){
   e.target=0;
   if(!visible.has(e.index))continue;
   const pixels=span[e.index]/Math.min(...e.repeat);
   e.goal=Math.min(sizeFor(pixels*1.35),e.native||4096);
   e.priority=(counts[e.index]+1)*Math.min(pixels||1,4096);
   e.target=256;wanted.push(e);
  }
  // All visible channels keep a base mip. Assign larger mips to those that
  // resolve the most additional pixels, reallocating as the camera approaches.
  let used=wanted.length*bytes(256);
  while(true){
   let best=null,score=-1;
   for(const e of wanted){
    if(e.target>=e.goal||used+bytes(e.target*2)-bytes(e.target)>budget)continue;
    const gain=e.priority/(e.target*e.target)*(e.slot==='map'?2:1);
    if(gain>score){best=e;score=gain}
   }
   if(!best)break;
   used+=bytes(best.target*2)-bytes(best.target);best.target*=2;
  }
  for(const e of entries)if(e.width>e.target)release(e);
  finished=0;
  total=wanted.filter(e=>Math.min(e.target,e.native||Infinity)!==e.width&&!e.error).length;
  pump();
  if(!active)updateStatus();
 }
 function measure(scene,camera,group){
  const start=performance.now();
  const saved=[],visible=new Set(),counts=new Uint32Array(values.length),span=new Float32Array(values.length);
  group.traverseVisible(o=>{
   if(!o.isMesh||!Array.isArray(o.material))return;
   saved.push([o,o.material]);o.material=probes;
   for(const g of o.geometry.groups)visible.add(g.materialIndex);
  });
  const target=renderer.getRenderTarget(),shadow=renderer.shadowMap.enabled,background=scene.background;
  renderer.getDrawingBufferSize(size);ratio.set(probe.width/size.x,probe.height/size.y);
  try{
   renderer.shadowMap.enabled=false;scene.background=null;
   renderer.setRenderTarget(probe);renderer.render(scene,camera);
   renderer.readRenderTargetPixels(probe,0,0,probe.width,probe.height,pixels);
   for(let i=0;i<pixels.length;i+=4){
    const id=pixels[i]-1;
    if(id>=0&&id<values.length){
     counts[id]++;span[id]=Math.max(span[id],2**(pixels[i+1]/12));
    }
   }
  }finally{
   renderer.setRenderTarget(target);renderer.shadowMap.enabled=shadow;scene.background=background;
   for(const [o,m] of saved)o.material=m;
  }
  slow=performance.now()-start>240;
  plan(counts,span,visible);
 }
 function update(scene,camera,group,retry=false){
  if(!group||lost)return;
  renderer.getDrawingBufferSize(size);
  const key=[group.uuid,group.userData.revision,group.children[0]?.uuid,size.x,size.y,...camera.matrixWorld.elements,...camera.projectionMatrix.elements].join(',');
  if(retry)for(const e of entries)e.error=false;
  if(!retry&&key===signature)return;
  signature=key;
  clearTimeout(timer);pending=true;
  timer=setTimeout(()=>{
   pending=false;
   if(!lost)measure(scene,camera,group);
  },155);
 }
 renderer.domElement.addEventListener('webglcontextlost',()=>{lost=true;epoch++;clearTimeout(timer)});
 renderer.domElement.addEventListener('webglcontextrestored',()=>{
  lost=false;signature='';
  for(const e of entries){release(e);e.error=false}
  schedule();
 });
 function stats(){
  const maps=entries.filter(e=>e.target||e.width).map(({file,width,target,goal,native,error})=>({file,width,target,goal,native,error}));
  const wanted=maps.filter(m=>m.target).length,failed=maps.filter(m=>m.error&&m.target).length;
  const loaded=maps.filter(m=>m.target&&!m.error&&m.width===Math.min(m.native,m.target,renderer.capabilities.maxTextureSize)&&m.width>0).length;
  const ready=!pending&&!active&&!lost&&!!lastDemand&&loaded===wanted&&!failed;
  return {ready,loaded,wanted,failed,lost,pending:pending||!!active,active,finished,total,allocatedMiB:Math.round(entries.reduce((n,e)=>n+bytes(e.width),0)/mib),budgetMiB:budget/mib,maps};
 }
 function status(){
  if(lost)return 'Graphics paused';
  if(pending||active)return 'Refining textures';
  return entries.some(e=>e.error&&e.target)?'Some maps unavailable':'';
 }
 return {update,stats,status};
}
