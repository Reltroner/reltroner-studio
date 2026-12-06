"""Independent regression fixtures for conditional RPDIN traffic ratification."""

import importlib.util
import unittest
from decimal import Decimal
from pathlib import Path


spec = importlib.util.spec_from_file_location(
    'integrate_civilization', Path(__file__).parents[1] / 'tools' / 'integrate-civilization.py',
)
integration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integration)


class MonitoringTrafficTest(unittest.TestCase):
    def setUp(self):
        inputs = {
            'RPDIN.monitoring_nodes': ('12359502', 'node', 'RATIFIED'),
            'RPDIN.raw_node_bps': ('10000000000', 'bit/s/node', 'DISCOVERY'),
            'RPDIN.forwarded_fraction': ('0.01', 'fraction', 'DISCOVERY'),
            'RPDIN.raw_bps': ('123595020000000000', 'bit/s', 'DISCOVERY'),
            'RPDIN.forwarded_bps': ('1235950200000000', 'bit/s', 'DISCOVERY'),
            'RGTNM.single_backbone_capacity': ('64000000000000000000', 'bit/s', 'DERIVED_RATIFIED'),
            'RGTNM.single_required_with_RPDIN': ('62815162574039030000', 'bit/s', 'DISCOVERY'),
        }
        self.metrics = {
            identifier: (index, {'unit': unit, 'value': integration.NumericToken(value), 'status': status})
            for index, (identifier, (value, unit, status)) in enumerate(inputs.items())
        }
        self.tables = {
            'formula_registry': [{'formula_id': 'F78', 'unit': 'bit/s', 'expression': 'nodes*1e10;raw*.01'}],
            'models': [{'model_id': 'RPDIN', 'version': 'V0.2', 'status': 'RATIFIED'}],
            'environmental_monitoring': [
                {'zone': 'fixture-a', 'nodes': '12359500', 'raw_bps': '123595000000000000',
                 'forwarded_bps': '1235950000000000'},
                {'zone': 'fixture-b', 'nodes': '2', 'raw_bps': '20000000000', 'forwarded_bps': '200000000'},
            ],
            'network_backbone_reconciliation': [
                {'component': 'base_busy_hour', 'bps': '62500000000000000000'},
                {'component': 'CCTV_metadata', 'bps': '1426623839037500'},
                {'component': 'cyber_telemetry', 'bps': '312500000000000000'},
                {'component': 'RPDIN_telemetry', 'bps': '1235950200000000'},
                {'component': 'required_single', 'bps': '62815162574039030000'},
                {'component': 'provisioned_single', 'bps': '64000000000000000000'},
            ],
        }

    def read_metric(self, identifier, unit, status):
        index, row = self.metrics[identifier]
        self.assertEqual((row['unit'], row['status']), (unit, status))
        return Decimal(row['value']), f'/tables/metrics/{index}/value'

    def generate(self):
        return integration.verify_monitoring_traffic(self.tables, self.metrics, self.read_metric)

    def test_receipts_are_repeatable_and_keep_conditional_authority(self):
        receipts = self.generate()
        self.assertEqual(receipts, self.generate())
        self.assertEqual([receipt['metric_id'] for receipt in receipts], ['RPDIN.raw_bps', 'RPDIN.forwarded_bps'])
        self.assertEqual([Decimal(receipt['decimal_result']) for receipt in receipts],
                         [123595020000000000, 1235950200000000])
        for receipt in receipts:
            self.assertEqual(receipt['source_status'], 'DISCOVERY')
            self.assertEqual(receipt['effective_status'], 'DERIVED_RATIFIED')
            self.assertEqual(receipt['value_kind'], 'CONDITIONAL_DESIGN')
        self.assertIn(receipts[0]['source_pointer'], receipts[1]['dependency_pointers'])

    def test_inconsistent_zone_is_rejected(self):
        self.tables['environmental_monitoring'][1]['forwarded_bps'] = '200000001'
        with self.assertRaisesRegex(ValueError, 'does not reconcile for fixture-b'):
            self.generate()

    def test_over_budget_or_mismatched_path_is_rejected(self):
        self.metrics['RGTNM.single_backbone_capacity'][1]['value'] = '60000000000000000000'
        self.tables['network_backbone_reconciliation'][-1]['bps'] = '60000000000000000000'
        with self.assertRaisesRegex(ValueError, 'single-path design budget'):
            self.generate()

    def test_changed_formula_and_missing_model_are_rejected(self):
        formula = self.tables['formula_registry'][0]
        expression = formula['expression']
        formula['expression'] = 'nodes*1e9;raw*.01'
        with self.assertRaisesRegex(ValueError, 'Source formula changed'):
            self.generate()
        formula['expression'] = expression
        self.tables['models'].clear()
        with self.assertRaisesRegex(ValueError, 'Model version lacks source authority'):
            self.generate()


if __name__ == '__main__':
    unittest.main()
