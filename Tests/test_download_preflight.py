import pathlib,sys,tempfile,unittest,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
import chrome_download_preflight as p
import normal_browser_download as d
class Test(unittest.TestCase):
 def test_preflight(self):
  with tempfile.TemporaryDirectory() as t:
   root=pathlib.Path(t); nonce='a'*32; msg={'type':'preflight','name':'x.zip','nonce':nonce,'total':d.BLOCK+7}; marker=root/('.openai-export-destination-'+nonce)
   with self.assertRaisesRegex(ValueError,'WRONG_DESTINATION'):p.check(root,msg,10**9)
   marker.write_text(nonce);self.assertEqual(p.check(root,msg,10**9)[2],0)
   with self.assertRaisesRegex(ValueError,'INSUFFICIENT_FREE_SPACE'):p.check(root,msg,1)
   (root/'x.zip').touch()
   with self.assertRaisesRegex(ValueError,'DESTINATION_EXISTS'):p.check(root,msg,10**9)
   (root/'x.zip').unlink();parts=root/'x.zip.range-parts';parts.mkdir();(parts/'identity.json').write_text(json.dumps({'schema':1,'name':'x.zip','total':msg['total'],'block':d.BLOCK,'etag':'"x"'}));(parts/('part-00000000-'+'b'*64+'.bin')).write_bytes(b'x'*d.BLOCK)
   required,_,existing=p.check(root,msg,10**9);self.assertEqual(existing,d.BLOCK);self.assertEqual(required,2*msg['total'])
   self.assertTrue(marker.exists())
 def test_invalid(self):
  for msg in ({}, {'type':'preflight','name':'../x.zip','nonce':'a'*32,'total':1},{'type':'preflight','name':'x.zip','nonce':'a'*32,'total':True}):
   with self.assertRaises(ValueError):p.validate(msg)
if __name__=='__main__':unittest.main()
