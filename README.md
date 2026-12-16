# CDOP MRV pod schemas

A draft set of shared data definitions for the CDOP pod's monitoring, reporting
and verification (MRV) work. It describes project information, monitoring plans
and results, and supporting evidence for discussion and review with the pod.

[Browse the documentation](https://clevinson.github.io/cdop-mrv-pod-schema/)
for field descriptions, required information, and examples.

The definitions use [LinkML](https://linkml.io/), a language for describing
structured data, and are kept in one [schema file](schema/mrv-pod.yaml).

## Current revision and build

The current LinkML source is the 0.3.0 testing candidate. It renames
`Result` / `ResultInput` to `CalculatedValue` / `CalculatedValueInput`,
`monitoring.results` to `monitoring.calculated_values`, and the corresponding
input kind `result` to `calculated_value`. It also removes the four
methodology-specific fields identified in the [0.2.7 import audit](docs/chad-update-audit.md).
Earlier examples and data using removed or renamed fields need migration.
The September workbook is historical; no 0.3.0 workbook comparison was performed.

```sh
uv sync --locked
make validate docs
```

JSON Schema is regenerated into `build/mrv-pod.schema.json` from LinkML; generated
schema and documentation are not committed. The September 22 workbook is retained
for history only. Existing 0.1.0 data must be migrated: typed quantities,
methodology objects, keyed reporting periods, and separate static/measurement/calculated-value
collections replace the earlier free-text and JSON-blob structures.
