const assert=require('node:assert/strict');
const fs=require('node:fs');const os=require('node:os');const path=require('node:path');const vm=require('node:vm');
const {spawnSync}=require('node:child_process');const {webcrypto,createHash}=require('node:crypto');
const root=fs.mkdtempSync(path.join(os.tmpdir(),'export-e2e-'));const dest=path.join(root,'Custom Archive');fs.mkdirSync(dest);
const fixture=path.join(__dirname,'native_e2e_fixture.py'),python=process.env.EXPORT_TEST_PYTHON||'python3';
const src=path.join(__dirname,'..','ChromeExtension');const name='fixture.zip',BLOCK=8*1024*1024;
const digest=b=>createHash('sha256').update(b).digest('hex');
function invoke(args,input){const p=spawnSync(python,['-B',fixture,...args,root],{input,maxBuffer:4*1024*1024,timeout:60000});if(p.error)throw p.error;assert.equal(p.signal,null);return p;}
function notFound(){return Object.assign(Error('Not found'),{name:'NotFoundError'});}
// Disk-backed adapter for the browser File System Access API; writes commit on close.
class Dir{
 constructor(p){this.p=p;this.name=path.basename(p);}
 async getFileHandle(n,{create=false}={}){const p=path.join(this.p,n);if(!fs.existsSync(p)){if(!create)throw notFound();fs.writeFileSync(p,'',{flag:'wx'});}return {async getFile(){const b=fs.readFileSync(p);return {size:b.length,text:async()=>b.toString(),arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)};},async createWritable(){let b;return {async write(data){b=typeof data==='string'?Buffer.from(data):Buffer.from(data);},async close(){assert(b);fs.writeFileSync(p,b);},async abort(){}};}};}
 async getDirectoryHandle(n,{create=false}={}){const p=path.join(this.p,n);if(!fs.existsSync(p)){if(!create)throw notFound();fs.mkdirSync(p);}return new Dir(p);}
 async *entries(){for(const n of fs.readdirSync(this.p))yield [n,{}];}
 async removeEntry(n){fs.unlinkSync(path.join(this.p,n));}
}
function event(){const f=[];return {addListener(x){f.push(x);},emit(...a){for(const x of f)x(...a);}};}
async function main(){
 assert.equal(invoke(['create']).status,0);const data=fs.readFileSync(path.join(root,'original.zip'));assert(data.length>2*BLOCK&&data.length<3*BLOCK);
 let network=[],requests=[],nativeCalls=[],mode='interrupt',transient=2,tag='"fixture-v1"',panel,logs=[];
 const onConnect=event();
 const chrome={action:{onClicked:event()},runtime:{onConnect,connect({name:portName}){
  const a={name:portName,onMessage:event(),onDisconnect:event(),disconnect(){},postMessage(m){queueMicrotask(()=>b.onMessage.emit(m));}};
  const b={name:portName,sender:{tab:{id:1},url:'https://chatgpt.com/'},onMessage:event(),onDisconnect:event(),disconnect(){queueMicrotask(()=>a.onDisconnect.emit());},postMessage(m){queueMicrotask(()=>a.onMessage.emit(m));}};
  onConnect.emit(b);return a;
 },connectNative(hostName){assert.equal(hostName,'de.retroniks.openai_export');const p={onMessage:event(),onDisconnect:event(),postMessage(m){
  nativeCalls.push(JSON.parse(JSON.stringify(m)));const body=Buffer.from(JSON.stringify(m)),head=Buffer.alloc(4);head.writeUInt32LE(body.length);
  const r=invoke(['host'],Buffer.concat([head,body]));assert.equal(r.stderr.toString(),'');let at=0,final;
  while(at<r.stdout.length){assert(at+4<=r.stdout.length);const n=r.stdout.readUInt32LE(at);at+=4;assert(at+n<=r.stdout.length);const v=JSON.parse(r.stdout.subarray(at,at+n));at+=n;if(v.type==='result')final=v;queueMicrotask(()=>p.onMessage.emit(v));}
  assert(final,'missing native result');assert.equal(r.status,final.ok?0:1);
 }};return p;}}};
 const ctx=vm.createContext({chrome,crypto:webcrypto,AbortController,URL,performance,clearTimeout,setTimeout:(f,ms)=>setTimeout(f,ms===120000||ms===30000?ms:0),location:{origin:'https://chatgpt.com'},document:{getElementById:()=>null},showDirectoryPicker:async()=>new Dir(dest),console:{log:s=>logs.push(s)},fetch:async(url,opt)=>{
  assert.equal(url,'https://chatgpt.com/backend-api/estuary/content?id=fixture.zip&sig=fixture');assert.equal(opt.credentials,'same-origin');const [a,b]=opt.headers.Range.slice(6).split('-').map(Number);requests.push([a,b]);if(b!==a)assert.equal(opt.headers['If-Range'],tag);
  let status=206;if(a===0&&b!==0&&transient){transient--;if(transient===1)throw new TypeError('simulated network interruption');status=503;}if(a===2*BLOCK&&mode==='interrupt')status=403;
  network.push([a,b,status]);const bytes=data.subarray(a,Math.min(b+1,data.length));return {status,headers:{get(k){return k==='content-range'?`bytes ${a}-${Math.min(b,data.length-1)}/${data.length}`:k==='etag'?tag:null;}},body:{cancel:async()=>{}},arrayBuffer:async()=>bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength)};
 },__export009UI:{makePanel(){panel={host:{dataset:{},remove(){}},header:[],actions:[],out:{textContent:''},progress:{}};return panel;},addButton(arr,label){const b={label,disabled:false,setAttribute(){}};arr.push(b);return b;},updateProgress(){}}});
 for(const n of ['worker.js','download.js'])vm.runInContext(fs.readFileSync(path.join(src,n),'utf8'),ctx);
 const cfg={url:'https://chatgpt.com/backend-api/estuary/content?id=fixture.zip&sig=fixture',name,nonce:'a'.repeat(32)};
 async function attempt(nonce){ctx.__export006Mount({...cfg,nonce});await panel.actions[0].onclick();return panel.out.textContent;}
 const parts=path.join(dest,name+'.range-parts');
 assert.match(await attempt(cfg.nonce),/FAIL: HTTP_403/);assert(logs.some(s=>s.includes('Retry 1/8')));assert(logs.some(s=>s.includes('Retry 2/8')));assert.equal(requests.filter(x=>x[0]===0&&x[1]!==0).length,3);assert.equal(nativeCalls.filter(x=>!x.type).length,0);assert(!fs.existsSync(path.join(dest,name)));
 const files=fs.readdirSync(parts).filter(x=>x.startsWith('part-')).sort();assert.equal(files.length,2);assert.equal(fs.readFileSync(path.join(parts,files[0])).length,BLOCK);console.log('INTERRUPTED_DOWNLOAD_AND_RETRY=PASS saved_blocks=2');
 // Changed ETag must reject the existing identity without fetching another block.
 tag='"fixture-v2"';requests=[];assert.match(await attempt('b'.repeat(32)),/Exportidentität geändert/);assert.deepEqual(requests,[[0,0]]);assert.equal(fs.readdirSync(parts).filter(x=>x.startsWith('part-')).length,2);console.log('CHANGED_ETAG_REJECTED=PASS');
 // Damage a same-length checkpoint. Resume must reuse block 0, repair block 1 and fetch tail.
 tag='"fixture-v1"';mode='resume';requests=[];const damaged=path.join(parts,files[1]);const b=fs.readFileSync(damaged);b[0]^=255;fs.writeFileSync(damaged,b);
 assert.equal(await attempt('c'.repeat(32)),'ARCHIVE_VERIFIED');assert.deepEqual(requests,[[0,0],[BLOCK,2*BLOCK-1],[2*BLOCK,data.length-1]]);assert(logs.some(s=>s.includes('wiederverwendet 1')));assert.deepEqual(fs.readFileSync(path.join(dest,name)),data);assert.equal(fs.readFileSync(path.join(dest,name+'.sha256'),'utf8'),`${digest(data)}  ${name}\n`);assert(!fs.existsSync(parts));assert.equal(nativeCalls.filter(x=>!x.type).length,1);
 const reports=path.join(root,'Archive','Reports');const report=fs.readFileSync(path.join(reports,fs.readdirSync(reports)[0]),'utf8');assert.match(report,/ZIP_CRC_TEST=PASS entries=2/);assert(report.includes('SHA256_TEST=PASS SHA256='+digest(data)));assert.match(report,/RESULT=PASS\nEXIT=0/);
 console.log('RESUME_REUSE_REPAIR_FINALIZE=PASS reused=1 repaired=1 tail=1 bytes='+data.length);
 requests=[];assert.match(await attempt('d'.repeat(32)),/Zieldatei existiert bereits/);assert.equal(requests.length,0);assert.deepEqual(fs.readFileSync(path.join(dest,name)),data);console.log('DUPLICATE_ARCHIVE_PROTECTION=PASS');
 console.log('OFFLINE_CHROME_NATIVE_E2E=PASS');
}
main().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>fs.rmSync(root,{recursive:true,force:true}));
