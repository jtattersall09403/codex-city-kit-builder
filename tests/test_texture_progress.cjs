// Standalone WebGL loader lifecycle, using synthetic headers and a mock GPU.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const source=fs.readFileSync(path.join(__dirname,'../viewer/web/texture-stream.js'),'utf8')
 .replace("import * as T from 'three';",'').replace('export function','function');
class Texture{
 constructor(pixels,w,h){this.repeat={set(){}};this.size=w;this.pixels=pixels}
 dispose(){this.disposed=true}
}
class Vector2{set(x,y){this.x=x;this.y=y}}
const T={DataTexture:Texture,Texture,ShaderMaterial:Texture,Vector2,
 WebGLRenderTarget:class {constructor(w,h){this.width=w;this.height=h}}};
let broken=true,downloads=0,uploads=0,delay=false;
const events={};
const renderer={
 capabilities:{maxTextureSize:4096,getMaxAnisotropy:()=>4},
 domElement:{addEventListener(k,cb){events[k]=cb}},shadowMap:{enabled:true},
 initTexture(t){assert(t.needsUpdate);uploads++},
 getDrawingBufferSize(size){size.set(640,480)},render(){},setRenderTarget(){},getRenderTarget(){return null},
 readRenderTargetPixels(rt,x,y,w,h,bytes){bytes[0]=1;bytes[1]=144}
};
async function fetch(name,options){
 assert(name.startsWith('../leafcards'));assert(options.signal);
 downloads++;
 if(delay)await wait(80);
 if(broken&&name.endsWith('_r.webp'))return {ok:false};
 const header=Buffer.alloc(32);header.write('VP8X',12);header.writeUInt32LE(2047,24);
 return {ok:true,blob:async()=>new Blob([header])};
}
const create=Function('T','fetch','createImageBitmap','matchMedia','navigator','console',source+';return createTextureStream')
 (T,fetch,async(blob,options)=>{assert(!options.resizeWidth);return {close(){}}},()=>({matches:false}),{deviceMemory:8},{warn(){}});
const mat={userData:{preview:{size:128,pixels:new Uint8Array(128*128*4)}}};
const camera={matrixWorld:{elements:[0]},projectionMatrix:{elements:[0]}};
const group={uuid:'first',userData:{},children:[{uuid:1}],traverseVisible(cb){
 cb({isMesh:true,material:[mat],geometry:{groups:[{materialIndex:0}]}});
}};
const mgr=create(renderer,{leafcards:mat},()=>{},()=>{},{leafcards:{mapSizes:{'leafcards.webp':4096}}},'../');
async function settle(){
 for(let i=0;i<300&&mgr.stats().pending;i++)await wait(12);
 assert.equal(mgr.stats().pending,false);
}
(async()=>{
 assert.equal(mat.map.size,128);
 assert.equal(mgr.stats().ready,false);
 assert.equal(mgr.stats().loaded,0);
 mgr.update({},camera,group);
 await settle();
 assert.equal(mgr.stats().ready,false);
 assert.equal(mgr.stats().failed,1);
 assert.equal(mgr.stats().loaded,2);
 assert.match(mgr.status(),/unavailable/);
 broken=false;
 mgr.update({},camera,group,true);
 await settle();
 assert.equal(mgr.stats().ready,true);
 assert.equal(mgr.stats().wanted,3);
 assert.equal(mgr.stats().loaded,3);
 assert.equal(uploads,3);
 for(const item of mgr.stats().maps){
  assert.equal(item.native,2048);assert.equal(item.width,2048);
 }
 const hot=downloads;
 mgr.update({},camera,group);await settle();
 assert.equal(downloads,hot);
 events.webglcontextlost();
 assert(!mgr.stats().ready&&mgr.stats().lost);
 events.webglcontextrestored();
 assert.equal(mat.map.size,128);
 assert.equal(mgr.stats().loaded,0);
 assert(!mgr.stats().ready);
 delay=true;
 mgr.update({},camera,group);
 await settle();
 assert.equal(mgr.stats().ready,true);
 assert.equal(mgr.stats().loaded,3);
 assert.equal(uploads,6);
 console.log('Passed preview, native upload, failed map, retry, warm reuse and context restoration.');
})().catch(err=>{console.error(err);process.exitCode=1});
