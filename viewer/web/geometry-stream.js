// Native 32-byte corner rows, indexed without converting UVs or normals.
// A gzip member is an ordinary file, so Python's http.server needs no ranges.
const MiB=1024*1024;
// A host limited to text and image types serves each binary file as base64
// text beside its original name. Decode in transit. Quads can span two reads.
const digits=new Uint8Array(128);
for(let i=0;i<64;i++)digits['ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'.charCodeAt(i)]=i;
export function base64Stream(){
 let carry=new Uint8Array(0);
 return new TransformStream({
  transform(chunk,controller){
   let data=chunk;
   if(carry.length){data=new Uint8Array(carry.length+chunk.length);data.set(carry);data.set(chunk,carry.length)}
   const n=data.length&~3;
   carry=data.slice(n);
   if(!n)return;
   const out=new Uint8Array(n/4*3-(data[n-1]===61)-(data[n-2]===61));
   for(let i=0,j=0;i<n;i+=4){
    const v=digits[data[i]&127]<<18|digits[data[i+1]&127]<<12|digits[data[i+2]&127]<<6|digits[data[i+3]&127];
    out[j++]=v>>16;
    if(j<out.length)out[j++]=v>>8&255;
    if(j<out.length)out[j++]=v&255;
   }
   controller.enqueue(out);
  },
  flush(controller){if(carry.length)controller.error(new Error('Incomplete base64 text'))}
 });
}
// A hosted copy can keep its largest files in separate storage under other addresses.
export const address=path=>globalThis.available?.assets?.[path]||path;
export async function binary(path,options){
 const text=globalThis.available?.encoding==='base64';
 const response=await fetch(address(text?path+'.txt':path),options);
 if(!response.ok)throw new Error('Missing '+path);
 return text?response.body.pipeThrough(base64Stream()):response.body;
}
function crc32(bytes){
 const table=new Uint32Array(256);
 for(let i=0;i<256;i++){
  let x=i;
  for(let bit=0;bit<8;bit++)x=(x>>>1)^((x&1)?0xedb88320:0);
  table[i]=x;
 }
 let c=-1;
 for(const b of bytes)c=(c>>>8)^table[(c^b)&255];
 return (c^-1)>>>0;
}

export async function geometryManifest(model,cityBytes){
 if(typeof DecompressionStream!=='function')return null;
 const response=await fetch('geometry/index.json',{cache:'no-cache'});
 if(response.status===404)return null;
 if(!response.ok)throw new Error('Unable to read the geometry index');
 const index=await response.json();
 if(index.format!=='indexed-f32-gzip-1'||index.cityCRC32!==crc32(cityBytes))
  throw new Error('Geometry index belongs to a different survey');
 let size=0;
 for(const [key,piece] of Object.entries(model.pieces)){
  const corners=piece[0].reduce((n,a)=>n+a[2],0);
  if(!corners)continue;
  const item=index.pieces[key];
  if(!item||!/^[a-f0-9]{64}$/.test(item.id)||item.bounds?.length!==6||!item.bounds.every(Number.isFinite)
      ||!Number.isInteger(item.vertices)||item.vertices<1||item.vertices>corners)
   throw new Error('Invalid package for '+key);
  size+=corners*32;
  item.corners=corners;
  item.decoded=item.vertices*32+corners*4;
 }
 if(size!==index.sourceBytes)throw new Error('Geometry source size changed');
 return index.pieces;
}

function unshuffle(bytes,offset,width,count){
 const data=new Uint8Array(count*width);
 for(let col=0;col<width;col++){
  for(let dst=col;dst<data.length;dst+=width)data[dst]=bytes[offset++];
 }
 return data.buffer;
}
async function load(item,signal){
 const reader=(await binary(item.path||'geometry/'+item.id+'.bin',{signal})).pipeThrough(new DecompressionStream('gzip')).getReader();
 const data=new Uint8Array(item.decoded);
 let used=0;
 while(true){
  const {done,value}=await reader.read();
  if(done)break;
  if(used+value.length>data.length){await reader.cancel();throw new Error('Oversized mesh')}
  data.set(value,used);used+=value.length;
 }
 if(used!==data.length)throw new Error('Incomplete mesh');
 const vertices=new Float32Array(unshuffle(data,0,32,item.vertices));
 const index=new Uint32Array(unshuffle(data,item.vertices*32,4,item.corners));
 return {vertices,index};
}

// A district request lists keys nearest first. Keep a warm cache up to the
// decoded buffer budget. Texture and GPU copies have separate lifetimes.
export function createGeometryStream(index,{attach,detach,notify}){
 const compact=(navigator.deviceMemory||8)<=4||matchMedia('(pointer:coarse)').matches;
 const budget=(compact?80:192)*MiB,cache=new Map(),active=new Map(),failed=new Set();
 let wanted=new Set(),queue=[],memory=0,limited=0,finished=0,version=0,isolating,receivedBytes=0;
 function evict(key){
  if(!cache.has(key))return;
  detach(key);memory-=index[key].decoded;cache.delete(key);
 }
 function pump(){
  while(active.size<2&&queue.length){
   const key=queue.shift(),controller=new AbortController();
   active.set(key,controller);
   load(index[key],controller.signal).then(data=>{
    if(controller.signal.aborted||!wanted.has(key))return;
    attach(key,data);receivedBytes+=index[key].bytes;memory+=index[key].decoded;cache.set(key,true);version++;
   }).catch(error=>{
    if(!controller.signal.aborted){failed.add(key);console.warn('Could not load '+key,error)}
   }).finally(()=>{
    active.delete(key);
    if(controller.signal.aborted&&wanted.has(key)&&!cache.has(key))queue.push(key);
    finished++;pump();
    // Draw the first arrivals promptly. Do not rerender the full district
    // every few files while dozens of other chunks are still in flight.
    if(!active.size||finished===3||finished%18===0)
     notify(!active.size,finished===3);
   });
  }
  if(isolating&&!active.size&&!queue.length){
   const done=isolating;isolating=null;
   done([...wanted].every(k=>cache.has(k)));
  }
 }
 function select(keys){
  const next=new Set();
  let reserved=0;
  limited=0;
  for(const key of keys){
   if(next.has(key)||failed.has(key)||!index[key])continue;
   if(reserved+index[key].decoded>budget){limited++;continue}
   next.add(key);reserved+=index[key].decoded;
  }
  if(next.size===wanted.size&&[...next].every(k=>wanted.has(k))){pump();return}
  wanted=next;finished=0;
  for(const [key,task] of active)if(!wanted.has(key))task.abort();
  let projected=reserved;
  for(const key of cache.keys())if(!wanted.has(key))projected+=index[key].decoded;
  for(const key of cache.keys()){
   if(projected<=budget)break;
   if(!wanted.has(key)){projected-=index[key].decoded;evict(key)}
  }
  for(const key of wanted)if(cache.delete(key))cache.set(key,true);
  queue=[...wanted].filter(k=>!active.has(k)&&!cache.has(k));
  pump();
 }
 function cancelKit(){
  if(isolating){isolating(false);isolating=null}
 }
 async function isolate(keys){
  cancelKit();
  if(keys.some(k=>!index[k]))return false;
  for(const key of keys)failed.delete(key);
  const ok=await new Promise(resolve=>{isolating=resolve;select(keys)});
  return ok&&keys.every(k=>cache.has(k));
 }
 function clear(){
  cancelKit();select([]);
  for(const key of cache.keys())evict(key);
 }
 function stats(){
  return {pending:active.size+queue.length,active:active.size,resident:cache.size,
          decodedMiB:Math.round(memory/MiB),budgetMiB:budget/MiB,limited,receivedBytes,version,failed:[...failed]};
 }
 function status(){
  const count=active.size+queue.length;
  if(count)return 'Refining geometry · '+count+' left';
  if(failed.size)return 'Some near meshes unavailable';
  return limited?'Some meshes at distant detail':'';
 }
 return {select,isolate,cancelKit,clear,status,stats};
}
