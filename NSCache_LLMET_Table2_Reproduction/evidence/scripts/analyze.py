"""PRIVATE raw-only standalone RAM analysis; never cache energy extraction."""
import csv,hashlib,json,math,re,sys
from decimal import Decimal as D
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R.parent/'Power_Modeling'
REF={'read_nj':D('14.965'),'write_nj':D('14.949'),'routing_read_nj':D('14.936'),'routing_write_nj':D('14.936')}
REF['average_nj']=(REF['read_nj']+REF['write_nj'])/2
REF['average_pj_bit']=REF['average_nj']*1000/16384
REF['read_pj_bit']=REF['read_nj']*1000/16384
REF['write_pj_bit']=REF['write_nj']*1000/16384
PAPER=D('.917')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def metric(raw,pattern):
 m=re.findall(pattern,raw,re.M);require(len(m)==1,'ambiguous/missing metric '+pattern);return D(m[0])
def parse(raw):
 for text in ('Design Target: Random Access Memory','Capacity   : 64MB','Data Width : 16384Bits','Optimized for: Read Latency','Memory Cell: SRAM','Using cell file: config/New_Configs/SRAM_cell_3nm.cell','Finished!','Associativity setting is ignored for non-cache designs'):require(text in raw,'missing output evidence '+text)
 require('Cache Hit Dynamic Energy' not in raw and 'CACHE TAG' not in raw,'unexpected cache output')
 result={}
 for op in ('read','write'):
  title=op.title();result[op+'_nj']=metric(raw,r'^\s*-\s*'+title+r' Dynamic Energy\s*=\s*([\d.]+)nJ\s*$')
  result[op+'_latency_ns']=metric(raw,r'^\s*-\s*'+title+r' Latency\s*=\s*([\d.]+)ns\s*$')
 tree=re.findall(r'H-Tree Dynamic Energy\s*=\s*([\d.]+)nJ',raw);require(len(tree)==2,'expected read/write routing')
 result.update(routing_read_nj=D(tree[0]),routing_write_nj=D(tree[1]),area_mm2=metric(raw,r'Total Area\s*=.*=\s*([\d.]+)mm\^2'),leakage_mw=metric(raw,r'^\s*- Leakage Power\s*=\s*([\d.]+)mW'),feasible_solutions=metric(raw,r'^numSolutions\s*=\s*(\d+)'),explored_designs=metric(raw,r'^numSolutions\s*=\s*\d+ / numDesigns\s*=\s*(\d+)'))
 result['average_nj']=(result['read_nj']+result['write_nj'])/2
 for op in ('read','write','average'):result[op+'_pj_bit']=result[op+'_nj']*1000/16384
 for op in ('read','write'):
  result['routing_'+op+'_percent']=100*result['routing_'+op+'_nj']/result[op+'_nj'];result['nonrouting_'+op+'_nj']=result[op+'_nj']-result['routing_'+op+'_nj']
 org={}
 for key,pattern in [('bank',r'Bank Organization:\s*(\d+) x (\d+)'),('subarray',r'SubArray Organization:\s*(\d+) x (\d+)'),('mat',r'Mat Size\s*:\s*(\d+) Rows x (\d+) Columns')]:
  m=re.findall(pattern,raw);require(len(m)==1,'organization not unique');org[key]=list(map(int,m[0]))
 bits=math.prod(v for dims in org.values() for v in dims);require(bits==64*1024**2*8,'selected geometry not 64MiB');org['selected_bytes']=bits//8
 cfg=raw.split('CONFIGURATION',1)[1].split('RESULT',1)[0];org['raw_configuration']=cfg.strip()
 activations=re.findall(r'Activation\s*:\s*(\d+) / (\d+)',cfg);require(len(activations)==4,'missing activation detail');org['activations']=[list(map(int,x)) for x in activations]
 sa=re.findall(r'SubArray Dynamic Energy\s*=\s*([\d.]+)pJ per subarray',raw);require(len(sa)==2,'missing subarray energy')
 active_subarrays=org['activations'][0][0]*org['activations'][1][0];org['active_subarrays']=active_subarrays
 for op,value in zip(('read','write'),sa):
  subtotal=D(value)*active_subarrays
  result[op+'_active_subarray_estimate_pj']=subtotal
  result[op+'_bank_minus_tree_minus_active_subarray_pj']=result[op+'_nj']*1000-result['routing_'+op+'_nj']*1000-subtotal
  require(abs(result[op+'_bank_minus_tree_minus_active_subarray_pj'])<=D(1)+D('.0005')*active_subarrays,'hierarchy not consistent at printed precision')
 # Preserve scoped peripheral lines; no additive aggregation across hierarchy.
 peripheral=[line.strip() for line in raw.splitlines() if any(t in line for t in ('Dynamic Energy','Latency','Leakage Power',' Area'))]
 return {k:str(v) for k,v in result.items()},org,peripheral

def load():
 history=json.loads((R/'provenance/protected_repository.json').read_text())
 for n,h in history['sha256'].items():require(sha(P/n)==h,'public repository changed '+n)
 source=json.loads((R/'provenance/source_identity.json').read_text())
 for f in source['files']:require(sha(P/'NSCache_Experiment_DB'/f['file'])==f['sha256'],'source changed')
 cell=P/'NSCache_Experiment_DB/configs/New_Configs/SRAM_cell_3nm.cell';cfg=R/'configs/author_transcribed_3nm_64MiB_RAM.cfg';binary_digest=json.loads((R/'logs/build/metadata.json').read_text())['binary_sha256']
 rows=[]
 for p in sorted((R/'logs').glob('20*/metadata.json')):
  m=json.loads(p.read_text());row=dict(attempt=p.parent.name,status=m['status'],metadata=str(p.relative_to(R)))
  if m['status']=='RUNNING':rows.append(row);continue
  for path,key in [(p.parent/'executed.cfg','config_sha256'),(cell,'cell_sha256'),(p.parent/'stdout.log','stdout_sha256'),(p.parent/'stderr.log','stderr_sha256'),(p.parent/'environment.json','environment_sha256')]:require(sha(path)==m[key],'hash mismatch '+str(path))
  require(sha(cfg)==m['config_sha256'] and m['binary_sha256']==binary_digest,'executed identity mismatch')
  if m['status']=='FINISHED':
   require(m['returncode']==0,'nonzero successful exit');values,org,peripheral=parse((p.parent/'stdout.log').read_text());row.update(values,organization=org,peripheral_scoped_lines=peripheral)
  row.update(elapsed_seconds=m.get('elapsed_seconds'),max_rss_kib=m.get('max_rss_kib'),returncode=m.get('returncode'),stdout=str((p.parent/'stdout.log').relative_to(R)),stderr=str((p.parent/'stderr.log').relative_to(R)),config_sha256=m['config_sha256'],cell_sha256=m['cell_sha256'],binary_sha256=m['binary_sha256']);rows.append(row)
 return rows

def write_csv(path,rows):
 keys=list(dict.fromkeys(k for r in rows for k in r)) or ['status']
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 try:rows=load()
 except (ValueError,KeyError,OSError) as e:print('Invalid evidence:',e,file=sys.stderr);return 2
 comps=[]
 for r in rows:
  if r['status']!='FINISHED':continue
  for key,ref in REF.items():
   value=D(r[key]);comps.append(dict(attempt=r['attempt'],reference_class='author screenshot values transcribed in task',metric=key,reference=str(ref),measured=str(value),difference=str(value-ref),absolute_difference=str(abs(value-ref)),relative_difference_percent=str(100*(value/ref-1)),stdout=r['stdout']))
  value=D(r['average_pj_bit']);comps.append(dict(attempt=r['attempt'],reference_class='published LLMET Table 2; separately compared',metric='average_pj_bit',reference=str(PAPER),measured=str(value),difference=str(value-PAPER),absolute_difference=str(abs(value-PAPER)),relative_difference_percent=str(100*(value/PAPER-1)),stdout=r['stdout']))
 (R/'results/ram_runs.json').write_text(json.dumps(rows,indent=2)+'\n');write_csv(R/'results/energy_and_normalization.csv',[{k:v for k,v in r.items() if k not in ('organization','peripheral_scoped_lines')} for r in rows]);write_csv(R/'results/reference_comparison.csv',comps)
 finished=[r for r in rows if r['status']=='FINISHED'];repeat=dict(actual_attempts=len(rows),successful_runs=len(finished),identical_metrics_and_organization=None,stdout_payload_equal_except_executed_config_path=None)
 if len(finished)==2:
  ignore={'attempt','metadata','elapsed_seconds','max_rss_kib','stdout','stderr'}
  repeat['identical_metrics_and_organization']={k:v for k,v in finished[0].items() if k not in ignore}=={k:v for k,v in finished[1].items() if k not in ignore}
  payloads=[re.sub(r'User-defined configuration file \([^\n]*\) is loaded','User-defined configuration file (<attempt path>) is loaded',(R/r['stdout']).read_text()) for r in finished]
  repeat['stdout_payload_equal_except_executed_config_path']=payloads[0]==payloads[1]
 (R/'results/repeatability.json').write_text(json.dumps(repeat,indent=2)+'\n')
 report(rows,repeat);print('Private RAM attempts:',len(rows),'completed:',len(finished));return 0 if len(rows)==2 and len(finished)==2 else 1

def report(rows,repeat):
 lines=['# PRIVATE — Author-reference RAM reproduction','',
 '## Method and provenance','',
 'User-transcribed non-public author configuration; original attachment and author code revision unavailable. Only 3nm/64MiB RAM, 16384bit, ReadLatency is executed. Identical independent repeat is the same condition, not a sweep. No public files/branches change; no commit, push or PR. Current source upstream 2fdcbf093f806bc9a28964aca8402c42738d58e5; repository fac8e8e5a4002e27b5675de0934ce70691402406; source 54-file hash and previous binary identity verified. Full provenance/options audit/build logs are private. [Compatibility audit](source_compatibility_audit.md).',
 'RAM is standalone with no tag search; input associativity16 is overridden to1. NSWiring is silently unrecognized, retained as transcribed, not patched. ForceBankA/ViewQuantization are inactive. Parser probe verifies node3, capacity67108864, width16384 and all supported input settings. Stdout explicitly confirms RAM/capacity/width/objective/cell file; node itself is verified by parser/initialization source, not an invented stdout field.',
 '', '## Actual execution and normalized results','',
 '| Attempt | Status | Read nJ | Write nJ | H-tree read nJ | H-tree write nJ | Average nJ | Read pJ/bit | Write pJ/bit | Average pJ/bit |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for r in rows:lines.append('| '+r['attempt']+' | '+r['status']+' | '+' | '.join(str(r.get(k,'—')) for k in ('read_nj','write_nj','routing_read_nj','routing_write_nj','average_nj','read_pj_bit','write_pj_bit','average_pj_bit'))+' |')
 lines+=['', 'E_read_bit=E_read_nJ×1000/16384; E_write_bit=E_write_nJ×1000/16384; E_average_bit=((E_read+E_write)/2)×1000/16384. Author reference calculation gives **0.91290283203125 pJ/bit** from 14.965/14.949nJ. Denominator is exactly configured WordWidth; no fitting. Printed total energies have 0.001nJ resolution, so normalized trailing digits are exact arithmetic on rounded inputs, not extra measurement precision.',
 '', '## Separate reference comparisons','', '| Reference class | Metric | Reference | Reproduced | Difference | Relative difference % |','|---|---|---:|---:|---:|---:|']
 for r in rows:
  if r['status']!='FINISHED':continue
  for key,ref in REF.items():
   v=D(r[key]);lines.append(f"| Author / {r['attempt']} | {key} | {ref} | {v} | {v-ref} | {100*(v/ref-1):.8f} |")
  v=D(r['average_pj_bit']);lines.append(f"| Paper / {r['attempt']} | average_pj_bit | {PAPER} | {v} | {v-PAPER} | {100*(v/PAPER-1):.8f} |")
 lines+=['', 'Agreement is at the supplied screenshot values and their printed precision. It does not establish identical author source/binary or reproduce the exact paper value 0.917. The author explanation of minor code updates is correspondence provenance, not independently verified revision history.',
 '', '## Routing, geometry and physical limits','']
 for r in rows:
  if r['status']!='FINISHED':continue
  org=r['organization'];lines.append(f"- {r['attempt']}: bank organization {org['bank']} (subarray rows×columns in one modeled bank), subarray organization {org['subarray']} (mat rows×columns), mat {org['mat']} bits; {org['selected_bytes']} selected bytes; {org['active_subarrays']} active subarrays. Read/write latency {r['read_latency_ns']}/{r['write_latency_ns']}ns; area {r['area_mm2']}mm²; leakage {r['leakage_mw']}mW; {r['feasible_solutions']} feasible / {r['explored_designs']} explored. Routing read {D(r['routing_read_percent']):.6f}%, write {D(r['routing_write_percent']):.6f}%; residual read/write {r['nonrouting_read_nj']}/{r['nonrouting_write_nj']}nJ.")
 lines+=['', 'Routing is already included; do not add H-tree to RAM total again. Bank=tree + active_subarray_count×per-subarray energy closes at printed rounding tolerance. Per-mat/decoder/MUX/senseamp/precharge energy is preserved with raw scope, never added across overlapping levels. Tree source sums wire energies weighted by address/data bits and active horizontal/vertical wires; 16384bit access and the selected tree organization support routing dominance. No controlled test isolates the quantitative share caused by width versus capacity/banking/mode. The two-block floorplan premise is author modeling methodology, not a verified physical 3nm cache or A100 slice/bank mapping. Reproducing this generic RAM result is not GPU hierarchy validation.',
 '', '## Compared with previous 3nm/128MiB Cache','',
 '| Property | Prior Cache ReadLatency | Author-reference RAM ReadLatency |','|---|---|---|',
 '| DesignTarget / capacity | cache / 128MiB | RAM / 64MiB (one modeled block) |',
 '| WordWidth | 256bit (32B model line) | 16384bit (2048B RAM word) |',
 '| Tag | separate Data+Tag, Cache Hit/Write summary | no cache tag array |',
 '| Associativity | 16-way | input16 overridden to1 |',
 '| Bank constraint | ForceBankA=4×4 | unforced; selected256×64 subarrays |',
 '| Objective | ReadLatency | ReadLatency |',
 '| Energy selection | Read Cache Hit / Cache Write separately | RAM Read/Write totals, averaged |',
 '| Normalization | separate E_read/256 and E_write/256 | ((E_read+E_write)/2)×1000/16384 for nJ |',
 '| Prior summary values | 369/246pJ; 1.44140625/0.9609375pJ/bit | see raw-derived table above |',
 '', 'Prior cache provenance: ../Power_Modeling/NSCache_3nm_128MiB_Feasibility (relative to private directory); its unchanged config/raw logs and hashes are in the protected repository snapshot. Both share 3nm cell, 300K and ReadLatency, but multiple conditions differ simultaneously. No individual numerical contribution is assigned; no sensitivity sweep is run.',
 '', '## Repeatability and conclusions','',json.dumps(repeat,indent=2),
 '', 'Two independent attempts retain separate exact configs, raw stdout/stderr, exit/time/RSS/CPU and environment/source/cell/binary hashes. Raw stdout differs in its executed-config path; it is not edited. Path-normalized payload equality is a separate explicit check. Original author attachment/version still needed for full source-level reproduction. Preserve this study private; seek explicit publication permission before sharing any reconstruction or derivative. No other Table 2 cases are executed. Any future 7nm40MB=16MB condition must be confirmed as stated rather than changed to20MB. No private GPU data or coefficients are inputs.']
 (R/'reports/experiment_report.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':raise SystemExit(main())
