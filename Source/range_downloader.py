#!/usr/bin/env python3
"""Authenticated range transfer, durable checkpoints and verified ZIP publication."""
import argparse, base64, hashlib, json, os, pathlib, re, subprocess, sys, time, zipfile, fcntl, tempfile
from urllib.parse import urlsplit, parse_qs
from browser_session import APP, ORIGIN, launch, validate_url, private_dir

BLOCK = 8*1024*1024
from destination_config import configured_destination
DEFAULT = configured_destination()
JS = r'''async ({url,start,end,origin,etag}) => {
 const ctrl=new AbortController(); const timer=setTimeout(()=>ctrl.abort(),90000); let reader;
 try {
  const headers={Range:`bytes=${start}-${end}`}; if(etag) headers['If-Range']=etag;
  const r=await fetch(url,{credentials:'same-origin',cache:'no-store',redirect:'follow',headers,signal:ctrl.signal});
  const u=new URL(r.url); if(u.origin!==origin) return {error:'CROSS_ORIGIN'};
  if(r.status!==206) return {error:r.status===200&&/html/i.test(r.headers.get('content-type')||'')?'AUTH_OR_HTML':'HTTP_'+r.status};
  const m=/^bytes (\d+)-(\d+)\/(\d+)$/.exec(r.headers.get('content-range')||'');
  const tag=r.headers.get('etag')||'';
  if(!m||!/^"[^"\r\n]+"$/.test(tag)) return {error:'RANGE_OR_ETAG'};
  const [a,b,total]=m.slice(1).map(Number);
  if(![a,b,total].every(Number.isSafeInteger)||a!==start||total<=start||b!==Math.min(end,total-1)) return {error:'CONTENT_RANGE'};
  if(etag&&tag!==etag) return {error:'IDENTITY_CHANGED'};
  if(!r.body) return {error:'EMPTY_BODY'};
  const bytes=new Uint8Array(b-a+1); let pos=0; reader=r.body.getReader();
  while(true){const {done,value}=await reader.read();if(done)break;if(pos+value.length>bytes.length)return {error:'BODY_LENGTH'};bytes.set(value,pos);pos+=value.length;}
  if(pos!==bytes.length)return {error:'BODY_LENGTH'};
  let raw='';for(let i=0;i<bytes.length;i+=32768)raw+=String.fromCharCode(...bytes.subarray(i,i+32768));
  return {a,b,total,etag:tag,data:btoa(raw),name:u.searchParams.get('id')};
 }catch(e){return {error:e.name==='AbortError'?'TIMEOUT':'NETWORK_OR_STREAM'};}
 finally{clearTimeout(timer);ctrl.abort();if(reader){try{await reader.cancel();}catch(_){}}}
}'''

class Failure(Exception): pass

def fetch(page,url,a,b,tag=None,origin=ORIGIN,attempts=8):
    for i in range(attempts):
        if urlsplit(page.url).netloc!=urlsplit(origin).netloc or urlsplit(page.url).scheme!=urlsplit(origin).scheme: raise Failure('PAGE_ORIGIN')
        try: r=page.evaluate(JS,dict(url=url,start=a,end=b,origin=origin,etag=tag))
        except Exception: r={'error':'BROWSER_EVALUATION'}
        err=r.get('error')
        if not err:
            try:
                data=base64.b64decode(r['data'],validate=True)
                if r['a']!=a or r['b']!=min(b,r['total']-1) or len(data)!=r['b']-a+1 or not re.fullmatch(r'"[^"\r\n]+"',r['etag']) or (tag and tag!=r['etag']): raise ValueError()
                return r,data
            except (KeyError,ValueError,TypeError): raise Failure('INVALID_RANGE_RESULT') from None
        if err not in {'NETWORK_OR_STREAM','TIMEOUT','BROWSER_EVALUATION','BODY_LENGTH','HTTP_408','HTTP_429','HTTP_500','HTTP_502','HTTP_503','HTTP_504'}: raise Failure(err)
        print(f'RETRY block_offset={a} attempt={i+1}/{attempts} reason={err}',flush=True)
        if i+1<attempts: time.sleep(min(2**i,20))
    raise Failure('RETRIES_EXHAUSTED')

def valid_name(name):
    if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,230}\.zip',name): raise Failure('EXPORT_FILENAME')
    return name

def syncdir(p):
    fd=os.open(str(p),os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)

def atomic_json(path,obj):
    fd,tmpname=tempfile.mkstemp(prefix='.'+path.name+'.',dir=path.parent)
    tmp=pathlib.Path(tmpname)
    try:
        with os.fdopen(fd,'w') as f: json.dump(obj,f,sort_keys=True);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path);syncdir(path.parent)
    finally: tmp.unlink(missing_ok=True)

def safe_regular(p): return p.is_file() and not p.is_symlink()
def exists(p): return os.path.lexists(p)
def hash_prefix(path,offset):
    h=hashlib.sha256();left=offset
    with path.open('rb') as f:
        while left:
            data=f.read(min(BLOCK,left))
            if not data: raise Failure('PARTIAL_SHORT')
            h.update(data);left-=len(data)
    return h

def verify_zip(path,total):
    if not safe_regular(path) or path.stat().st_size!=total: raise Failure('FINAL_SIZE')
    print('ZIP_CRC_TEST=RUNNING',flush=True)
    with zipfile.ZipFile(path) as z:
        entries=z.infolist()
        for i,entry in enumerate(entries,1):
            with z.open(entry) as f:
                while f.read(1024*1024): pass
            if i%1000==0 or i==len(entries): print(f'ZIP_TEST processed={i}/{len(entries)} pct={100*i/max(len(entries),1):.1f}',flush=True)
    print(f'ZIP_CRC_TEST=PASS entries={len(entries)}',flush=True)
    return hash_prefix(path,total).hexdigest()

def publish_checksum(final,digest):
    p=final.with_name(final.name+'.sha256'); content=f'{digest}  {final.name}\n'
    if exists(p):
        if not safe_regular(p) or p.read_text().split()[0]!=digest: raise Failure('CHECKSUM_CONFLICT')
        return
    with p.open('x') as f: f.write(content);f.flush();os.fsync(f.fileno())
    syncdir(p.parent)

def transfer(get,meta,folder,mode='auto',block=BLOCK):
    name=valid_name(meta['name']);total=meta['total'];tag=meta['etag']
    if total<=0: raise Failure('TOTAL_SIZE')
    final=folder/name; partial=folder/(name+'.range.partial'); state=folder/(name+'.range.json'); lock=folder/(name+'.range.lock')
    if folder.is_symlink() or not folder.is_dir(): raise Failure('DESTINATION_DIRECTORY')
    fd=os.open(str(lock),os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'r+') as lf:
        fcntl.flock(lf,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if exists(final):
            if not safe_regular(final) or final.stat().st_size!=total: raise Failure('EXISTING_FILE_CONFLICT')
            # Compare distributed samples against the previously verified archive, never overwrite.
            with final.open('rb') as f:
                for a in sorted(set((0,max(0,total//2-2048),max(0,total-4096)))):
                    r,data=get(a,min(a+4095,total-1),tag)
                    if r['total']!=total: raise Failure('IDENTITY_CHANGED')
                    f.seek(a)
                    if f.read(len(data))!=data: raise Failure('EXISTING_FILE_RANGE_MISMATCH')
            digest=verify_zip(final,total);publish_checksum(final,digest)
            print('LIVE_RANGE_SAMPLE_MATCH=PASS samples=3; EXISTING_ARCHIVE_VERIFIED SHA256='+digest,flush=True)
            return 'EXISTING_VERIFIED'
        if mode=='probe': print('LIVE_RANGE_PROBE=PASS; no existing archive to compare',flush=True);return 'PROBE_ONLY'
        identity={'name':name,'total':total,'etag':tag,'block':block,'schema':1}
        if exists(state):
            if not safe_regular(state): raise Failure('INVALID_CHECKPOINT_FILES')
            s=json.loads(state.read_text())
            if any(s.get(k)!=v for k,v in identity.items()): raise Failure('CHECKPOINT_IDENTITY_CHANGED')
            offset=s['offset']
            if type(offset)!=int or not 0<=offset<=total or (offset!=total and offset%block): raise Failure('CHECKPOINT_OFFSET')
            if not exists(partial) and offset==0:
                with partial.open('xb') as f:f.flush();os.fsync(f.fileno())
            if not safe_regular(partial): raise Failure('INVALID_CHECKPOINT_FILES')
            h=hash_prefix(partial,offset)
            if h.hexdigest()!=s['sha256']: raise Failure('CHECKPOINT_HASH_MISMATCH')
            if partial.stat().st_size>offset:
                with partial.open('r+b') as f:f.truncate(offset);f.flush();os.fsync(f.fileno())
            print(f'RESUME offset={offset}',flush=True)
        else:
            if exists(partial): raise Failure('ORPHAN_PARTIAL_PRESERVED')
            offset=0;h=hashlib.sha256();atomic_json(state,{**identity,'offset':0,'sha256':h.hexdigest()})
            with partial.open('xb') as f:f.flush();os.fsync(f.fileno())
        initial=offset;start=time.monotonic()
        with partial.open('r+b') as f:
            f.seek(offset)
            while offset<total:
                end=min(offset+block,total)-1;r,data=get(offset,end,tag)
                if r['total']!=total or r['etag']!=tag or len(data)!=end-offset+1: raise Failure('IDENTITY_CHANGED')
                f.write(data);f.flush();os.fsync(f.fileno());h.update(data);offset+=len(data)
                atomic_json(state,{**identity,'offset':offset,'sha256':h.hexdigest()})
                rate=(offset-initial)/max(time.monotonic()-start,.001)
                print(f'LIVE processed={offset}/{total} pct={100*offset/total:.2f} rate_MiB_s={rate/1048576:.2f} ETA_s={(total-offset)/max(rate,1):.0f}',flush=True)
        digest=verify_zip(partial,total)
        if digest!=h.hexdigest(): raise Failure('FINAL_HASH_MISMATCH')
        if exists(final.with_name(final.name+'.sha256')): raise Failure('CHECKSUM_CONFLICT')
        os.link(partial,final);syncdir(folder);publish_checksum(final,digest)
        partial.unlink();state.unlink();syncdir(folder)
        print('DOWNLOAD_COMPLETE SHA256='+digest,flush=True);return 'DOWNLOADED'

AUTH_RETRY = frozenset(('AUTH_OR_HTML','HTTP_401','HTTP_403','HTTP_404','PAGE_ORIGIN'))


def route_kind(url):
    # Never return actual paths, query strings, tokens or response bodies.
    u=urlsplit(url)
    if u.scheme!='https' or u.netloc!='chatgpt.com': return 'OTHER_ORIGIN'
    if u.path=='/backend-api/estuary/content': return 'ESTUARY_CONTENT'
    if any(x in u.path.lower() for x in ('auth','login','signin')): return 'AUTH_ROUTE'
    return 'CHATGPT_OTHER_ROUTE'


def traced_probe(page,url):
    print('INPUT_ROUTE='+route_kind(url),flush=True)
    seen=[]
    def observe(response):
        try:
            request=response.request
            root=request
            while root.redirected_from is not None: root=root.redirected_from
            if root.url!=url: return
            content=response.headers.get('content-type','').lower()
            kind='HTML' if 'html' in content else 'JSON' if 'json' in content else 'ZIP_OR_BINARY' if ('zip' in content or 'octet-stream' in content) else 'OTHER_OR_ABSENT'
            seen.append((response.status,route_kind(response.url),kind))
        except Exception: pass
    page.on('response',observe)
    try: return fetch(page,url,0,0,attempts=1)
    finally:
        page.remove_listener('response',observe)
        for i,(status,route,kind) in enumerate(seen,1):
            print(f'HTTP_TRACE hop={i} status={status} route={route} type={kind}',flush=True)
        if not seen: print('HTTP_TRACE=NO_MATCHING_RESPONSE',flush=True)


def authenticated_probe(page,url,login,probe=traced_probe):
    try: return probe(page,url)
    except Failure as e:
        if str(e) not in AUTH_RETRY: raise
        print('INITIAL_PROBE='+str(e)+'; LOGIN_RECHECK_REQUIRED',flush=True)
        login()
        try: return probe(page,url)
        except Failure as second:
            if str(second)=='HTTP_404':
                print('HTTP_404_AFTER_LOGIN: Link oder Export nicht erreichbar; Ablauf, falsches Konto oder Serverfehler nicht unterscheidbar.',flush=True)
            raise


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--destination',type=pathlib.Path,default=DEFAULT);ap.add_argument('--mode',choices=['auto','probe'],default='auto');args=ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
        print('Direkten signierten estuary/content-Link aus dem erfolgreichen R4-Test kopieren (bei neuem Export aktuellen Link), dann Enter:',flush=True);input()
        url=validate_url(subprocess.check_output(['/usr/bin/pbpaste'],text=True).strip())
        with sync_playwright() as pw:
            ctx=launch(pw,APP/'browser-profile')
            try:
                page=ctx.pages[0] if ctx.pages else ctx.new_page();page.goto(ORIGIN+'/',wait_until='domcontentloaded',timeout=60000)
                def login():
                    print('Im separaten Chrome-Fenster Anmeldung mit DEM Konto des Exports abschließen bzw. kontrollieren. Danach ChatGPT-Startseite öffnen und hier Enter drücken:',flush=True);input()
                    page.goto(ORIGIN+'/',wait_until='domcontentloaded',timeout=60000)
                meta,data=authenticated_probe(page,url,login)
                print(f'LIVE_RANGE_PROBE=PASS total={meta["total"]}',flush=True)
                transfer(lambda a,b,t:fetch(page,url,a,b,t),meta,args.destination,args.mode)
            finally:ctx.close()
        return 0
    except (Exception,KeyboardInterrupt) as e:
        print('LIVE_TEST_OR_DOWNLOAD=FAIL reason='+ (str(e) if isinstance(e,Failure) else type(e).__name__),flush=True);return 1
if __name__=='__main__':sys.exit(main())
