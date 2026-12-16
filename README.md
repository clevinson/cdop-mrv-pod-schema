# CDOP MRV pod schema

Version 0.3.0 is the public testing candidate for monitoring, reporting, and
verification (MRV) data.

## Files to test with

- [JSON Schema](artifacts/mrv-pod.schema.json): use this to check a project JSON file.
- [Field reference workbook (.xlsx)](artifacts/MRV-schema-2026-12-10.xlsx): browse
  field definitions, types, and choices. The JSON Schema takes precedence for
  validation; it requires some IDs that the workbook labels optional.

On GitHub, open a file and choose **Download raw file** to save it. The other
starting points are the [minimal example](examples/Project-minimal.yaml), the
[worked example](examples/Project-with-monitoring.yaml), and the
[LinkML source](schema/mrv-pod.yaml).

## Check a project JSON file

Save the JSON Schema and your project file in the same folder. If you have
[uv](https://docs.astral.sh/uv/getting-started/installation/), open a terminal
in that folder and run (replace `my-project.json` with your filename):

```sh
uvx check-jsonschema --schemafile mrv-pod.schema.json my-project.json
```

No repository checkout is needed. The command reports validation errors and
where they occur in the project file.

### Using ChatGPT or Claude

No skill install is needed. Attach the JSON Schema and your project JSON in a
chat that can run code, then paste:

> Validate my project JSON against the attached JSON Schema. Run a Draft
> 2019-09 JSON Schema validator with format checks. Report each error and its
> field path. Don't change my file. If you can't run a validator, tell me
> instead of giving me a pass or fail.

## Build the docs from source

[Browse the hosted documentation](https://clevinson.github.io/cdop-mrv-pod-schema/).
To build it from this checkout:

```sh
uv sync --locked
make validate docs
```

The build generates the JSON Schema at `build/mrv-pod.schema.json` and checks
that it matches the testing download. The generated documentation is in
`build/site/`.
