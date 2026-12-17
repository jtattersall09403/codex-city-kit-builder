// Offline check of real channel headers, cold allocations and repeat plans.
// Usage: node tests/test_texture_stream.cjs /absolute/path/to/work/Gideon/atlas
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const atlas=process.argv[2];
const makePath=file=>path.join(atlas,file);
const response=JSON.parse(fs.readFileSync(makePath('response.json')));
const names=Object.keys(response);
const source=fs.readFileSync(makePath('texture-stream.js'),'utf8')
 .replace("import * as T from 'three';",'').replace('export function','function')
 .replace('return {update,stats,status};','return {update,stats,status,plan};');
let compact=false;
const Mock=class{repeat={set(){}};dispose(){}};
const T={DataTexture:Mock,Texture:Mock,ShaderMaterial:Mock,Vector2:Mock,WebGLRenderTarget:Mock};
const downloads=[],uploads=[];
async function fetch(file){
 const b=Buffer.alloc(32),handle=fs.openSync(makePath(file),'r');
 try{assert.equal(fs.readSync(handle,b,0,32,0),32);}finally{fs.closeSync(handle)}
 downloads.push(file);
 return {ok:true,blob:async()=>new Blob([b])};
}
const make=Function('T','fetch','matchMedia','createImageBitmap','navigator',source+';return createTextureStream')
 (T,fetch,()=>({matches:compact}),async()=>({close(){}}),{deviceMemory:8});
const renderer={capabilities:{maxTextureSize:4096,getMaxAnisotropy:()=>16},
 initTexture(t){uploads.push(t.name)},domElement:{addEventListener(){}}};
async function pose(name,span,count,context){
 const selected=context?names:[name];
 const mats=Object.fromEntries(selected.map(k=>[k,{}]));
 const mgr=make(renderer,mats,()=>{},()=>{},response);
 async function settle(){
  mgr.plan(selected.map(k=>k===name?count:150),selected.map(k=>k===name?span:350),
   new Set(selected.map((_,i)=>i)));
  for(let i=0;mgr.stats().pending&&i<300;i++)await new Promise(r=>setTimeout(r,1));
  const st=mgr.stats();
  assert(!st.pending&&st.allocatedMiB<=st.budgetMiB);
  assert(!st.maps.some(m=>m.error||m.width!==m.target||!m.width));
  return st;
 }
 downloads.length=uploads.length=0;
 const cold=await settle(),warm=await settle();
 assert.deepEqual(cold.maps,warm.maps);
 const files=cold.maps.map(m=>m.file).sort();
 assert.deepEqual(downloads.sort(),files);
 assert.deepEqual(uploads.sort(),files);
 for(const m of cold.maps){
  const key=m.file.replace(/(_[rn])?\.webp$/,'');
  assert.equal(m.native,response[key].mapSizes[m.file]);
  if(key===name&&!context&&span>=900)assert.equal(m.width,m.native);
 }
}
(async()=>{
 for(compact of [false,true]){
  await pose('greyoak',1024,4147,false);
  await pose('oak',912,15496,false);
  await pose('oak',342,5314,true);
  await pose('greyoak',645,3060,true);
 }
 console.log('Eight close and mixed-channel replay plans passed.');
})().catch(e=>{console.error(e);process.exitCode=1});
