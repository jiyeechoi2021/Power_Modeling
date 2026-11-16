# PRIVATE — Author-reference RAM reproduction

## Method and provenance

User-transcribed non-public author configuration; original attachment and author code revision unavailable. Only 3nm/64MiB RAM, 16384bit, ReadLatency is executed. Identical independent repeat is the same condition, not a sweep. No public files/branches change; no commit, push or PR. Current source upstream 2fdcbf093f806bc9a28964aca8402c42738d58e5; repository fac8e8e5a4002e27b5675de0934ce70691402406; source 54-file hash and previous binary identity verified. Full provenance/options audit/build logs are private. [Compatibility audit](source_compatibility_audit.md).
RAM is standalone with no tag search; input associativity16 is overridden to1. NSWiring is silently unrecognized, retained as transcribed, not patched. ForceBankA/ViewQuantization are inactive. Parser probe verifies node3, capacity67108864, width16384 and all supported input settings. Stdout explicitly confirms RAM/capacity/width/objective/cell file; node itself is verified by parser/initialization source, not an invented stdout field.

## Actual execution and normalized results

| Attempt | Status | Read nJ | Write nJ | H-tree read nJ | H-tree write nJ | Average nJ | Read pJ/bit | Write pJ/bit | Average pJ/bit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 20261116T020906.009137Z | FINISHED | 14.965 | 14.949 | 14.936 | 14.936 | 14.957 | 0.91339111328125 | 0.91241455078125 | 0.91290283203125 |
| 20261116T021254.871792Z | FINISHED | 14.965 | 14.949 | 14.936 | 14.936 | 14.957 | 0.91339111328125 | 0.91241455078125 | 0.91290283203125 |

E_read_bit=E_read_nJ×1000/16384; E_write_bit=E_write_nJ×1000/16384; E_average_bit=((E_read+E_write)/2)×1000/16384. Author reference calculation gives **0.91290283203125 pJ/bit** from 14.965/14.949nJ. Denominator is exactly configured WordWidth; no fitting. Printed total energies have 0.001nJ resolution, so normalized trailing digits are exact arithmetic on rounded inputs, not extra measurement precision.

## Separate reference comparisons

| Reference class | Metric | Reference | Reproduced | Difference | Relative difference % |
|---|---|---:|---:|---:|---:|
| Author / 20261116T020906.009137Z | read_nj | 14.965 | 14.965 | 0.000 | 0.00000000 |
| Author / 20261116T020906.009137Z | write_nj | 14.949 | 14.949 | 0.000 | 0.00000000 |
| Author / 20261116T020906.009137Z | routing_read_nj | 14.936 | 14.936 | 0.000 | 0.00000000 |
| Author / 20261116T020906.009137Z | routing_write_nj | 14.936 | 14.936 | 0.000 | 0.00000000 |
| Author / 20261116T020906.009137Z | average_nj | 14.957 | 14.957 | 0.000 | 0.00000000 |
| Author / 20261116T020906.009137Z | average_pj_bit | 0.91290283203125 | 0.91290283203125 | 0E-14 | 0.00000000 |
| Author / 20261116T020906.009137Z | read_pj_bit | 0.91339111328125 | 0.91339111328125 | 0E-14 | 0.00000000 |
| Author / 20261116T020906.009137Z | write_pj_bit | 0.91241455078125 | 0.91241455078125 | 0E-14 | 0.00000000 |
| Paper / 20261116T020906.009137Z | average_pj_bit | 0.917 | 0.91290283203125 | -0.00409716796875 | -0.44680131 |
| Author / 20261116T021254.871792Z | read_nj | 14.965 | 14.965 | 0.000 | 0.00000000 |
| Author / 20261116T021254.871792Z | write_nj | 14.949 | 14.949 | 0.000 | 0.00000000 |
| Author / 20261116T021254.871792Z | routing_read_nj | 14.936 | 14.936 | 0.000 | 0.00000000 |
| Author / 20261116T021254.871792Z | routing_write_nj | 14.936 | 14.936 | 0.000 | 0.00000000 |
| Author / 20261116T021254.871792Z | average_nj | 14.957 | 14.957 | 0.000 | 0.00000000 |
| Author / 20261116T021254.871792Z | average_pj_bit | 0.91290283203125 | 0.91290283203125 | 0E-14 | 0.00000000 |
| Author / 20261116T021254.871792Z | read_pj_bit | 0.91339111328125 | 0.91339111328125 | 0E-14 | 0.00000000 |
| Author / 20261116T021254.871792Z | write_pj_bit | 0.91241455078125 | 0.91241455078125 | 0E-14 | 0.00000000 |
| Paper / 20261116T021254.871792Z | average_pj_bit | 0.917 | 0.91290283203125 | -0.00409716796875 | -0.44680131 |

Agreement is at the supplied screenshot values and their printed precision. It does not establish identical author source/binary or reproduce the exact paper value 0.917. The author explanation of minor code updates is correspondence provenance, not independently verified revision history.

## Routing, geometry and physical limits

- 20261116T020906.009137Z: bank organization [256, 64] (subarray rows×columns in one modeled bank), subarray organization [2, 2] (mat rows×columns), mat [128, 64] bits; 67108864 selected bytes; 128 active subarrays. Read/write latency 7.325/3.902ns; area 14.937mm²; leakage 17.778mW; 173799 feasible / 19448991 explored. Routing read 99.806215%, write 99.913038%; residual read/write 0.029/0.013nJ.
- 20261116T021254.871792Z: bank organization [256, 64] (subarray rows×columns in one modeled bank), subarray organization [2, 2] (mat rows×columns), mat [128, 64] bits; 67108864 selected bytes; 128 active subarrays. Read/write latency 7.325/3.902ns; area 14.937mm²; leakage 17.778mW; 173799 feasible / 19448991 explored. Routing read 99.806215%, write 99.913038%; residual read/write 0.029/0.013nJ.

Routing is already included; do not add H-tree to RAM total again. Bank=tree + active_subarray_count×per-subarray energy closes at printed rounding tolerance. Per-mat/decoder/MUX/senseamp/precharge energy is preserved with raw scope, never added across overlapping levels. Tree source sums wire energies weighted by address/data bits and active horizontal/vertical wires; 16384bit access and the selected tree organization support routing dominance. No controlled test isolates the quantitative share caused by width versus capacity/banking/mode. The two-block floorplan premise is author modeling methodology, not a verified physical 3nm cache or A100 slice/bank mapping. Reproducing this generic RAM result is not GPU hierarchy validation.

## Compared with previous 3nm/128MiB Cache

| Property | Prior Cache ReadLatency | Author-reference RAM ReadLatency |
|---|---|---|
| DesignTarget / capacity | cache / 128MiB | RAM / 64MiB (one modeled block) |
| WordWidth | 256bit (32B model line) | 16384bit (2048B RAM word) |
| Tag | separate Data+Tag, Cache Hit/Write summary | no cache tag array |
| Associativity | 16-way | input16 overridden to1 |
| Bank constraint | ForceBankA=4×4 | unforced; selected256×64 subarrays |
| Objective | ReadLatency | ReadLatency |
| Energy selection | Read Cache Hit / Cache Write separately | RAM Read/Write totals, averaged |
| Normalization | separate E_read/256 and E_write/256 | ((E_read+E_write)/2)×1000/16384 for nJ |
| Prior summary values | 369/246pJ; 1.44140625/0.9609375pJ/bit | see raw-derived table above |

Prior cache provenance: ../Power_Modeling/NSCache_3nm_128MiB_Feasibility (relative to private directory); its unchanged config/raw logs and hashes are in the protected repository snapshot. Both share 3nm cell, 300K and ReadLatency, but multiple conditions differ simultaneously. No individual numerical contribution is assigned; no sensitivity sweep is run.

## Repeatability and conclusions

{
  "actual_attempts": 2,
  "successful_runs": 2,
  "identical_metrics_and_organization": true,
  "stdout_payload_equal_except_executed_config_path": true
}

Two independent attempts retain separate exact configs, raw stdout/stderr, exit/time/RSS/CPU and environment/source/cell/binary hashes. Raw stdout differs in its executed-config path; it is not edited. Path-normalized payload equality is a separate explicit check. Original author attachment/version still needed for full source-level reproduction. Preserve this study private; seek explicit publication permission before sharing any reconstruction or derivative. No other Table 2 cases are executed. Any future 7nm40MB=16MB condition must be confirmed as stated rather than changed to20MB. No private GPU data or coefficients are inputs.
