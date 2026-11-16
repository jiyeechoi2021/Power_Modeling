"""Private author-reference evidence tests; no additional model runs."""
import io,json,math,re,shutil,sys,tempfile,unittest
from contextlib import redirect_stdout,redirect_stderr
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'));import analyze as a
class EvidenceTests(unittest.TestCase):
 def test_author_normalization_fixed_denominator(self):
  self.assertEqual(a.REF['average_nj'],D('14.957'));self.assertEqual(a.REF['average_pj_bit'],D('0.91290283203125'))
  for r in a.load():
   self.assertEqual(D(r['average_pj_bit']),(D(r['read_nj'])+D(r['write_nj']))/2*1000/16384)
   self.assertEqual(D(r['read_pj_bit']),D(r['read_nj'])*1000/16384);self.assertEqual(D(r['write_pj_bit']),D(r['write_nj'])*1000/16384)
 def test_two_real_completed_attempts(self):
  paths=list((R/'logs').glob('20*/metadata.json'));self.assertEqual(len(paths),2)
  for p in paths:
   m=json.loads(p.read_text());self.assertEqual(m['status'],'FINISHED');self.assertEqual(m['returncode'],0)
   self.assertGreater(m['elapsed_seconds'],0);self.assertLess(m['elapsed_seconds'],m['timeout_seconds']);self.assertGreater(m['max_rss_kib'],0)
   self.assertEqual((p.parent/'stderr.log').read_bytes(),b'');self.assertEqual(a.sha(p.parent/'executed.cfg'),a.sha(R/'configs/author_transcribed_3nm_64MiB_RAM.cfg'))
 def test_geometry_and_width(self):
  for r in a.load():
   org=r['organization'];self.assertEqual(org['selected_bytes'],67108864)
   active_mats=org['activations'][2][0]*org['activations'][3][0]
   self.assertEqual(org['active_subarrays']*active_mats*org['mat'][1],16384)
 def test_routing_is_component_not_addend(self):
  for r in a.load():
   for op in ('read','write'):
    total=D(r[op+'_nj']);route=D(r['routing_'+op+'_nj']);self.assertLess(route,total)
    self.assertEqual(D(r['nonrouting_'+op+'_nj']),total-route)
    self.assertEqual(D(r['routing_'+op+'_percent']),100*route/total);self.assertGreater(D(r['routing_'+op+'_percent']),D('99.8'))
    self.assertLessEqual(abs(D(r[op+'_bank_minus_tree_minus_active_subarray_pj'])),D('1.064'))
 def test_repeat_matches_at_printed_precision(self):
  self.assertEqual(a.main(),0);repeat=json.loads((R/'results/repeatability.json').read_text());self.assertTrue(repeat['identical_metrics_and_organization']);self.assertTrue(repeat['stdout_payload_equal_except_executed_config_path'])
  for r in a.load():
   for k,ref in a.REF.items():self.assertEqual(D(r[k]),ref)
 def test_no_cache_extraction(self):
  p=next((R/'logs').glob('20*/stdout.log'));raw=p.read_text()
  with self.assertRaises(ValueError):a.parse(raw.replace('Design Target: Random Access Memory','Design Target: Cache'))
  with self.assertRaises(ValueError):a.parse(raw+'\nCache Hit Dynamic Energy = 1.0nJ\n')
 def test_audit_source_history_and_private_scope(self):
  self.assertTrue(R.is_relative_to(Path('/workspace')));self.assertFalse(R.is_relative_to(a.P))
  self.assertEqual(len(json.loads((R/'provenance/protected_repository.json').read_text())['sha256']),737)
  self.assertEqual(len(json.loads((R/'provenance/source_identity.json').read_text())['files']),54)
  probe=json.loads((R/'provenance/parser_probe.json').read_text());self.assertTrue(probe['all_supported_options_asserted']);self.assertEqual(probe['process_node_nm'],3)
  self.assertNotIn('-ForceBank',(R/'configs/author_transcribed_3nm_64MiB_RAM.cfg').read_text());self.assertNotIn('-ViewQuantization',(R/'configs/author_transcribed_3nm_64MiB_RAM.cfg').read_text())
  a.load() # all protected/source/config/raw/environment hashes must verify

class TemporaryTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)/R.name
  shutil.copytree(R,self.root,ignore=lambda directory,names:[n for n in names if n=='__pycache__' or (Path(directory)==R and n in ('build','runtime'))])
  self.patch=patch.object(a,'R',self.root);self.patch.start()
 def tearDown(self):self.patch.stop();self.temp.cleanup()
 def execute(self):
  with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):return a.main()
 def outputs(self):return {str(p.relative_to(self.root)):p.read_bytes() for p in list((self.root/'results').glob('*'))+[self.root/'reports/experiment_report.md']}
 def test_raw_regeneration_is_deterministic_without_binary(self):
  shutil.rmtree(self.root/'results');(self.root/'results').mkdir();(self.root/'reports/experiment_report.md').unlink()
  self.assertEqual(self.execute(),0);first=self.outputs();self.assertEqual(self.execute(),0);self.assertEqual(first,self.outputs());self.assertFalse((self.root/'build/nsc').exists())
 def test_corrupt_raw_rejected_without_overwriting_outputs(self):
  self.assertEqual(self.execute(),0);old=self.outputs();p=next((self.root/'logs').glob('20*/stdout.log'));p.write_text('corrupt')
  self.assertEqual(self.execute(),2);self.assertEqual(old,self.outputs())
 def test_failed_attempt_has_no_fabricated_energy(self):
  p=next((self.root/'logs').glob('20*/metadata.json'));m=json.loads(p.read_text());m.update(status='FAILED',returncode=255);p.write_text(json.dumps(m))
  self.assertEqual(self.execute(),1);rows=json.loads((self.root/'results/ram_runs.json').read_text());bad=next(r for r in rows if r['status']=='FAILED');self.assertNotIn('read_nj',bad);self.assertNotIn('average_pj_bit',bad)

if __name__=='__main__':unittest.main()
