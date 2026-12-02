import http.server,os,pathlib,sys,tempfile,threading,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
from browser_session import launch
from range_downloader import fetch,Failure
from playwright.sync_api import sync_playwright
DATA=bytes(range(256))*4096
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  if self.path=='/':
   self.send_response(200);self.send_header('Set-Cookie','session=fixture; Path=/; HttpOnly');self.end_headers();self.wfile.write(b'<html>fixture</html>');return
  if self.path=='/redirect':self.send_response(307);self.send_header('Location','/export?id=fixture.zip');self.end_headers();return
  if 'session=fixture' not in self.headers.get('Cookie',''):self.send_error(403);return
  a,b=map(int,self.headers['Range'].split('=')[1].split('-'));b=min(b,len(DATA)-1);body=DATA[a:b+1]
  self.send_response(206);self.send_header('Content-Range',f'bytes {a}-{b}/{len(DATA)}');self.send_header('ETag','"changed"' if self.path.startswith('/changed') else '"fixture"');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
class Tests(unittest.TestCase):
 def test_browser_payload(self):
  srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);th=threading.Thread(target=srv.serve_forever,daemon=True);th.start();origin=f'http://127.0.0.1:{srv.server_port}'
  try:
   with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
    ctx=launch(pw,pathlib.Path(d)/'profile',headless=True,executable=os.environ.get('OPENAI_EXPORT_TEST_CHROME'))
    try:
     p=ctx.pages[0];p.goto(origin+'/');m,data=fetch(p,origin+'/redirect',0,0,origin=origin,attempts=1);self.assertEqual(m['name'],'fixture.zip');self.assertEqual(data,DATA[:1]);m,data=fetch(p,origin+'/redirect',3,len(DATA)-1,m['etag'],origin,1);self.assertEqual(data,DATA[3:]);self.assertEqual(m['total'],len(DATA))
     with self.assertRaisesRegex(Failure,'IDENTITY_CHANGED'):fetch(p,origin+'/changed',0,0,'"fixture"',origin,1)
    finally:ctx.close()
  finally:srv.shutdown();srv.server_close();th.join()
if __name__=='__main__':unittest.main(verbosity=2)
