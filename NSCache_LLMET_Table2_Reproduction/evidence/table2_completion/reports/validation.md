# PRIVATE completion validation

## Actual commands

```bash
python3 table2_completion/scripts/run.py
python3 table2_completion/scripts/analyze.py
python3 -m unittest discover -s table2_completion/tests -v
python3 table2_completion/scripts/manifest.py
python3 table2_completion/scripts/manifest.py --check
```

Commands above use the parent private directory as working directory. The runner launches two independent executions each for A then B then C. Exactly six new Popen model attempts; no resume or analysis is counted as execution. Prior D two runs are hash-verified, not rerun. Same original source/binary/build environment reused read-only. Current runtime environment and actual prlimit wrapper commands are recorded per attempt.

| Case | Repeat | Status | Exit | Elapsed s | maxRSS KiB | stderr bytes |
|---|---:|---|---:|---:|---:|---:|
| A | 1 | FINISHED | 0 | 92.88 | 15008 | 0 |
| A | 2 | FINISHED | 0 | 93.68 | 15008 | 0 |
| B | 1 | FINISHED | 0 | 270.66 | 15008 | 0 |
| B | 2 | FINISHED | 0 | 265.25 | 15008 | 0 |
| C | 1 | FINISHED | 0 | 263.26 | 15008 | 0 |
| C | 2 | FINISHED | 0 | 267.47 | 15008 | 0 |

Six completed, zero failed/timeout;1800s wall timeout and4GiB address-space cap per process. Actual timestamps show case ordering and peak2 simultaneous model processes. Original capacity checks remain active; selected data geometry equals16MiB/512MiB/512MiB respectively. Inputs differ only in authorized node/capacity/cell fields. Cached cell bytes match the verified corresponding public cell file.

**9 tests passed:** six real executions/order/concurrency/limits; authorized config equivalence and all historical/source/cell/binary hashes; independent raw nJ↔pJ/bit and capacity/routing hierarchy; per-case repeatability and stdout equality except config path; paper-implied energy provenance and comparison arithmetic; raw-operand technology/capacity SFs; raw-only deterministic regeneration; corrupt-log rejection before output mutation; failed-attempt fixture without energy/SF fabrication. Fixtures modify copies only, not real evidence.

Two consecutive analysis invocations create six byte-identical generated result/report files; hashes recorded in provenance/regeneration_validation.json. Each run is normalized independently before comparison. All six real logs have empty stderr, parseable RAM totals and Finished!. Exact normalized trailing digits are arithmetic on printed-rounded energies; no extra physical precision is claimed.

Protected95 pre-existing private files (including original configs/logs/reports/manifest and binary) remain byte-identical. All737 public tracked files remain identical; branch and HEAD stay fac8e8e5a4002e27b5675de0934ce70691402406. The new completion manifest covers this subtree only; the old historical manifest is deliberately not regenerated. No commit, push, branch update, PR or merge. No private GPU measurements, calibration coefficients or author email/images are copied.

NSWiring is ignored by unchanged parser; RAM associativity becomes1, no cache Tag, ForceBank/ViewQuantization inactive. Source54 hashes and binary identity match prior validated build. Author revision and new-case author raw logs remain unavailable. Publication-precision criterion is±0.0005pJ/bit, reported independently from author-output agreement. Three new cases differ from paper, especially3nm512MiB (−7.58092%); source/config/units/capacity verification does not resolve that difference. No fitting or unsupported architecture/sweep is attempted.

Observed model results and selected organization are reproducible. The author16MiB-for40MB mapping, author source/cell versions, precise publication boundary and physical GPU equivalence remain unresolved.
