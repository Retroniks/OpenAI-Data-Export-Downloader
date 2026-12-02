import json, pathlib, sys, tempfile, unittest
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Source'))
import destination_config as c
import chrome_download_preflight as p

class Test(unittest.TestCase):
 def test_default_and_reinstall(self):
  with tempfile.TemporaryDirectory() as t:
   h=pathlib.Path(t); default=(h/'Downloads/OpenAI-Exports').resolve()
   self.assertEqual(c.configured_destination(h),default)
   self.assertEqual(c.configure(h),default);self.assertTrue(default.is_dir())
   self.assertEqual(c.configure(h),default);self.assertEqual(c.config_path(h).stat().st_mode & 0o777,0o600)
 def test_symlinked_home(self):
  with tempfile.TemporaryDirectory() as t:
   h=pathlib.Path(t); real=h/'real';real.mkdir();alias=h/'alias';alias.symlink_to(real,target_is_directory=True)
   expected=real.resolve()/'Downloads/OpenAI-Exports'
   self.assertEqual(c.configured_destination(alias),expected)
   self.assertEqual(c.configure(alias),expected)
   self.assertEqual(c.configure(alias),expected)
   self.assertEqual(c.configured_destination(real),expected)
 def test_custom_path(self):
  with tempfile.TemporaryDirectory() as t:
   h=pathlib.Path(t); d=h/'External Archive';d.mkdir()
   self.assertEqual(c.configure(h,d),d.resolve());self.assertEqual(c.configure(h),d.resolve())
   with self.assertRaises(ValueError):c.configure(h,'relative')
   with self.assertRaises(ValueError):c.configure(h,h/'missing')
   self.assertEqual(c.configured_destination(h),d.resolve())
 def test_invalid_config(self):
  with tempfile.TemporaryDirectory() as t:
   h=pathlib.Path(t);c.configure(h);p=c.config_path(h);p.write_text('{}')
   with self.assertRaises(ValueError):c.configure(h)
 def test_hardlink_preflight(self):
  with tempfile.TemporaryDirectory() as t:
   d=pathlib.Path(t);n='a'*32;m=d/('.openai-export-destination-'+n);m.write_text(n)
   request={'type':'preflight','name':'fixture.zip','nonce':n,'total':10}
   with patch.object(p.os,'link',side_effect=OSError('unsupported')):
    with self.assertRaisesRegex(ValueError,'FILESYSTEM_HARDLINK_UNAVAILABLE'):p.check(d,request,10**9)
   p.check(d,request,10**9);self.assertEqual(list(d.iterdir()),[m])

if __name__=='__main__':unittest.main()
