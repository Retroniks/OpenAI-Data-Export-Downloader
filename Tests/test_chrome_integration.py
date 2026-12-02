import io,json,pathlib,struct,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Source'))
import chrome_native_host as host
import install_chrome_integration as setup
class Test(unittest.TestCase):
 def test_protocol(self):
  b=io.BytesIO();msg={'name':'test.zip','nonce':'a'*32};host.send(b,msg);b.seek(0);self.assertEqual(host.validate(host.receive(b)),('test.zip','a'*32))
 def test_invalid(self):
  for msg in ({'name':'../x.zip','nonce':'a'*32},{'name':'x.zip','nonce':'z'*32},{'name':'x.zip','nonce':'a'*32,'url':'secret'},None):
   with self.assertRaises(ValueError):host.validate(msg)
 def test_length(self):
  for b in (b'',struct.pack('=I',4097),struct.pack('=I',3)+b'a'):
   with self.assertRaises(ValueError):host.receive(io.BytesIO(b))
 def test_registration(self):
  with tempfile.TemporaryDirectory() as t:
   home=pathlib.Path(t);eid=setup.install(ROOT,home,'/path with space/python');self.assertEqual(len(eid),32);self.assertEqual(setup.install(ROOT,home,'/path with space/python'),eid)
   config=home/'Library/Application Support/Google/Chrome/NativeMessagingHosts'/ (setup.HOST+'.json');self.assertEqual(json.loads(config.read_text())['allowed_origins'],['chrome-extension://'+eid+'/']);config.write_text('{}')
   with self.assertRaises(FileExistsError):setup.install(ROOT,home,'/path with space/python')
if __name__=='__main__':unittest.main()
