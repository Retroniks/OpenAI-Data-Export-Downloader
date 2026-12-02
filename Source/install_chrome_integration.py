#!/usr/bin/env python3
import argparse, base64, hashlib, json, os, pathlib, shlex, sys
from destination_config import configure
HOST='de.retroniks.openai_export'
def extension_id(manifest):
    key=base64.b64decode(manifest['key'],validate=True)
    return ''.join(chr(97+int(c,16)) for c in hashlib.sha256(key).hexdigest()[:32])
def install(repo,home,python):
    manifest=json.loads((repo/'ChromeExtension/manifest.json').read_text());eid=extension_id(manifest)
    private=home/'Library/Application Support/Retroniks/OpenAI-Data-Export-Downloader';private.mkdir(parents=True,exist_ok=True)
    wrapper=private/'chrome-native-host.sh';hosts=home/'Library/Application Support/Google/Chrome/NativeMessagingHosts';hosts.mkdir(parents=True,exist_ok=True)
    config=hosts/(HOST+'.json');source=repo/'Source/chrome_native_host.py'
    data={'name':HOST,'description':'OpenAI export ZIP finalization','path':str(wrapper),'type':'stdio','allowed_origins':['chrome-extension://'+eid+'/']}
    script='#!/bin/sh\nexec '+shlex.quote(str(python))+' -B '+shlex.quote(str(source))+' "$@"\n'
    for path,content in ((wrapper,script),(config,json.dumps(data,indent=2)+'\n')):
        if os.path.lexists(path) and (path.is_symlink() or not path.is_file() or path.read_text()!=content):raise FileExistsError('Native host configuration conflict: '+str(path))
    for path,content in ((wrapper,script),(config,json.dumps(data,indent=2)+'\n')):
        if not path.exists():
            with path.open('x') as out:out.write(content)
        path.chmod(0o700 if path==wrapper else 0o600)
    print('NATIVE_HOST_REGISTERED='+HOST);print('EXTENSION_ID='+eid);return eid
if __name__=='__main__':
    os.umask(0o077)
    if sys.platform!='darwin':sys.exit('macOS required')
    parser=argparse.ArgumentParser(description='Register the Chrome native host and configure the export directory.')
    parser.add_argument('--destination', help='Existing absolute export directory; omit to keep settings or create the default.')
    args=parser.parse_args()
    install(pathlib.Path(__file__).resolve().parents[1],pathlib.Path.home(),pathlib.Path(sys.executable).resolve())
    print('EXPORT_DESTINATION='+str(configure(destination=args.destination)))
