"""Private RAM parser derived byte-preserving from prior parser, generalized node/capacity only."""
import re,math
from decimal import Decimal as D
def require(ok,msg):
 if not ok:raise ValueError(msg)
def metric(raw,pattern):
 m=re.findall(pattern,raw,re.M);require(len(m)==1,'ambiguous/missing metric '+pattern);return D(m[0])
def parse(raw,node,capacity):
 for text in ('Design Target: Random Access Memory',f'Capacity   : {capacity}MB','Data Width : 16384Bits','Optimized for: Read Latency','Memory Cell: SRAM',f'Using cell file: config/New_Configs/SRAM_cell_{node}nm.cell','Finished!','Associativity setting is ignored for non-cache designs'):require(text in raw,'missing output evidence '+text)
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
 bits=math.prod(v for dims in org.values() for v in dims);require(bits==capacity*1024**2*8,'selected geometry capacity mismatch');org['selected_bytes']=bits//8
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
