# Publication validation

## Scope and authorization

The user explicitly confirmed publication of all author-transcribed settings, eight original run logs and derived analyses in jiyeechoi2021/Power_Modeling on2026-11-16. A new research branch is created from verified remote feasibility HEAD fac8e8e5a4002e27b5675de0934ce70691402406. Publication changes only NSCache_LLMET_Table2_Reproduction/. Earlier737 tracked public files and the original private repository are preserved. No source/cell/model parameter or experiment result is changed; no new model execution.

All97 files in evidence/ are exported from private local commit188f1d1c9475c38d727c144b3379e8f600da2b71 and individually SHA-256 checked. Original raw stdout/stderr/config/metadata bytes and historical reports/scripts remain unchanged. Historical privacy restrictions are explained as superseded by this later explicit user authorization. No author email or images, private GPU measurements/calibration/scaling factors or reconstructible GPU derivatives are exported.

## Commands executed

```bash
python3 NSCache_LLMET_Table2_Reproduction/scripts/analyze.py
python3 -m unittest discover -s NSCache_LLMET_Table2_Reproduction/tests -v
python3 NSCache_LLMET_Table2_Reproduction/scripts/manifest.py
python3 NSCache_LLMET_Table2_Reproduction/scripts/manifest.py --check
```

**Four new publication tests passed:**97-file export/eight-run coverage and repeatability; independent raw normalization/selected capacity/SF operands; corruption rejection before output mutation; and portable binary-free deterministic regeneration in a temporary checkout with private-workspace filesystem access explicitly denied.

The original private reports record ten first-reproduction tests and nine completion tests; those are historical validation results, not newly rerun or counted as new publication tests. The exported six A/B/C and two prior D model attempts were verified as FINISHED/exit0, with matching within-case results. New portable analysis verifies config/cell/raw/environment/binary identities and all54 source hashes. It does not rely on compiled binaries or absolute private workspace paths.

Two consecutive actual public analyses produced six byte-identical derived CSV/JSON/report files; hashes are retained in provenance/regeneration_validation.json. The public manifest covers the new public subtree (except itself as a hash target) and includes historical evidence unchanged. Private snapshot files reference historical excluded build/runtime artifacts; the public wrapper instead verifies97 exported files and all737 earlier public files. It does not falsely claim those excluded private binaries are archived.

Before push, staged contents and the outgoing commit are reviewed for scope and content. Allowed data are the specifically authorized author-method study artifacts, independently generated NS-Cache outputs and task-described paper references. No credentials, personal correspondence or private GPU data are added. Only the new research branch is pushed; no existing branch/main update or merge and no PR creation is part of this publication.

## Findings retained without adjustment

New conditions differ from paper at printed precision: A+1.527975%,B−1.093408%,C−7.580920%; the prior D matches supplied author-output values while differing from paper−0.446801%. The original author source revision/new-case author raw logs and16MiB-for40MB mapping remain unresolved. Publication does not convert numerical/model evidence into source-level or physical GPU validation.
