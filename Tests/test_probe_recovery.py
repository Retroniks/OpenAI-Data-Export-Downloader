import pathlib,sys,unittest,io,contextlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
from range_downloader import authenticated_probe,route_kind,traced_probe,Failure
from unittest.mock import patch

class ProbeRecovery(unittest.TestCase):
 def test_auth_retry(self):
  for error in ('HTTP_404','HTTP_401','HTTP_403','AUTH_OR_HTML','PAGE_ORIGIN'):
   with self.subTest(error=error):
    calls=[]
    def probe(page,url):
     calls.append('probe')
     if len(calls)==1: raise Failure(error)
     return ('meta',b'x')
    self.assertEqual(authenticated_probe(None,'private',lambda:calls.append('login'),probe),('meta',b'x'))
    self.assertEqual(calls,['probe','login','probe'])
 def test_permanent_404(self):
  calls=[]
  def probe(*a): calls.append('probe');raise Failure('HTTP_404')
  with self.assertRaisesRegex(Failure,'HTTP_404'): authenticated_probe(None,'private',lambda:calls.append('login'),probe)
  self.assertEqual(calls,['probe','login','probe'])
 def test_no_retry_other_error(self):
  def probe(*a): raise Failure('CONTENT_RANGE')
  with self.assertRaisesRegex(Failure,'CONTENT_RANGE'): authenticated_probe(None,'private',lambda:self.fail('unexpected login'),probe)
 def test_trace_redaction(self):
  from types import SimpleNamespace as N
  url='https://chatgpt.com/backend-api/estuary/content?id=private.zip&sig=secret'
  req=N(url=url,redirected_from=None)
  next_req=N(url='https://chatgpt.com/auth/login?token=secret',redirected_from=req)
  class Page:
   def on(self,event,fn): self.fn=fn
   def remove_listener(self,event,fn): self.fn=None
  page=Page()
  def fake(*a,**kw):
   page.fn(N(request=req,status=307,url=url,headers={}))
   page.fn(N(request=next_req,status=404,url=next_req.url,headers={'content-type':'text/html'}))
   raise Failure('HTTP_404')
  buf=io.StringIO()
  with patch('range_downloader.fetch',fake),contextlib.redirect_stdout(buf),self.assertRaises(Failure): traced_probe(page,url)
  out=buf.getvalue();self.assertIn('status=307 route=ESTUARY_CONTENT',out);self.assertIn('status=404 route=AUTH_ROUTE',out)
  self.assertNotIn('secret',out);self.assertNotIn('private.zip',out);self.assertIsNone(page.fn)
 def test_route(self):
  self.assertEqual(route_kind('https://chatgpt.com/backend-api/estuary/content?id=secret.zip'),'ESTUARY_CONTENT')
  self.assertEqual(route_kind('https://example.com/secret'),'OTHER_ORIGIN')
if __name__=='__main__':unittest.main(verbosity=2)
