"""Published evidence integrity and portable raw-only regeneration."""
import hashlib,io,json,math,re,shutil,sys,tempfile,unittest
from contextlib import redirect_stdout,redirect_stderr
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch
S=Path(__file__).resolve().parents[1];sys.path.insert(0,str(S/'scripts'));import analyze as a
class EvidenceTests(unittest.TestCase):
 def test_export_and_actual_coverage(self):
  a.verify();self.assertEqual(len(json.loads((S/'provenance/evidence_export.json').read_text())['exported_sha256']),97)
  rows=a.load();self.assertEqual(len(rows),8);self.assertTrue(all(r['status']=='FINISHED' for r in rows));self.assertEqual(sum(r['origin']=='new_independent_execution' for r in rows),6)
  _,repeat,_=a.comparisons(rows)
  for r in repeat:self.assertTrue(r['matching_metrics_organization']);self.assertTrue(r['matching_stdout_except_path'])
 def test_independent_raw_normalization_capacity_and_sf(self):
  rows=a.load()
  for r in rows:
   raw=(a.E/r['stdout']).read_text();read=D(re.search(r'-\s*Read Dynamic Energy\s*=\s*([\d.]+)nJ',raw).group(1));write=D(re.search(r'-\s*Write Dynamic Energy\s*=\s*([\d.]+)nJ',raw).group(1))
   self.assertEqual(D(r['average_pj_bit']),(read+write)/2*1000/16384);o=r['organization'];self.assertEqual(math.prod(v for k in ('bank','subarray','mat') for v in o[k])//8,r['capacity_mib']*1024**2)
  table,_,sf=a.comparisons(rows)
  self.assertTrue(all(not r['actual_author_raw_available'] for r in table))
  for s in sf:
   x=next(r for r in rows if r['stdout']==s['from_log']);y=next(r for r in rows if r['stdout']==s['to_log']);self.assertEqual(D(s['model_sf']),D(y[s['operation']+'_nj'])/D(x[s['operation']+'_nj']))
class PortableCopyTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.repo=Path(self.temp.name);self.study=self.repo/S.name
  shutil.copytree(S,self.study,ignore=shutil.ignore_patterns('__pycache__'))
  for n in json.loads((a.E/'provenance/protected_repository.json').read_text())['sha256']:
   p=self.repo/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.P/n,p)
  self.patches=[patch.object(a,'S',self.study),patch.object(a,'P',self.repo),patch.object(a,'E',self.study/'evidence'),patch.object(a.legacy,'N',self.study/'evidence/table2_completion'),patch.object(a.legacy,'R',self.study/'evidence'),patch.object(a.legacy,'P',self.repo)]
  for p in self.patches:p.start()
 def tearDown(self):
  for p in reversed(self.patches):p.stop()
  self.temp.cleanup()
 def execute(self):
  with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):return a.main()
 def outputs(self):return {str(p.relative_to(self.study)):p.read_bytes() for p in list((self.study/'results').glob('*'))+[self.study/'reports/LLMET_Table2_SRAM_Reproduction_Final.md']}
 def test_no_private_workspace_or_binary_needed_and_deterministic(self):
  shutil.rmtree(self.study/'results');(self.study/'results').mkdir();(self.study/'reports/LLMET_Table2_SRAM_Reproduction_Final.md').unlink()
  original_open=Path.open
  def guarded(path,*args,**kwargs):
   if 'NSCache_LLMET_Author_Reproduction_PRIVATE' in str(path):raise AssertionError('private filesystem access')
   return original_open(path,*args,**kwargs)
  with patch.object(Path,'open',guarded):self.assertEqual(self.execute(),0);out=self.outputs();self.assertEqual(self.execute(),0);self.assertEqual(out,self.outputs())
 def test_corrupt_export_rejected_without_overwriting_results(self):
  self.assertEqual(self.execute(),0);out=self.outputs();next((self.study/'evidence/logs').glob('20*/stdout.log')).write_text('corrupt')
  self.assertEqual(self.execute(),2);self.assertEqual(out,self.outputs())
if __name__=='__main__':unittest.main()
