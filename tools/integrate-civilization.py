"""Verify the owner package and project one lossless English source ledger."""

import argparse
import csv
import hashlib
import json
import re
from decimal import Decimal, ROUND_CEILING, localcontext
from pathlib import Path


DATASET_ID = 'RELTRONLAND-INTEGRATED-CHAT-DATASET-20261205-V1.2.0'
DATASET_SHA = '78fd275d4e2216d9947de51cda05cf5b0417639f2bbb74490d7ba6b1f14769e9'
DOMAINS = dict(zip(
    ('Governance & Diplomacy', 'Species & Ancestry', 'Spatial 3D', 'Economy', 'Structure',
     'Mobility', 'Energy', 'Resources & Environment', 'Connectivity', 'Resilience', 'Security',
     'Worlds', 'History', 'Methodology'),
    ('governance', 'species', 'spatial', 'economy', 'structure', 'mobility', 'energy', 'resources',
     'connectivity', 'resilience', 'security', 'worlds', 'history', 'methodology'),
))
SOURCE_DESCRIPTIONS = {
    'chat.v01_v04': 'Early RVCM conversation and detailed V0.4 summary',
    'chat.v05_partial': 'Early RVCM V0.5–V0.5.2 discussion, with only aggregate figures recovered',
    'chat.aviation': 'Extended RVCM V0.5.2 airfields, DSNG, RSC, water and energy',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'Duplicate JSON field')
    return result


class NumericToken(str):
    """A source number kept as its original JSON lexeme, even above JS safe integer range."""


def verify_package(root):
    files = {}
    for line in (root / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        entry = re.fullmatch(r'([a-f0-9]{64})  ([\w./-]+)', line, flags=re.ASCII)
        require(entry is not None, 'Invalid checksum entry')
        expected, name = entry.groups()
        file = (root / name).resolve()
        require(root in file.parents and file.is_file() and file == root / name and name not in files,
                f'Unconfined or duplicate input: {name}')
        require(digest(file.read_bytes()) == expected, f'Checksum mismatch: {name}')
        files[name] = expected
    require(len(files) == 129 and files.get('dataset.json') == DATASET_SHA, 'Unknown dataset package')
    actual = {file.relative_to(root).as_posix() for file in root.rglob('*') if file.is_file()}
    require(actual == set(files) | {'SHA256SUMS.txt'}, 'Package file inventory mismatch')
    raw = (root / 'dataset.json').read_text(encoding='utf-8')
    standard = json.loads(raw, object_pairs_hook=unique_object)
    for name, rows in standard['tables'].items():
        fields = list(dict.fromkeys(key for row in rows for key in row))
        with (root / 'tables' / f'{name}.csv').open(encoding='utf-8-sig', newline='') as file:
            reader = csv.DictReader(file)
            require(reader.fieldnames == fields, f'CSV columns differ: {name}')
            require(list(reader) == [
                {key: '' if row.get(key) is None else str(row[key]) for key in fields} for row in rows
            ], f'CSV rows differ: {name}')
    return json.loads(raw, parse_int=NumericToken, parse_float=NumericToken, object_pairs_hook=unique_object), files


def routing(spec, appendix, row_pattern):
    section = spec.split(f'## Appendix {appendix} ', 1)[1].split('\n## Appendix ', 1)[0]
    result = {}
    domain = None
    for line in section.splitlines():
        if line.startswith('### '):
            title = re.sub(r'^[A-Z]\.\d+ ', '', line[4:].split(' — ', 1)[0])
            domain = DOMAINS[title]
        match = re.fullmatch(row_pattern, line)
        if match:
            identity, submodel, check = match.groups()
            require(domain and identity not in result, f'Duplicate or unrouted source identity: {identity}')
            result[identity] = (domain, submodel, check)
    return result


def verify_recorded_operands(rows):
    ids = set()
    for row in rows:
        identifier = row['id']
        require(identifier not in ids, f'Duplicate validation ID: {identifier}')
        ids.add(identifier)
        computed, expected, relative = (Decimal(row[key]) for key in ('computed', 'expected', 'relative_tolerance'))
        absolute = relative if abs(expected) >= 1 else Decimal('1e-12')
        require(relative >= 0 and abs(computed - expected) <= max(absolute, relative * max(abs(computed), abs(expected))),
                f'Recorded operands disagree: {identifier}')
    return len(ids)


def conditional_receipt(tables, metrics, *, target_id, unit, model_version, period, formula_id, expression,
                        result, inputs, dependencies, checks, engineering_limit, scoped_decision=None):
    index, row = metrics[target_id]
    require(row['status'] == 'DISCOVERY' and row['unit'] == unit and isinstance(row['value'], NumericToken)
            and Decimal(row['value']) == result, f'Invalid conditional result: {target_id}')
    formula_index, formula = next((i, entry) for i, entry in enumerate(tables['formula_registry'])
                                  if entry['formula_id'] == formula_id)
    require(formula['unit'] == unit and formula['expression'] == expression, f'Source formula changed: {formula_id}')
    registries = [entry for entry in tables['models'] if f"{entry['model_id']} {entry['version']}" == model_version]
    require(len(registries) == 1, f'Model version lacks source authority: {model_version}')
    model = registries[0]
    if scoped_decision is None:
        require(model['status'] == 'RATIFIED', f'Model version lacks source authority: {model_version}')
    else:
        require(model['model_status'] == 'MIXED_STATUS' and model['status'] == 'HISTORICAL'
                and formula['model'] == model['model_id'] and scoped_decision in formula['dependency_keys'].split(';')
                and any(entry['decision_id'] == scoped_decision and entry['model'] == model['model_id']
                        and entry['status'] == 'RATIFIED' for entry in tables['ratifications']),
                f'Model version lacks scoped source authority: {model_version} {scoped_decision}')
    receipt = {
        'authorization_id': 'RS-IC-MATH-RAT-001', 'source_dataset_id': DATASET_ID,
        'source_dataset_sha256': DATASET_SHA, 'metric_id': target_id, 'model_version': model_version,
        'source_pointer': f'/tables/metrics/{index}/value', 'source_status': row['status'],
        'effective_status': 'DERIVED_RATIFIED', 'value_kind': 'CONDITIONAL_DESIGN', 'unit': unit,
        'decimal_result': str(result.normalize()), 'period': period, 'formula_id': formula_id,
        'formula_pointer': f'/tables/formula_registry/{formula_index}', 'inputs': inputs,
        'dependency_pointers': dependencies, 'checks': checks, 'engineering_limit': engineering_limit,
    }
    receipt['ratification_id'] = 'rs-ic-' + digest(json.dumps(receipt, sort_keys=True).encode())[:24]
    return receipt


def verify_monitoring_traffic(tables, metrics, metric):
    nodes, node_pointer = metric('RPDIN.monitoring_nodes', 'node', 'RATIFIED')
    rate, rate_pointer = metric('RPDIN.raw_node_bps', 'bit/s/node', 'DISCOVERY')
    fraction, fraction_pointer = metric('RPDIN.forwarded_fraction', 'fraction', 'DISCOVERY')
    require(nodes == nodes.to_integral_value() and nodes > 0
            and rate == Decimal('1e10') and fraction == Decimal('0.01'), 'Monitoring traffic premises changed')
    raw, raw_pointer = metric('RPDIN.raw_bps', 'bit/s', 'DISCOVERY')
    require(nodes * rate == raw, 'Monitoring raw traffic does not reconcile')
    forwarded = raw * fraction
    zones = tables['environmental_monitoring']
    require(len({row['zone'] for row in zones}) == len(zones) and
            sum(Decimal(row['nodes']) for row in zones) == nodes, 'Monitoring node inventory does not reconcile')
    for row in zones:
        zone_nodes = Decimal(row['nodes'])
        require(zone_nodes >= 0 and zone_nodes == zone_nodes.to_integral_value()
                and zone_nodes * rate == Decimal(row['raw_bps'])
                and zone_nodes * rate * fraction == Decimal(row['forwarded_bps']),
                f"Monitoring traffic does not reconcile for {row['zone']}")
    network_rows = tables['network_backbone_reconciliation']
    network = {row['component']: Decimal(row['bps']) for row in network_rows}
    require(len(network) == len(network_rows), 'Duplicate backbone accounting component')
    required = sum(network[key] for key in ('base_busy_hour', 'CCTV_metadata', 'cyber_telemetry')) + forwarded
    capacity, _ = metric('RGTNM.single_backbone_capacity', 'bit/s', 'DERIVED_RATIFIED')
    recorded_required, _ = metric('RGTNM.single_required_with_RPDIN', 'bit/s', 'DISCOVERY')
    # The input records store modeled network totals as binary doubles. One ULP at
    # the recorded 6.3e19 bit/s magnitude is 8192 bit/s.
    require(network['RPDIN_telemetry'] == forwarded and network['provisioned_single'] == capacity
            and network['required_single'] == recorded_required
            and abs(required - network['required_single']) <= Decimal(8192) and required <= capacity,
            'Forwarded monitoring traffic does not reconcile with the single-path design budget')
    common = {
        'unit': 'bit/s', 'model_version': 'RPDIN V0.2', 'period': 'per second at continuous modeled traffic rates',
        'formula_id': 'F78', 'expression': 'nodes*1e10;raw*.01',
        'engineering_limit': 'Modeled rates and screening-only backbone capacity. No measured traffic, rollout, or failover performance was verified.',
    }
    return [
        conditional_receipt(tables, metrics, target_id='RPDIN.raw_bps', result=nodes * rate,
                            inputs={'nodes': str(nodes), 'raw_bit_per_second_per_node': str(rate)},
                            dependencies=[node_pointer, rate_pointer],
                            checks=['decimal-equality', 'node-count-times-rate', 'zone-node-and-traffic-closure'], **common),
        conditional_receipt(tables, metrics, target_id='RPDIN.forwarded_bps', result=forwarded,
                            inputs={'raw_bit_per_second': str(raw), 'forwarded_fraction': str(fraction)},
                            dependencies=[raw_pointer, fraction_pointer],
                            checks=['decimal-equality', 'forwarded-fraction', 'zone-node-and-traffic-closure',
                                    'single-backbone-path-budget'], **common),
    ]


def verify_continuity_reserves(tables, metrics, metric):
    horizon, horizon_pointer = metric('RCCM.survival_horizon', 'day', 'RATIFIED')
    require(horizon == 90, 'RCCM creator-ratified 90-day horizon differs')
    scenarios = {row['scenario']: row for row in tables['continuity_reserves']}
    require(len(tables['continuity_reserves']) == 2 and set(scenarios) == {'actual', 'design'},
            'RCCM population scenarios are incomplete or overlap')
    require(Decimal(scenarios['actual']['population']) <= Decimal(scenarios['design']['population']),
            'RCCM design population is smaller than the actual population')
    models = (
        ('water', 'L/person/day', 'km3', 'F45', 'population*liters_per_day*days/1e12',
         'water_km3', Decimal('1e12'), Decimal(15)),
        ('food', 'kg/person/day', 'tonne', 'F46', 'population*kg_per_day*days/1000',
         'dry_food_tonne', Decimal(1000), Decimal('0.6')),
    )
    receipts = []
    for scenario, status in (('actual', 'CANON_BASELINE'), ('design', 'RATIFIED')):
        row = scenarios[scenario]
        population, population_pointer = metric(f'BASE.population_{scenario}', 'person', status)
        require(population > 0 and population == population.to_integral_value()
                and Decimal(row['population']) == population and Decimal(row['days']) == horizon,
                f'RCCM {scenario} population or civil period does not reconcile')
        for commodity, rate_unit, unit, formula, expression, output, conversion, expected_rate in models:
            rate, rate_pointer = metric(f'RCCM.{commodity}_daily_per_person', rate_unit, 'DISCOVERY')
            require(rate == expected_rate, f'RCCM stated {commodity} premise changed')
            result = population * rate * horizon / conversion
            require(Decimal(row[output]) == result, f'RCCM {scenario} {commodity} reserve does not reconcile')
            receipts.append(conditional_receipt(
                tables, metrics, target_id=f'RCCM.{commodity}_90d_{scenario}', unit=unit, model_version='RCCM V0.2',
                period=f'90 civil days for the {scenario} population scope', formula_id=formula, expression=expression,
                result=result, inputs={'population': str(population), 'days': str(horizon),
                                       'daily_per_person': str(rate), 'unit_divisor': str(conversion)},
                dependencies=[population_pointer, horizon_pointer, rate_pointer],
                checks=['decimal-equality', 'distinct-population-scenario', 'person-day-unit-conversion',
                        'continuity-reserves-table-parity', 'owner-decision-R15-B'],
                engineering_limit='Conditional total at the supplied ration rate. This does not establish nutritional adequacy, available inventory, or delivery.',
                scoped_decision='R15-B',
            ))
    return receipts


def verify_intervention_complexes(tables, metrics, metric):
    complexes, complexes_pointer = metric('RATES.complexes', 'facility', 'RATIFIED')
    cities = tables['cities_governance']
    require(len(cities) == 3 and {row['type'] for row in cities} == {'private', 'regional_public', 'central_public'},
            'City governance groups are incomplete or overlap')
    require(all(isinstance(row['nodes'], NumericToken) for row in cities), 'City counts must be source numbers')
    counts = [Decimal(row['nodes']) for row in cities]
    require(all(count.is_finite() and count > 0 and count == count.to_integral_value() for count in counts),
            'City counts must be positive integers')
    city_count = sum(counts)
    result = complexes / city_count
    require(complexes == 24000 and result == 10 and any(
                row['decision_id'] == 'ND5-B' and row['model'] == 'RATES' and row['status'] == 'RATIFIED'
                and row['decision'] == '24000 intervention complexes; mean ten per city'
                for row in tables['ratifications']), 'Intervention complex count conflicts with owner decision ND5-B')
    city_inputs = {row['type'] + '_cities': str(count) for row, count in zip(cities, counts)}
    return conditional_receipt(
        tables, metrics, target_id='RATES.complexes_per_city', unit='facility/city', model_version='RATES V0.2',
        period='national design inventory', formula_id='F79', expression='complexes/cities',
        result=result, inputs={'complexes': str(complexes), **city_inputs},
        dependencies=[complexes_pointer, *(f'/tables/cities_governance/{i}/nodes' for i in range(len(cities)))],
        checks=['decimal-equality', 'distinct-city-governance-groups', 'facility-per-city', 'owner-decision-ND5-B'],
        engineering_limit='National design mean. The calculation does not establish site distribution or deployment feasibility.',
    )


def verify_cyber_telemetry(tables, metrics, metric):
    population, population_pointer = metric('BASE.population_design', 'person', 'RATIFIED')
    busy, busy_pointer = metric('RGTNM.busy_hour_design', 'bit/s', 'DISCOVERY')
    fraction, fraction_pointer = metric('RCDSM.telemetry_fraction', 'fraction', 'RATIFIED')
    backbone, _ = metric('RGTNM.single_backbone_capacity', 'bit/s', 'DERIVED_RATIFIED')
    design_rows = [row for row in tables['network_traffic'] if row['scenario'] == 'design']
    require(len(design_rows) == 1 and population > 0 and population == population.to_integral_value(),
            'Design network population scope differs')
    row = design_rows[0]
    concurrent = population / 5
    payload = concurrent * 10**8
    require(Decimal(row['population']) == population and Decimal(row['concurrent_users']) == concurrent
            and Decimal(row['payload_bps']) == payload
            and Decimal(row['with_overhead_bps']) == payload * Decimal('1.25') == busy
            and Decimal(row['provisioned_bps']) == 2 * backbone,
            'Design traffic and installed backbone do not reconcile')
    result = busy * fraction
    reconciliation = {item['component']: Decimal(item['bps']) for item in tables['network_backbone_reconciliation']}
    require(len(reconciliation) == len(tables['network_backbone_reconciliation'])
            and fraction == Decimal('0.005') and reconciliation['base_busy_hour'] == busy
            and reconciliation['cyber_telemetry'] == result and
            busy + result < reconciliation['required_single'] <= backbone, 'Design cyber telemetry budget differs')
    return conditional_receipt(
        tables, metrics, target_id='RCDSM.telemetry_design', unit='bit/s', model_version='RCDSM V0.2',
        period='design population busy hour', formula_id='F57', expression='busy_hour*0.005', result=result,
        inputs={'design_population': str(population), 'busy_hour_bits_per_second': str(busy),
                'telemetry_fraction': str(fraction)},
        dependencies=[population_pointer, busy_pointer, fraction_pointer],
        checks=['decimal-equality', 'design-baseline-with-overhead', 'distinct-telemetry-in-current-backbone'],
        engineering_limit='Conditional busy-hour allocation. This does not establish measured traffic or network availability.',
        scoped_decision='R24-B',
    )


def verify_orbital_panel_material(tables, metrics, metric):
    count, count_pointer = metric('ROTRN.main_peak_modules', 'module', 'RATIFIED')
    capacity, capacity_pointer = metric('IEVTN.capacity', 'PW', 'RATIFIED')
    sectors, sectors_pointer = metric('ROTRN.sectors', 'sector', 'RATIFIED')
    temperature, temperature_pointer = metric('ROTRN.temperature', 'K', 'RATIFIED')
    intensity, intensity_pointer = metric('ROTRN.material_intensity', 'kg/m2_emitting', 'RATIFIED')
    emissivity, emissivity_pointer = metric('ROTRN.emissivity', 'fraction', 'DISCOVERY')
    derating, derating_pointer = metric('ROTRN.derating', 'fraction', 'DISCOVERY')
    area, area_pointer = metric('ROTRN.emitting_area_module', 'km2', 'DISCOVERY')
    require(sectors == 6 and temperature == 320 and area == 100 and intensity == 5
            and emissivity == Decimal('0.9') and derating == Decimal('0.8')
            and capacity == 20 and count == 2082774, 'Orbital panel premises differ')
    flux = emissivity * derating * Decimal('5.670374419e-8') * temperature**4
    batch_capacity = flux * area * 10**6 * sectors / 10**15
    emergency = (capacity / batch_capacity).to_integral_value(rounding=ROUND_CEILING) * sectors
    inventory = {row['train']: row for row in tables['orbital_radiator_inventory']}
    require(len(inventory) == len(tables['orbital_radiator_inventory']) == 3
            and set(inventory) == {'normal_subset', 'main_peak', 'independent_emergency'},
            'Orbital train identities overlap or are incomplete')
    normal = Decimal(inventory['normal_subset']['modules'])
    main = inventory['main_peak']
    reserve = inventory['independent_emergency']
    require(0 < normal < count and Decimal(main['modules']) == count
            and Decimal(reserve['target_PW']) == capacity and Decimal(reserve['modules']) == emergency,
            'Orbital train scope or sector rounding differs')
    for row, modules in ((main, count), (reserve, emergency)):
        require(Decimal(row['modules_sector']) * sectors == modules and
                Decimal(row['emitting_km2']) == modules * area and
                Decimal(row['material_tonne']) == modules * area * 1000 * intensity,
                'Orbital panel area or material differs')
    total_area, total_area_pointer = metric('ROTRN.total_emitting_area', 'km2', 'DISCOVERY')
    total_count, _ = metric('ROTRN.total_modules', 'module', 'DISCOVERY')
    require(total_count == count + emergency and total_area == total_count * area,
            'Orbital total includes an overlapping train or differing area')
    scope = {'model_version': 'ROTRN V0.2', 'period': 'nominal thermal design inventory'}
    _, emergency_pointer = metric('ROTRN.emergency_modules', 'module', 'DISCOVERY')
    return [
        conditional_receipt(
            tables, metrics, target_id='ROTRN.emergency_modules', unit='module', formula_id='F69',
            expression='ceil(target_W/(flux*100e6)/6)*6', result=emergency,
            inputs={'nominal_target_PW': str(capacity), 'screening_flux_W_per_m2': str(flux),
                    'emitting_area_km2_per_module': str(area), 'independent_sectors': str(sectors)},
            dependencies=[capacity_pointer, sectors_pointer, temperature_pointer, emissivity_pointer,
                          derating_pointer, area_pointer],
            checks=['decimal-equality', 'nominal-capacity-sector-rounding', 'independent-emergency-train'],
            engineering_limit='Nominal module count under the stated flux model. It does not establish installed stock, physical feasibility, or 20 PW after sector loss.',
            **scope,
        ),
        conditional_receipt(
            tables, metrics, target_id='ROTRN.total_material', unit='tonne', formula_id='F70',
            expression='emitting_km2*1e6*5/1000', result=total_area * 1000 * intensity,
            inputs={'main_modules': str(count), 'emergency_modules': str(emergency),
                    'total_emitting_km2': str(total_area), 'mass_kg_per_emitting_m2': str(intensity)},
            dependencies=[count_pointer, emergency_pointer, area_pointer, total_area_pointer, intensity_pointer],
            checks=['decimal-equality', 'emitting-area-and-mass-parity', 'normal-subset-counted-once'],
            engineering_limit='Panel-only conditional material mass. Procurement, other orbital stock, and engineering feasibility remain unverified.',
            **scope,
        ),
    ]


def verify_essential_thermal_buffer(tables, metrics, metric):
    essential, essential_pointer = metric('RNESM_V02.essential_load', 'PW', 'DISCOVERY')
    fraction, fraction_pointer = metric('RNESM_V02.essential_fraction', 'fraction', 'DISCOVERY')
    delivery, delivery_pointer = metric('RNESM_V02.delivery_fraction', 'fraction', 'DISCOVERY')
    antimatter_eff, antimatter_pointer = metric('AMES.conversion_efficiency', 'fraction', 'DISCOVERY')
    fusion_eff, fusion_pointer = metric('ORBITAL_ENERGY.fusion_efficiency', 'fraction', 'DISCOVERY')
    hours, hours_pointer = metric('RTECM.emergency_buffer_hours', 'h', 'RATIFIED')
    flux, flux_pointer = metric('RTECM.atmospheric_flux_screen', 'W/m2', 'RATIFIED')
    direct_share, direct_pointer = metric('RTECM.direct_budget_share', 'fraction', 'RATIFIED')
    area, area_pointer = metric('SPATIAL.combined_domain', 'km2', 'DISCOVERY')
    capacity, capacity_pointer = metric('IEVTN.capacity', 'PW', 'RATIFIED')
    _, heat_pointer = metric('RTECM.emergency_heat', 'PW', 'DISCOVERY')
    _, transfer_pointer = metric('IEVTN.essential_transfer', 'PW', 'DISCOVERY')

    demand_rows = tables['energy_demand']
    demand = sum(Decimal(row['design_PW']) for row in demand_rows)
    mix = {row['source']: (i, Decimal(row['share'])) for i, row in enumerate(tables['generation_mix'])}
    anti_i, anti_share = mix['antimatter']
    fusion_i, fusion_share = mix['fusion']
    require(len({row['sector'] for row in demand_rows}) == len(demand_rows) == 7 and
            len(mix) == len(tables['generation_mix']) and sum(share for _, share in mix.values()) == 1 and
            (fraction, delivery, antimatter_eff, fusion_eff, anti_share, fusion_share) ==
            tuple(map(Decimal, ('0.3', '0.9', '0.8', '0.5', '0.65', '0.18'))) and
            demand * fraction == essential, 'Essential demand or conversion inputs do not reconcile')

    gross = essential / delivery
    conversion = gross * (anti_share * (1 / antimatter_eff - 1) + fusion_share * (1 / fusion_eff - 1))
    heat = essential + conversion + gross * (1 - delivery)
    direct = flux * direct_share * area / 10**9
    transfer = heat - direct
    essential_row = next(row for row in tables['thermal_heat_balance'] if row['scenario'] == 'essential')
    nested_row = next(row for row in tables['disaster_continuity_energy'] if row['scenario'] == 'nested')
    stress_row = next(row for row in tables['disaster_continuity_energy'] if row['scenario'] == 'additional_stress')
    require(Decimal(essential_row['export_PW']) == 0 and Decimal(essential_row['domestic_PW']) == essential
            and Decimal(essential_row['modeled_heat_PW']) == heat
            and abs(Decimal(essential_row['direct_PW']) - direct) <= Decimal('1e-15')
            and Decimal(essential_row['offplanet_PW']) == transfer == Decimal(nested_row['emergency_transfer_PW'])
            and Decimal(nested_row['essential_PW']) == essential < Decimal(stress_row['essential_PW'])
            and 0 < transfer < capacity and hours == 1, 'Essential thermal scope or emergency buffer differs')

    period = 'essential load with nested monitoring and no exports'
    return [
        conditional_receipt(
            tables, metrics, target_id='RTECM.emergency_heat', unit='PW', model_version='RTECM V0.5',
            period=period, formula_id='F62',
            expression='D+G*(.65*(1/.8-1)+.18*(1/.5-1)+(1-delivery))', result=heat,
            inputs={'essential_PW': str(essential), 'gross_PW': str(gross), 'delivery_fraction': str(delivery),
                    'antimatter_share': str(anti_share), 'fusion_share': str(fusion_share),
                    'antimatter_efficiency': str(antimatter_eff), 'fusion_efficiency': str(fusion_eff)},
            dependencies=[essential_pointer, fraction_pointer, delivery_pointer, antimatter_pointer, fusion_pointer,
                          f'/tables/generation_mix/{anti_i}/share', f'/tables/generation_mix/{fusion_i}/share',
                          *(f'/tables/energy_demand/{i}/design_PW' for i in range(len(demand_rows)))],
            checks=['decimal-equality', 'seven-sector-essential-load', 'no-export-heat-accounting', 'scenario-isolation'],
            engineering_limit='Modeled heat from the stated essential scenario and conversion losses. This does not establish operating or climate limits.',
        ),
        conditional_receipt(
            tables, metrics, target_id='IEVTN.essential_transfer', unit='PW', model_version='IEVTN V0.1',
            period=period, formula_id='F65', expression='Q-direct', result=transfer,
            inputs={'modeled_heat_PW': str(heat), 'direct_screen_W_per_m2': str(flux),
                    'direct_share': str(direct_share), 'modeled_jurisdiction_km2': str(area)},
            dependencies=[heat_pointer, flux_pointer, direct_pointer, area_pointer, capacity_pointer],
            checks=['decimal-equality', 'direct-and-offplanet-rejection-closure', 'independent-emergency-capacity-screen'],
            engineering_limit='Single essential off-planet allocation under the stated atmospheric screen. Common-mode outage and actual atmospheric limits remain open.',
        ),
        conditional_receipt(
            tables, metrics, target_id='IEVTN.buffer_energy', unit='TWh_thermal', model_version='IEVTN V0.1',
            period='one civil hour at the nested essential off-planet load', formula_id='F74',
            expression='essential_offplanet_PW*1000*hours', result=transfer * 1000 * hours,
            inputs={'essential_offplanet_PW': str(transfer), 'hours': str(hours)},
            dependencies=[transfer_pointer, hours_pointer],
            checks=['decimal-equality', 'PW-hour-to-TWh', 'one-hour-thermal-buffer-only'],
            engineering_limit='Thermal energy sizing for one hour. Electrical storage and survival during a 90-day total Void outage remain separate.',
        ),
    ]


def independent_checks(tables, metrics, nccm):
    def metric(identifier, unit, status=None):
        index, row = metrics[identifier]
        require(row['unit'] == unit and isinstance(row['value'], NumericToken), f'Invalid operand: {identifier}')
        require(status is None or row['status'] == status, f'Unexpected authority: {identifier}')
        return Decimal(row['value']), f'/tables/metrics/{index}/value'

    residents, _ = metric('BASE.population_actual', 'person', 'CANON_BASELINE')
    nccm_row = next(row for row in nccm['countries_14'] if row['name'] == 'Reltronland')
    require(residents == Decimal(str(nccm_row['population_billion'])) * 10**9, 'NCCM resident scope conflict')
    require(sum(Decimal(row['actual_people']) for row in tables['habitats']) == residents and
            sum(Decimal(row['share']) for row in tables['habitats']) == 1, 'Habitat resident closure failed')

    load, _ = metric('RNESM_V02.domestic_actual', 'PW', 'DISCOVERY')
    sectors = tables['energy_demand']
    require({row['sector'] for row in sectors} == {'general', 'food', 'material', 'airfield', 'water',
            'aerospace_RSC', 'thermal_resilience'} and len(sectors) == 7, 'Energy sector identities changed')
    sector_total = sum(Decimal(row['actual_PW']) for row in sectors)
    require(abs(sector_total - load) <= Decimal('1e-13'), 'RNESM sector demand closure failed')
    mix = tables['generation_mix']
    require(sum(Decimal(row['share']) for row in mix) == 1, 'Generation shares fail closure')
    supply, _ = metric('RNESM_V02.gross_available', 'PW', 'DISCOVERY')
    require(all(abs(supply * Decimal(row['share']) - Decimal(row['available_gross_PW'])) <= Decimal('1e-13')
                for row in mix), 'Generation share fails gross available capacity reconciliation')

    peak, _ = metric('RTECM.peak_generation_gross', 'PW', 'DISCOVERY')
    nameplate, _ = metric('RNESM_V02.nameplate', 'PW', 'DISCOVERY')
    firm_gate = next(row for row in tables['engineering_gate_status'] if row['gate'] == 'firm_peak_generation')
    require(supply < peak <= nameplate and firm_gate['result'] == 'OPEN', 'Firm peak screening scope changed')

    recovery_fraction, _ = metric('RTECM.recovery_fraction', 'fraction', 'RATIFIED')
    for row in tables['thermal_heat_balance']:
        def read(key):
            require(isinstance(row[key], NumericToken), f'Missing heat operand: {key}')
            return Decimal(row[key])

        heat = read('modeled_heat_PW')
        losses = sum(read(key) for key in ('antimatter_conversion_heat_PW', 'fusion_conversion_heat_PW', 'delivery_heat_PW'))
        require(abs(heat - read('domestic_PW') - losses) <= Decimal('1e-12'), 'Modeled thermal load does not close')
        require(abs(heat - read('direct_PW') - read('offplanet_PW')) <= Decimal('1e-12'), 'Thermal rejection does not close')
        require(abs(heat * recovery_fraction - read('recovery_internal_PW')) <= Decimal('1e-12'), 'Internal heat recovery does not close')
        require(abs(heat * 365 * 24 * 1000 - read('annual_heat_TWh')) <= Decimal('1e-6'), 'Annual thermal flow does not close')
        if row['cooling_total_PW'] is not None:
            cooling = sum(read(key) for key in ('heat_pump_PW', 'VTTB_PW', 'auxiliary_PW'))
            require(abs(cooling - read('cooling_total_PW')) <= Decimal('1e-12') and
                    abs(cooling + read('cooling_remaining_PW') - read('cooling_allowance_PW')) <= Decimal('1e-12'),
                    'Cooling power allowance does not close')

    main_modules, _ = metric('ROTRN.main_peak_modules', 'module', 'RATIFIED')
    emergency_modules, _ = metric('ROTRN.emergency_modules', 'module', 'DISCOVERY')
    total_modules, _ = metric('ROTRN.total_modules', 'module', 'DISCOVERY')
    module_area, _ = metric('ROTRN.emitting_area_module', 'km2', 'DISCOVERY')
    emitting_area, _ = metric('ROTRN.total_emitting_area', 'km2', 'DISCOVERY')
    panel_intensity, _ = metric('ROTRN.material_intensity', 'kg/m2_emitting', 'RATIFIED')
    panel_material, _ = metric('ROTRN.total_material', 'tonne', 'DISCOVERY')
    require(main_modules + emergency_modules == total_modules and total_modules * module_area == emitting_area and
            emitting_area * 10**6 * panel_intensity / 1000 == panel_material, 'Orbital panel geometry or material totals do not close')

    power, power_pointer = metric('RPDIN.routine_power', 'PW', 'RATIFIED')
    days, days_pointer = metric('BASE.civil_year', 'day', 'CANON_BASELINE')
    target, target_pointer = metric('RPDIN.annual_energy', 'TWh/year', 'DISCOVERY')
    formula_index = next(i for i, row in enumerate(tables['formula_registry'])
                         if row['model'] == 'RNESM' and row['output'] == 'routine RPDIN energy')
    formula = tables['formula_registry'][formula_index]
    require(formula['expression'] == '0.025*8760*1000', 'RPDIN source formula changed')
    require(any(row['model_id'] == 'RPDIN' and row['version'] == 'V0.2' and row['status'] == 'RATIFIED'
                for row in tables['models']), 'RPDIN model version lacks source authority')
    annual = power * days * 24 * 1000
    require(power == Decimal('0.025') and days == 365 and target == annual, 'RPDIN annual energy consistency failed')
    telecom, _ = metric('RNESM_V02.telecom_in_general', 'PW', 'DISCOVERY')
    general = next(row for row in sectors if row['sector'] == 'general')
    require(power + telecom <= Decimal(general['actual_PW']), 'Nested allowances exceed general demand')
    receipt = {
        'authorization_id': 'RS-IC-MATH-RAT-001', 'source_dataset_id': DATASET_ID,
        'source_dataset_sha256': DATASET_SHA,
        'metric_id': 'RPDIN.annual_energy', 'model_version': 'RPDIN V0.2', 'source_pointer': target_pointer,
        'source_status': 'DISCOVERY', 'effective_status': 'DERIVED_RATIFIED',
        'value_kind': 'CONDITIONAL_DESIGN', 'unit': 'TWh/year', 'decimal_result': str(annual.normalize()),
        'period': 'one 365-day civil year at continuous routine allocation',
        'formula_id': formula['formula_id'], 'formula_pointer': f'/tables/formula_registry/{formula_index}',
        'inputs': {'routine_PW': str(power), 'civil_days': str(days), 'hours_per_day': '24', 'TWh_per_PWh': '1000'},
        'dependency_pointers': [power_pointer, days_pointer],
        'checks': ['decimal-equality', 'power-times-duration', 'civil-calendar', 'model-version', 'nested-general-allowance'],
        'engineering_limit': 'Continuous allocation assumption. No measured usage or extra generation was verified.',
    }
    receipt['ratification_id'] = 'rs-ic-' + digest(json.dumps(receipt, sort_keys=True).encode())[:24]
    return [receipt, *verify_monitoring_traffic(tables, metrics, metric),
            *verify_continuity_reserves(tables, metrics, metric), verify_intervention_complexes(tables, metrics, metric),
            verify_cyber_telemetry(tables, metrics, metric), *verify_orbital_panel_material(tables, metrics, metric),
            *verify_essential_thermal_buffer(tables, metrics, metric)]


def project(package, spec, nccm):
    source, files = verify_package(package)
    require(source['metadata']['dataset_id'] == DATASET_ID, 'Dataset identity mismatch')
    tables = source['tables']
    table_routes = routing(spec, 'A', r'\| `([^`]+)` \| `([^`]+)` \| (\d+) \|')
    metric_routes = routing(spec, 'B', r'\| `([^`]+)` \| `([^`]+)` \| `([^`]+)` \|')
    metrics = {row['id']: (index, row) for index, row in enumerate(tables['metrics'])}
    require(len(table_routes) == 122 and set(table_routes) == set(tables), 'Table routing coverage failed')
    require(len(metrics) == len(tables['metrics']) == len(metric_routes) == 530 and set(metrics) == set(metric_routes),
            'Metric coverage or uniqueness failed')
    require(all(row['status'] == metric_routes[mid][2] for mid, (_, row) in metrics.items()), 'Metric source status changed')
    counts = {name: len(rows) for name, rows in tables.items()}
    require(sum(counts.values()) == 1886 and all(counts[name] == int(route[2]) == int(source['table_counts'][name])
            for name, route in table_routes.items()), 'Source record coverage failed')
    registry_counts = {'models': 61, 'unrecovered_detail_registry': 25, 'engineering_gate_status': 7,
                       'formula_registry': 86, 'ratifications': 61, 'dependency_graph': 37, 'invariants': 39,
                       'sources': 32, 'validation': 166, 'open_issues': 45}
    require(all(counts.get(name) == count for name, count in registry_counts.items()), 'A source registry is incomplete')

    source_ids = {row['id'] for row in tables['sources']}
    require(len(source_ids) == counts['sources'], 'Duplicate source ID')
    require(all(row.get('source_id') in source_ids for rows in tables.values() for row in rows if row.get('source_id')),
            'An input provenance reference is unresolved')
    validation = verify_recorded_operands(tables['validation'])
    ratifications = independent_checks(tables, metrics, nccm)
    for row in tables['sources']:
        if row['id'] in SOURCE_DESCRIPTIONS:
            row['description'] = SOURCE_DESCRIPTIONS[row['id']]
    source['metadata']['language'] = 'en'
    return {
        'schema_version': 'reltroner-civilization-source.v1', 'country_id': 'reltronland',
        'source': {'dataset_id': DATASET_ID, 'dataset_sha256': DATASET_SHA, 'file_sha256': files,
                   'original_language': 'id/en', 'source_owner': 'Reltroner/reltroner-studio'},
        'metadata': source['metadata'],
        'tables': {name: {'domain': table_routes[name][0], 'submodel': table_routes[name][1], 'rows': rows}
                   for name, rows in tables.items()},
        'metric_routes': {mid: {'domain': route[0], 'submodel': route[1]} for mid, route in metric_routes.items()},
        'validation': {'verified_recorded_operand_pairs': validation, 'independent_checks': [
            'reltronland-nccm-residents', 'habitat-resident-closure', 'rnesm-sector-sum', 'rnesm-generation-share-closure',
            'firm-peak-gap', 'thermal-load-rejection-and-recovery-closure', 'orbital-panel-module-area-material-identities',
            'monitoring-zone-traffic-and-backbone-budget',
            'continuity-water-and-food-reserve-scenario-parity',
            'intervention-complexes-city-cohort-and-owner-decision',
            'cyber-telemetry-design-baseline-and-single-backbone-budget',
            'orbital-panel-sector-rounding-and-nonoverlapping-material',
            'essential-thermal-scope-and-one-hour-buffer',
        ]},
        'ratification_events': ratifications,
    }


def encode(value):
    if isinstance(value, NumericToken):
        return {'decimal': str(value)}
    if isinstance(value, list):
        return [encode(item) for item in value]
    if isinstance(value, dict):
        return {key: encode(item) for key, item in value.items()}
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('specification', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--output', type=Path, help='Write a new verification copy instead of the default ledger')
    args = parser.parse_args()
    data = Path(__file__).resolve().parents[1] / 'data' / 'asthortera'
    nccm = json.loads((data / 'nccm-v6-active-cross-domain.json').read_text(encoding='utf-8'))
    with localcontext() as ctx:
        ctx.prec = 60
        result = project(args.package.resolve(), args.specification.read_text(encoding='utf-8'), nccm)
    output = args.output or data / 'reltronland-civilization-v1.2.0.json'
    raw = (json.dumps(encode(result), ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')
    if args.check:
        require(output.read_bytes() == raw, 'Tracked source ledger differs from verified projection')
    else:
        with output.open('xb') as stream:
            stream.write(raw)
    print(json.dumps({'tables': len(result['tables']), 'metrics': len(result['metric_routes']),
                      'sha256': digest(raw), 'ratifications': result['ratification_events']}))


if __name__ == '__main__':
    main()
