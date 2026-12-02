"""Read-only validation of authenticated server samples against an existing ZIP."""
import hashlib,re,pathlib,zipfile,os
from normal_browser_download import NAME, regular

def expected_ranges(total):
    n=min(65536,total)
    return [(x,n) for x in dict.fromkeys((0,(total-n)//2,total-n))]

def validate(msg):
    if not isinstance(msg,dict) or set(msg)!={'type','name','total','samples','route'} or msg['type']!='validate':raise ValueError('INVALID_PROBE')
    name,total,samples,route=msg['name'],msg['total'],msg['samples'],msg['route']
    if not isinstance(name,str) or not NAME.fullmatch(name) or type(total) is not int or not 0<total<2**53 or route not in ('direct','same-origin') or not isinstance(samples,list):raise ValueError('INVALID_PROBE')
    ranges=expected_ranges(total)
    if len(samples)!=len(ranges):raise ValueError('INVALID_SAMPLES')
    for s,(offset,length) in zip(samples,ranges):
        if not isinstance(s,dict) or set(s)!={'offset','length','sha256'} or type(s['offset']) is not int or type(s['length']) is not int or (s['offset'],s['length'])!=(offset,length) or not isinstance(s['sha256'],str) or not re.fullmatch(r'[a-f0-9]{64}',s['sha256']):raise ValueError('INVALID_SAMPLES')
    return name,total,samples,route

def compare(dest,msg):
    name,total,samples,route=validate(msg)
    path=dest/name
    if not dest.is_dir() or dest.is_symlink() or not regular(path) or path.stat().st_size!=total:raise ValueError('ARCHIVE_MISSING_OR_SIZE_MISMATCH')
    with path.open('rb') as f:
        before=os.fstat(f.fileno())
        for s in samples:
            f.seek(s['offset']);b=f.read(s['length'])
            if len(b)!=s['length'] or hashlib.sha256(b).hexdigest()!=s['sha256']:raise ValueError('SAMPLE_MISMATCH')
        after=os.fstat(f.fileno())
        if (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino):raise ValueError('ARCHIVE_CHANGED')
    with zipfile.ZipFile(path) as z:entries=len(z.infolist())
    if not entries:raise ValueError('EMPTY_ZIP')
    return name,total,len(samples),entries,route
