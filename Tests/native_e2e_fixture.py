"""Offline native-host fixture. Only OS integration and destination are substituted."""
import pathlib, sys, zipfile
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Source'))
import chrome_native_host as host
import normal_browser_download as d

def main():
    root=pathlib.Path(sys.argv[2]).resolve()
    if sys.argv[1]=='create':
        with zipfile.ZipFile(root/'original.zip','w',zipfile.ZIP_STORED) as z:
            z.writestr('fixture.bin',b'a'*(2*d.BLOCK+123))
            z.writestr('meta.txt','offline fixture')
        return 0
    if sys.argv[1]!='host':raise ValueError('invalid fixture mode')
    # The actual host and framing run in a separate process. No real user files or tags.
    with patch.object(d,'DEST',root/'Custom Archive'),patch.object(host,'__file__',str(root/'repo/Source/chrome_native_host.py')),patch.object(host,'tag'),patch.object(host.subprocess,'run'):
        return host.main()
if __name__=='__main__':sys.exit(main())
