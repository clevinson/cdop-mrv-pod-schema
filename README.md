# CDOP MRV pod schema

Version 0.3.0 is a testing candidate for the CDOP pod’s monitoring, reporting
and verification (MRV) work. It describes project information, reporting periods,
monitoring plans, supporting evidence, and three kinds of monitoring data:
static values, measurements, and calculated values.

[Browse the documentation](https://clevinson.github.io/cdop-mrv-pod-schema/)
for field descriptions and required information. The
[LinkML schema](schema/mrv-pod.yaml) defines the data structure, and the
[worked example](examples/Project-with-monitoring.yaml) shows how to use it.

## Validate and build

```sh
uv sync --locked
make validate docs
```

The build generates a JSON Schema at `build/mrv-pod.schema.json` and
documentation at `build/site/`.
