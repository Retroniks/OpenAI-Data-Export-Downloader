/* Normal authenticated Chrome session; user runs this explicitly. */
async function probeRanges(cfg, fetcher=fetch, cryptoImpl=crypto) {
  const results=[]; let etag=null;
  for(const sample of cfg.samples){
    const ctrl=new AbortController(); const timer=setTimeout(()=>ctrl.abort(),30000);
    let r,reader;
    try {
      const headers={Range:`bytes=${sample.a}-${sample.b}`}; if(etag)headers['If-Range']=etag;
      r=await fetcher(cfg.url,{credentials:'same-origin',cache:'no-store',redirect:'follow',headers,signal:ctrl.signal});
      if(new URL(r.url).origin!==cfg.origin)throw Error('CROSS_ORIGIN');
      if(r.status!==206)throw Error('HTTP_'+r.status);
      const m=/^bytes (\d+)-(\d+)\/(\d+)$/.exec(r.headers.get('content-range')||'');
      const tag=r.headers.get('etag')||'';
      if(!m||!/^"[^"\r\n]+"$/.test(tag))throw Error('RANGE_OR_ETAG');
      const [a,b,total]=m.slice(1).map(Number);
      if(![a,b,total].every(Number.isSafeInteger)||a!==sample.a||b!==sample.b||total!==cfg.total||b>=total)throw Error('CONTENT_RANGE');
      if(etag!==null&&tag!==etag)throw Error('IDENTITY_CHANGED'); etag=tag;
      const data=new Uint8Array(b-a+1);let pos=0;reader=r.body.getReader();
      while(true){const {done,value}=await reader.read();if(done)break;if(pos+value.length>data.length)throw Error('BODY_LENGTH');data.set(value,pos);pos+=value.length;}
      if(pos!==data.length)throw Error('BODY_LENGTH');
      const digest=Array.from(new Uint8Array(await cryptoImpl.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
      results.push({a,b,sha256:digest});
    }finally{clearTimeout(timer);ctrl.abort();if(reader){try{await reader.cancel();}catch(_){}}else if(r?.body){try{await r.body.cancel();}catch(_){}}}
  }
  return {nonce:cfg.nonce,status:'PASS',total:cfg.total,samples:results};
}
function mountProbe(cfg){
  if(location.origin!==cfg.origin)throw Error('Open the signed-in ChatGPT tab');
  document.getElementById('export-normal-probe')?.remove();
  const panel=document.createElement('div');panel.id='export-normal-probe';panel.style.cssText='position:fixed;top:15px;right:15px;width:420px;z-index:2147483647;background:#202124;color:white;padding:18px;border:2px solid #999;font:14px monospace';
  const run=document.createElement('button');run.textContent='Range-Test starten';
  const copy=document.createElement('button');copy.textContent='Ergebnis kopieren';copy.disabled=true;
  const status=document.createElement('pre');status.style.whiteSpace='pre-wrap';
  const output=document.createElement('textarea');output.readOnly=true;output.style.cssText='width:100%;height:100px';
  panel.append(run,copy,status,output);document.body.append(panel);
  async function copyResult(){
    try{await navigator.clipboard.writeText(output.value);status.textContent='Ergebnis übertragen – Terminal prüft automatisch';}
    catch(_){output.focus();output.select();status.textContent='Cmd+C drücken – Terminal übernimmt automatisch';}
  }
  run.onclick=async()=>{
    run.disabled=true;copy.disabled=true;output.value='';status.textContent='Range-Test läuft …';
    const resultPromise=(async()=>{
      try{return await probeRanges(cfg);}
      catch(e){const msg=String(e?.message||'');const reason=/^(HTTP_\d{3}|CROSS_ORIGIN|RANGE_OR_ETAG|CONTENT_RANGE|IDENTITY_CHANGED|BODY_LENGTH)$/.test(msg)?msg:'NETWORK_OR_BROWSER';return {nonce:cfg.nonce,status:'FAIL',reason};}
    })();
    // Start clipboard write during the explicit user click. The actual result resolves asynchronously.
    let transfer=Promise.resolve(false);
    try{if(typeof ClipboardItem!=='undefined'&&navigator.clipboard?.write){
      transfer=navigator.clipboard.write([new ClipboardItem({'text/plain':resultPromise.then(r=>new Blob([JSON.stringify(r)],{type:'text/plain'}))})]).then(()=>true,()=>false);
    }}catch(_){}
    const result=await resultPromise;output.value=JSON.stringify(result);copy.disabled=false;run.disabled=false;
    status.textContent='Range-Test '+result.status+(result.reason?' – '+result.reason:'');
    if(await transfer){status.textContent+=' – Ergebnis automatisch übertragen';}
    else{await copyResult();}
  };
  copy.onclick=copyResult;
}
