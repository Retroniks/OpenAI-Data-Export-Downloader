import hashlib,pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
from normal_browser_probe import sample_ranges,local_samples,check_result,hash_progress,result_from_clip
class Test(unittest.TestCase):
 def test_valid(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td)/'test.zip'; data=bytes(range(256))*100;p.write_bytes(data);s=sample_ranges(len(data));x=local_samples(p,s)
   check_result(dict(nonce='abc',status='PASS',total=len(data),samples=x),'abc',len(data),x)
   self.assertEqual(hash_progress(p),hashlib.sha256(data).hexdigest())
 def test_mismatch(self):
  with self.assertRaises(ValueError):check_result(dict(nonce='n',status='PASS',total=2,samples=[]),'n',2,[{}])
 def test_nonce(self):
  with self.assertRaises(ValueError):check_result(dict(nonce='x',status='PASS',total=2,samples=[]),'n',2,[])
 def test_short(self):self.assertEqual(sample_ranges(1),[{'a':0,'b':0}])
 def test_clipboard_handoff(self):
  self.assertIsNone(result_from_clip('https://example.test','n'))
  self.assertIsNone(result_from_clip('{"nonce":"stale"}','n'))
  self.assertIsNone(result_from_clip('[]','n'))
  self.assertEqual(result_from_clip('{"nonce":"n","status":"PASS"}','n'),{'nonce':'n','status':'PASS'})
if __name__=='__main__':unittest.main()
