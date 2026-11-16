"""Private raw evidence, fixed normalization, no fabricated success."""
import io,json,math,re,shutil,sys,tempfile,unittest
from contextlib import redirect_stdout,redirect_stderr
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch
N=Path(__file__).resolve().parents[1];sys.path.insert(0,str(N/'scripts'));import analyze as a
class EvidenceTests(unittest.TestCase):
 def test_six_actual_new_runs_and_order_limits(self):
  rows=a.load();self.assertEqual(len(rows),8);self.assertEqual(sum(r['origin']=='new_independent_execution' for r in rows),6)
  groups={c:[json.loads(p.read_text()) for p in (N/'cases'/c/'logs').glob('*/metadata.json')] for c in 'ABC'}
  events=[]
  for c,group in groups.items():
   self.assertEqual({m['repeat'] for m in group},{1,2})
   for m in group:
    self.assertIn(m['status'],('FINISHED','FAILED','TIMEOUT'));self.assertTrue(m['independent_execution']);self.assertEqual(m['timeout_seconds'],1800);self.assertEqual(m['address_space_limit_bytes'],4294967296)
    events.extend([(m['started_utc'],1),(m['finished_utc'],-1)])
  for x,y in [('A','B'),('B','C')]:self.assertLessEqual(max(m['finished_utc'] for m in groups[x]),min(m['started_utc'] for m in groups[y]))
  active=peak=0
  for _,delta in sorted(events):active+=delta;peak=max(peak,active)
  self.assertLessEqual(peak,2);self.assertEqual(active,0)
 def test_config_only_allowed_changes_and_history(self):
  a.verify();base=(a.R/'configs/author_transcribed_3nm_64MiB_RAM.cfg').read_bytes()
  for c in json.loads((N/'provenance/cases.json').read_text()):
   expected=base.replace(b'-ProcessNode: 3',f"-ProcessNode: {c['node_nm']}".encode()).replace(b'-Capacity (MB): 64',f"-Capacity (MB): {c['capacity_mib']}".encode()).replace(b'SRAM_cell_3nm.cell',f"SRAM_cell_{c['node_nm']}nm.cell".encode())
   self.assertEqual(a.sha(N/'cases'/c['case']/'runtime/config/New_Configs'/Path(c['cell']).name),c['cell_sha256']);self.assertEqual((N/c['config']).read_bytes(),expected);self.assertNotIn(b'-ForceBank',expected);self.assertNotIn(b'-ViewQuantization',expected)
 def test_independent_raw_units_capacity_and_hierarchy(self):
  for r in a.load():
   if r['status']!='FINISHED':continue
   raw=(a.R/r['stdout']).read_text()
   for op,title in [('read','Read'),('write','Write')]:
    energy=D(re.search(r'^\s*-\s*'+title+r' Dynamic Energy\s*=\s*([\d.]+)nJ',raw,re.M).group(1));self.assertEqual(energy,D(r[op+'_nj']));self.assertEqual(energy*1000/16384,D(r[op+'_pj_bit']))
    self.assertEqual(D(r['routing_'+op+'_percent']),100*D(r['routing_'+op+'_nj'])/energy);self.assertEqual(D(r['nonrouting_'+op+'_nj']),energy-D(r['routing_'+op+'_nj']))
   self.assertEqual(D(r['average_pj_bit']),(D(r['read_nj'])+D(r['write_nj']))/2*1000/16384)
   org=r['organization'];self.assertEqual(math.prod(v for dims in (org['bank'],org['subarray'],org['mat']) for v in dims)//8,r['capacity_mib']*1024**2)
 def test_repeatability_each_case_without_run_averaging(self):
  table,repeat,sf=a.compare(a.load())
  for c in repeat:
   if c['successful']==2:self.assertTrue(c['matching_metrics_organization']);self.assertTrue(c['matching_stdout_except_path'])
  for r in table:self.assertFalse(r['actual_author_raw_available'])
 def test_paper_implied_is_not_author_raw(self):
  table,_,_=a.compare(a.load());by={r['case']:r for r in table}
  self.assertEqual(D(by['A']['paper_implied_average_nj']),D('8.11008'));self.assertEqual(D(by['B']['paper_implied_average_nj']),D('45.54752'));self.assertEqual(D(by['C']['paper_implied_average_nj']),D('39.64928'))
  for r in table:
   if r['reproduced_pj_bit'] is not None:self.assertEqual(D(r['difference_percent']),100*(D(r['reproduced_pj_bit'])/D(r['published_pj_bit'])-1))
 def test_all_sf_raw_operands(self):
  rows=a.load();_,_,sf=a.compare(rows)
  for s in sf:
   if s['status']!='VALID_MODEL_RATIO':self.assertIsNone(s['model_sf']);continue
   x=next(r for r in rows if r['stdout']==s['from_log']);y=next(r for r in rows if r['stdout']==s['to_log']);key=s['operation']+'_nj'
   self.assertEqual(D(s['model_sf']),D(y[key])/D(x[key]));self.assertEqual(D(s['paper_average_reference_sf']),a.PAPER[s['to_case']]/a.PAPER[s['from_case']])
class TemporaryTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(dir=a.R,prefix='temporary_validation_');self.root=Path(self.t.name)/'completion';shutil.copytree(N,self.root,ignore=shutil.ignore_patterns('__pycache__'));self.patch=patch.object(a,'N',self.root);self.patch.start()
 def tearDown(self):self.patch.stop();self.t.cleanup()
 def execute(self):
  with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):return a.main()
 def outputs(self):return {str(p.relative_to(self.root)):p.read_bytes() for p in list((self.root/'results').glob('*'))+[self.root/'reports/LLMET_Table2_SRAM_Reproduction_Final.md']}
 def test_raw_only_regeneration_deterministic(self):
  shutil.rmtree(self.root/'results');(self.root/'results').mkdir();(self.root/'reports/LLMET_Table2_SRAM_Reproduction_Final.md').unlink()
  self.assertEqual(self.execute(),0);out=self.outputs();self.assertEqual(self.execute(),0);self.assertEqual(out,self.outputs())
 def test_hash_corruption_rejected_before_mutation(self):
  self.assertEqual(self.execute(),0);out=self.outputs();p=next((self.root/'cases').glob('*/logs/*/stdout.log'));p.write_text('damaged')
  self.assertEqual(self.execute(),2);self.assertEqual(out,self.outputs())
 def test_failed_case_missing_energy_and_sf(self):
  p=next((self.root/'cases').glob('*/logs/*/metadata.json'));m=json.loads(p.read_text());m.update(status='FAILED',returncode=255);p.write_text(json.dumps(m));self.assertEqual(self.execute(),0)
  rows=json.loads((self.root/'results/all_runs.json').read_text());bad=next(r for r in rows if r['status']=='FAILED');self.assertNotIn('read_nj',bad)
  table,_,sf=a.compare(rows);self.assertEqual(next(r for r in table if r['case']==m['case'])['status'],'Inconclusive');self.assertTrue(any(s['status']=='UNAVAILABLE' for s in sf))
if __name__=='__main__':unittest.main()
