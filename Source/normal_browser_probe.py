#!/usr/bin/env python3
"""Bounded range validation in a regular, user-authenticated Chrome tab."""
import argparse, hashlib, json, pathlib, re, secrets, subprocess, sys, time, select, getpass
from urllib.parse import urlsplit, parse_qs
from browser_session import validate_url, ORIGIN


def sample_ranges(total):
    if type(total) is not int or total<=0: raise ValueError('INVALID_TOTAL')
    return [{'a':a,'b':min(a+4095,total-1)} for a in sorted(set((0,max(0,total//2-2048),max(0,total-4096))))]


def hash_progress(path):
    h=hashlib.sha256(); total=path.stat().st_size; done=0; start=time.monotonic(); last=start-1
    with path.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):
            h.update(b);done+=len(b);now=time.monotonic()
            if now-last>=1 or done==total:
                rate=done/max(now-start,.001);print(f'SHA256 processed={done}/{total} pct={100*done/max(total,1):.2f} rate_MiB_s={rate/1048576:.2f} ETA_s={(total-done)/max(rate,1):.1f}',flush=True);last=now
    if done!=total: raise ValueError('ARCHIVE_SIZE_CHANGED')
    return h.hexdigest()


def local_samples(path,samples):
    out=[]
    with path.open('rb') as f:
        for s in samples:
            f.seek(s['a']); data=f.read(s['b']-s['a']+1)
            if len(data)!=s['b']-s['a']+1: raise ValueError('LOCAL_RANGE_LENGTH')
            out.append({**s,'sha256':hashlib.sha256(data).hexdigest()})
    return out


def check_result(result,nonce,total,expected):
    if not isinstance(result,dict) or result.get('nonce')!=nonce: raise ValueError('RESULT_NONCE')
    if result.get('status')!='PASS':
        reason=result.get('reason','');raise ValueError(reason if isinstance(reason,str) and re.fullmatch(r'HTTP_\d{3}|CROSS_ORIGIN|RANGE_OR_ETAG|CONTENT_RANGE|IDENTITY_CHANGED|BODY_LENGTH|NETWORK_OR_BROWSER',reason) else 'BROWSER_PROBE_FAILED')
    if result.get('total')!=total or result.get('samples')!=expected: raise ValueError('ARCHIVE_SAMPLE_MISMATCH')


def read_clip(): return subprocess.check_output(['/usr/bin/pbpaste'],text=True).strip()


def export_url(raw, archive):
    url=validate_url(raw);u=urlsplit(url)
    if u.path!='/backend-api/estuary/content' or parse_qs(u.query).get('id')!=[archive.name]:raise ValueError('DIRECT_EXPORT_LINK_OR_ARCHIVE_NAME_REQUIRED')
    return url


def result_from_clip(raw, nonce):
    if len(raw)>10000: return None
    try: result=json.loads(raw)
    except (ValueError,TypeError): return None
    return result if isinstance(result,dict) and result.get('nonce')==nonce else None


def wait_result(nonce, script, timeout=600):
    start=time.monotonic(); last=-15
    while time.monotonic()-start<timeout:
        result=result_from_clip(read_clip(),nonce)
        if result is not None: return result
        elapsed=time.monotonic()-start
        if elapsed-last>=15:
            print(f'WAIT_BROWSER elapsed_s={int(elapsed)} remaining_s={int(timeout-elapsed)} | JavaScript erneut kopieren: Enter',flush=True);last=elapsed
        if select.select([sys.stdin],[],[],1)[0]:
            if not sys.stdin.readline(): raise ValueError('TERMINAL_INPUT_CLOSED')
            subprocess.run(['/usr/bin/pbcopy'],input=script.encode(),check=True)
            print('JAVASCRIPT_READY – Chrome-Konsole: Cmd+V, Enter',flush=True)
    raise ValueError('BROWSER_RESULT_TIMEOUT')


def run(archive,expected_digest):
    if archive.is_symlink() or not archive.is_file(): raise ValueError('ARCHIVE_MISSING')
    if not re.fullmatch(r'[0-9a-f]{64}',expected_digest):raise ValueError('INVALID_EXPECTED_SHA256')
    total=archive.stat().st_size; samples=sample_ranges(total);expected=local_samples(archive,samples)
    try: url=export_url(read_clip(),archive)
    except ValueError:
        print('Direkten Exportlink hier einfügen (Eingabe bleibt unsichtbar), dann Enter.',flush=True)
        url=export_url(getpass.getpass('Exportlink: '),archive)
    nonce=secrets.token_hex(16)
    cfg={'url':url,'origin':ORIGIN,'total':total,'nonce':nonce,'samples':samples}
    js=(pathlib.Path(__file__).with_name('normal_browser_probe.js')).read_text()
    script='(()=>{\n'+js+'\nmountProbe('+json.dumps(cfg)+');\n})()'
    subprocess.run(['/usr/bin/pbcopy'],input=script.encode(),check=True)
    print('JAVASCRIPT_READY – regulärer Chrome-Tab: Konsole öffnen, Cmd+V, Enter. Range-Test starten anklicken.',flush=True)
    print('Das Ergebnis wird automatisch übernommen. Terminal wartet selbstständig.',flush=True)
    check_result(wait_result(nonce,script),nonce,total,expected)
    print(f'LIVE_RANGE_SAMPLE_MATCH=PASS samples={len(samples)} total={total}',flush=True)
    print('SHA256_TEST=RUNNING',flush=True)
    digest=hash_progress(archive)
    if digest!=expected_digest:raise ValueError('ARCHIVE_SHA256_MISMATCH')
    print('SHA256_TEST=PASS SHA256='+digest,flush=True)
    print('EXISTING_ARCHIVE_VERIFIED=PASS',flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('archive',type=pathlib.Path);p.add_argument('sha256');a=p.parse_args()
    try:run(a.archive,a.sha256);return 0
    except KeyboardInterrupt:print('LIVE_PROBE=ABORTED',flush=True);return 130
    except ValueError as e:
        s=str(e);print('LIVE_PROBE=FAIL reason='+ (s if re.fullmatch(r'[A-Z0-9_]+',s) else 'INVALID_INPUT_OR_RESULT'),flush=True);return 1
    except Exception as e:print('LIVE_PROBE=FAIL reason='+type(e).__name__,flush=True);return 1
if __name__=='__main__':sys.exit(main())
