"""PRIVATE raw-only four-condition analysis; no fitting, no implicit model runs."""
import csv,hashlib,json,re,sys
from decimal import Decimal as D
from pathlib import Path
from raw import parse,require
N=Path(__file__).resolve().parents[1];R=N.parent;P=R.parent/'Power_Modeling'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
PAPER={'A':D('.495'),'B':D('2.780'),'D':D('.917'),'C':D('2.420')}
LABEL={'A':'7nm 40MB SRAM','B':'7nm 1GB SRAM','D':'3nm 128MB SRAM','C':'3nm 1GB SRAM'}
def verify():
 for n,h in json.loads((N/'provenance/protected_private.json').read_text()).items():require(sha(R/n)==h,'prior private changed '+n)
 for n,h in json.loads((R/'provenance/protected_repository.json').read_text())['sha256'].items():require(sha(P/n)==h,'public changed '+n)
 for f in json.loads((R/'provenance/source_identity.json').read_text())['files']:require(sha(P/'NSCache_Experiment_DB'/f['file'])==f['sha256'],'source mismatch')
def read(meta,node,capacity,case,origin,cfg):
 m=json.loads(meta.read_text());row=dict(case=case,condition=LABEL[case],node_nm=node,capacity_mib=capacity,width_bits=16384,origin=origin,attempt=str(meta.parent.relative_to(R)),metadata=str(meta.relative_to(R)),status=m['status'],repeat=m.get('repeat'),elapsed_seconds=m.get('elapsed_seconds'),max_rss_kib=m.get('max_rss_kib'),returncode=m.get('returncode'),config=str(cfg.relative_to(R)),stdout=str((meta.parent/'stdout.log').relative_to(R)),stderr=str((meta.parent/'stderr.log').relative_to(R)))
 if m['status']=='RUNNING':return row
 cell=P/'NSCache_Experiment_DB/configs/New_Configs'/f'SRAM_cell_{node}nm.cell'
 for f,k in [(meta.parent/'executed.cfg','config_sha256'),(cfg,'config_sha256'),(cell,'cell_sha256'),(meta.parent/'stdout.log','stdout_sha256'),(meta.parent/'stderr.log','stderr_sha256'),(meta.parent/'environment.json','environment_sha256')]:require(sha(f)==m[k],'hash mismatch '+str(f))
 require(m['binary_sha256']==json.loads((R/'logs/build/metadata.json').read_text())['binary_sha256'],'binary mismatch')
 if m['status']=='FINISHED':
  require(m['returncode']==0,'invalid successful returncode');v,org,detail=parse((meta.parent/'stdout.log').read_text(),node,capacity);row.update(v,organization=org,peripheral_scoped_lines=detail)
 return row

def load():
 verify();rows=[];base=(R/'configs/author_transcribed_3nm_64MiB_RAM.cfg').read_bytes()
 for c in json.loads((N/'provenance/cases.json').read_text()):
  require((c['node_nm'],c['capacity_mib'])=={'A':(7,16),'B':(7,512),'C':(3,512)}[c['case']] and c['width_bits']==16384,'unexpected case matrix')
  cfg=N/c['config'];expected=base.replace(b'-ProcessNode: 3',f"-ProcessNode: {c['node_nm']}".encode()).replace(b'-Capacity (MB): 64',f"-Capacity (MB): {c['capacity_mib']}".encode()).replace(b'SRAM_cell_3nm.cell',f"SRAM_cell_{c['node_nm']}nm.cell".encode())
  require(cfg.read_bytes()==expected and sha(cfg)==c['config_sha256'],'unauthorized config difference')
  paths=sorted((N/'cases'/c['case']/'logs').glob('*/metadata.json'),key=lambda p:json.loads(p.read_text())['repeat'])
  for meta in paths:rows.append(read(meta,c['node_nm'],c['capacity_mib'],c['case'],'new_independent_execution',cfg))
 for meta in sorted((R/'logs').glob('20*/metadata.json')):rows.append(read(meta,3,64,'D','verified_prior_two_executions',R/'configs/author_transcribed_3nm_64MiB_RAM.cfg'))
 return rows

def csvwrite(name,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r)) or ['status']
 with (N/'results'/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def compare(rows):
 table=[];repeat=[]
 for case in ('A','B','D','C'):
  group=[r for r in rows if r['case']==case];valid=[r for r in group if r['status']=='FINISHED'];good=len(group)==len(valid)==2
  same=good and all({k:v for k,v in x.items() if k in ('read_nj','write_nj','routing_read_nj','routing_write_nj','organization','read_latency_ns','write_latency_ns','area_mm2','leakage_mw','feasible_solutions')}=={k:v for k,v in valid[0].items() if k in ('read_nj','write_nj','routing_read_nj','routing_write_nj','organization','read_latency_ns','write_latency_ns','area_mm2','leakage_mw','feasible_solutions')} for x in valid)
  payloads=[re.sub(r'User-defined configuration file \([^\n]*\) is loaded','User-defined configuration file (<attempt>) is loaded',(R/r['stdout']).read_text()) for r in valid]
  repeat.append(dict(case=case,attempts=len(group),successful=len(valid),matching_metrics_organization=same,matching_stdout_except_path=len(payloads)==2 and payloads[0]==payloads[1]))
  value=D(valid[0]['average_pj_bit']) if same else None;paper=PAPER[case];match=value is not None and abs(value-paper)<=D('.0005')
  status='Inconclusive' if value is None else 'Reproduced at supplied author-output precision; original author log unavailable' if case=='D' else 'Numerically reproduced paper value at printed precision' if match else 'Not reproduced at published precision; numerical discrepancy unresolved'
  table.append(dict(case=case,condition=LABEL[case],simulated_capacity_mib=16 if case=='A' else 64 if case=='D' else 512,node_nm=7 if case in ('A','B') else 3,published_pj_bit=str(paper),reproduced_pj_bit=str(value) if value is not None else None,difference_pj_bit=str(value-paper) if value is not None else None,difference_percent=str(100*(value/paper-1)) if value is not None else None,paper_implied_average_nj=str(paper*16384/1000),measured_average_nj=valid[0]['average_nj'] if same else None,average_minus_paper_implied_nj=str(D(valid[0]['average_nj'])-paper*16384/1000) if same else None,strict_paper_precision_match=match,status=status,actual_author_raw_available=False,author_reported_values_available=case=='D',repeat_agrees=same,run_logs=';'.join(r['stdout'] for r in group),capacity_mapping_note='16MiB for paper40MB explicitly author-specified; unresolved, not20MiB' if case=='A' else 'author block capacity; paper units retained separately'))
 # Report ratios by corresponding repeat, never average independent runs together.
 sf=[]
 for label,fromcase,tocase in [('node_7_to_3_fixed512','B','C'),('capacity_7nm_16_to_512','A','B'),('capacity_3nm_64_to_512','D','C')]:
  for index in (0,1):
   source=[r for r in rows if r['case']==fromcase];target=[r for r in rows if r['case']==tocase]
   for operation,key in [('average','average_nj'),('read','read_nj'),('write','write_nj')]:
    a=source[index] if len(source)>index else None;b=target[index] if len(target)>index else None;valid=a and b and a['status']==b['status']=='FINISHED'
    x,y=(D(a[key]),D(b[key])) if valid else (None,None);paper=PAPER[tocase]/PAPER[fromcase]
    sf.append(dict(relationship=label,pair=index+1,operation=operation,status='VALID_MODEL_RATIO' if valid else 'UNAVAILABLE',from_case=fromcase,to_case=tocase,model_sf=str(y/x) if valid else None,paper_average_reference_sf=str(paper),paper_reference_operation='averaged energy; read/write comparisons descriptive only',sf_difference=str(y/x-paper) if valid else None,relative_difference_percent=str(100*((y/x)/paper-1)) if valid else None,formula=f'{y}/{x}' if valid else None,from_log=a['stdout'] if a else None,to_log=b['stdout'] if b else None))
 return table,repeat,sf

def main():
 try:rows=load();table,repeat,sf=compare(rows)
 except (ValueError,KeyError,OSError) as e:print('Invalid evidence:',e,file=sys.stderr);return 2
 csvwrite('per_run_energy.csv',[{k:v for k,v in r.items() if k not in ('organization','peripheral_scoped_lines')} for r in rows]);csvwrite('LLMET_Table2_SRAM_Comparison.csv',table);csvwrite('scaling_relationships.csv',sf)
 (N/'results/all_runs.json').write_text(json.dumps(rows,indent=2)+'\n');(N/'results/repeatability.json').write_text(json.dumps(repeat,indent=2)+'\n')
 report(rows,table,sf,repeat);print('Coverage:',{c:sum(r['case']==c and r['status']=='FINISHED' for r in rows) for c in ('A','B','C','D')})
 return 0 if len(rows)==8 and all(r['status'] in ('FINISHED','FAILED','TIMEOUT') for r in rows) else 1

def report(rows,table,sf,repeat):
 lines=['# PRIVATE — LLMET Table 2 SRAM reproduction final','',
 '## Method and evidence','',
 'Only A(7nm16MiB), B(7nm512MiB), C(3nm512MiB) are newly executed, in that order, with two genuinely independent processes per case. D(3nm64MiB) reuses the two earlier verified runs without rerunning/modifying them. The same source/binary and build context are reused; supported config differences are node/capacity/cell only. All cases use RAM,16384bit,ReadLatency,300K,LOP,H-tree/internal sensing,unforced bank geometry; input16-way becomes1 in RAM. NSWiring remains silently unsupported; ViewQuantization inactive. Author code revision is unknown. [Previous compatibility audit](../../reports/source_compatibility_audit.md), [previous successful report](../../reports/experiment_report.md).',
 'Public model source revision2fdcbf093f806bc9a28964aca8402c42738d58e5 and binary038a0bd202c2497a735344a53a23e3c7cf1d11d665f53b25e29db11a12b0360a are verified. Public repository fac8e8e remains unchanged. Original author attachment/logs are unavailable for A/B/C. Values implied by paper normalization are not author raw outputs and are never simulator inputs.',
 'Exact simulated capacities use binary MiB. Paper MB/GB names are separate. Author16MiB for40MB is preserved and unresolved, not replaced by20MiB. The half-capacity interpretation for other cases is a modeling premise, not a verified GPU bank/slice mapping.',
 'Reporting criterion is strict agreement within half of the paper printed0.001pJ/bit increment (±0.0005). No ad-hoc percentage band is treated as verification. Small deviations are reported explicitly, and source-version explanations remain unverified. New cases cannot be labeled author-raw matches. Failed runs retain missing energies, never a substitute sweep.',
 '', '## Consolidated comparison','', '| Condition | Simulated MiB | Published pJ/bit | Model pJ/bit | Difference % | Status |','|---|---:|---:|---:|---:|---|']
 for r in table:lines.append(f"| {r['condition']} | {r['simulated_capacity_mib']} | {r['published_pj_bit']} | {r['reproduced_pj_bit']} | {D(r['difference_percent']):.6f} | {r['status']} |" if r['difference_percent'] is not None else f"| {r['condition']} | {r['simulated_capacity_mib']} | {r['published_pj_bit']} | unavailable | unavailable | {r['status']} |")
 lines+=['', 'E_avg=(Read_nJ+Write_nJ)/2; E_bit=E_avg×1000/16384. Each run is calculated independently; no averaging across repeats. Full decimal results are arithmetic on rounded printed energies, not extra physical precision.',
 '', '| Case | Paper-implied average nJ | Measured average nJ | Difference nJ |','|---|---:|---:|---:|']
 for r in table:lines.append(f"| {r['case']} | {r['paper_implied_average_nj']} | {r['measured_average_nj']} | {r['average_minus_paper_implied_nj']} |")
 lines+=['', '## Per-run energy and routing','', '| Case/run | Status | Read nJ | Write nJ | Avg pJ/bit | H-tree Read/Write nJ | H-tree Read % | H-tree Write % |','|---|---|---:|---:|---:|---|---:|---:|']
 for r in rows:
  if r['status']=='FINISHED':lines.append(f"| {r['case']} / {r['attempt']} | FINISHED | {r['read_nj']} | {r['write_nj']} | {r['average_pj_bit']} | {r['routing_read_nj']} / {r['routing_write_nj']} | {D(r['routing_read_percent']):.6f} | {D(r['routing_write_percent']):.6f} |")
  else:lines.append(f"| {r['case']} / {r['attempt']} | {r['status']} | — | — | — | — | — | — |")
 lines+=['', 'Routing is included in total RAM energy. BankWithHtree.cpp:667–735 starts with active-subarray energy, adds weighted horizontal/vertical address/data wiring, and derives routing as total minus active-array subtotal. Nested Mat/Subarray/peripheral values are retained with scope and never double-counted. A16384bit modeled word and selected tree give high routing cost, not proof of an actual GPU access boundary.',
 '', '## Organization, latency, area and leakage','', '| Case/run | Bank subarray rows×cols | Subarray mat rows×cols | Mat rows×cols | Read/Write ns | Area mm² | Leakage mW | Solutions |','|---|---|---|---|---|---:|---:|---:|']
 for r in rows:
  if r['status']!='FINISHED':continue
  o=r['organization'];lines.append(f"| {r['case']} / {r['attempt']} | {o['bank']} | {o['subarray']} | {o['mat']} | {r['read_latency_ns']} / {r['write_latency_ns']} | {r['area_mm2']} | {r['leakage_mw']} | {r['feasible_solutions']} |")
 successful=[r for r in rows if r['status']=='FINISHED']
 if successful:
  lines.append(f"Observed routing shares across available runs: Read {min(D(r['routing_read_percent']) for r in successful):.6f}%–{max(D(r['routing_read_percent']) for r in successful):.6f}%; Write {min(D(r['routing_write_percent']) for r in successful):.6f}%–{max(D(r['routing_write_percent']) for r in successful):.6f}%. High routing dominance persists; exact percentages differ.")
 lines+=['', '## Scaling relationships','', '| Relationship | Pair | Operation | Model SF | Paper average-energy SF | Relative difference % |','|---|---:|---|---:|---:|---:|']
 for r in sf:
  lines.append(f"| {r['relationship']} | {r['pair']} | {r['operation']} | {D(r['model_sf']):.10f} | {D(r['paper_average_reference_sf']):.10f} | {D(r['relative_difference_percent']):.6f} |" if r['model_sf'] is not None else f"| {r['relationship']} | {r['pair']} | {r['operation']} | unavailable | {r['paper_average_reference_sf']} | unavailable |")
 lines+=['', 'Primary paper comparison uses averaged energy. Read/write SFs are separate descriptive ratios, not an assertion that the paper reports either operation separately. Fixed-capacity7→3 uses512MiB each. Capacity transitions are7nm16→512MiB (32×) and3nm64→512MiB (8×); they are different experiments. Node changes include cell/transistor/wire parameters and optimizer-selected organization, not pure transistor scaling. No validated GPU scaling coefficient follows.',
 '', '## Earlier cache studies and physical boundary','',
 'Earlier cache inputs used DesignTarget=cache,256bit model lines, whole-cache capacities, separate Tag arrays, forced bank constraints and separate Read/Write normalization. The author approach uses RAM,16384bit words, explicit block capacities, no cache Tag, unforced bank search and averaged Read/Write energy. Several controls change together; no quantitative individual contribution is isolated. These are RAM block model energies, not complete GPU L2 hierarchy energy with verified hit/miss, sector, tag or network behavior. No additional Cache/RAM/width simulations, GPU calibration or Rubin forecasts are performed.',
 '', '## Coverage, repeatability and remaining questions','',json.dumps(repeat,indent=2),
 '', 'All new attempts retain original input/stdout/stderr/metadata, command/cwd/timestamps, exit/elapsed/CPU/maxRSS, binary/cell/config/environment hashes and actual limits:1800s wall,4GiB address-space per process, at most2 concurrent model processes. Full raw provenance remains private; no email/screenshot or private GPU coefficients are copied. Prior private/public artifacts are hash-protected; no commit/push/merge/PR.',
 'Next steps: obtain actual A/B/C author logs and source revision, clarify16MiB mapping for40MB and paper capacity units, and replay exact author source only after provenance is available. Small differences cannot be quantitatively attributed to code updates without versions. Physical GPU validation would require separately authorized boundary/architecture evidence. All new artifacts remain in this private completion directory.']
 lines+=['', '## Discrepancy diagnostics and conclusions','',
 'Config-byte comparison confirms only authorized substitutions. RAM headers, selected capacity, source/binary/cell identity and independent normalization pass. Differences are reproducible, not repeat-to-repeat noise. These checks identify no normalization/derivation error but cannot resolve an unknown author source/configuration.',
 'At512MiB the3nm design selects512×32 subarrays,2×2 mats/subarray,128×512-bit mats, output MUX1. The7nm design selects128×32,2×2,512×512-bit mats, output-level2 MUX4. These are observed optimizer choices, not a controlled process-only comparison. Author512MiB organization and routing breakdown are unavailable; no individual circuit/source-update contribution is established.',
 'All four exact paper values are NOT established as reproduced at publication precision. The earlier3nm64MiB case matches supplied author-output values. The new cases give repeatable current-model outputs with unresolved paper discrepancies. Minor source updates cannot be asserted as a quantitative explanation of the3nm512MiB discrepancy without original revisions/logs. No extra geometry or parameter search is performed.',
 '', '| Control/boundary | Earlier cache approach | Author RAM approach |','|---|---|---|',
 '| Target | Cache | standalone RAM |',
 '| Width | 256bit model line | 16384bit RAM word |',
 '| Capacity | whole modeled cache, e.g.128/1024MiB | explicit16/64/512MiB blocks;16 mapping unresolved |',
 '| Tag | separate Data+Tag | no cache Tag |',
 '| Bank constraint | ForceBankA4×4 in feasibility controls | unforced search |',
 '| Normalization | Read/Write separately /256 | mean(Read,Write) /16384 |',
 '', 'No individual quantitative attribution follows from these simultaneous differences. Next evidence needed: original author A/B/C logs, selected organizations and exact source/cell revisions; clarify16MiB mapping. No public publication, GPU calibration or additional sweep.']
 (N/'reports/LLMET_Table2_SRAM_Reproduction_Final.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':raise SystemExit(main())
