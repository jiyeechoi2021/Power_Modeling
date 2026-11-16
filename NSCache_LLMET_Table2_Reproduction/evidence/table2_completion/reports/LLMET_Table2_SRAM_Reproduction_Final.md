# PRIVATE — LLMET Table 2 SRAM reproduction final

## Method and evidence

Only A(7nm16MiB), B(7nm512MiB), C(3nm512MiB) are newly executed, in that order, with two genuinely independent processes per case. D(3nm64MiB) reuses the two earlier verified runs without rerunning/modifying them. The same source/binary and build context are reused; supported config differences are node/capacity/cell only. All cases use RAM,16384bit,ReadLatency,300K,LOP,H-tree/internal sensing,unforced bank geometry; input16-way becomes1 in RAM. NSWiring remains silently unsupported; ViewQuantization inactive. Author code revision is unknown. [Previous compatibility audit](../../reports/source_compatibility_audit.md), [previous successful report](../../reports/experiment_report.md).
Public model source revision2fdcbf093f806bc9a28964aca8402c42738d58e5 and binary038a0bd202c2497a735344a53a23e3c7cf1d11d665f53b25e29db11a12b0360a are verified. Public repository fac8e8e remains unchanged. Original author attachment/logs are unavailable for A/B/C. Values implied by paper normalization are not author raw outputs and are never simulator inputs.
Exact simulated capacities use binary MiB. Paper MB/GB names are separate. Author16MiB for40MB is preserved and unresolved, not replaced by20MiB. The half-capacity interpretation for other cases is a modeling premise, not a verified GPU bank/slice mapping.
Reporting criterion is strict agreement within half of the paper printed0.001pJ/bit increment (±0.0005). No ad-hoc percentage band is treated as verification. Small deviations are reported explicitly, and source-version explanations remain unverified. New cases cannot be labeled author-raw matches. Failed runs retain missing energies, never a substitute sweep.

## Consolidated comparison

| Condition | Simulated MiB | Published pJ/bit | Model pJ/bit | Difference % | Status |
|---|---:|---:|---:|---:|---|
| 7nm 40MB SRAM | 16 | 0.495 | 0.5025634765625 | 1.527975 | Not reproduced at published precision; numerical discrepancy unresolved |
| 7nm 1GB SRAM | 512 | 2.780 | 2.749603271484375 | -1.093408 | Not reproduced at published precision; numerical discrepancy unresolved |
| 3nm 128MB SRAM | 64 | 0.917 | 0.91290283203125 | -0.446801 | Reproduced at supplied author-output precision; original author log unavailable |
| 3nm 1GB SRAM | 512 | 2.420 | 2.236541748046875 | -7.580920 | Not reproduced at published precision; numerical discrepancy unresolved |

E_avg=(Read_nJ+Write_nJ)/2; E_bit=E_avg×1000/16384. Each run is calculated independently; no averaging across repeats. Full decimal results are arithmetic on rounded printed energies, not extra physical precision.

| Case | Paper-implied average nJ | Measured average nJ | Difference nJ |
|---|---:|---:|---:|
| A | 8.11008 | 8.234 | 0.12392 |
| B | 45.54752 | 45.0495 | -0.49802 |
| D | 15.024128 | 14.957 | -0.067128 |
| C | 39.64928 | 36.6435 | -3.00578 |

## Per-run energy and routing

| Case/run | Status | Read nJ | Write nJ | Avg pJ/bit | H-tree Read/Write nJ | H-tree Read % | H-tree Write % |
|---|---|---:|---:|---:|---|---:|---:|
| A / table2_completion/cases/A/logs/20261116T044254.476753Z | FINISHED | 8.244 | 8.224 | 0.5025634765625 | 8.212 / 8.212 | 99.611839 | 99.854086 |
| A / table2_completion/cases/A/logs/20261116T044254.476830Z | FINISHED | 8.244 | 8.224 | 0.5025634765625 | 8.212 / 8.212 | 99.611839 | 99.854086 |
| B / table2_completion/cases/B/logs/20261116T044428.166287Z | FINISHED | 45.142 | 44.957 | 2.749603271484375 | 44.889 / 44.889 | 99.439546 | 99.848744 |
| B / table2_completion/cases/B/logs/20261116T044428.166352Z | FINISHED | 45.142 | 44.957 | 2.749603271484375 | 44.889 / 44.889 | 99.439546 | 99.848744 |
| C / table2_completion/cases/C/logs/20261116T044858.829077Z | FINISHED | 36.651 | 36.636 | 2.236541748046875 | 36.623 / 36.623 | 99.923604 | 99.964516 |
| C / table2_completion/cases/C/logs/20261116T044858.829188Z | FINISHED | 36.651 | 36.636 | 2.236541748046875 | 36.623 / 36.623 | 99.923604 | 99.964516 |
| D / logs/20261116T020906.009137Z | FINISHED | 14.965 | 14.949 | 0.91290283203125 | 14.936 / 14.936 | 99.806215 | 99.913038 |
| D / logs/20261116T021254.871792Z | FINISHED | 14.965 | 14.949 | 0.91290283203125 | 14.936 / 14.936 | 99.806215 | 99.913038 |

Routing is included in total RAM energy. BankWithHtree.cpp:667–735 starts with active-subarray energy, adds weighted horizontal/vertical address/data wiring, and derives routing as total minus active-array subtotal. Nested Mat/Subarray/peripheral values are retained with scope and never double-counted. A16384bit modeled word and selected tree give high routing cost, not proof of an actual GPU access boundary.

## Organization, latency, area and leakage

| Case/run | Bank subarray rows×cols | Subarray mat rows×cols | Mat rows×cols | Read/Write ns | Area mm² | Leakage mW | Solutions |
|---|---|---|---|---|---:|---:|---:|
| A / table2_completion/cases/A/logs/20261116T044254.476753Z | [128, 8] | [2, 2] | [64, 512] | 2.416 / 1.337 | 4.910 | 3.833 | 163794 |
| A / table2_completion/cases/A/logs/20261116T044254.476830Z | [128, 8] | [2, 2] | [64, 512] | 2.416 / 1.337 | 4.910 | 3.833 | 163794 |
| B / table2_completion/cases/B/logs/20261116T044428.166287Z | [128, 32] | [2, 2] | [512, 512] | 12.086 / 6.260 | 134.139 | 110.924 | 491358 |
| B / table2_completion/cases/B/logs/20261116T044428.166352Z | [128, 32] | [2, 2] | [512, 512] | 12.086 / 6.260 | 134.139 | 110.924 | 491358 |
| C / table2_completion/cases/C/logs/20261116T044858.829077Z | [512, 32] | [2, 2] | [128, 512] | 18.165 / 9.733 | 97.602 | 115.297 | 491175 |
| C / table2_completion/cases/C/logs/20261116T044858.829188Z | [512, 32] | [2, 2] | [128, 512] | 18.165 / 9.733 | 97.602 | 115.297 | 491175 |
| D / logs/20261116T020906.009137Z | [256, 64] | [2, 2] | [128, 64] | 7.325 / 3.902 | 14.937 | 17.778 | 173799 |
| D / logs/20261116T021254.871792Z | [256, 64] | [2, 2] | [128, 64] | 7.325 / 3.902 | 14.937 | 17.778 | 173799 |
Observed routing shares across available runs: Read 99.439546%–99.923604%; Write 99.848744%–99.964516%. High routing dominance persists; exact percentages differ.

## Scaling relationships

| Relationship | Pair | Operation | Model SF | Paper average-energy SF | Relative difference % |
|---|---:|---|---:|---:|---:|
| node_7_to_3_fixed512 | 1 | average | 0.8134052542 | 0.8705035971 | -6.559231 |
| node_7_to_3_fixed512 | 1 | read | 0.8119046564 | 0.8705035971 | -6.731614 |
| node_7_to_3_fixed512 | 1 | write | 0.8149120270 | 0.8705035971 | -6.386139 |
| node_7_to_3_fixed512 | 2 | average | 0.8134052542 | 0.8705035971 | -6.559231 |
| node_7_to_3_fixed512 | 2 | read | 0.8119046564 | 0.8705035971 | -6.731614 |
| node_7_to_3_fixed512 | 2 | write | 0.8149120270 | 0.8705035971 | -6.386139 |
| capacity_7nm_16_to_512 | 1 | average | 5.4711561817 | 5.6161616162 | -2.581931 |
| capacity_7nm_16_to_512 | 1 | read | 5.4757399321 | 5.6161616162 | -2.500314 |
| capacity_7nm_16_to_512 | 1 | write | 5.4665612840 | 5.6161616162 | -2.663747 |
| capacity_7nm_16_to_512 | 2 | average | 5.4711561817 | 5.6161616162 | -2.581931 |
| capacity_7nm_16_to_512 | 2 | read | 5.4757399321 | 5.6161616162 | -2.500314 |
| capacity_7nm_16_to_512 | 2 | write | 5.4665612840 | 5.6161616162 | -2.663747 |
| capacity_3nm_64_to_512 | 1 | average | 2.4499231129 | 2.6390403490 | -7.166137 |
| capacity_3nm_64_to_512 | 1 | read | 2.4491146007 | 2.6390403490 | -7.196773 |
| capacity_3nm_64_to_512 | 1 | write | 2.4507324905 | 2.6390403490 | -7.135467 |
| capacity_3nm_64_to_512 | 2 | average | 2.4499231129 | 2.6390403490 | -7.166137 |
| capacity_3nm_64_to_512 | 2 | read | 2.4491146007 | 2.6390403490 | -7.196773 |
| capacity_3nm_64_to_512 | 2 | write | 2.4507324905 | 2.6390403490 | -7.135467 |

Primary paper comparison uses averaged energy. Read/write SFs are separate descriptive ratios, not an assertion that the paper reports either operation separately. Fixed-capacity7→3 uses512MiB each. Capacity transitions are7nm16→512MiB (32×) and3nm64→512MiB (8×); they are different experiments. Node changes include cell/transistor/wire parameters and optimizer-selected organization, not pure transistor scaling. No validated GPU scaling coefficient follows.

## Earlier cache studies and physical boundary

Earlier cache inputs used DesignTarget=cache,256bit model lines, whole-cache capacities, separate Tag arrays, forced bank constraints and separate Read/Write normalization. The author approach uses RAM,16384bit words, explicit block capacities, no cache Tag, unforced bank search and averaged Read/Write energy. Several controls change together; no quantitative individual contribution is isolated. These are RAM block model energies, not complete GPU L2 hierarchy energy with verified hit/miss, sector, tag or network behavior. No additional Cache/RAM/width simulations, GPU calibration or Rubin forecasts are performed.

## Coverage, repeatability and remaining questions

[
  {
    "case": "A",
    "attempts": 2,
    "successful": 2,
    "matching_metrics_organization": true,
    "matching_stdout_except_path": true
  },
  {
    "case": "B",
    "attempts": 2,
    "successful": 2,
    "matching_metrics_organization": true,
    "matching_stdout_except_path": true
  },
  {
    "case": "D",
    "attempts": 2,
    "successful": 2,
    "matching_metrics_organization": true,
    "matching_stdout_except_path": true
  },
  {
    "case": "C",
    "attempts": 2,
    "successful": 2,
    "matching_metrics_organization": true,
    "matching_stdout_except_path": true
  }
]

All new attempts retain original input/stdout/stderr/metadata, command/cwd/timestamps, exit/elapsed/CPU/maxRSS, binary/cell/config/environment hashes and actual limits:1800s wall,4GiB address-space per process, at most2 concurrent model processes. Full raw provenance remains private; no email/screenshot or private GPU coefficients are copied. Prior private/public artifacts are hash-protected; no commit/push/merge/PR.
Next steps: obtain actual A/B/C author logs and source revision, clarify16MiB mapping for40MB and paper capacity units, and replay exact author source only after provenance is available. Small differences cannot be quantitatively attributed to code updates without versions. Physical GPU validation would require separately authorized boundary/architecture evidence. All new artifacts remain in this private completion directory.

## Discrepancy diagnostics and conclusions

Config-byte comparison confirms only authorized substitutions. RAM headers, selected capacity, source/binary/cell identity and independent normalization pass. Differences are reproducible, not repeat-to-repeat noise. These checks identify no normalization/derivation error but cannot resolve an unknown author source/configuration.
At512MiB the3nm design selects512×32 subarrays,2×2 mats/subarray,128×512-bit mats, output MUX1. The7nm design selects128×32,2×2,512×512-bit mats, output-level2 MUX4. These are observed optimizer choices, not a controlled process-only comparison. Author512MiB organization and routing breakdown are unavailable; no individual circuit/source-update contribution is established.
All four exact paper values are NOT established as reproduced at publication precision. The earlier3nm64MiB case matches supplied author-output values. The new cases give repeatable current-model outputs with unresolved paper discrepancies. Minor source updates cannot be asserted as a quantitative explanation of the3nm512MiB discrepancy without original revisions/logs. No extra geometry or parameter search is performed.

| Control/boundary | Earlier cache approach | Author RAM approach |
|---|---|---|
| Target | Cache | standalone RAM |
| Width | 256bit model line | 16384bit RAM word |
| Capacity | whole modeled cache, e.g.128/1024MiB | explicit16/64/512MiB blocks;16 mapping unresolved |
| Tag | separate Data+Tag | no cache Tag |
| Bank constraint | ForceBankA4×4 in feasibility controls | unforced search |
| Normalization | Read/Write separately /256 | mean(Read,Write) /16384 |

No individual quantitative attribution follows from these simultaneous differences. Next evidence needed: original author A/B/C logs, selected organizations and exact source/cell revisions; clarify16MiB mapping. No public publication, GPU calibration or additional sweep.
