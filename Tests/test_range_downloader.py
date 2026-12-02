import pathlib,sys,tempfile,unittest,zipfile,io,hashlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
from range_downloader import transfer,Failure
class Tests(unittest.TestCase):
 def test_transfer_resume_and_conflict(self):
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w') as z:z.writestr('fixture.txt','hello'*500)
  data=b.getvalue();meta=dict(name='fixture.zip',total=len(data),etag='"fixture"')
  def get(a,b,t):return dict(meta,a=a,b=b),data[a:b+1]
  def interrupted(a,b,t):
   if a>=256:raise Failure('fixture interrupted')
   return get(a,b,t)
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)
   with self.assertRaises(Failure):transfer(interrupted,meta,p,block=128)
   part=p/'fixture.zip.range.partial';self.assertEqual(part.stat().st_size,256)
   with part.open('ab') as f:f.write(b'uncommitted')
   self.assertEqual(transfer(get,meta,p,block=128),'DOWNLOADED');self.assertEqual((p/'fixture.zip').read_bytes(),data)
   self.assertEqual(transfer(get,meta,p,block=128),'EXISTING_VERIFIED')
   bad=dict(meta,etag='"other"',total=len(data)+1)
   with self.assertRaises(Failure):transfer(get,bad,p,block=128)
 def test_checkpoint_identity_and_hash(self):
  data=b'x'*512;meta=dict(name='fixture.zip',total=len(data),etag='"a"')
  def get(a,b,t):
   if a:raise Failure('stop')
   return dict(meta,a=a,b=b),data[a:b+1]
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)
   with self.assertRaises(Failure):transfer(get,meta,p,block=128)
   with self.assertRaisesRegex(Failure,'CHECKPOINT_IDENTITY_CHANGED'):transfer(get,dict(meta,etag='"b"'),p,block=128)
   part=p/'fixture.zip.range.partial';part.write_bytes(b'y'*128)
   with self.assertRaisesRegex(Failure,'CHECKPOINT_HASH_MISMATCH'):transfer(get,meta,p,block=128)
if __name__=='__main__':unittest.main(verbosity=2)
