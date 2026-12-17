import * as T from 'three';

// Local, unscaled coordinates, matching the authored Z-up mesh. Compute in
// linear light once per vertex. Only the sampled diffuse colour is modulated.
const vertex = `
attribute vec4 dirtWeights;
attribute vec4 dirtBed;
attribute vec3 dirtDomain;
#ifdef LOCAL_DEPOSITS
attribute float dirtGain;
#endif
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
 #ifdef LOCAL_DEPOSITS
 k *= dirtGain;
 #endif
 vec3 tone = clamp(dirtBed.rgb+dirtResponse.y*vec3(.07,0.,-.055),0.,1.);
 return mix(vec3(1.),tone,.94*(1.-exp(-1.32*k*dirtStrength)));
}`;

const clean=[0,0,0,0,1,1,1];
const valid=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

// Match soil_sources.attenuation in unscaled chamber space. One half float
// per corner on the affected shell, with a constant 1 on all other meshes.
function sourceGain(g,source,materialNames){
 const {base,plumes,exclude}=source;
 if(!Number.isFinite(base)||base<0||!Array.isArray(exclude)||!Array.isArray(plumes)||
    !plumes.length||!plumes.every(rows=>Array.isArray(rows)&&rows.length>=2&&
      rows.every((r,i)=>valid(r,7)&&(!i||r[0]>rows[i-1][0])&&r[3]>0&&r[4]>0&&r[5]>=base&&r[6]>0)))return;
 const p=g.attributes.position,gain=new T.Float16BufferAttribute(p.count,1);
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  let value=base;
  for(const rows of plumes){
   let j=1;
   while(j<rows.length-1&&rows[j][0]<z)j++;
   const a=rows[j-1],b=rows[j];
   const t=Math.min(1,Math.max(0,(z-a[0])/(b[0]-a[0])));
   const cx=a[1]+t*(b[1]-a[1]),cy=a[2]+t*(b[2]-a[2]);
   const dx=a[3]+t*(b[3]-a[3]),dy=a[4]+t*(b[4]-a[4]);
   const edge=Math.max(Math.abs(x-cx)-dx,Math.abs(y-cy)-dy);
   const fade=a[6]+t*(b[6]-a[6]);
   if(edge>=fade)continue;
   const peak=a[5]+t*(b[5]-a[5]),u=Math.max(0,edge/fade);
   value=Math.max(value,peak+(base-peak)*u*u*(3-2*u));
  }
  gain.setX(i,value);
 }
 for(const group of g.groups){
  if(!exclude.includes(materialNames[group.materialIndex]))continue;
  const end=group.start+group.count;
  if(g.index){
   for(let j=group.start;j<end;j++)gain.setX(g.index.getX(j),1);
  }else gain.array.fill(T.DataUtils.toHalfFloat(1),group.start,end);
 }
 g.setAttribute('dirtGain',gain);
}

// Unique pavement cells can span several districts. Filter the circles per
// cell before evaluating the shared world-space field at its mesh vertices.
function pavingBuffer(g,origin,marks,paving,floor){
 if(!g.boundingBox)g.computeBoundingBox();
 const {min,max}=g.boundingBox,[ox,oy]=origin;
 const nearby=marks.filter(m=>m.x+m.outer>=min.x+ox && m.x-m.outer<=max.x+ox &&
                              m.y+m.outer>=min.y+oy && m.y-m.outer<=max.y+oy);
 if(!nearby.length)return new T.InstancedInterleavedBuffer(new Float32Array([...paving,floor]),8);
 const coords=g.attributes.position;
 const field=new Float32Array(8*coords.count),mix=new Float64Array(7);
 for(let i=0;i<coords.count;i++){
  const x=coords.getX(i)+ox,y=coords.getY(i)+oy;
  let total=0;
  mix.fill(0);
  for(const m of nearby){
   const dx=x-m.x,dy=y-m.y,d2=dx*dx+dy*dy;
   if(d2>=m.outer*m.outer)continue;
   const t=Math.max(0,(Math.sqrt(d2)-m.inner)/(m.outer-m.inner));
   const w=1-t*t*(3-2*t);
   total+=w;
   for(let j=0;j<7;j++)mix[j]+=m.values[j]*w;
  }
  const base=Math.max(0,1-total),norm=Math.max(1,total);
  for(let j=0;j<7;j++)field[8*i+j]=(mix[j]+base*paving[j])/norm;
  field[8*i+7]=floor;
 }
 return new T.InterleavedBuffer(field,8);
}

export function createSoil(schedule){
 let data,control,marks=[],materialNames=[];
 const strength={value:1};
 async function init(){
  try{
   const response=await fetch('soil.json',{cache:'no-cache'});
   if(!response.ok)return;
   const file=await response.json();
   if(!file?.materials||!valid(file.profiles?.[file.default],7))return;
   marks=[];
   if(Array.isArray(file.marks)&&valid(file.profiles.paving,7)){
    for(const mark of file.marks){
     if(!Array.isArray(mark)||mark.length!==5)continue;
     const [x,y,inner,outer,name]=mark,values=file.profiles[name];
     if([x,y,inner,outer].every(Number.isFinite)&&inner>=0&&outer>inner&&valid(values,7))
      marks.push({x,y,inner,outer,values});
    }
   }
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
  materialNames=Object.keys(materials);
  const deposits=Object.keys(data.sources??{}).length>0;
  for(const [name,material] of Object.entries(materials)){
   const response=data.materials[name];
   if(!valid(response,2)||!response[0])continue;
   if(deposits){
    material.defines.LOCAL_DEPOSITS=1;
    material.defaultAttributeValues={...material.defaultAttributeValues,dirtGain:[1]};
   }
   material.onBeforeCompile=shader=>{
    shader.uniforms.dirtStrength=strength;
    shader.uniforms.dirtResponse={value:new T.Vector2(...response)};
    shader.vertexShader=vertex+'\n'+shader.vertexShader.replace(
     '#include <begin_vertex>','#include <begin_vertex>\n vDirt = soilAt(position,clamp(normal.z,-1.,1.));');
    shader.fragmentShader='varying vec3 vDirt;\n'+shader.fragmentShader.replace(
     '#include <map_fragment>','#include <map_fragment>\n diffuseColor.rgb *= vDirt;');
   };
   material.customProgramCacheKey=()=>'gideon-local-dirt-v3';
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

 // Ordinary pieces use two vec4s per instance, compacted in instanceMatrix
 // order after each cull. Ground marks are static for the life of the mesh.
 function prepare(g,key,count=1){
  if(!data||!g||g.attributes.dirtBed)return;
  const coords=g.attributes.position;
  let floor=data.beds?.[key];
  if(!Number.isFinite(floor)){
   floor=Infinity;
   for(let i=0;i<coords.count;i++)floor=Math.min(floor,coords.getZ(i));
  }
  const origin=data.origins?.[key],halfWidth=data.seams?.[key];
  let attr;
  if(marks.length&&count===1&&valid(origin,2)&&(origin[0]||origin[1])&&
     /^(Lane|Yard)/.test(key)&&!data.skip?.includes(key)){
   attr=pavingBuffer(g,origin,marks,data.profiles.paving,floor);
  }else{
   attr=new T.InstancedInterleavedBuffer(new Float32Array(8*count),8);
   attr.setUsage(T.DynamicDrawUsage);
   for(let i=7;i<attr.array.length;i+=8)attr.array[i]=floor;
  }
  g.setAttribute('dirtWeights',new T.InterleavedBufferAttribute(attr,4,0));
  g.setAttribute('dirtBed',new T.InterleavedBufferAttribute(attr,4,4));
  // A divisor equal to the batch capacity shares one xyz triple across
  // every instance of this piece, including when visibility changes.
  const domain=new Float32Array(3);
  if(valid(origin,2))domain.set(origin);
  if(Number.isFinite(halfWidth)&&halfWidth>0)domain[2]=halfWidth;
  g.setAttribute('dirtDomain',new T.InstancedBufferAttribute(domain,3,false,count));
  if(data.sources?.[key])sourceGain(g,data.sources[key],materialNames);
 }
 function write(g,index,values){
  const attr=g?.attributes.dirtBed?.data;
  if(attr?.usage!==T.DynamicDrawUsage)return;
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
