(()=>{
/* Regular, user-authenticated Chrome tab. No session credentials exported. */
const BLOCK=8*1024*1024;
function rangeMeta(status, range, tag, a, b, expected){
 if(status!==206) throw Error('HTTP_'+status);
 const m=/^bytes (\d+)-(\d+)\/(\d+)$/.exec(range||'');
 if(!m || !/^"[^"\r\n]+"$/.test(tag||'')) throw Error('RANGE_OR_STRONG_ETAG');
 const [x,y,total]=m.slice(1).map(Number);
 if(![x,y,total].every(Number.isSafeInteger)||total<=0||x!==a||y!==Math.min(b,total-1)||x>y) throw Error('RANGE_MISMATCH');
 if(expected&&(expected.total!==total||expected.etag!==tag)) throw Error('IDENTITY_CHANGED');
 return {total,etag:tag,length:y-x+1};
}
async function hash(data){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');}
async function getRange(url,a,b,expected,log){
 for(let attempt=1;attempt<=8;attempt++){
  const ctrl=new AbortController(), timer=setTimeout(()=>ctrl.abort(),120000);let response;
  try{
   response=await fetch(url,{credentials:'same-origin',cache:'no-store',redirect:'error',headers:{Range:`bytes=${a}-${b}`,...(expected?{'If-Range':expected.etag}:{})},signal:ctrl.signal});
   if(response.status!==206){const s=response.status;throw Object.assign(Error('HTTP_'+s),{fatal:![408,429,500,502,503,504].includes(s)});}
   let meta;try{meta=rangeMeta(response.status,response.headers.get('content-range'),response.headers.get('etag'),a,b,expected);}catch(e){e.fatal=true;throw e;}
   if(response.headers.get('content-encoding')&&!['identity'].includes(response.headers.get('content-encoding').toLowerCase()))throw Object.assign(Error('CONTENT_ENCODING'),{fatal:true});
   const data=await response.arrayBuffer();if(data.byteLength!==meta.length)throw Error('BODY_LENGTH');
   return {...meta,data};
  }catch(e){try{await response?.body?.cancel()}catch(_){}if(e.fatal||attempt===8)throw e;log(`Retry ${attempt}/8 | Offset ${a}`);await new Promise(r=>setTimeout(r,Math.min(30000,1000*2**attempt)));}finally{clearTimeout(timer);}
 }
}
async function readFile(dir,name){try{return await (await dir.getFileHandle(name)).getFile();}catch(e){if(e.name==='NotFoundError')return null;throw e;}}
async function writeFile(dir,name,data){const f=await dir.getFileHandle(name,{create:true});const w=await f.createWritable();try{await w.write(data);await w.close();}catch(e){try{await w.abort()}catch(_){}throw e;}}
async function destinationPreflight(dest,cfg,total){
 const marker='.openai-export-destination-'+cfg.nonce;
 if(await readFile(dest,marker))throw Error('PREFLIGHT_MARKER_EXISTS');
 await writeFile(dest,marker,cfg.nonce);
 try{return await new Promise((resolve,reject)=>{
  const port=chrome.runtime.connect({name:'export-finalize'});let settled=false;
  const timer=setTimeout(()=>finish(false,'PREFLIGHT_TIMEOUT'),30000);
  function finish(ok,message){if(settled)return;settled=true;clearTimeout(timer);try{port.disconnect();}catch(_){}ok?resolve(message):reject(Error(message));}
  port.onMessage.addListener(m=>{if(m.type==='result')finish(m.ok,m.message);});
  port.onDisconnect.addListener(()=>finish(false,'NATIVE_HOST_UNAVAILABLE'));
  port.postMessage({type:'preflight',name:cfg.name,nonce:cfg.nonce,total});
 });}finally{await dest.removeEntry(marker);}
}
function partName(index,digest){return `part-${String(index).padStart(8,'0')}-${digest}.bin`;}
function mountDownload(cfg){
 if(location.origin!=='https://chatgpt.com')throw Error('Angemeldeter ChatGPT-Tab erforderlich');
 const prior=document.getElementById('export-005');if(prior){if(prior.dataset.active==='1')throw Error('Download läuft bereits');prior.remove();}
 const ui=globalThis.__export009UI;
 const {host:panel,header,actions,out,progress}=ui.makePanel('export-005','Export herunterladen','Den bei der Installation konfigurierten Zielordner auswählen. Bereits geprüfte Blöcke werden wiederverwendet.');
 const button=ui.addButton(actions,'Export starten / fortsetzen','primary');
 const close=ui.addButton(header,'×','close');close.setAttribute('aria-label','Schließen');close.onclick=()=>{if(panel.dataset.active!=='1')panel.remove();};
 const log=s=>{out.textContent=s;ui.updateProgress(progress,s);console.log('[Export 005] '+s);};
 button.onclick=async()=>{button.disabled=true;close.disabled=true;panel.dataset.active='1';let done=0;
  try{
   const dest=await showDirectoryPicker({mode:'readwrite'});
   if(await readFile(dest,cfg.name))throw Error('Zieldatei existiert bereits');
   const probe=await getRange(cfg.url,0,0,null,log);log('Zielordner und Speicherplatz werden geprüft …');await destinationPreflight(dest,cfg,probe.total);log('Zielordner und Speicherplatz: PASS');const identity={schema:1,name:cfg.name,total:probe.total,etag:probe.etag,block:BLOCK};
   const dir=await dest.getDirectoryHandle(cfg.name+'.range-parts',{create:true});
   const existing=await readFile(dir,'identity.json');
   if(existing){const old=JSON.parse(await existing.text());if(Object.keys(identity).some(k=>old[k]!==identity[k]))throw Error('Exportidentität geändert; Teile bleiben erhalten');}
   else {for await(const [n] of dir.entries())if(n!=='identity.json')throw Error('Teile ohne Identitätsdatei');await writeFile(dir,'identity.json',JSON.stringify(identity));}
   const files=new Map();for await(const [n,h] of dir.entries()){const m=/^part-(\d{8})-([a-f0-9]{64})\.bin$/.exec(n);if(m){const i=Number(m[1]);if(files.has(i))throw Error('Mehrdeutige Teildateien');files.set(i,{name:n,digest:m[2]});}}
   const start=performance.now();let downloaded=0, reused=0;
   for(let a=0,i=0;a<identity.total;a+=BLOCK,i++){
    const b=Math.min(a+BLOCK-1,identity.total-1);const old=files.get(i);
    if(old){const f=await readFile(dir,old.name);if(f&&f.size===b-a+1&&await hash(await f.arrayBuffer())===old.digest){reused++;}else{const r=await getRange(cfg.url,a,b,identity,log);if(await hash(r.data)!==old.digest)throw Error('Blockidentität geändert: '+i);await writeFile(dir,old.name,r.data);downloaded+=r.data.byteLength;}}
    else{const r=await getRange(cfg.url,a,b,identity,log);const digest=await hash(r.data);await writeFile(dir,partName(i,digest),r.data);downloaded+=r.data.byteLength;}
    done+=b-a+1;const rate=downloaded/Math.max((performance.now()-start)/1000,.001);log(`${done}/${identity.total} Bytes | ${(100*done/identity.total).toFixed(2)}%\n${(rate/1048576).toFixed(2)} MiB/s | ETA ${rate?Math.ceil((identity.total-done)/rate)+' s':'–'} | wiederverwendet ${reused}`);
   }
   await writeFile(dir,'complete-'+cfg.nonce+'.json',JSON.stringify({nonce:cfg.nonce,total:identity.total,name:cfg.name,etag:identity.etag}));log('DOWNLOAD COMPLETE – '+done+' Bytes. Lokale Finalisierung läuft.');
   await new Promise((resolve,reject)=>{const port=chrome.runtime.connect({name:'export-finalize'});let settled=false;port.onMessage.addListener(m=>{log(m.message);if(m.type==='result'){settled=true;port.disconnect();m.ok?resolve():reject(Error(m.message));}});port.onDisconnect.addListener(()=>{if(!settled)reject(Error('Native Host getrennt; Teile bleiben erhalten'));});port.postMessage({type:'finalize',name:cfg.name,nonce:cfg.nonce});});
  }catch(e){log('FAIL: '+(e.message||e.name)+' | bestätigte Bytes: '+done);button.disabled=false;}finally{panel.dataset.active='0';close.disabled=false;}
 };
}
if(typeof module!=='undefined'&&module.exports)module.exports={rangeMeta,partName};

globalThis.__export006Mount=mountDownload;
})();
