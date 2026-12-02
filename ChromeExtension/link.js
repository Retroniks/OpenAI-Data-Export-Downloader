/* Resolve user-supplied same-origin export links in the signed-in tab. */
(()=>{
const ORIGIN='https://chatgpt.com';
const DIRECT='/backend-api/estuary/content';
function parse(raw){
 if(typeof raw!=='string'||raw.length>16384)throw Error('INVALID_LINK');
 let u;try{u=new URL(raw.trim());}catch(_){throw Error('INVALID_LINK');}
 if(u.origin!==ORIGIN||u.username||u.password||u.hash)throw Error('UNSUPPORTED_ORIGIN');
 return u;
}
function direct(u){
 const name=u.searchParams.get('id');
 if(u.pathname!==DIRECT||u.searchParams.getAll('id').length!==1||u.searchParams.getAll('sig').length!==1||!u.searchParams.get('sig')||!name||!/^[A-Za-z0-9][A-Za-z0-9._-]{0,219}\.zip$/.test(name))throw Error('INVALID_DIRECT_LINK');
 return {url:u.href,name};
}
async function resolve(raw,fetcher=globalThis.fetch){
 const u=parse(raw);
 if(u.pathname===DIRECT)return direct(u);
 // Only export/download routes, never arbitrary account-management URLs.
 if(!/(?:^|[\/_-])(?:export|download)(?:[\/_-]|$)/i.test(u.pathname))throw Error('UNSUPPORTED_ROUTE');
 const ctrl=new AbortController();const timer=setTimeout(()=>ctrl.abort(),30000);let r,reader;
 try{
  r=await fetcher(u.href,{method:'GET',mode:'same-origin',credentials:'same-origin',cache:'no-store',redirect:'follow',headers:{Range:'bytes=0-0'},signal:ctrl.signal});
  if(r.status!==206)throw Error('HTTP_'+r.status);
  const result=direct(parse(r.url));
  const m=/^bytes 0-0\/(\d+)$/.exec(r.headers.get('content-range')||'');
  if(!m||!Number.isSafeInteger(Number(m[1]))||Number(m[1])<1||!/^"[^"\r\n]+"$/.test(r.headers.get('etag')||''))throw Error('RANGE_OR_STRONG_ETAG');
  if(r.headers.get('content-encoding')&&!/^identity$/i.test(r.headers.get('content-encoding')))throw Error('CONTENT_ENCODING');
  if(!r.body)throw Error('BODY_LENGTH');reader=r.body.getReader();let count=0;
  while(true){const {done,value}=await reader.read();if(done)break;count+=value.byteLength;if(count>1)throw Error('BODY_LENGTH');}
  if(count!==1)throw Error('BODY_LENGTH');return result;
 }finally{clearTimeout(timer);ctrl.abort();try{if(reader)await reader.cancel();else await r?.body?.cancel();}catch(_){}}
}
const api={parse,direct,resolve};if(typeof module!=='undefined'&&module.exports)module.exports=api;else globalThis.__export007Link=api;
})();
