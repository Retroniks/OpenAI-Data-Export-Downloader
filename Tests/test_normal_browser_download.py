import hashlib,io,json,pathlib,sys,tempfile,unittest,zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
import normal_browser_download as d
class Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.t.name);self.name='fixture.zip';self.nonce='0'*32;self.parts=self.root/(self.name+'.range-parts');self.parts.mkdir()
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w',zipfile.ZIP_STORED) as z:z.writestr('file.bin',b'a'*(d.BLOCK+128))
  self.data=b.getvalue();m={'schema':1,'name':self.name,'total':len(self.data),'etag':'"fixture"','block':d.BLOCK};(self.parts/'identity.json').write_text(json.dumps(m));(self.parts/('complete-'+self.nonce+'.json')).write_text(json.dumps({'nonce':self.nonce,'total':len(self.data),'name':self.name,'etag':'"fixture"'}));self.files=[]
  for i,a in enumerate(range(0,len(self.data),d.BLOCK)):
   data=self.data[a:a+d.BLOCK];p=self.parts/f'part-{i:08d}-{hashlib.sha256(data).hexdigest()}.bin';p.write_bytes(data);self.files.append(p)
 def tearDown(self):self.t.cleanup()
 def test_finalize(self):
  h=d.finalize(self.root,self.name,self.nonce);self.assertEqual(h,hashlib.sha256(self.data).hexdigest());self.assertEqual((self.root/self.name).read_bytes(),self.data);self.assertFalse(self.parts.exists())
 def test_corruption(self):
  p=self.files[0];b=bytearray(p.read_bytes());b[0]^=1;p.write_bytes(b)
  with self.assertRaisesRegex(ValueError,'BLOCK_HASH_MISMATCH'):d.finalize(self.root,self.name,self.nonce)
  self.assertTrue(p.exists());self.assertFalse((self.root/self.name).exists())
 def test_missing(self):
  self.files[-1].unlink()
  with self.assertRaisesRegex(ValueError,'MISSING_PARTS'):d.finalize(self.root,self.name,self.nonce)
 def test_collision(self):
  p=self.root/self.name;p.write_bytes(b'old')
  with self.assertRaises(FileExistsError):d.finalize(self.root,self.name,self.nonce)
  self.assertEqual(p.read_bytes(),b'old')
 def test_nonce(self):
  with self.assertRaises(ValueError):d.finalize(self.root,self.name,'1'*32)
 def test_url(self):
  u='https://chatgpt.com/backend-api/estuary/content?id=fixture.zip&sig=test';self.assertEqual(d.parse_url(u)[1],self.name)
  for bad in [u.replace('chatgpt.com','evil.test'),u.replace('fixture.zip','../fixture.zip'),u.replace('sig=test','other=test')]:
   with self.assertRaises(ValueError):d.parse_url(bad)
if __name__=='__main__':unittest.main()
