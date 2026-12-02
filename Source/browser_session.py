#!/usr/bin/env python3
"""Local authenticated browser foundation; only a bounded range probe, no export download."""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
from urllib.parse import urlsplit, parse_qs

APP = pathlib.Path.home() / 'Library/Application Support/Retroniks/OpenAI-Data-Export-Downloader'
ORIGIN = 'https://chatgpt.com'
JS = r'''async ({url, start, end, origin}) => {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 30000);
  let reader;
  try {
    const r = await fetch(url, {credentials:'same-origin', cache:'no-store', redirect:'follow',
      headers:{Range:`bytes=${start}-${end}`}, signal:ctrl.signal});
    const type = (r.headers.get('content-type') || '').split(';')[0];
    const m = /^bytes (\d+)-(\d+)\/(\d+)$/.exec(r.headers.get('content-range') || '');
    const tag = r.headers.get('etag') || '';
    if (new URL(r.url).origin !== origin) return {ok:false, reason:'CROSS_ORIGIN'};
    if (r.status !== 206) return {ok:false, reason:r.status===200 && type==='text/html'?'AUTH_OR_HTML':'HTTP_'+r.status};
    if (!m) return {ok:false, reason:'CONTENT_RANGE'};
    const [a,b,total] = m.slice(1).map(Number);
    if (![a,b,total].every(Number.isSafeInteger) || a!==start || total<=start || b!==Math.min(end,total-1)) return {ok:false, reason:'CONTENT_RANGE'};
    if (!/^"[^"\r\n]+"$/.test(tag)) return {ok:false,reason:'STRONG_ETAG_REQUIRED'};
    if (!r.body) return {ok:false,reason:'EMPTY_BODY'};
    reader=r.body.getReader(); let count=0;
    while (true) {const {done,value}=await reader.read(); if(done)break; count+=value.byteLength; if(count>b-a+1)return {ok:false,reason:'BODY_LENGTH'};}
    if(count!==b-a+1)return {ok:false,reason:'BODY_LENGTH'};
    return {ok:true,total,bytes:count,etag:tag};
  } catch(e) {return {ok:false,reason:e.name==='AbortError'?'TIMEOUT':'NETWORK_OR_STREAM'};}
  finally {clearTimeout(timer); if(reader){try{await reader.cancel();}catch(_){}} ctrl.abort();}
}'''


def validate_url(url):
    try:
        u=urlsplit(url)
        if u.scheme!='https' or u.netloc!='chatgpt.com' or u.fragment or any(ord(c)<33 for c in url):
            raise ValueError()
        if u.path=='/backend-api/estuary/content':
            names=parse_qs(u.query).get('id',[])
            if len(names)!=1 or not re.fullmatch(r'[A-Za-z0-9._-]+\.zip',names[0]): raise ValueError()
        elif not u.path.startswith('/'): raise ValueError()
        return url
    except (ValueError,TypeError):
        raise ValueError('Expected HTTPS chatgpt.com export link') from None


def private_dir(path):
    if path.is_symlink(): raise RuntimeError('Profile directory is a symlink')
    path.mkdir(parents=True,exist_ok=True,mode=0o700)
    if not path.is_dir(): raise RuntimeError('Invalid profile directory')
    path.chmod(0o700)
    return path


def launch(pw, profile, *, headless=False, executable=None):
    opts=dict(headless=headless, service_workers='block', accept_downloads=False)
    if executable: opts['executable_path']=executable
    else: opts['channel']='chrome'
    return pw.chromium.launch_persistent_context(str(private_dir(profile)), **opts)


def probe(page,url,origin=ORIGIN):
    if page.url.split('/',3)[:3]!=origin.split('/',3)[:3]: raise RuntimeError('Unexpected page origin')
    return page.evaluate(JS,dict(url=url,start=0,end=0,origin=origin))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['login','probe'])
    args=parser.parse_args()
    try:
        from playwright.sync_api import sync_playwright
        url=None
        if args.action=='probe':
            input('Exportlink aus E-Mail kopieren, dann Enter: ')
            url=validate_url(subprocess.check_output(['/usr/bin/pbpaste'],text=True).strip())
        private_dir(APP)
        with sync_playwright() as pw:
            ctx=launch(pw,APP/'browser-profile')
            try:
                page=ctx.pages[0] if ctx.pages else ctx.new_page()
                page.goto(ORIGIN+'/',wait_until='domcontentloaded',timeout=60000)
                if args.action=='login':
                    input('Im separaten Chrome-Fenster bei ChatGPT anmelden, dann Enter: ')
                    print('PROFILE_SAVED_ON_CLOSE; Authentifizierung wird beim Range-Probe verifiziert.')
                else:
                    result=probe(page,url)
                    if not result.get('ok'):
                        print('RANGE_PROBE=FAIL '+result['reason']); return 1
                    print('RANGE_PROBE=PASS TOTAL_BYTES='+str(result['total'])+' STRONG_ETAG=PASS')
            finally: ctx.close()
        return 0
    except KeyboardInterrupt:
        print('ABORTED'); return 130
    except Exception as e:
        # Playwright exceptions may contain a signed URL or other session details.
        print('FAIL: '+type(e).__name__+' (private browser details omitted)'); return 1

if __name__=='__main__': sys.exit(main())
