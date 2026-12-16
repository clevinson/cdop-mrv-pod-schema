"""Check the current schema contract and the illustrative worked example."""
import copy
import json
from pathlib import Path
import unittest
from decimal import Decimal

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]


class SchemaContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads((ROOT / 'build/mrv-pod.schema.json').read_text())
        validator_class = jsonschema.validators.validator_for(cls.schema)
        validator_class.check_schema(cls.schema)
        cls.validator = validator_class(
            cls.schema, format_checker=jsonschema.FormatChecker())

    @staticmethod
    def read_example(name):
        return yaml.safe_load((ROOT / 'examples' / name).read_text())

    def test_current_schema_and_examples(self):
        self.assertEqual(self.schema['version'], '0.3.0')
        for name in ('Project-minimal.yaml', 'Project-with-monitoring.yaml'):
            with self.subTest(example=name):
                self.validator.validate(self.read_example(name))

    def test_contract_rejects_invalid_data_at_expected_paths(self):
        original = self.read_example('Project-with-monitoring.yaml')
        calc = ('monitoring', 'calculated_values', 0)
        measurement = ('monitoring', 'measurements', 0)
        cases = (
            ('missing project identifier', (), 'id', None, 'required', (), True),
            ('missing calculated output', calc, 'output', None, 'required', calc, True),
            ('missing output unit', calc + ('output',), 'unit', None, 'required',
             calc + ('output',), True),
            ('nonnumeric output value', calc + ('output',), 'value', {}, 'type',
             calc + ('output', 'value'), False),
            ('invalid input kind', calc + ('inputs', 0), 'kind', 'unrecognized', 'enum',
             calc + ('inputs', 0, 'kind'), False),
            ('malformed measurement timestamp', measurement, 'timestamp', 'not-a-timestamp',
             'format', measurement + ('timestamp',), False),
            ('unknown project field', (), 'typo_field', 'typo', 'additionalProperties',
             (), False),
            ('unknown monitoring field', ('monitoring',), 'typo_field', 'typo',
             'additionalProperties', ('monitoring',), False),
        )
        for name, parent, field, value, keyword, path, delete in cases:
            with self.subTest(case=name):
                example = copy.deepcopy(original)
                target = example
                for part in parent:
                    target = target[part]
                if delete:
                    del target[field]
                else:
                    target[field] = value
                errors = list(self.validator.iter_errors(example))
                self.assertEqual(
                    [(error.validator, tuple(error.absolute_path)) for error in errors],
                    [(keyword, path)],
                )
                if keyword in ('required', 'additionalProperties'):
                    self.assertIn(repr(field), errors[0].message)


class WorkedExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = yaml.safe_load(
            (ROOT / 'examples/Project-with-monitoring.yaml').read_text())

    def test_example_references_and_acyclic_calculated_values(self):
        p = self.example
        periods = {x['id'] for x in p['reporting_periods']}
        self.assertEqual(len(periods), len(p['reporting_periods']))
        self.assertIn(p['reporting']['current_period'], periods)
        self.assertIn(p['reporting']['initial_period'], periods)
        m = p['monitoring']
        pools = {kind: {x['id']: x for x in m[key]} for kind, key in (
            ('plan', 'monitoring_plans'), ('static', 'static_values'),
            ('measurement', 'measurements'), ('calculated_value', 'calculated_values'))}
        for kind, key in (('plan', 'monitoring_plans'), ('static', 'static_values'),
                          ('measurement', 'measurements'), ('calculated_value', 'calculated_values')):
            self.assertEqual(len(pools[kind]), len(m[key]), kind)
        for measurement in m['measurements']:
            self.assertIn(measurement['plan'], pools['plan'])
        for result in m['calculated_values']:
            self.assertIn(result['period'], periods)
            for item in result.get('inputs', []):
                self.assertIn(item['ref'], pools[item['kind']])
        def visit(key, ancestors):
            self.assertNotIn(key, ancestors, 'Cyclic calculated-value inputs')
            for item in pools['calculated_value'][key].get('inputs', []):
                if item['kind'] == 'calculated_value':
                    visit(item['ref'], ancestors | {key})
        for key in pools['calculated_value']:
            visit(key, set())

    def test_worked_example_arithmetic_to_declared_precision(self):
        m = self.example['monitoring']
        s = {x['id']: Decimal(str(x['value']['value'])) for x in m['static_values']}
        values = [Decimal(str(x['value']['value'])) for x in m['measurements']]
        mean = sum(values) / len(values)
        baseline = s['static-baseline-fuel'] * s['static-ef'] * s['static-fnrb']
        project = mean * s['static-ef'] * s['static-fnrb']
        expected = {'calc-project-fuel-mean': mean, 'calc-baseline-emissions': baseline,
                    'calc-project-emissions': project, 'calc-net-reduction': baseline - project}
        for result in m['calculated_values']:
            self.assertLessEqual(abs(Decimal(str(result['output']['value'])) - expected[result['id']]),
                                 Decimal('0.00005'))


if __name__ == '__main__':
    unittest.main()
