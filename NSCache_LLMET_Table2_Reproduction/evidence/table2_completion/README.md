# PRIVATE — Remaining LLMET Table2 SRAM reproduction

All material stays local outside the public repository. No commit, push or PR is authorized. No private GPU measurements or calibration factors are inputs. Original author correspondence and screenshots are not copied.

cases/A: 7nm16MiB for paper40MB (author-specified unresolved mapping, never20MiB).
cases/B: 7nm512MiB for paper1GB.
cases/C: 3nm512MiB for paper1GB.

Only node/capacity/cell differ from the prior successful3nm64MiB RAM input. Other controls including16384bit width and ReadLatency are fixed; ForceBank/ViewQuantization stay inactive. The prior source/binary and build environment are reused read-only; NSWiring is ignored by the existing parser and associativity16 becomes1 in RAM. No source patches or sensitivity sweeps.

The runner creates two real independent processes per case, with cases A then B then C; at most2 simultaneous processes,1800s timeout and4GiB address-space cap per process. It refuses to silently resume/retry already attempted cases. Original stdout/stderr/executed input/environment/metadata remain per timestamp. New three cases lack author raw output; paper-implied averages are calculated reference values only.

Run analysis/tests without model execution:

```bash
python3 scripts/analyze.py
python3 -m unittest discover -s tests -v
python3 scripts/manifest.py --check
```

See [final report](reports/LLMET_Table2_SRAM_Reproduction_Final.md), [comparison CSV](results/LLMET_Table2_SRAM_Comparison.csv), [per-run table](results/per_run_energy.csv), [SFs](results/scaling_relationships.csv), [validation](reports/validation.md), and [original successful author reproduction](../reports/experiment_report.md).

New manifests cover only this completion subtree. The earlier manifest is preserved verbatim as historical evidence; invoking its old recursive inventory checker after adding this subtree would report the added files. Instead, protected_private.json verifies every95 earlier file hash, and the earlier public snapshot protects all737 tracked public files. No original input/raw log/report/manifest is regenerated or overwritten.

Strict paper printed-precision agreement uses±0.0005pJ/bit, without choosing an arbitrary percentage tolerance after seeing outputs. Statuses distinguish supplied author-output agreement, paper-precision agreement, unresolved numerical deviations, and incomplete experiments. Exact normalization is mean(Read,Write)nJ×1000/16384 per run; no averaging across repeats. No source-level or physical GPU validation is claimed. Inherited NS-Cache CC BY-NC notices remain applicable; nothing is relicensed.
