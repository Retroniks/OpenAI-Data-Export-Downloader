#!/usr/bin/env python3
import contextlib, fcntl, json, os, pathlib, plistlib, re, struct, subprocess, sys, time
import normal_browser_download as d
import chrome_archive_probe as probe
import chrome_download_preflight as preflight

def receive(stream):
    head=stream.read(4)
    if len(head)!=4:raise ValueError('INVALID_MESSAGE')
    size=struct.unpack('=I',head)[0]
    if not 0<size<=4096:raise ValueError('INVALID_MESSAGE')
    data=stream.read(size)
    if len(data)!=size:raise ValueError('INVALID_MESSAGE')
    return json.loads(data)

def validate(msg):
    if not isinstance(msg,dict) or set(msg)!={'name','nonce'} or not isinstance(msg['name'],str) or not d.NAME.fullmatch(msg['name']) or not isinstance(msg['nonce'],str) or not re.fullmatch(r'[a-f0-9]{32}',msg['nonce']):raise ValueError('INVALID_REQUEST')
    return msg['name'],msg['nonce']

def send(stream,msg):
    b=json.dumps(msg,ensure_ascii=True).encode();stream.write(struct.pack('=I',len(b))+b);stream.flush()

def tag(path,color):
    key='com.apple.metadata:_kMDItemUserTags';value=plistlib.dumps([f'{color}\n'+str({'Purple':3,'Red':6,'Green':2}[color])],fmt=plistlib.FMT_BINARY)
    subprocess.run(['/usr/bin/xattr','-wx',key,value.hex(),str(path)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    check=subprocess.check_output(['/usr/bin/xattr','-px',key,str(path)],text=True)
    if bytes.fromhex(check)!=value:raise RuntimeError('TAG_VERIFICATION')

class Log:
    def __init__(self,f,output):self.f=f;self.output=output;self.buf=''
    def write(self,s):
        self.f.write(s);self.f.flush();self.buf+=s
        while '\n' in self.buf:
            line,self.buf=self.buf.split('\n',1)
            if line:
                try:send(self.output,{'type':'progress','message':line[:1000]})
                except OSError:pass
        return len(s)
    def flush(self):self.f.flush()

def main():
    os.umask(0o077);output=sys.stdout.buffer;report=None;ok=False;message='FINALIZATION_FAILED';is_preflight=False
    try:
        request=receive(sys.stdin.buffer)
        is_probe=isinstance(request,dict) and request.get('type')=='validate'
        is_preflight=isinstance(request,dict) and request.get('type')=='preflight'
        if is_preflight:
            try:
                dest=d.DEST
                required,available,existing=preflight.check(dest,request)
                send(output,{'type':'result','ok':True,'message':'DESTINATION_PREFLIGHT_PASS','required':required,'available':available,'existing':existing})
                return 0
            except Exception as e:
                code=str(e) if isinstance(e,ValueError) and re.fullmatch(r'[A-Z_]+',str(e)) else 'PREFLIGHT_FAILED'
                send(output,{'type':'result','ok':False,'message':code});return 1
        if is_probe:probe.validate(request)
        else:name,nonce=validate(request)
        dest=d.DEST
        if not dest.is_dir() or dest.is_symlink():raise ValueError('ARCHIVE_DIRECTORY_MISSING')
        reports=pathlib.Path(__file__).resolve().parents[2]/'Archive/Reports';reports.mkdir(parents=True,exist_ok=True)
        prefix='OPENAI_EXPORT_NATIVE_PROBE' if is_probe else 'OPENAI_EXPORT_NATIVE'
        report=reports/f'{prefix}_{time.strftime("%Y%m%d-%H%M%S")}_{os.getpid()}_REPORT.txt'
        with report.open('x',encoding='utf-8',buffering=1) as f:
            tag(report,'Purple')
            with contextlib.redirect_stdout(Log(f,output)):
                try:
                    with (dest/'.openai-export-download.lock').open('a') as lock:
                        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                        if is_probe:
                            name,total,count,entries,route=probe.compare(dest,request)
                            print(f'ARCHIVE_NAME={name}\nARCHIVE_BYTES={total}\nARCHIVE_ENTRIES={entries}\nINPUT_ROUTE={route}\nLIVE_RANGE_SAMPLE_MATCH=PASS samples={count} total={total}')
                            message='LIVE_PROBE_PASS – vorhandenes Archiv stimmt in allen Stichproben überein.'
                        else:
                            d.finalize(dest,name,nonce);message='ARCHIVE_VERIFIED'
                    ok=True;print('RESULT=PASS\nEXIT=0')
                except Exception as e:
                    print('FAIL='+type(e).__name__+((' '+str(e)) if isinstance(e,ValueError) and re.fullmatch(r'[A-Z_]+',str(e)) else ''));print('RESULT=FAIL\nEXIT=1')
            tag(report,'Green' if ok else 'Red')
    except Exception:ok=False
    finally:
        if not is_preflight:
            try:send(output,{'type':'result','ok':ok,'message':message if ok else 'Finalisierung fehlgeschlagen; vorhandene Teile prüfen.'})
            except OSError:pass
        if report is not None:subprocess.run(['/usr/bin/open',str(report.parent)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return 0 if ok else 1
if __name__=='__main__':sys.exit(main())
