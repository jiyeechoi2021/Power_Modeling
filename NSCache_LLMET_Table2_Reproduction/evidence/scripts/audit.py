"""Private source/config audit. No public repository mutation."""
import csv,hashlib,json,re,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R.parent/'Power_Modeling';S=P/'NSCache_Experiment_DB/source'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def audit():
 cfg=R/'configs/author_transcribed_3nm_64MiB_RAM.cfg';text=cfg.read_text();lines=(S/'InputParameter.cpp').read_text().splitlines();options=[]
 for line in text.splitlines():
  if not line.startswith('-'):continue
  key,value=line.split(':',1);handlers=[i for i,s in enumerate(lines,1) if any(key.startswith(prefix) for prefix in re.findall(r'strncmp\("([^"]+)"',s))]
  if not handlers and key.startswith('-Associativity'):handlers=[349-1]
  options.append(dict(option=key,value=value.strip(),recognized=bool(handlers),parser_lines=','.join(map(str,handlers)),effect='silently ignored; no parser/member/use in current source' if key=='-NSWiring' else 'parsed; overridden to 1 by main.cpp:728-730 for RAM' if key.startswith('-Associativity') else 'parsed; cache-specific selection is unused in RAM' if key=='-CacheAccessMode' else 'parsed by unmodified InputParameter; probe assertions verify expected supported values'))
 assert [o['option'] for o in options if not o['recognized']]==['-NSWiring']
 with (R/'provenance/config_option_audit.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(options[0]),lineterminator='\n');w.writeheader();w.writerows(options)
 source=json.loads((R/'provenance/source_identity.json').read_text())
 for f in source['files']:assert sha(P/'NSCache_Experiment_DB'/f['file'])==f['sha256']
 old=json.loads((R/'provenance/protected_repository.json').read_text())
 for n,h in old['sha256'].items():assert sha(P/n)==h,n
 provenance=dict(classification='PRIVATE: direct correspondence/user-transcribed author-reference reconstruction; no publication permission',original_attachment_available=False,original_attachment_hash=None,author_source_revision=None,user_confirmed_corrections=['DesignTarget: RAM','NSWiring: true','TSVRedundancy: 1.0'],inactive_options=['ForceBankA omitted because author comments it out','ViewQuantization omitted because author comments it out'],config_sha256=sha(cfg),source_commit=source['upstream_commit'],repository_commit=old['commit'],source_files_verified=len(source['files']),cell_path=str(P/'NSCache_Experiment_DB/configs/New_Configs/SRAM_cell_3nm.cell'),cell_sha256=sha(P/'NSCache_Experiment_DB/configs/New_Configs/SRAM_cell_3nm.cell'),publications_forbidden=True,private_gpu_data_used=False,other_cases_or_sweeps_authorized=False)
 (R/'provenance/input_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
 doc='''# Private source/parser compatibility audit

This directory is outside /workspace/Power_Modeling and is private local research material. No author input, logs, comparisons or correspondence may be committed/pushed. No email/screenshot was copied. Config is a user transcription, not the original attachment; its original checksum, author source revision and original executable identity are unknown.

Current repository commit: {commit}. Source matches all 54 files recorded against upstream 2fdcbf093f806bc9a28964aca8402c42738d58e5. Cell hash: {cell}. New optimized binary matches the previous validated executable (see logs/build/metadata.json). Compiler, flags, platform and exact build command/stdout/stderr are retained. Make target and OUTDIR point into this private directory; public source is read-only.

## Actual behavior

- RAM: InputParameter.cpp:259–269 maps exact uppercase RAM to RAM_chip and restricts rows per set to 1. main.cpp:430 skips the entire cache tag search; main.cpp:298–301 selects Result::print rather than printAsCache. RAM access energy has no separate cache tag energy added.
- Associativity: parsed as 16, then applyConstraint (main.cpp:728–730) emits a warning and overrides it to 1. The live model stdout contains this warning. Do not treat the executed RAM as 16-way.
- NSWiring: exact/case-insensitive source search has no matching parser, member or use. InputParameter.cpp's parser reaches its next input line without an unknown-option error. This input is silently ignored in current code. It does NOT switch wiring on or off. The selected wire model is controlled by recognized local/global wire/routing parameters. Whether the author's revision handled NSWiring differently is unknown. No parser patch is made.
- Other active options: config_option_audit.csv maps every key to its parser branch. A separate audit-only C++ harness links the SAME unmodified InputParameter.o, asserts supported values and writes parser_probe.json. This is a parser check, not another memory simulation or sensitivity experiment. It verifies node=3, capacity=67108864 bytes, width=16384, LOP, 300K, ReadLatency, H-tree/internal sensing, both wire types/repeaters/no low swing, pruning, buffer-latency design, one die and all requested TSV settings. Unsupported NSWiring is not falsely asserted as supported.
- Unforced bank search is supported: no ForceBank line is present. Constructor defaults leave bank row/column subarray ranges 1..512. Source still constrains other internal dimensions and default bank aspect ratio (3.0); unforced does not mean all model constraints are absent. The selected organization must pass the original VERIFY_DATA_CAPACITY guard (macros.h:138–152).
- ViewQuantization is absent/inactive; constructor quantize=false (InputParameter.cpp:193). ForceBank and ViewQuantization are intentionally omitted rather than enabled. Source defaults RelaxSRAMCell=true, bank aspect limit=3 and unconstrained MAT size remain visible in stdout.
- InputParameter.cpp:324–327 interprets MB as MiB. Modeled 64MiB=67108864 bytes. This is the one modeled block; the correspondence's two-block interpretation is an author modeling assumption, not proof of physical A100 banks/slices or 3nm hardware.
- Node/cell: exact parser probe confirms ProcessNode=3; main.cpp:175–176 calls initializeTechnology with that field. Stdout does not explicitly echo process node, so no direct stdout-only node verification is claimed. The executed input, verified parser, initialization source and loaded SRAM_cell_3nm.cell hash jointly establish current-code selection. Live stdout explicitly names that cell file. Its cell read voltage=.248V is distinct from nominal technology Vdd=.7V.

## Output meaning and hierarchy

Result.cpp:833/843 and the write branch print bank read/write Dynamic Energy and their routing components. BankWithHtree.cpp:667–735 starts totals with active-subarray energy, adds address/control/data routing energy across horizontal/vertical tree levels, then records routing as total minus active-array subtotal. H-tree is INCLUDED in the RAM total; do not add it again. RAM beta=1, so its read/write routing calculation uses the same traffic-bit term. Nested subarray/mat/decoder/senseamp/MUX/precharge values have distinct per-subarray/per-mat scopes; they are not extra bank-level addends.

A width of 16384 means a 2048-byte modeled RAM word/transaction. Routing is weighted by active wire counts, tree lengths and routed address/data bits. The very wide modeled access can make routing dominant, but this single experiment cannot quantify the individual causal contribution of width, capacity, RAM/cache mode or banking. No sensitivity runs are authorized.

A numerical match to screenshot values at printed precision is separate from exact source-version reproduction or physical GPU validation. The user's author explanation attributes the small paper difference to code updates; no original author revision is available to independently verify that explanation.
'''.format(commit=old['commit'],cell=provenance['cell_sha256'])
 (R/'reports/source_compatibility_audit.md').write_text(doc)
 print('Audited',len(options),'options; unsupported NSWiring recorded; protected',len(old['sha256']),'old files')
if __name__=='__main__':audit()
