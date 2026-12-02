"""Read-only destination binding and disk space preflight."""
import os,re,shutil
import normal_browser_download as d

def validate(msg):
    if not isinstance(msg,dict) or set(msg)!={'type','name','nonce','total'} or msg['type']!='preflight':raise ValueError('INVALID_PREFLIGHT')
    name,nonce,total=msg['name'],msg['nonce'],msg['total']
    if not isinstance(name,str) or not d.NAME.fullmatch(name) or not isinstance(nonce,str) or not re.fullmatch(r'[a-f0-9]{32}',nonce) or type(total) is not int or not 0<total<2**53:raise ValueError('INVALID_PREFLIGHT')
    return name,nonce,total

def check(dest,msg,free=None):
    name,nonce,total=validate(msg)
    marker=dest/('.openai-export-destination-'+nonce)
    if not dest.is_dir() or dest.is_symlink() or not d.regular(marker) or marker.stat().st_size!=32 or marker.read_text()!=nonce:raise ValueError('WRONG_DESTINATION')
    if any(os.path.lexists(dest/n) for n in (name,name+'.sha256')):raise ValueError('DESTINATION_EXISTS')
    # Finalization uses a same-filesystem hard link for no-overwrite publication.
    link=dest/(marker.name+'.link')
    try:os.link(marker,link)
    except OSError as e:raise ValueError('FILESYSTEM_HARDLINK_UNAVAILABLE') from e
    else:link.unlink()
    parts=dest/(name+'.range-parts'); existing=0; seen=set()
    if os.path.lexists(parts):
        identity=d.manifest(parts,name)
        if identity['total']!=total:raise ValueError('IDENTITY_MISMATCH')
        for p in parts.iterdir():
            m=d.PART.fullmatch(p.name)
            if not m:continue
            i=int(m[1]); n=min(d.BLOCK,total-i*d.BLOCK)
            if i in seen or n<=0 or not d.regular(p) or p.stat().st_size!=n:raise ValueError('INVALID_PART_LAYOUT')
            seen.add(i);existing+=n
    required=2*total-existing+d.BLOCK
    available=shutil.disk_usage(dest).free if free is None else free
    if available<required:raise ValueError('INSUFFICIENT_FREE_SPACE')
    return required,available,existing
