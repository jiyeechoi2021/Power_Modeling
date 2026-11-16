# PRIVATE validation and reproduction record

The environment initially could not dispatch `pwd`, despite a status API reporting connected. After the selected environment changed to starting, wait_for_environment returned ready and a fresh shell `pwd` succeeded. Exact platform-side cause is unknown; this was not an NS-Cache simulation error. All work below happened after shell recovery.

## Actual commands (private paths only)

```bash
python3 /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/build.py
python3 /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/run.py --timeout 1800
python3 /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/run.py --timeout 1800
python3 /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/audit.py
python3 /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/analyze.py
python3 -m unittest discover -s /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/tests -v
python3 /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/manifest.py
python3 /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/manifest.py --check
```

Audit-only parser probe (no model run, no source changes):

```bash
g++ -std=c++17 -I/workspace/Power_Modeling/NSCache_Experiment_DB/source /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/scripts/parser_probe.cpp /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/build/obj/InputParameter.o -o /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/build/parser_probe
/workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/build/parser_probe /workspace/NSCache_LLMET_Author_Reproduction_PRIVATE/configs/author_transcribed_3nm_64MiB_RAM.cfg
```

Its stdout is retained in provenance/parser_probe.json; all supported-value assertions pass. NSWiring is separately identified as unsupported, not declared supported by the probe. The public original InputParameter object is reused. The original simulator binary SHA-256 `038a0bd202c2497a735344a53a23e3c7cf1d11d665f53b25e29db11a12b0360a` matches prior studies.

## Actual execution

- Exactly two independent executions of the same 3nm/64MiB RAM/16384bit/ReadLatency condition: **2 FINISHED**, exit0, Finished!, empty stderr. No sensitivity sweep or other Table2 configuration.
- First elapsed147.81s; repeat142.34s. Timeout1800s each, sequential execution, Linux wait4 CPU/maxRSS retained. No timeout or resource failure; no hard memory cap claimed.
- Exact input bytes match across attempts; source54 hashes, 3nm cell hash, binary/config/environment/stdout/stderr hashes verify. Raw configs are separately retained per attempt.
- Selected bank×subarray×mat bits independently equal67108864bytes. Active128 subarrays×2 mats×64columns=16384 output bits at unit MUX. Original capacity guards remain active. Input16-way is overridden to1 in RAM; no separate tag array is used.
- Read14.965nJ, Write14.949nJ, Read/Write H-tree14.936nJ match task-transcribed screenshot values at printed0.001nJ resolution. Average14.957nJ; average normalized0.91290283203125pJ/bit. Difference from paper0.917 is -0.00409716796875pJ/bit (approximately -0.4468013%). No source-version identity with the author is claimed.
- Read/Write routing fractions approximately99.8062%/99.9130%. Routing is included, not added to total. Source/printed hierarchy closes at rounding bounds; per-Mat/per-subarray values are not added across overlapping scopes.
- Both metric/organization records and raw stdout payloads agree except the executed-config pathname. Complete raw stdout is preserved unmodified; its file hashes need not match because paths differ.

## Tests and deterministic analysis

**10 tests passed:** fixed author denominator/arithmetic; two actual completed attempts/config hashes; selected capacity and active output width; routing inclusion/percentage/rounding-aware hierarchy closure; printed reference agreement and independent repeat; rejection of Cache output; source/history/parser/private-scope evidence; binary-free raw regeneration and deterministic outputs; corrupt-log rejection without output overwrite; failed-attempt fixture without fabricated energy.

Temporary fixture bugs encountered during development were corrected before this successful test run; they were not simulator failures. Failure fixtures use copies only and never modify original logs. Analysis was executed twice consecutively: five generated result/report files are byte-identical; retained digests are in provenance/regeneration_validation.json. No binary/model execution is needed for reanalysis.

All **737 tracked public repository files** retain initial hashes; branch and HEAD remain fac8e8e5a4002e27b5675de0934ce70691402406. Source and cells are read-only. This whole study is outside the public checkout under mode0700, with private file permissions. No commit, push, merge or public PR was performed. No author email/screenshot or private GPU measurement/coefficient is copied into public artifacts. A SHA-256 manifest covers retained private config/log/report/analysis/script evidence; source/cell/binary hashes are separately recorded and verified.
