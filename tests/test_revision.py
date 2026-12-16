"""Regression checks for the 0.3.0 candidate and original 0.2.7 fixture."""
import copy
import json
from pathlib import Path
import unittest
from decimal import Decimal

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = json.loads((ROOT / 'build/mrv-pod.schema.json').read_text())
        cls.supplied = json.loads((ROOT / 'tests/fixtures/chad-2026-11-05/mrv-pod.schema.json').read_text())
        cls.example = yaml.safe_load((ROOT / 'examples/Project-with-monitoring.yaml').read_text())

    def validator(self, schema):
        return jsonschema.validators.validator_for(schema)(
            schema, format_checker=jsonschema.FormatChecker())

    def test_versioned_shape_and_legacy_fixture(self):
        self.assertEqual(self.generated['version'], '0.3.0')
        self.assertIs(self.supplied['additionalProperties'], True)
        self.assertIs(self.generated['additionalProperties'], False)
        self.assertIn('Result', self.supplied['$defs'])
        self.assertNotIn('Result', self.generated['$defs'])
        self.assertIn('CalculatedValue', self.generated['$defs'])
        self.assertIn('CalculatedValueInput', self.generated['$defs'])
        self.assertNotIn('assessment_area', self.generated['properties'])
        monitoring = self.generated['$defs']['MonitoringScope']['properties']
        self.assertIn('calculated_values', monitoring)
        for removed in ('results', 'calculation_worksheet', 'hwp_worksheet',
                        'chain_of_custody_and_application_evidence'):
            self.assertNotIn(removed, monitoring)

    def test_schema_metaschema_and_example(self):
        for schema in (self.supplied, self.generated):
            jsonschema.validators.validator_for(schema).check_schema(schema)
        self.validator(self.generated).validate(self.example)

    def test_old_names_do_not_pass_new_validation(self):
        example = copy.deepcopy(self.example)
        monitoring = example['monitoring']
        monitoring['results'] = monitoring.pop('calculated_values')
        self.assertTrue(list(self.validator(self.generated).iter_errors(example)))
        monitoring['calculated_values'] = monitoring.pop('results')
        for calculated in monitoring['calculated_values']:
            for item in calculated.get('inputs', []):
                if item['kind'] == 'calculated_value':
                    item['kind'] = 'result'
        errors = list(self.validator(self.generated).iter_errors(example))
        self.assertTrue(any(error.validator == 'enum' for error in errors))

    def test_root_unknown_property_is_rejected(self):
        example = copy.deepcopy(self.example)
        example['unknown_property'] = 'typo'
        self.assertTrue(list(self.validator(self.generated).iter_errors(example)))

    def test_identifiers_are_required(self):
        for name in ('Project', 'ReportingPeriod', 'MonitoringPlan', 'StaticValue', 'Measurement', 'CalculatedValue'):
            definition = self.generated if name == 'Project' else self.generated['$defs'][name]
            self.assertIn('id', definition['required'], name)

    def test_example_references_and_acyclic_results(self):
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
            self.assertNotIn(key, ancestors, 'Cyclic result inputs')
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
