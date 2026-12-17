const $=id=>document.getElementById(id);
function node(tag,text,cls){
 const n=document.createElement(tag);
 if(text!=null)n.textContent=text;
 if(cls)n.className=cls;
 return n;
}
function link(text,href){
 const n=node('a',text);n.href=href;return n;
}
const label={pending:'Pending',related:'Related frames',captured:'Captured',changed:'Changed',unverified:'Unverified'};
const collator=new Intl.Collator('en',{numeric:true,sensitivity:'base'});
const byName=(a,b)=>collator.compare(a.id,b.id)||collator.compare(a.kind,b.kind);
const rank=r=>r.accepted?5:({captured:4,changed:3,unverified:3,related:2,pending:1})[r.state];
const completion=(a,b)=>rank(b)-rank(a)||b.count-a.count||b.activity-a.activity||byName(a,b);
const sorts={completion,least:(a,b)=>completion(b,a),recent:(a,b)=>b.activity-a.activity,count:(a,b)=>b.count-a.count,
 name:byName,type:(a,b)=>collator.compare(a.kind,b.kind)||byName(a,b)};
const normalized=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const keyOf=r=>r.kind+'/'+r.id;
const recordLink=r=>'register.html?record='+encodeURIComponent(keyOf(r));
const framesFor=name=>Object.hasOwn(data.captures,name)?data.captures[name]:[];
const fields=['q','kind','state','sort'];
const params=new URLSearchParams(location.search);
const size=32;
let data,scope=params.get('record'),opened=scope||params.get('open'),page=Math.max(1,parseInt(params.get('page'))||1);
function updateURL(){
 const query=new URLSearchParams();
 for(const id of fields)if($(id).value&&(id!=='sort'||$(id).value!=='completion'))query.set(id,$(id).value);
 if(page>1)query.set('page',page);
 if(scope)query.set('record',scope);
 if(opened&&opened!==scope)query.set('open',opened);
 history.replaceState(null,'',location.pathname+(query.size?'?'+query:''));
}
function totals(){
 document.title=data.name+' · Field register';
 $('name').textContent=data.name;
 const ids=new Set(data.rows.filter(r=>r.kind==='view').map(r=>r.id));
 const cameras=data.rows.filter(r=>r.kind==='view'&&r.state==='captured').length;
 const count=Object.values(data.captures).flat().length;
 for(const [n,label] of [[data.rows.length,'Inventory rows'],[cameras+' / '+ids.size,'Cameras captured'],[count,'Frame records'],[data.rows.filter(r=>r.accepted).length,'Marked accepted']]){
  const block=node('div');
  block.append(node('strong',n),node('small',label));$('totals').append(block);
 }
 $('source').textContent='Scene metadata SHA-256 · '+data.revision;
 $('source').style.overflowWrap='anywhere';
 const tests=Object.entries(data.walk);
 $('walk').hidden=!tests.length;
 for(const [layer,result] of tests){
  $('tests').append(node('p',layer+' · '+(result.ok===true?'Checks clear':'Requires inspection'),result.ok===true?'':'warning'));
  for(const issue of result.issues||[])$('tests').append(node('p',typeof issue==='string'?issue:JSON.stringify(issue),'warning'));
 }
 if(tests.some(([,result])=>result.ok!==true))$('walk').firstElementChild.textContent='Route checks · issues recorded';
}
function detail(row){
 const box=node('div',null,'detail');
 box.append(link('Link to this record',recordLink(row)));
 if(row.hosts.length)box.append(node('p','Hosts · '+row.hosts.join(' · ')));
 if(row.piece)box.append(node('p',row.piece+' · '+row.position.map(n=>n.toFixed(2)).join(', ')+' m'));
 if(row.street)box.append(node('p',row.street+' · '+row.service));
 if(!row.cameras.length)box.append(node('p','No camera is linked to this record.'));
 else if(row.kind!=='view')box.append(node('p','Related views follow. Check the actual frame for visibility.'));
 for(const view of row.cameras){
  const links=node('div',null,'links');
  links.append(link('Explore '+view,'index.html#'+encodeURIComponent(view)));
  if(row.kind!=='view')links.append(link('Camera record',recordLink({kind:'view',id:view})));
  box.append(links);
  const history=framesFor(view);
  if(!history.length)box.append(node('p','No render receipt.'));
  for(const frame of history){
   const figure=node('div',null,'figure'),notes=node('div');
   if(/^captures\/[a-f0-9]{64}\.png$/.test(frame.file)){
    const a=link('',frame.file),img=node('img');
    img.src=frame.file;img.alt=view+' · '+frame.label;img.loading='lazy';img.decoding='async';
    img.onerror=()=>a.replaceWith(node('p','Frame unavailable','warning'));a.append(img);figure.append(a);
   }
   notes.append(node('small',frame.label+' · '+label[frame.state]+(frame.retained?' · Retained':''),frame.state),node('p',frame.reason),
    node('p',[frame.level===1?'Far mesh':frame.level===0?'Near mesh':'',frame.grey?'Clay':'',frame.samples&&frame.samples+' samples',
     new Date(frame.date).toLocaleString()].filter(Boolean).join(' · ')));
   if(frame.image)notes.append(node('p','PNG SHA-256 · '+frame.image));
   figure.append(notes);box.append(figure);
  }
 }
 return box;
}
function add(row){
 const article=node('article'),b=node('button',null,'record'),heading=node('span');
 b.type='button';
 heading.append(node('small',row.kind),node('b',row.id));
 const count=row.count+' '+(row.kind==='view'?'frame':'related frame')+(row.count===1?'':'s');
 b.append(heading,node('span',label[row.state],row.state),node('span',count,'secondary'),
  node('span',row.accepted?'Marked accepted':'Awaiting review','secondary'));
 article.append(b);$('rows').append(article);
 const key=keyOf(row);
 function show(){
  const yes=opened===key;
  b.setAttribute('aria-expanded',String(yes));
  if(yes)article.append(detail(row));
 }
 show();
 b.onclick=()=>{
  const current=$('rows').querySelector('[aria-expanded=true]');
  if(current){current.setAttribute('aria-expanded','false');current.nextElementSibling?.remove()}
  opened=opened===key?null:key;show();updateURL();
  if(b.getBoundingClientRect().top<0)b.scrollIntoView();
 };
}
function draw(){
 const terms=normalized($('q').value).split(' '),kind=$('kind').value,state=$('state').value,sort=$('sort').value;
 const found=data.rows.filter(r=>(!scope||keyOf(r)===scope)&&(!kind||kind===r.kind)&&
  (!state||(state==='open'?!r.accepted:state==='accepted'?r.accepted:r.state===state))&&terms.every(s=>r.terms.includes(s)));
 found.sort((a,b)=>sorts[sort](a,b)||completion(a,b));
 const pages=Math.max(1,Math.ceil(found.length/size));
 page=Math.min(page,pages);
 const start=(page-1)*size;
 $('rows').replaceChildren();found.slice(start,start+size).forEach(add);
 $('results').textContent=found.length?(start+1)+'–'+Math.min(start+size,found.length)+' of '+found.length+' records':'No matching records. Try Reset.';
 $('scope').textContent=scope||'';
 $('page').textContent=page+' / '+pages;$('prev').disabled=page===1;$('next').disabled=page===pages;
 updateURL();
}
function change(){
 scope=opened=null;page=1;draw();
}
async function start(){
 const res=await fetch('register.json',{cache:'no-store'});
 if(!res.ok)throw new Error('Missing register');
 data=await res.json();
 totals();
 for(const row of data.rows){
  const passes=row.cameras.flatMap(v=>framesFor(v).map(f=>f.label));
  row.terms=normalized([row.kind,row.id,row.street,row.service,row.piece,...row.hosts,...row.cameras,...passes].join(' '));
 }
 for(const k of [...new Set(data.rows.map(r=>r.kind))].sort())$('kind').add(new Option(k,k));
 for(const id of fields){
  const v=params.get(id),field=$(id);
  if(v&&(id==='q'||Array.from(field.options).some(o=>o.value===v)))field.value=v;
  field.oninput=change;
 }
 const form=document.querySelector('form');
 form.onsubmit=e=>e.preventDefault();
 $('clear').onclick=()=>{form.reset();change();$('q').focus()};
 for(const [id,n] of [['prev',-1],['next',1]])$(id).onclick=()=>{page+=n;opened=null;draw();$('results').scrollIntoView()};
 draw();
 $('loading').hidden=true;document.querySelector('main').hidden=false;
}
start().catch(e=>{$('loading').textContent='Register unavailable. '+e.message});
