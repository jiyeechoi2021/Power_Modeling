# PRIVATE — LLMET author-reference reproduction

Non-public author correspondence was transcribed by the user. This reconstruction, its raw outputs and all derived comparisons must remain private. **No commit, push or public PR.** Original author config attachment/source revision/binary are not available. No private GPU measurement or coefficient is used.

One authorized condition only: RAM / 3nm / 64MiB / 16384bit / ReadLatency / 300K; no forced bank, ViewQuantization inactive. Two independent executions of this same condition check repeatability. Public model source is used read-only; objects/binaries/runtime/results all remain here. No parameter fitting or sensitivity sweep.

See [report](reports/experiment_report.md), [source/parser audit](reports/source_compatibility_audit.md), [validation](reports/validation.md), [raw runs](results/ram_runs.json), [normalization/comparison table](results/reference_comparison.csv), and [option-by-option audit](provenance/config_option_audit.csv). The original raw stdout/stderr/executed configs and metadata are retained in timestamped logs/ directories.

From this private directory, raw-only reanalysis and validation:

```bash
python3 scripts/analyze.py
python3 -m unittest discover -s tests -v
python3 scripts/manifest.py --check
```

`build.py` builds the unchanged public source into this directory. `run.py --timeout 1800` executes only the specified configuration and always creates a fresh attempt; it does not resume. Two actual runs already exist; do not run again just to analyze. The simulator source has no NSWiring handler: that transcribed option is silently ignored. No unsupported-option patch is made. Parser probe is an audit-only harness linked against the original InputParameter object, not another SRAM simulation. Source and license notices remain inherited, no relicensing (NS-Cache CC BY-NC).

Calculated value is exact arithmetic on rounded printed energies, not extra output precision. H-tree energy is a component, not an addend. Agreement with the author screenshot at printed precision does not establish the author's source version or validate GPU physical behavior/the exact paper value.

Directory resides outside the public repository with mode0700. It is private workspace storage, not a guarantee of external backup or permanent retention; retain a private copy if needed. No external/public artifacts are created by this workflow.
