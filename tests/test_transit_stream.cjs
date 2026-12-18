// Base64 transit decoding and stored addresses, without a browser.
// Usage: node tests/test_transit_stream.cjs [file.txt]  (prints the decoded sha256)
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const source=fs.readFileSync(path.join(__dirname,'../viewer/web/geometry-stream.js'),'utf8').replace(/^export /gm,'');
let asked=[],served={};
const fetch=async url=>{asked.push(url);const body=served[url];
 return {ok:body!=null,body:body==null?null:new Blob([body]).stream()}};
const {base64Stream,address,binary}=new Function('fetch',source+';return {base64Stream,address,binary}')(fetch);
const collect=async stream=>Buffer.from(await new Response(stream).arrayBuffer());
// Feed the text in cuts that never respect a quad.
const pieces=(text,cuts)=>new ReadableStream({start(c){let at=0,i=0;while(at<text.length){const n=cuts[i++%cuts.length];c.enqueue(text.subarray(at,at+n));at+=n}c.close()}});
(async()=>{
 let seed=11;const random=()=>(seed=seed*1103515245+12345&0x7fffffff)/0x7fffffff;
 for(const size of [0,1,2,3,4,5,255,256,257,4099]){
  const data=Buffer.from(Array.from({length:size},()=>random()*256|0)),text=Buffer.from(data.toString('base64'));
  for(const cuts of [[1],[2,5],[3],[7,1,1,6],[4],[1000]])
   assert.deepEqual(await collect(pieces(text,cuts).pipeThrough(base64Stream())),data,'size '+size+' cuts '+cuts);
 }
 // A cut inside the padding still ends on the right byte.
 assert.deepEqual(await collect(pieces(Buffer.from('QUI='),[3,1]).pipeThrough(base64Stream())),Buffer.from('AB'));
 assert.deepEqual(await collect(pieces(Buffer.from('QQ=='),[2,1,1]).pipeThrough(base64Stream())),Buffer.from('A'));
 await assert.rejects(collect(pieces(Buffer.from('QUJDR'),[5]).pipeThrough(base64Stream())),/Incomplete base64 text/);

 // An ordinary site asks for the file itself.
 served={'city1.bin':Buffer.from([1,2,3])};
 assert.equal(address('city1.bin'),'city1.bin');
 assert.deepEqual(await collect(await binary('city1.bin')),Buffer.from([1,2,3]));
 // A text host asks for the encoded neighbour, at its stored address if it has one.
 globalThis.available={encoding:'base64',assets:{'g/near.txt':'/_blob/77'}};
 served={'/_blob/77':Buffer.from(Buffer.from('near').toString('base64')),'g/held.txt':Buffer.from(Buffer.from('held').toString('base64'))};
 asked=[];
 assert.equal((await collect(await binary('g/near'))).toString(),'near');
 assert.equal((await collect(await binary('g/held'))).toString(),'held');
 assert.deepEqual(asked,['/_blob/77','g/held.txt']);
 await assert.rejects(binary('g/lost'),/Missing g\/lost/);
 delete globalThis.available;

 console.log('transit stream ok');
 const file=process.argv[2];
 if(file)console.log(crypto.createHash('sha256').update(await collect(pieces(fs.readFileSync(file),[8191,3,65536]).pipeThrough(base64Stream()))).digest('hex'));
})().catch(error=>{console.error(error);process.exit(1)});
