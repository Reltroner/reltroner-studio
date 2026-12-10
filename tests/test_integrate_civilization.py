"""Independent regression fixtures for conditional civilization calculations."""

import importlib.util
import json
import unittest
from copy import deepcopy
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


class ContinuityReservesTest(unittest.TestCase):
    def setUp(self):
        inputs = {
            'BASE.population_actual': ('500000000', 'person', 'CANON_BASELINE'),
            'BASE.population_design': ('1000000000', 'person', 'RATIFIED'),
            'RCCM.survival_horizon': ('90', 'day', 'RATIFIED'),
            'RCCM.water_daily_per_person': ('15', 'L/person/day', 'DISCOVERY'),
            'RCCM.food_daily_per_person': ('0.6', 'kg/person/day', 'DISCOVERY'),
            'RCCM.water_90d_actual': ('0.675', 'km3', 'DISCOVERY'),
            'RCCM.water_90d_design': ('1.35', 'km3', 'DISCOVERY'),
            'RCCM.food_90d_actual': ('27000000', 'tonne', 'DISCOVERY'),
            'RCCM.food_90d_design': ('54000000', 'tonne', 'DISCOVERY'),
        }
        self.metrics = {
            name: (index, {'value': integration.NumericToken(value), 'unit': unit, 'status': status})
            for index, (name, (value, unit, status)) in enumerate(inputs.items())
        }
        self.tables = {
            'formula_registry': [
                {'formula_id': 'F45', 'unit': 'km3', 'model': 'RCCM', 'dependency_keys': 'R15-B',
                 'expression': 'population*liters_per_day*days/1e12'},
                {'formula_id': 'F46', 'unit': 'tonne', 'model': 'RCCM', 'dependency_keys': 'R15-B',
                 'expression': 'population*kg_per_day*days/1000'},
            ],
            'models': [{'model_id': 'RCCM', 'version': 'V0.2', 'model_status': 'MIXED_STATUS',
                        'status': 'HISTORICAL'}],
            'ratifications': [{'decision_id': 'R15-B', 'model': 'RCCM', 'status': 'RATIFIED'}],
            'continuity_reserves': [
                {'scenario': 'actual', 'population': '500000000', 'days': '90',
                 'water_km3': '0.675', 'dry_food_tonne': '27000000'},
                {'scenario': 'design', 'population': '1000000000', 'days': '90',
                 'water_km3': '1.35', 'dry_food_tonne': '54000000'},
            ],
        }

    def read_metric(self, identifier, unit, status):
        index, row = self.metrics[identifier]
        self.assertEqual((row['unit'], row['status']), (unit, status))
        return Decimal(row['value']), f'/tables/metrics/{index}/value'

    def generate(self):
        return integration.verify_continuity_reserves(self.tables, self.metrics, self.read_metric)

    def test_scoped_reserves_keep_population_labels_and_receipts_stable(self):
        receipts = self.generate()
        self.assertEqual(receipts, self.generate())
        self.assertEqual({event['metric_id']: Decimal(event['decimal_result']) for event in receipts}, {
            'RCCM.water_90d_actual': Decimal('0.675'),
            'RCCM.food_90d_actual': Decimal('27000000'),
            'RCCM.water_90d_design': Decimal('1.35'),
            'RCCM.food_90d_design': Decimal('54000000'),
        })
        self.assertTrue(all(event['value_kind'] == 'CONDITIONAL_DESIGN' for event in receipts))

    def test_mismatched_reserve_and_unratified_owner_decision_fail_closed(self):
        self.tables['continuity_reserves'][1]['water_km3'] = '1.4'
        with self.assertRaisesRegex(ValueError, 'water reserve does not reconcile'):
            self.generate()
        self.tables['continuity_reserves'][1]['water_km3'] = '1.35'
        self.tables['ratifications'][0]['status'] = 'DISCOVERY'
        with self.assertRaisesRegex(ValueError, 'lacks scoped source authority'):
            self.generate()


class InterventionComplexesTest(unittest.TestCase):
    def setUp(self):
        self.metrics = {
            'RATES.complexes': (0, {'value': integration.NumericToken('24000'), 'unit': 'facility',
                                   'status': 'RATIFIED'}),
            'RATES.complexes_per_city': (1, {'value': integration.NumericToken('10.0'), 'unit': 'facility/city',
                                            'status': 'DISCOVERY'}),
        }
        self.tables = {
            'formula_registry': [{'formula_id': 'F79', 'unit': 'facility/city', 'expression': 'complexes/cities'}],
            'models': [{'model_id': 'RATES', 'version': 'V0.2', 'status': 'RATIFIED'}],
            'ratifications': [{'decision_id': 'ND5-B', 'model': 'RATES', 'status': 'RATIFIED',
                               'decision': '24000 intervention complexes; mean ten per city'}],
            'cities_governance': [
                {'type': 'private', 'nodes': integration.NumericToken('1800')},
                {'type': 'regional_public', 'nodes': integration.NumericToken('540')},
                {'type': 'central_public', 'nodes': integration.NumericToken('60')},
            ],
        }

    def generate(self):
        def metric(identifier, unit, status):
            index, row = self.metrics[identifier]
            self.assertEqual((row['unit'], row['status']), (unit, status))
            return Decimal(row['value']), f'/tables/metrics/{index}/value'

        return integration.verify_intervention_complexes(self.tables, self.metrics, metric)

    def test_mean_is_repeatable_and_points_to_original_city_counts(self):
        event = self.generate()
        self.assertEqual(event, self.generate())
        self.assertEqual(Decimal(event['decimal_result']), 10)
        self.assertEqual(event['value_kind'], 'CONDITIONAL_DESIGN')
        self.assertEqual(event['dependency_pointers'], [
            '/tables/metrics/0/value', '/tables/cities_governance/0/nodes',
            '/tables/cities_governance/1/nodes', '/tables/cities_governance/2/nodes',
        ])

    def test_conflicting_counts_or_source_authority_fail_closed(self):
        city = self.tables['cities_governance'][2]
        for changes, message in [
            ({'type': 'private'}, 'groups are incomplete or overlap'),
            ({'nodes': integration.NumericToken('60.5')}, 'positive integers'),
            ({'nodes': integration.NumericToken('61')}, 'conflicts with owner decision'),
            ({'nodes': '60'}, 'source numbers'),
        ]:
            with self.subTest(changes=changes):
                self.tables['cities_governance'][2] = {**city, **changes}
                with self.assertRaisesRegex(ValueError, message):
                    self.generate()
        self.tables['cities_governance'][2] = city
        self.tables['ratifications'][0]['status'] = 'DISCOVERY'
        with self.assertRaisesRegex(ValueError, 'conflicts with owner decision'):
            self.generate()


class DesignInventoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ledger = Path(__file__).resolve().parents[1] / 'data' / 'asthortera' / 'reltronland-civilization-v1.2.0.json'
        tables = json.loads(ledger.read_bytes())['tables']
        names = ('metrics', 'models', 'formula_registry', 'ratifications', 'network_traffic',
                 'network_backbone_reconciliation', 'orbital_radiator_inventory', 'energy_demand',
                 'generation_mix', 'thermal_heat_balance', 'disaster_continuity_energy')
        cls.source_tables = {
            name: [{key: integration.NumericToken(value['decimal']) if isinstance(value, dict) else value
                    for key, value in row.items()} for row in tables[name]['rows']]
            for name in names
        }

    def setUp(self):
        self.tables = deepcopy(self.source_tables)
        self.metrics = {row['id']: (i, row) for i, row in enumerate(self.tables['metrics'])}

    def metric(self, identifier, unit, status):
        index, row = self.metrics[identifier]
        self.assertEqual((row['unit'], row['status']), (unit, status))
        return Decimal(row['value']), f'/tables/metrics/{index}/value'

    def test_design_telemetry_reconciles_with_the_single_backbone(self):
        event = integration.verify_cyber_telemetry(self.tables, self.metrics, self.metric)
        self.assertEqual(Decimal(event['decimal_result']), 312500000000000000)
        design = next(row for row in self.tables['network_traffic'] if row['scenario'] == 'design')
        design['payload_bps'] = '1'
        with self.assertRaisesRegex(ValueError, 'traffic and installed backbone do not reconcile'):
            integration.verify_cyber_telemetry(self.tables, self.metrics, self.metric)

    def test_telemetry_requires_ratified_rate_and_matching_budget(self):
        ratio = self.metrics['RCDSM.telemetry_fraction'][1]
        ratio['value'] = '0.006'
        with self.assertRaisesRegex(ValueError, 'Design cyber telemetry budget differs'):
            integration.verify_cyber_telemetry(self.tables, self.metrics, self.metric)

    def test_panel_material_excludes_the_normal_subset_and_keeps_dependency(self):
        events = integration.verify_orbital_panel_material(self.tables, self.metrics, self.metric)
        self.assertEqual(events, integration.verify_orbital_panel_material(self.tables, self.metrics, self.metric))
        self.assertEqual([Decimal(event['decimal_result']) for event in events], [467184, 1274979000000])
        self.assertIn(events[0]['source_pointer'], events[1]['dependency_pointers'])
        total = self.metrics['ROTRN.total_modules'][1]
        total['value'] = str(2549958 + 1415640)
        with self.assertRaisesRegex(ValueError, 'overlapping train'):
            integration.verify_orbital_panel_material(self.tables, self.metrics, self.metric)

    def test_emergency_module_count_must_round_up_across_all_sectors(self):
        train = next(row for row in self.tables['orbital_radiator_inventory']
                     if row['train'] == 'independent_emergency')
        train['modules'] = '467178'
        with self.assertRaisesRegex(ValueError, 'sector rounding differs'):
            integration.verify_orbital_panel_material(self.tables, self.metrics, self.metric)

    def test_essential_heat_transfer_and_buffer_use_one_dependency_chain(self):
        receipts = integration.verify_essential_thermal_buffer(self.tables, self.metrics, self.metric)
        self.assertEqual(receipts, integration.verify_essential_thermal_buffer(self.tables, self.metrics, self.metric))
        self.assertEqual([Decimal(event['decimal_result']) for event in receipts],
                         list(map(Decimal, ('14.18410789875', '13.50000126675', '13500.00126675'))))
        self.assertIn(receipts[0]['source_pointer'], receipts[1]['dependency_pointers'])
        self.assertIn(receipts[1]['source_pointer'], receipts[2]['dependency_pointers'])

    def test_essential_buffer_rejects_exports_and_stress_scenario_mixup(self):
        essential = next(row for row in self.tables['thermal_heat_balance'] if row['scenario'] == 'essential')
        essential['export_PW'] = '6'
        with self.assertRaisesRegex(ValueError, 'Essential thermal scope'):
            integration.verify_essential_thermal_buffer(self.tables, self.metrics, self.metric)
        essential['export_PW'] = '0'
        nested, stress = self.tables['disaster_continuity_energy']
        nested['emergency_transfer_PW'] = stress['emergency_transfer_PW']
        with self.assertRaisesRegex(ValueError, 'Essential thermal scope'):
            integration.verify_essential_thermal_buffer(self.tables, self.metrics, self.metric)


if __name__ == '__main__':
    unittest.main()
