import http.server
import os
import pathlib
import sys
import tempfile
import threading
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
from browser_session import launch,probe,validate_url,JS
from playwright.sync_api import sync_playwright

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        path=self.path
        if path=='/redirect':
            self.send_response(307); self.send_header('Location','/export'); self.end_headers(); return
        if path=='/login':
            self.send_response(200); self.send_header('Set-Cookie','session=fixture; Max-Age=3600; HttpOnly; SameSite=Lax; Path=/'); self.send_header('Content-Type','text/html'); self.end_headers(); self.wfile.write(b'<html>fixture</html>'); return
        if path=='/' or 'session=fixture' not in self.headers.get('Cookie',''):
            self.send_response(200); self.send_header('Content-Type','text/html'); self.end_headers(); self.wfile.write(b'<html>login</html>'); return
        if self.headers.get('Range')!='bytes=0-0':
            self.send_error(400); return
        self.send_response(206); self.send_header('Content-Type','application/zip')
        self.send_header('Content-Range','bytes 1-1/123' if path=='/bad-range' else 'bytes 0-0/123')
        self.send_header('ETag','W/"fixture"' if path=='/weak' else '"fixture"')
        body=b'PK' if path=='/long' else b'P'
        self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)

class Tests(unittest.TestCase):
    def test_urls(self):
        self.assertEqual(validate_url('https://chatgpt.com/backend-api/estuary/content?id=test.zip'),'https://chatgpt.com/backend-api/estuary/content?id=test.zip')
        for url in ['http://chatgpt.com/a','https://chatgpt.com.evil/a','https://chatgpt.com@evil/a','https://chatgpt.com/backend-api/estuary/content?id=../x.zip']:
            with self.assertRaises(ValueError):validate_url(url)
    def test_browser_persistence_and_ranges(self):
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
        th=threading.Thread(target=server.serve_forever,daemon=True); th.start()
        origin='http://127.0.0.1:'+str(server.server_port)
        try:
            with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
                profile=pathlib.Path(d)/'profile'; executable=os.environ.get('OPENAI_EXPORT_TEST_CHROME')
                ctx=launch(pw,profile,headless=True,executable=executable)
                try:
                    p=ctx.pages[0]; p.goto(origin+'/'); self.assertEqual(probe(p,origin+'/export',origin)['reason'],'AUTH_OR_HTML'); p.goto(origin+'/login')
                finally:ctx.close()
                ctx=launch(pw,profile,headless=True,executable=executable)
                try:
                    p=ctx.pages[0]; p.goto(origin+'/'); self.assertEqual(probe(p,origin+'/redirect',origin),dict(ok=True,total=123,bytes=1,etag='"fixture"'))
                    for suffix,reason in [('bad-range','CONTENT_RANGE'),('weak','STRONG_ETAG_REQUIRED'),('long','BODY_LENGTH')]:
                        self.assertEqual(probe(p,origin+'/'+suffix,origin)['reason'],reason)
                finally:ctx.close()
        finally:server.shutdown(); server.server_close(); th.join()

if __name__=='__main__': unittest.main(verbosity=2)
