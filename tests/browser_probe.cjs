// Real-browser check of a served atlas or a hosted bundle. Records console
// faults, failed and foreign requests, loaded map widths and deep links.
// Usage: node tests/browser_probe.cjs http://127.0.0.1:8117/ out-dir
//   [--device desktop,phone] [--pages index.html#FishBed,inspection.html?kind=interior]
//   [--warm South,FishBed] [--interact] [--isolate] [--shots] [--limit seconds]
// --isolate aborts every request to another host, as a strict hosting policy does.
// --interact drives dirt, light and orbit, then checks each undo restores the frame.
// --warm visits the destinations twice in one session and compares each
// settled map plan with a cold load of the same link.
const {chromium,devices}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const [base,out,...rest]=process.argv.slice(2);
if(!base||!out){console.error('Usage: browser_probe.cjs <base-url> <out-dir> [options]');process.exit(2)}
const option=(name,fallback)=>{const i=rest.indexOf('--'+name);return i<0?fallback:rest[i+1]};
const flag=name=>rest.includes('--'+name);
const kinds=option('device','desktop,phone').split(',');
const pages=option('pages','index.html,inspection.html,work.html,materials.html,stills.html').split(',').filter(Boolean);
const warm=option('warm','').split(',').filter(Boolean);
const profiles={desktop:{viewport:{width:1440,height:900}},phone:{...devices['Pixel 7']}};
const noise=/GPU stall due to ReadPixels|GL Driver Message/;
fs.mkdirSync(out,{recursive:true});

function watch(page,record){
 page.on('console',m=>{if(['error','warning'].includes(m.type())&&!noise.test(m.text()))record.console.push(m.type()+' · '+m.text().slice(0,300))});
 page.on('pageerror',e=>record.console.push('exception · '+String(e).slice(0,300)));
 page.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ERR_ABORTED')||new URL(r.url()).origin!==new URL(base).origin)record.failed.push(r.url()+' · '+r.failure()?.errorText)});
 page.on('response',r=>{record.requests++;if(r.status()>=400)record.failed.push(r.url()+' · '+r.status())});
}
// The survey is settled once two polls agree and nothing is pending.
async function settle(page,limit=Number(option('limit',420))*1000){
 const start=Date.now();
 await page.waitForFunction(()=>window.survey||!document.getElementById('key').hidden,null,{timeout:limit});
 let last='';const trail=[];
 while(Date.now()-start<limit){
  const state=await page.evaluate(()=>{
   if(!window.survey)return {webgl:false,note:document.getElementById('key').textContent};
   const t=survey.textures.stats(),g=survey.geometry?.stats()||null;
   return {webgl:true,ready:t.ready&&(!g||!g.pending)&&document.getElementById('busy').hidden,textures:t,geometry:g,
    hash:decodeURIComponent(location.hash),caption:document.getElementById('caption').textContent,
    status:document.getElementById('stream').textContent,triangles:survey.renderer.info.render.triangles,
    room:survey.rooms.model?.children.length||0,notice:document.getElementById('notice').hidden?'':document.getElementById('notice').textContent,
    maxTexture:survey.renderer.capabilities.maxTextureSize,pixelRatio:survey.renderer.getPixelRatio()};
  });
  if(!state.webgl)return state;
  trail.push({ready:state.ready,busy:state.status,textures:[state.textures.ready,state.textures.pending,state.textures.active,state.textures.allocatedMiB],
   geometry:state.geometry&&[state.geometry.pending,state.geometry.resident,state.geometry.decodedMiB],triangles:state.triangles});
  const key=JSON.stringify([state.textures.maps,state.geometry?.resident,state.triangles]);
  if(state.ready&&key===last){state.seconds=(Date.now()-start)/1000;return state}
  last=state.ready?key:'';
  await page.waitForTimeout(1500);
 }
 // Say what kept moving. A plan that never rests is a fault to read, not a crash.
 const error=new Error('Survey did not settle · '+JSON.stringify(trail.slice(-6)));
 throw error;
}
const plan=state=>Object.fromEntries(state.textures.maps.filter(m=>m.target).map(m=>[m.file,m.width]));
function grade(state){
 const maps=state.textures.maps.filter(m=>m.target);
 return {wanted:maps.length,missing:maps.filter(m=>m.error||!m.width).map(m=>m.file),
  short:maps.filter(m=>m.width<Math.min(m.target,m.native)).map(m=>m.file),
  native:maps.filter(m=>m.width===m.native).length,
  // Held under the width the view resolves, by the memory budget alone.
  starved:maps.filter(m=>m.goal&&m.target<Math.min(m.goal,m.native||m.goal)).map(m=>m.file+' '+m.target+'<'+Math.min(m.goal,m.native||m.goal)),
  allocatedMiB:state.textures.allocatedMiB,budgetMiB:state.textures.budgetMiB,
  geometryMiB:state.geometry?.decodedMiB,geometryBudgetMiB:state.geometry?.budgetMiB,
  farOnly:state.geometry?.limited||0,unavailable:state.geometry?.failed||[]};
}
async function explorer(page,record){
 const state=await settle(page);
 if(!state.webgl){record.webgl=false;record.note=state.note;return}
 Object.assign(record,{webgl:true,hash:state.hash,caption:state.caption,status:state.status,notice:state.notice,triangles:state.triangles,
  seconds:state.seconds,maxTexture:state.maxTexture,pixelRatio:state.pixelRatio,room:state.room,...grade(state),plan:plan(state)});
}
const ready={
 register:async(page,record)=>{
  await page.waitForSelector('#register:not([hidden])',{timeout:120000});
  Object.assign(record,await page.evaluate(()=>({note:document.getElementById('note').textContent,rows:document.querySelectorAll('tbody tr.row').length,
   work:[...document.querySelectorAll('#work summary')].map(s=>s.textContent),workRows:document.querySelectorAll('#work li').length,
   filter:document.getElementById('kind').value,images:[...document.images].filter(i=>i.complete&&!i.naturalWidth).length})));
 },
 work:async(page,record)=>{
  await page.waitForSelector('#register:not([hidden])',{timeout:60000});
  Object.assign(record,await page.evaluate(()=>({counts:document.getElementById('counts').textContent,rows:document.querySelectorAll('#list article').length,
   open:document.querySelector('.detail')?.id||'',levels:[...document.querySelectorAll('#levels button')].map(b=>b.textContent)})));
 },
 explorer
};
// A hosted register serves its own page as the index. Identify a page by content.
const identify=page=>page.evaluate(()=>{
 const has=(...ids)=>ids.every(id=>document.getElementById(id));
 return has('world','place')?'explorer':has('summary','note','paging')?'register':has('levels','counts')?'work':''});
async function visit(browser,kind,target){
 const context=await browser.newContext(profiles[kind]),page=await context.newPage();
 const record={device:kind,page:target,console:[],failed:[],foreign:[],requests:0};
 // Intercept only when isolating. An ordinary run must see the network as a visitor does.
 const foreign=url=>!['data:','blob:'].includes(url.protocol)&&url.origin!==new URL(base).origin;
 page.on('request',r=>{const url=new URL(r.url());if(foreign(url))record.foreign.push(url.origin)});
 if(flag('isolate'))await context.route(url=>foreign(url),route=>route.abort());
 watch(page,record);
 try{
  // A build without a still catalogue must not offer its gallery anywhere.
  if(target.startsWith('stills.html')){
   await page.goto(new URL('index.html',base).href,{waitUntil:'domcontentloaded',timeout:120000});
   const offered=await page.evaluate(()=>!!window.available?.gallery);
   if(!offered){
    record.offered=false;record.linked=await page.evaluate(()=>!document.getElementById('gallery').hidden);
    if(record.linked)record.error='Gallery linked without a catalogue';
    await context.close();return record;
   }
  }
  await page.goto(new URL(target,base).href,{waitUntil:'load',timeout:120000});
  record.kind=await identify(page);
  if(ready[record.kind])await ready[record.kind](page,record);
  else{
   await page.waitForLoadState('networkidle',{timeout:60000}).catch(()=>{});
   record.text=(await page.evaluate(()=>document.body.innerText)).length;
   record.images=await page.evaluate(()=>[document.images.length,[...document.images].filter(i=>i.complete&&!i.naturalWidth).length]);
  }
  if(flag('shots'))await page.screenshot({path:path.join(out,kind+'-'+target.replace(/[^\w.]+/g,'_')+'.png')});
 }catch(error){record.error=String(error).slice(0,400)}
 if(flag('interact')&&record.kind==='explorer'&&!record.error&&record.webgl){
  // Each control must change the frame, and undoing it must return the
  // identical frame and map plan. Rendering is on demand, so a difference
  // after the undo is stale state, not noise.
  const crypto=require('node:crypto');
  const frame=async()=>{const state=await settle(page);await page.waitForTimeout(400);
   return {hash:crypto.createHash('sha256').update(await page.screenshot()).digest('hex'),plan:JSON.stringify(plan(state)),ratio:state.pixelRatio}};
  const dirt=async v=>{await page.selectOption('#soil',String(v));return frame()};
  const box=page.viewportSize();
  await page.mouse.move(2,box.height/2);
  const first=await frame(),off=await dirt(0),heavy=await dirt(2),back=await dirt(1);
  // Compare the scene, not the pressed button. Clear hover and focus first.
  const light=async()=>{await page.click('#light');await page.mouse.move(2,box.height/2);await page.evaluate(()=>document.activeElement?.blur());return frame()};
  const neutral=await light(),lit=await light();
  await page.mouse.move(box.width/2,box.height/2);await page.mouse.down();
  await page.mouse.move(box.width/2+90,box.height/2+20,{steps:6});await page.mouse.up();
  const turned=await frame();
  await page.evaluate(v=>survey.go(v),decodeURIComponent(new URL(page.url()).hash.slice(1))||'South');
  const home=await frame();
  record.interact={dirtChanges:new Set([first.hash,off.hash,heavy.hash]).size===3,dirtRestores:back.hash===first.hash,
   lightChanges:neutral.hash!==first.hash,lightRestores:lit.hash===first.hash,orbitChanges:turned.hash!==first.hash,
   viewRestores:home.hash===first.hash,planHeld:[off,heavy,back,neutral,lit,home].every(f=>f.plan===first.plan),
   ratioHeld:[off,heavy,back,neutral,lit,turned,home].every(f=>f.ratio===first.ratio)};
  const failed=Object.entries(record.interact).filter(([,ok])=>!ok).map(([k])=>k);
  if(failed.length)record.error='Controls: '+failed.join(', ');
 }
 if(warm.length&&record.kind==='explorer'&&!record.error&&record.webgl){
  // Repeat every destination in the open session. A settled revisit must
  // hold the same widths as a cold load of that link.
  record.warm={};
  rounds:for(const round of [1,2])for(const view of warm){
   try{
    await page.evaluate(v=>survey.go(v),view);
    await page.waitForTimeout(600);
    const state=await settle(page);
    record.warm[view+'·'+round]={...grade(state),plan:plan(state),caption:state.caption,room:state.room};
   }catch(error){record.error=view+' round '+round+' · '+String(error).slice(0,1500);break rounds}
  }
 }
 await context.close();
 return record;
}
(async()=>{
 const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const records=[];
 for(const kind of kinds)for(const target of pages){
  const record=await visit(browser,kind,target);
  records.push(record);
  console.log(kind,target,record.error||'',record.console.length+' console',record.failed.length+' failed',record.foreign.length+' foreign',
   record.wanted!=null?record.wanted+' maps '+record.allocatedMiB+'/'+record.budgetMiB+' MiB · '+record.missing.length+' missing · '+record.short.length+' short':'');
 }
 if(warm.length){
  // Cold reference for each warm destination, one fresh session per link.
  for(const kind of kinds)for(const view of warm){
   const cold=await visit(browser,kind,'index.html#'+view),host=records.find(r=>r.device===kind&&r.warm);
   if(!host||cold.error)continue;
   for(const round of [1,2]){
    const seen=host.warm[view+'·'+round],lower=[],higher=[];
    if(!seen)continue;
    for(const [file,width] of Object.entries(cold.plan||{})){
     const other=seen.plan[file]||0;
     if(other<width)lower.push(file+' '+other+'<'+width);
     if(other>width)higher.push(file+' '+other+'>'+width);
    }
    seen.cold={wanted:cold.wanted,allocatedMiB:cold.allocatedMiB,warmBelowCold:lower,coldBelowWarm:higher};
    console.log(kind,view,'round',round,'cold',cold.wanted,'maps',cold.allocatedMiB,'MiB · warm below cold',lower.length,'· cold below warm',higher.length);
   }
  }
 }
 await browser.close();
 fs.writeFileSync(path.join(out,'probe.json'),JSON.stringify({base,isolate:flag('isolate'),records},null,1));
 const bad=records.filter(r=>r.error||r.console.some(c=>!c.startsWith('warning'))||r.failed.length||(flag('isolate')&&r.foreign.length)||r.missing?.length||r.short?.length);
 console.log(records.length+' visits · '+bad.length+' with faults');
 process.exitCode=bad.length?1:0;
})();
