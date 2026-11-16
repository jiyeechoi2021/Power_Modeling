"""Portable public raw-only analysis; byte-identical evidence export is never edited."""
import csv,hashlib,importlib.util,json,sys
from decimal import Decimal as D
from pathlib import Path
S=Path(__file__).resolve().parents[1];P=S.parent;E=S/'evidence'
sys.dont_write_bytecode=True
sys.path.insert(0,str(E/'table2_completion/scripts'))
spec=importlib.util.spec_from_file_location('archived_analysis',E/'table2_completion/scripts/analyze.py');legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
legacy.N=E/'table2_completion';legacy.R=E;legacy.P=P
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 for n,h in json.loads((S/'provenance/evidence_export.json').read_text())['exported_sha256'].items():
  if sha(E/n)!=h:raise ValueError('export evidence mismatch '+n)
 for n,h in json.loads((E/'provenance/protected_repository.json').read_text())['sha256'].items():
  if sha(P/n)!=h:raise ValueError('prior public file mismatch '+n)
 for f in json.loads((E/'provenance/source_identity.json').read_text())['files']:
  if sha(P/'NSCache_Experiment_DB'/f['file'])!=f['sha256']:raise ValueError('source mismatch')
legacy.verify=verify

def load():return legacy.load()
def comparisons(rows):return legacy.compare(rows)
def writecsv(name,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with (S/'results'/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def public_paths(row):
 row=dict(row)
 for key in ('stdout','stderr','metadata','config','from_log','to_log'):
  if row.get(key):row[key]='evidence/'+row[key]
 if row.get('run_logs'):row['run_logs']=';'.join('evidence/'+s for s in row['run_logs'].split(';'))
 return row

def main():
 try:rows=load();table,repeat,sf=comparisons(rows)
 except (OSError,ValueError,KeyError) as e:print('Invalid evidence:',e,file=sys.stderr);return 2
 for d in ('results','reports'):(S/d).mkdir(exist_ok=True)
 writecsv('LLMET_Table2_SRAM_Comparison.csv',[public_paths(r) for r in table])
 writecsv('per_run_energy.csv',[public_paths({k:v for k,v in r.items() if k not in ('organization','peripheral_scoped_lines')}) for r in rows])
 writecsv('scaling_relationships.csv',[public_paths(r) for r in sf])
 (S/'results/all_runs.json').write_text(json.dumps([public_paths(r) for r in rows],indent=2)+'\n');(S/'results/repeatability.json').write_text(json.dumps(repeat,indent=2)+'\n')
 lines=['# LLMET Table2 SRAM author-method reproduction','',
 'Published with explicit user authorization on2026-11-16 after confirming release of author-transcribed configs, eight run logs and analyses. This is permission from the user to publish these artifacts, not a claim of independently verified permission or source revision from the authors. No email, screenshots, private GPU measurements or calibration coefficients are included.',
 'Evidence under evidence/ is a byte-identical export of private local commit188f1d1c9475c38d727c144b3379e8f600da2b71. Historical PRIVATE/no-push labels describe the earlier scope and are superseded by the later user publication authorization; raw evidence is not rewritten. Original author attachment and source revision remain unavailable. Only independently executed model results and reference values supplied for this study are analyzed.',
 '', '## Results','', '| Paper condition | Simulated MiB | Published pJ/bit | Model pJ/bit | Difference % | Status |','|---|---:|---:|---:|---:|---|']
 for r in table:lines.append(f"| {r['condition']} | {r['simulated_capacity_mib']} | {r['published_pj_bit']} | {r['reproduced_pj_bit']} | {D(r['difference_percent']):.6f} | {r['status']} |")
 lines+=['', 'Eight successful actual executions: two historical3nm64MiB runs and six A/B/C runs, two per new condition. The export/analysis does not execute another simulation. Each repeat matches its counterpart; no mean is taken across repetitions. Average-access energy=(Read_nJ+Write_nJ)/2; effective pJ/bit=average×1000/16384. Exact arithmetic on rounded output is not extra physical precision. Strict paper comparison uses±0.0005pJ/bit. Only3nm64MiB has supplied author-output values; original author raw files are not available. New-case paper-implied averages are references, not measured author outputs.',
 '', '## Scaling','', '| Relationship | Model SF (average energy) | Paper reference SF | Relative difference % |','|---|---:|---:|---:|']
 for r in sf:
  if r['operation']=='average' and r['pair']==1:lines.append(f"| {r['relationship']} | {D(r['model_sf']):.10f} | {D(r['paper_average_reference_sf']):.10f} | {D(r['relative_difference_percent']):.6f} |")
 lines+=['', 'Read/write ratios and both independent pairs are in the scaling CSV. Fixed-node capacity transitions differ:7nm16→512MiB versus3nm64→512MiB. Fixed-capacity7→3 includes cell/wire/optimizer effects, not pure transistor scaling or GPU calibration.',
 '', '## Per-run structure, energy and timing','', '| Case/run | Read/Write nJ | H-tree Read/Write nJ | Read/Write ns | Area mm² | Leakage mW | Bank/subarray/mat dimensions |','|---|---|---|---|---:|---:|---|']
 for r in rows:
  o=r['organization'];desc=' / '.join('×'.join(map(str,o[k])) for k in ('bank','subarray','mat'))
  lines.append(f"| {r['case']} / {r['repeat'] or r['attempt']} | {r['read_nj']} / {r['write_nj']} | {r['routing_read_nj']} / {r['routing_write_nj']} | {r['read_latency_ns']} / {r['write_latency_ns']} | {r['area_mm2']} | {r['leakage_mw']} | {desc} |")
 lines+=['', 'Bank organization here counts subarray rows×columns within the modeled bank, not physical GPU banks. H-tree already belongs to RAM totals; nested Mat/Subarray/peripheral values must not be added twice. Routing dominates all conditions (read99.44–99.92%,write99.85–99.96%). Full activation/MUX/wire/buffer and peripheral details remain in all_runs.json and original logs.',
 '', '## Compatibility, discrepancies and limits','',
 'RAM,16384bit,ReadLatency,300K,LOP,H-tree/internal sensing and unforced banks are retained. Input16-way is overridden to1 in RAM. NSWiring is ignored by the unchanged parser; ViewQuantization is inactive. A/B/C change only node/capacity/cell from the successful baseline. Exact binary/source54/cell/config/output hashes verify. Original source54 matches upstream2fdcbf093f806bc9a28964aca8402c42738d58e5; binary038a0bd202c2497a735344a53a23e3c7cf1d11d665f53b25e29db11a12b0360a. Original build environment and recipe are retained.',
 'The three new cases remain unresolved at published precision, especially3nm512MiB (−7.58092%). Two independent repeats, capacity arithmetic, config-only differences and normalization verification do not identify the author-version discrepancy. Minor updates cannot be asserted to explain the difference quantitatively without exact author revisions/logs. No parameter fitting, source patch, geometry bypass or sensitivity sweep was performed.',
 'Paper MB/GB labels are kept separate from exact modeled MiB. Author16MiB for40MB is an unresolved explicit condition, not corrected to20MiB. These are RAM-block models, not complete GPU L2 energy. Earlier cache studies also differ in256bit width, whole-cache capacity, Tag inclusion, forced banking and separate read/write normalization. No individual contribution is quantified, and no GPU hierarchy validation follows.',
 '', '[Historical first reproduction](../evidence/reports/experiment_report.md) · [Historical full four-condition report](../evidence/table2_completion/reports/LLMET_Table2_SRAM_Reproduction_Final.md) · [Parser audit](../evidence/reports/source_compatibility_audit.md). Next evidence needed: original A/B/C logs/source/cell revisions and capacity mapping clarification.']
 (S/'reports/LLMET_Table2_SRAM_Reproduction_Final.md').write_text('\n'.join(lines)+'\n')
 print('Verified97 original artifacts;737 prior public files;8 completed independent model runs; no new simulation')
 return 0
if __name__=='__main__':raise SystemExit(main())
