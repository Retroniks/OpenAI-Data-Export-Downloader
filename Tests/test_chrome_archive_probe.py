import hashlib,sys,tempfile,pathlib,unittest,zipfile,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
import chrome_archive_probe as p
class Test(unittest.TestCase):
 def test_valid_and_invalid(self):
  with tempfile.TemporaryDirectory() as t:
   root=pathlib.Path(t); f=root/'test.zip'
   with zipfile.ZipFile(f,'w') as z:z.writestr('x',b'x'*200000)
   data=f.read_bytes();m={'type':'validate','name':f.name,'total':len(data),'route':'direct','samples':[{'offset':a,'length':n,'sha256':hashlib.sha256(data[a:a+n]).hexdigest()} for a,n in p.expected_ranges(len(data))]}
   self.assertEqual(p.compare(root,m),(f.name,len(data),3,1,'direct'))
   for key,val in [('name','../test.zip'),('total',True),('route','external'),('samples',[])]:
    bad={**m,key:val}
    with self.assertRaises(ValueError):p.compare(root,bad)
   bad=copy.deepcopy(m);bad['samples'][0]['sha256']='0'*64
   with self.assertRaisesRegex(ValueError,'SAMPLE_MISMATCH'):p.compare(root,bad)
   bad=copy.deepcopy(m);bad['samples'][1]['offset']+=1
   with self.assertRaises(ValueError):p.compare(root,bad)
   self.assertEqual(f.read_bytes(),data)
 def test_small(self):self.assertEqual(p.expected_ranges(10),[(0,10)])
if __name__=='__main__':unittest.main()
