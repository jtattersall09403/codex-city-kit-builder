import * as T from 'three';

// Local, unscaled coordinates, matching the authored Z-up mesh. Compute in
// linear light once per vertex. Only the sampled diffuse colour is modulated.
const vertex = `
attribute vec4 dirtWeights;
attribute vec4 dirtBed;
attribute vec3 dirtDomain;
uniform vec2 dirtResponse;
uniform float dirtStrength;
varying vec3 vDirt;
vec3 soilAt(vec3 p, float nz) {
 if (dirtStrength <= 0.0 || dirtResponse.x <= 0.0 || all(equal(dirtWeights, vec4(0.0)))) return vec3(1.0);
 // Seam distance is in piece space. Sample the pattern in shared ground space.
 float edge = dirtDomain.z - abs(p.x);
 p.xy += dirtDomain.xy;
 float a = sin(dot(p,vec3(2.13,1.11,1.64)));
 float b = sin(dot(p,vec3(-4.59,6.72,2.06)) + 1.6*a);
 float c = sin(dot(p,vec3(18.7,23.8,1.37)) + 2.4*b);
 float mottle = .60 + .19*a + .13*b + .08*c;
 float runoff = .5 + .5*sin(dot(p,vec3(13.7,-11.5,.91)) + .86*a + .33*c);
 if (dirtDomain.z > 0.) {
  float fade = smoothstep(0.,.33,edge);
  mottle = mix(.60,mottle,fade);
  runoff = mix(.50,runoff,fade);
 }
 float foot = exp(-max(0.,p.z-dirtBed.w)*2.55);
 float k = dirtResponse.x * (dirtWeights.x*mottle + dirtWeights.y*foot*(.57+.43*mottle)
           + dirtWeights.z*runoff*runoff*(1.-abs(nz))*(.19+.54*foot)
           + dirtWeights.w*max(0.,nz)*mottle);
 vec3 tone = clamp(dirtBed.rgb+dirtResponse.y*vec3(.07,0.,-.055),0.,1.);
 return mix(vec3(1.),tone,.94*(1.-exp(-1.32*k*dirtStrength)));
}`;

const clean=[0,0,0,0,1,1,1];
const valid=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

export function createSoil(schedule){
 let data,control;
 const strength={value:1};
 async function init(){
  try{
   const response=await fetch('soil.json',{cache:'no-cache'});
   if(!response.ok)return;
   const file=await response.json();
   if(!file?.materials||!valid(file.profiles?.[file.default],7))return;
   data=file;
  }catch{ /* Optional for surveys made before surface weathering. */ }
 }

 function profile(key,section,shell){
  if(!data||data.skip?.includes(key))return clean;
  const name=(shell?data.rooms?.[shell]:data.sections?.[section])??data.default;
  const v=data.profiles[name];
  return valid(v,7)?v:clean;
 }

 function install(materials){
  if(!data)return;
  for(const [name,material] of Object.entries(materials)){
   const response=data.materials[name];
   if(!valid(response,2)||!response[0])continue;
   material.onBeforeCompile=shader=>{
    shader.uniforms.dirtStrength=strength;
    shader.uniforms.dirtResponse={value:new T.Vector2(...response)};
    shader.vertexShader=vertex+'\n'+shader.vertexShader.replace(
     '#include <begin_vertex>','#include <begin_vertex>\n vDirt = soilAt(position,clamp(normal.z,-1.,1.));');
    shader.fragmentShader='varying vec3 vDirt;\n'+shader.fragmentShader.replace(
     '#include <map_fragment>','#include <map_fragment>\n diffuseColor.rgb *= vDirt;');
   };
   material.customProgramCacheKey=()=>'gideon-local-dirt-v2';
  }
  control=document.createElement('select');
  control.id='soil';control.setAttribute('aria-label','Dirt strength');
  control.title='Surface dirt intensity';
  control.style.padding='clamp(7px,1vw,11px) 6px';
  for(const [i,label] of ['Dirt off','Dirt 1×','Dirt 2×'].entries())control.add(new Option(label,i));
  control.value='1';
  control.addEventListener('change',()=>setStrength(Number(control.value)));
  document.getElementById('light').after(control);
 }
 function setStrength(value){
  if(![0,1,2].includes(value))throw new RangeError('Expected 0, 1 or 2');
  strength.value=value;
  if(control)control.value=String(value);
  schedule();
 }

 // Two vec4s per placed instance regardless of vertex count. The buffer is
 // compacted in exactly the same order as instanceMatrix after each cull.
 // An ordinary room or isolated kit mesh reads the first entry only.
 function prepare(g,key,count=1){
  if(!data||!g||g.attributes.dirtBed)return;
  const coords=g.attributes.position;
  let floor=data.beds?.[key];
  if(!Number.isFinite(floor)){
   floor=Infinity;
   for(let i=0;i<coords.count;i++)floor=Math.min(floor,coords.getZ(i));
  }
  const attr=new T.InstancedInterleavedBuffer(new Float32Array(8*count),8);
  attr.setUsage(T.DynamicDrawUsage);
  for(let i=7;i<attr.array.length;i+=8)attr.array[i]=floor;
  g.setAttribute('dirtWeights',new T.InterleavedBufferAttribute(attr,4,0));
  g.setAttribute('dirtBed',new T.InterleavedBufferAttribute(attr,4,4));
  // A divisor equal to the batch capacity shares one xyz triple across
  // every instance of this piece, including when visibility changes.
  const domain=new Float32Array(3),origin=data.origins?.[key],halfWidth=data.seams?.[key];
  if(valid(origin,2))domain.set(origin);
  if(Number.isFinite(halfWidth)&&halfWidth>0)domain[2]=halfWidth;
  g.setAttribute('dirtDomain',new T.InstancedBufferAttribute(domain,3,false,count));
 }
 function write(g,index,values){
  const attr=g?.attributes.dirtBed?.data;
  if(!attr)return;
  attr.array.set(values,index*8);
  if(index===0)attr.needsUpdate=true;
 }
 function single(g,key,section,shell){
  if(!data)return;
  prepare(g,key);
  write(g,0,profile(key,section,shell));
 }
 return {init,install,prepare,write,single,profile,setStrength,
  get strength(){return data?strength.value:0},get enabled(){return !!data}};
}
