#!/bin/bash
set -u
# Historical prototype; prefer the supported Chrome extension.
DEST="${1:-$HOME/Downloads/ChatGPT-Exports}"
mkdir -p "$DEST" || exit 1
REPORT="$DEST/OPENAI_EXPORT_015_R4_$(date +%Y%m%d-%H%M%S)_REPORT.txt"
exec > >(tee -a "$REPORT") 2>&1
trap 'rc=$?; echo "EXIT=$rc"; open "$DEST"' EXIT
command -v python3 >/dev/null || exit 1
printf 'Signierten estuary/content-Link aus dem Chat kopieren, dann Enter: '
read -r _ </dev/tty
python3 - "$DEST" <<'PY'
import json, subprocess, sys, re, pathlib
from urllib.parse import urlparse, parse_qs
url=subprocess.check_output(['pbpaste']).decode().strip()
u=urlparse(url); name=parse_qs(u.query).get('id',[''])[0]
if u.scheme!='https' or u.netloc!='chatgpt.com' or u.path!='/backend-api/estuary/content' or not re.fullmatch(r'[A-Za-z0-9._-]+\.zip',name): sys.exit('FAIL: Ungültiger Exportlink')
p=pathlib.Path(sys.argv[1]); (p/'r4_expected_name.txt').write_text(name)
js=r'''(()=>{
const url=__URL__, name=__NAME__, block=8*1024*1024;
if(location.origin!=='https://chatgpt.com') throw Error('ChatGPT-Tab erforderlich');
if(document.getElementById('export-r4')) return;
const panel=document.createElement('div'); panel.id='export-r4'; panel.style.cssText='position:fixed;top:15px;right:15px;width:420px;z-index:2147483647;background:#202124;color:white;padding:18px;border:2px solid #999;font:14px monospace;white-space:pre-wrap';
const button=document.createElement('button'); button.textContent='Export starten – Zielordner wählen'; const out=document.createElement('pre'); out.style.whiteSpace='pre-wrap'; panel.append(button,out); document.body.append(panel);
const log=s=>{out.textContent=s;console.log('[Export R4] '+s)};
async function get(a,b,expected){
 for(let i=1;i<=8;i++){
  const ctrl=new AbortController(), timer=setTimeout(()=>ctrl.abort(),120000); let r;
  try{
   r=await fetch(url,{credentials:'same-origin',cache:'no-store',redirect:'follow',headers:{Range:`bytes=${a}-${b}`,...(expected?.tag?{'If-Range':expected.tag}:{})},signal:ctrl.signal});
   if(r.status!==206){await r.body?.cancel(); throw Object.assign(Error(`HTTP ${r.status}; Typ=${r.headers.get('content-type')||'unbekannt'}`),{fatal:[200,401,403,404,416].includes(r.status)});}
   const m=/^bytes (\d+)-(\d+)\/(\d+)$/.exec(r.headers.get('content-range')||''); const tag=r.headers.get('etag')||'';
   if(!m) throw Object.assign(Error('Content-Range fehlt oder ist nicht sichtbar'),{fatal:true});
   const [x,y,t]=m.slice(1).map(Number);
   if(!Number.isSafeInteger(t)||x!==a||y!==Math.min(b,t-1)||t<=0|| (expected&&(t!==expected.total||tag!==expected.tag))) throw Object.assign(Error('Range/Exportidentität inkonsistent'),{fatal:true});
   const data=await r.arrayBuffer(); if(data.byteLength!==y-x+1) throw Error('Blocklänge falsch');
   return {data,total:t,tag};
  }catch(e){try{await r?.body?.cancel()}catch(_){} if(e.fatal||i===8)throw e;log(`Retry ${i}/8, Offset ${a}: ${e.name}`);await new Promise(r=>setTimeout(r,Math.min(30000,1000*2**i)));}finally{clearTimeout(timer);}
 }
}
button.onclick=async()=>{
 button.disabled=true; let writer=null, done=0;
 try{
  const dir=await window.showDirectoryPicker({mode:'readwrite'});
  log('Authentifizierter Range-Test ...'); const probe=await get(0,0,null);
  if(!probe.tag||probe.tag.startsWith('W/'))throw Error('Starker ETag fehlt; sichere Exportidentität nicht verifizierbar');
  const partial=name+'.r4.partial'; let handle;
  try{handle=await dir.getFileHandle(partial); if((await handle.getFile()).size>0)throw Error('Teildatei existiert bereits; bleibt erhalten. Separaten Zielordner wählen.');}catch(e){if(e.name!=='NotFoundError')throw e;handle=await dir.getFileHandle(partial,{create:true});}
  writer=await handle.createWritable(); const start=performance.now();
  for(let a=0;a<probe.total;a+=block){const r=await get(a,Math.min(a+block-1,probe.total-1),probe);await writer.write(r.data);done+=r.data.byteLength;const rate=done/Math.max((performance.now()-start)/1000,.001);log(`${done}/${probe.total} Bytes | ${(100*done/probe.total).toFixed(2)}%\n${(rate/1048576).toFixed(2)} MiB/s | ETA ${Math.ceil((probe.total-done)/rate)} s`);}
  await writer.close();writer=null; log('DOWNLOAD COMPLETE – '+done+' Bytes. Im Terminal Enter drücken zur ZIP-Prüfung.');
 }catch(e){if(writer)try{await writer.close()}catch(_){}log('FAIL: '+e.message+' | bestätigte Bytes: '+done);button.disabled=false;}
};
})()'''
js=js.replace('__URL__',json.dumps(url)).replace('__NAME__',json.dumps(name))
subprocess.run(['pbcopy'],input=js.encode(),check=True)
print('Browser-Skript in Zwischenablage. Zielordner:',p)
PY
[ "$?" -eq 0 ] || exit 1
printf '\nChrome: angemeldeter ChatGPT-Tab -> DevTools -> Console -> Skript einfügen und Enter.\nIm eingeblendeten Feld Export starten klicken, diesen Ordner wählen:\n%s\nNach DOWNLOAD COMPLETE hier Enter drücken: ' "$DEST"
read -r _ </dev/tty
python3 - "$DEST" <<'PY'
import sys,pathlib,zipfile,hashlib,os
p=pathlib.Path(sys.argv[1]); meta=p/'r4_expected_name.txt'; name=meta.read_text(); f=p/(name+'.r4.partial'); final=p/name
if not f.is_file():sys.exit('FAIL: Teildatei fehlt im Zielordner')
if final.exists():sys.exit('FAIL: Zieldatei existiert; bleibt unverändert')
print('BYTES='+str(f.stat().st_size),flush=True)
try:
 with zipfile.ZipFile(f) as z:
  entries=z.infolist(); print('ZIP_ENTRIES='+str(len(entries)),flush=True)
  for i,e in enumerate(entries,1):
   with z.open(e) as s:
    while s.read(1024*1024):pass
   if i%100==0 or i==len(entries):print(f'CRC {i}/{len(entries)}',flush=True)
 h=hashlib.sha256()
 with f.open('rb') as s:
  for b in iter(lambda:s.read(8*1024*1024),b''):h.update(b)
 print('SHA256='+h.hexdigest(),flush=True)
 os.link(f,final);f.unlink();meta.unlink(); print('PASS ZIP CRC SHA256 '+str(final),flush=True)
except Exception as e:sys.exit('FAIL: '+str(e))
PY
