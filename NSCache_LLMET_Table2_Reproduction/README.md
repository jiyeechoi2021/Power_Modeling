# LLMET Table2 SRAM author-method reproduction

The user explicitly authorized publication of the author-transcribed configurations, original execution logs and derived analyses on2026-11-16 after clarification of the previous confidentiality restriction. Publication scope is recorded in provenance/evidence_export.json. No author email/images, private GPU measurements, fitted coefficients or calibration data are included.

Eight successful model executions are preserved: two for3nm64MiB (paper128MB) and two each for7nm16MiB (paper40MB),7nm512MiB and3nm512MiB (paper1GB). The first condition agrees with supplied author-output values at printed precision. The three additional cases are repeatable but differ from paper by+1.5280%,−1.0934%,−7.5809%. These discrepancies are retained, not fitted away.

See [current report](reports/LLMET_Table2_SRAM_Reproduction_Final.md), [four-condition CSV](results/LLMET_Table2_SRAM_Comparison.csv), [per-run energy](results/per_run_energy.csv), [scaling](results/scaling_relationships.csv), and [validation](reports/validation.md).

`evidence/` is a byte-identical97-file export of local private commit188f1d1c9475c38d727c144b3379e8f600da2b71. It includes historical reports/scripts/provenance as recorded. Historical PRIVATE/no-publication text describes the earlier scope and is superseded by the subsequent explicit user authorization. Absolute workspace paths in original logs/metadata are preserved provenance; the portable public analysis below does not require that workspace.

## Raw-only regeneration

From repository root:

```bash
python3 NSCache_LLMET_Table2_Reproduction/scripts/analyze.py
python3 -m unittest discover -s NSCache_LLMET_Table2_Reproduction/tests -v
python3 NSCache_LLMET_Table2_Reproduction/scripts/manifest.py --check
```

No model execution or binary is needed. Public scripts verify all97 exported artifact hashes,737 earlier public tracked-file hashes,54 source hashes, config/cell/output/environment/binary identities, selected capacity and raw arithmetic. They regenerate public result CSV/JSON/report files without modifying evidence. After an intentional public derived-file change, regenerate the public manifest with scripts/manifest.py; original evidence hashes must not be changed to conceal edits.

Archived scripts in evidence/ describe the original private workflow and paths. They are not the portable public entry point and must not be run merely for analysis. They record the actual commands/build recipe if a separately authorized fresh reproduction is required. This publication executes no further model cases.

RAM,16384bit,ReadLatency,300K,LOP,H-tree/internal sensing and unforced bank search are used. Input16-way becomes1 in RAM; NSWiring is ignored by the current parser; ViewQuantization is inactive. Capacity inputs use binary MiB; author16MiB for40MB is unresolved, not20MiB. Effective pJ/bit is mean(Read,Write)nJ×1000/16384; routing is already included. Strict paper precision uses±0.0005pJ/bit. Original author logs for the additional cases and original author source version remain unavailable.

Do not interpret these RAM-block model outputs as full GPU L2 energy, pure process scaling, physical validation or calibration. No parameter sweep or fitting was done. Earlier phases/branches/main are not modified or merged. Inherited NS-Cache source and CC BY-NC notices remain applicable; this publication does not relicense source or assert permission beyond the user's explicit authorization. [Source and license provenance](../NSCache_Experiment_DB/README.md).
