# LLMET Table2 SRAM author-method reproduction

Published with explicit user authorization on2026-11-16 after confirming release of author-transcribed configs, eight run logs and analyses. This is permission from the user to publish these artifacts, not a claim of independently verified permission or source revision from the authors. No email, screenshots, private GPU measurements or calibration coefficients are included.
Evidence under evidence/ is a byte-identical export of private local commit188f1d1c9475c38d727c144b3379e8f600da2b71. Historical PRIVATE/no-push labels describe the earlier scope and are superseded by the later user publication authorization; raw evidence is not rewritten. Original author attachment and source revision remain unavailable. Only independently executed model results and reference values supplied for this study are analyzed.

## Results

| Paper condition | Simulated MiB | Published pJ/bit | Model pJ/bit | Difference % | Status |
|---|---:|---:|---:|---:|---|
| 7nm 40MB SRAM | 16 | 0.495 | 0.5025634765625 | 1.527975 | Not reproduced at published precision; numerical discrepancy unresolved |
| 7nm 1GB SRAM | 512 | 2.780 | 2.749603271484375 | -1.093408 | Not reproduced at published precision; numerical discrepancy unresolved |
| 3nm 128MB SRAM | 64 | 0.917 | 0.91290283203125 | -0.446801 | Reproduced at supplied author-output precision; original author log unavailable |
| 3nm 1GB SRAM | 512 | 2.420 | 2.236541748046875 | -7.580920 | Not reproduced at published precision; numerical discrepancy unresolved |

Eight successful actual executions: two historical3nm64MiB runs and six A/B/C runs, two per new condition. The export/analysis does not execute another simulation. Each repeat matches its counterpart; no mean is taken across repetitions. Average-access energy=(Read_nJ+Write_nJ)/2; effective pJ/bit=average×1000/16384. Exact arithmetic on rounded output is not extra physical precision. Strict paper comparison uses±0.0005pJ/bit. Only3nm64MiB has supplied author-output values; original author raw files are not available. New-case paper-implied averages are references, not measured author outputs.

## Scaling

| Relationship | Model SF (average energy) | Paper reference SF | Relative difference % |
|---|---:|---:|---:|
| node_7_to_3_fixed512 | 0.8134052542 | 0.8705035971 | -6.559231 |
| capacity_7nm_16_to_512 | 5.4711561817 | 5.6161616162 | -2.581931 |
| capacity_3nm_64_to_512 | 2.4499231129 | 2.6390403490 | -7.166137 |

Read/write ratios and both independent pairs are in the scaling CSV. Fixed-node capacity transitions differ:7nm16→512MiB versus3nm64→512MiB. Fixed-capacity7→3 includes cell/wire/optimizer effects, not pure transistor scaling or GPU calibration.

## Per-run structure, energy and timing

| Case/run | Read/Write nJ | H-tree Read/Write nJ | Read/Write ns | Area mm² | Leakage mW | Bank/subarray/mat dimensions |
|---|---|---|---|---:|---:|---|
| A / 1 | 8.244 / 8.224 | 8.212 / 8.212 | 2.416 / 1.337 | 4.910 | 3.833 | 128×8 / 2×2 / 64×512 |
| A / 2 | 8.244 / 8.224 | 8.212 / 8.212 | 2.416 / 1.337 | 4.910 | 3.833 | 128×8 / 2×2 / 64×512 |
| B / 1 | 45.142 / 44.957 | 44.889 / 44.889 | 12.086 / 6.260 | 134.139 | 110.924 | 128×32 / 2×2 / 512×512 |
| B / 2 | 45.142 / 44.957 | 44.889 / 44.889 | 12.086 / 6.260 | 134.139 | 110.924 | 128×32 / 2×2 / 512×512 |
| C / 1 | 36.651 / 36.636 | 36.623 / 36.623 | 18.165 / 9.733 | 97.602 | 115.297 | 512×32 / 2×2 / 128×512 |
| C / 2 | 36.651 / 36.636 | 36.623 / 36.623 | 18.165 / 9.733 | 97.602 | 115.297 | 512×32 / 2×2 / 128×512 |
| D / logs/20261116T020906.009137Z | 14.965 / 14.949 | 14.936 / 14.936 | 7.325 / 3.902 | 14.937 | 17.778 | 256×64 / 2×2 / 128×64 |
| D / logs/20261116T021254.871792Z | 14.965 / 14.949 | 14.936 / 14.936 | 7.325 / 3.902 | 14.937 | 17.778 | 256×64 / 2×2 / 128×64 |

Bank organization here counts subarray rows×columns within the modeled bank, not physical GPU banks. H-tree already belongs to RAM totals; nested Mat/Subarray/peripheral values must not be added twice. Routing dominates all conditions (read99.44–99.92%,write99.85–99.96%). Full activation/MUX/wire/buffer and peripheral details remain in all_runs.json and original logs.

## Compatibility, discrepancies and limits

RAM,16384bit,ReadLatency,300K,LOP,H-tree/internal sensing and unforced banks are retained. Input16-way is overridden to1 in RAM. NSWiring is ignored by the unchanged parser; ViewQuantization is inactive. A/B/C change only node/capacity/cell from the successful baseline. Exact binary/source54/cell/config/output hashes verify. Original source54 matches upstream2fdcbf093f806bc9a28964aca8402c42738d58e5; binary038a0bd202c2497a735344a53a23e3c7cf1d11d665f53b25e29db11a12b0360a. Original build environment and recipe are retained.
The three new cases remain unresolved at published precision, especially3nm512MiB (−7.58092%). Two independent repeats, capacity arithmetic, config-only differences and normalization verification do not identify the author-version discrepancy. Minor updates cannot be asserted to explain the difference quantitatively without exact author revisions/logs. No parameter fitting, source patch, geometry bypass or sensitivity sweep was performed.
Paper MB/GB labels are kept separate from exact modeled MiB. Author16MiB for40MB is an unresolved explicit condition, not corrected to20MiB. These are RAM-block models, not complete GPU L2 energy. Earlier cache studies also differ in256bit width, whole-cache capacity, Tag inclusion, forced banking and separate read/write normalization. No individual contribution is quantified, and no GPU hierarchy validation follows.

[Historical first reproduction](../evidence/reports/experiment_report.md) · [Historical full four-condition report](../evidence/table2_completion/reports/LLMET_Table2_SRAM_Reproduction_Final.md) · [Parser audit](../evidence/reports/source_compatibility_audit.md). Next evidence needed: original A/B/C logs/source/cell revisions and capacity mapping clarification.
