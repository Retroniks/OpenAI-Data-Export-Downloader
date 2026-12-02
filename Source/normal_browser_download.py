#!/usr/bin/env python3
"""Authenticated browser handoff; resumable part files and local ZIP finalization."""
import argparse, fcntl, getpass, hashlib, json, os, pathlib, re, secrets, select, shutil, subprocess, sys, time, zipfile
from urllib.parse import urlsplit, parse_qs
BLOCK=8*1024*1024
PART=re.compile(r'part-(\d{8})-([a-f0-9]{64})\.bin\Z')
NAME=re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,219}\.zip\Z')
from destination_config import configured_destination
DEST=configured_destination()
def regular(p):return p.is_file() and not p.is_symlink()
def parse_url(raw):
    u=urlsplit(raw.strip())
    if u.scheme!='https' or u.netloc!='chatgpt.com' or u.path!='/backend-api/estuary/content' or u.fragment:raise ValueError('DIRECT_EXPORT_LINK_REQUIRED')
    q=parse_qs(u.query); ids=q.get('id',[])
    if len(ids)!=1 or not NAME.fullmatch(ids[0]) or len(q.get('sig',[]))!=1:raise ValueError('INVALID_EXPORT_LINK')
    return raw.strip(),ids[0]
def read_json(p):
    if not regular(p) or p.stat().st_size>16384:raise ValueError('INVALID_METADATA')
    return json.loads(p.read_text())
def manifest(parts,name):
    if parts.is_symlink() or not parts.is_dir():raise ValueError('INVALID_PART_DIRECTORY')
    m=read_json(parts/'identity.json');total=m.get('total');tag=m.get('etag')
    if m.get('schema')!=1 or m.get('name')!=name or m.get('block')!=BLOCK or type(total) is not int or not 0<total<2**53 or not isinstance(tag,str) or not re.fullmatch(r'"[^"\r\n]+"',tag):raise ValueError('INVALID_IDENTITY')
    return m
def part_map(parts,total):
    found={};count=(total+BLOCK-1)//BLOCK
    for p in parts.iterdir():
        m=PART.fullmatch(p.name)
        if m:
            i=int(m[1]); expected=min(BLOCK,total-i*BLOCK)
            if i>=count or i in found or not regular(p) or p.stat().st_size!=expected:raise ValueError('INVALID_PART_LAYOUT')
            found[i]=(p,m[2])
    if len(found)!=count:raise ValueError('MISSING_PARTS')
    return found

def progress(stage,done,total,start):
    rate=done/max(time.monotonic()-start,.001);print(f'{stage} processed={done}/{total} pct={100*done/max(total,1):.2f} rate={rate:.2f}/s ETA_s={(total-done)/max(rate,1):.1f}',flush=True)
def verify_zip(p):
    start=time.monotonic();last=start-1
    with zipfile.ZipFile(p) as z:
        entries=z.infolist()
        if not entries:raise ValueError('EMPTY_ZIP')
        for i,e in enumerate(entries,1):
            with z.open(e) as s:
                while s.read(1024*1024):pass
            if time.monotonic()-last>=1 or i==len(entries):progress('ZIP_CRC',i,len(entries),start);last=time.monotonic()
    return len(entries)
def finalize(dest,name,nonce):
    if not NAME.fullmatch(name):raise ValueError('INVALID_NAME')
    parts=dest/(name+'.range-parts');m=manifest(parts,name);total=m['total']
    done=read_json(parts/('complete-'+nonce+'.json'))
    if done!={'nonce':nonce,'total':total,'name':name,'etag':m['etag']}:raise ValueError('COMPLETION_MISMATCH')
    files=part_map(parts,total);final=dest/name;side=dest/(name+'.sha256');temp=dest/(name+'.assembling-'+nonce)
    if os.path.lexists(final) or os.path.lexists(side):raise FileExistsError('DESTINATION_EXISTS')
    if shutil.disk_usage(dest).free<total:raise OSError('INSUFFICIENT_FREE_SPACE_FOR_ASSEMBLY')
    h=hashlib.sha256();start=time.monotonic();last=start-1;size=0;created=False
    try:
        with temp.open('xb') as out:
            created=True
            for i in range(len(files)):
                p,digest=files[i];data=p.read_bytes()
                if len(data)!=min(BLOCK,total-size) or hashlib.sha256(data).hexdigest()!=digest:raise ValueError('BLOCK_HASH_MISMATCH')
                out.write(data);h.update(data);size+=len(data)
                if time.monotonic()-last>=1 or size==total:progress('ASSEMBLY_BYTES',size,total,start);last=time.monotonic()
            out.flush();os.fsync(out.fileno())
        if size!=total or temp.stat().st_size!=total:raise ValueError('SIZE_MISMATCH')
        entries=verify_zip(temp);digest=h.hexdigest()
        # Re-read assembled bytes: independent disk verification before publication.
        check=hashlib.sha256();start=time.monotonic();last=start-1;n=0
        with temp.open('rb') as f:
            for b in iter(lambda:f.read(BLOCK),b''):
                check.update(b);n+=len(b)
                if time.monotonic()-last>=1 or n==total:progress('SHA256_BYTES',n,total,start);last=time.monotonic()
        if n!=total or check.hexdigest()!=digest:raise ValueError('ASSEMBLED_HASH_MISMATCH')
        os.link(temp,final)
        try:
            with side.open('x') as out:out.write(f'{digest}  {name}\n');out.flush();os.fsync(out.fileno())
        except BaseException:
            # Final archive remains verified; preserve all parts for recovery.
            raise
        print(f'ZIP_CRC_TEST=PASS entries={entries}\nSHA256_TEST=PASS SHA256={digest}\nARCHIVE={final}',flush=True)
        for p,_ in files.values():p.unlink()
        for p in parts.glob('complete-*.json'):
            if regular(p):p.unlink()
        (parts/'identity.json').unlink()
        try:parts.rmdir()
        except OSError:print('PART_DIRECTORY_RETAINED_UNKNOWN_FILES',flush=True)
        return digest
    finally:
        if created:temp.unlink(missing_ok=True)
def clip():return subprocess.check_output(['/usr/bin/pbpaste'],text=True).strip()
def copy_script(s):subprocess.run(['/usr/bin/pbcopy'],input=s.encode(),check=True)
def run(dest):
    if not dest.is_dir() or dest.is_symlink():raise ValueError('ARCHIVE_DIRECTORY_MISSING')
    try:url,name=parse_url(clip())
    except ValueError:url,name=parse_url(getpass.getpass('Direkten Exportlink einfügen, Enter: '))
    final=dest/name
    if os.path.lexists(final):
        print('ARCHIVE_ALREADY_EXISTS – vorhandenes Archiv bleibt unverändert. Für neuen Export neuen Link verwenden.',flush=True);return 2
    nonce=secrets.token_hex(16);parts=dest/(name+'.range-parts');marker=parts/('complete-'+nonce+'.json')
    if shutil.disk_usage(dest).free<BLOCK*2:raise OSError('INSUFFICIENT_FREE_SPACE')
    cfg={'url':url,'name':name,'directory':dest.name,'nonce':nonce}
    script='(()=>{\n'+pathlib.Path(__file__).with_suffix('.js').read_text()+'\nmountDownload('+json.dumps(cfg)+');\n})()'
    copy_script(script)
    print(f'JAVASCRIPT_READY – angemeldeter Chrome-Tab: Konsole, Cmd+V, Enter. Export starten; Zielordner: {dest}',flush=True)
    print('Terminal finalisiert automatisch. Enter kopiert JavaScript erneut. Ctrl+C unterbricht das Warten; bestätigte Teile bleiben erhalten.',flush=True)
    start=time.monotonic();last=start-15
    while not (regular(marker) and marker.stat().st_size>0):
        now=time.monotonic()
        if now-last>=15:
            count=0;size=0;total=0
            if parts.is_dir() and not parts.is_symlink():
                try:total=manifest(parts,name)['total']
                except (ValueError,OSError):pass
                for p in parts.iterdir():
                    if PART.fullmatch(p.name) and regular(p):count+=1;size+=p.stat().st_size
            print(f'WAIT_BROWSER elapsed_s={int(now-start)} parts={count} bytes={size}/{total}',flush=True);last=now
        if select.select([sys.stdin],[],[],1)[0]:
            if not sys.stdin.readline():raise ValueError('TERMINAL_INPUT_CLOSED')
            copy_script(script);print('JAVASCRIPT_READY – Chrome-Konsole: Cmd+V, Enter',flush=True)
    finalize(dest,name,nonce);return 0
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--destination',type=pathlib.Path,default=DEST);args=parser.parse_args()
    try:
        if not args.destination.is_dir() or args.destination.is_symlink():raise ValueError('ARCHIVE_DIRECTORY_MISSING')
        with (args.destination/'.openai-export-download.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);return run(args.destination)
    except KeyboardInterrupt:print('INTERRUPTED – bestätigte Teile bleiben erhalten.',flush=True);return 130
    except Exception as e:print('FAIL: '+type(e).__name__+' '+(str(e) if isinstance(e,(ValueError,FileExistsError)) and re.fullmatch(r'[A-Z_]+',str(e)) else 'siehe Status; Teile bleiben erhalten'),flush=True);return 1
if __name__=='__main__':sys.exit(main())
