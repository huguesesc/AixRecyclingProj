"""Independent disk validation of the v0.3 audit, with archived graph splitting.

Only qgis/v03/validation.json is refreshed. Historical data are opened read-only.
The producer is rerun once to prove byte and mtime idempotence of its five outputs.
"""
import ast
import csv
import gc
import hashlib
import io
import json
import math
import sqlite3
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import fiona
import networkx as nx
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely.geometry import Point, LineString, shape
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'qgis/v03'
BASE = ROOT / 'qgis/aix_recycling_access.gpkg'
V02 = ROOT / 'qgis/v02/aix_recycling_population_v02.gpkg'
TECHNICAL = ['audit.json', 'origins.csv', 'scenario_comparison.csv',
             'glass_sites.csv', 'source_hashes.json']


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def protected():
    result = {}
    for label, manifest, base in [
        ('original', ROOT / 'qgis/qa/input_hashes.json', ROOT),
        ('v02_delivery', ROOT / 'qgis/v02/qa/delivery_hashes.json', ROOT / 'qgis/v02')]:
        hashes = json.loads(manifest.read_text(encoding='utf-8'))
        for name, digest in hashes.items():
            assert sha((base / name).resolve()) == digest, name
        result[label] = len(hashes)
    return result


def csv_check(filename, expected):
    raw = (OUT / filename).read_bytes()
    actual = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    assert len(actual) == len(expected), filename
    fields = list(dict.fromkeys(k for r in expected for k in r))
    for a, e in zip(actual, expected):
        assert set(a) == set(fields)
        for key in fields:
            value = e.get(key)
            if value is None:
                assert a[key] == 'NULL', (filename, key)
            elif isinstance(value, bool):
                assert a[key] == str(value)
            elif isinstance(value, (int, float)):
                assert float(a[key]) == value
            elif isinstance(value, (dict, list)):
                assert json.loads(a[key]) == value
            else:
                assert a[key] == value
    assert '\ufffd' not in raw.decode('utf-8-sig')


def split_reference(segments, tree, origins, sites, ot, dt):
    """v0.2 graph-splitting method, with independent origin/destination cutoffs.

    Unlike production, this splits every physical edge at all accepted origin
    and destination projections, then routes on the reversed augmented graph.
    No endpoint-cost helper or result from the producer is used.
    """
    attachments, snaps, onodes, dnodes = defaultdict(list), {}, {}, {}
    def attach(p, key, cutoff, prefix):
        idx = int(tree.nearest(p))
        line = segments[idx][0]
        snaps[key] = p.distance(line)
        if snaps[key] > cutoff:
            return None
        node = prefix + key
        attachments[idx].append((line.project(p), node))
        return node
    for p, row in sites:
        dnodes[row['id']] = attach(p, row['id'], dt, 'dest:')
    for p, row in origins:
        onodes[row['origin_id']] = attach(p, row['origin_id'], ot, 'origin:')
    reverse = nx.DiGraph()
    for i, (line, e) in enumerate(segments):
        seq = [(0, e['node_a'])] + sorted(attachments.get(i, [])) + [(line.length, e['node_b'])]
        for (s, u), (t, v) in zip(seq, seq[1:]):
            if e['allow_ab']:
                reverse.add_edge(v, u, weight=max(0, t-s))
            if e['allow_ba']:
                reverse.add_edge(u, v, weight=max(0, t-s))
    for p, row in sites:
        node = dnodes[row['id']]
        if node is not None:
            reverse.add_edge('SOURCE', node, weight=snaps[row['id']])
    predecessors, distances = nx.dijkstra_predecessor_and_distance(reverse, 'SOURCE', weight='weight')
    result = {}
    for p, row in origins:
        key, node = row['origin_id'], onodes[row['origin_id']]
        d = distances.get(node)
        # Enumerate tied optimal destinations by walking the predecessor graph.
        pending, seen, nearest_destinations = [node] if d is not None else [], set(), set()
        while pending:
            n = pending.pop()
            if n in seen:
                continue
            seen.add(n)
            parents = predecessors.get(n, [])
            if 'SOURCE' in parents and n.startswith('dest:'):
                nearest_destinations.add(n.removeprefix('dest:'))
            pending.extend(p for p in parents if p != 'SOURCE')
        result[key] = (None if d is None else d + snaps[key],
            'ok' if d is not None else 'origin_connector_over_threshold' if node is None
            else 'no_route_to_retained_destination', nearest_destinations)
    return result


def main():
    start = time.perf_counter()
    report = {'status': 'RUNNING', 'executed_utc': datetime.now(timezone.utc).isoformat(),
              'command': '.venv\\Scripts\\python.exe -B scripts/validate_v03.py', 'checks': {}}
    checks = report['checks']
    checks['protected_before'] = protected()
    data = json.loads((OUT / 'audit.json').read_text(encoding='utf-8'))
    origins, results, sites = data['origins'], data['results'], data['glass_sites']
    assert (len(origins), len(results), len(sites)) == (104, 416, 350)
    origin_by_id = {o['origin_id']: o for o in origins}
    site_by_id = {s['id']: s for s in sites}
    keyed = {(r['origin_id'], r['origin_threshold_m'], r['destination_threshold_m']): r for r in results}
    assert len(origin_by_id) == 104 and len(site_by_id) == 350 and len(keyed) == 416
    assert {(r['origin_threshold_m'], r['destination_threshold_m']) for r in results} == {(25,25),(25,50),(50,25),(50,50)}
    for name, expected in [('origins.csv', origins), ('scenario_comparison.csv', results), ('glass_sites.csv', sites)]:
        csv_check(name, expected)
    assert sum(o['origin_kind'] == 'BAN_candidate_entrance' for o in origins) == 92
    assert all(o['type_position'] == 'entrée' for o in origins if o['origin_kind'] == 'BAN_candidate_entrance')
    assert all(o['population_allocated_to_origin'] is None for o in origins)
    assert all(o['cell_fiscal_ind'] is None for o in origins if o['origin_kind'] == 'BAN_candidate_entrance')
    assert all(o['field_status'] == 'NOT_VISITED' and o['legal_access'] == 'UNVERIFIED' for o in origins)
    checks['disk_counts_uniqueness_nulls_unicode_csv_json'] = 'PASS: 104 / 416 / 350; entrée round-trip'
    source_hashes = json.loads((OUT / 'source_hashes.json').read_text(encoding='utf-8'))
    assert source_hashes == data['source_hashes']
    for name, digest in source_hashes.items():
        assert sha(ROOT / name) == digest, name
    checks['source_hashes'] = len(source_hashes)
    for path in [BASE, V02]:
        with sqlite3.connect(path.as_uri()+'?mode=ro', uri=True) as c:
            assert c.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
            assert c.execute('SELECT count(*) FROM gpkg_geometry_columns WHERE srs_id!=2154').fetchone()[0] == 0
    checks['sqlite_integrity_and_layer_crs'] = 'PASS'

    # Independent source selection via Fiona, not the producer SQLite decoder.
    case_polygons = {}
    source_points, source_population = {}, {}
    for table in ['population_200m', 'grille_verre']:
        path = V02 if table == 'population_200m' else BASE
        with fiona.open(path, layer=table) as src:
            for f in src:
                p = dict(f['properties'])
                oid = p['origin_id'] if table == 'population_200m' else 'BASE:'+p['grid_id']
                if oid in origin_by_id:
                    case_polygons[oid] = shape(f['geometry'])
                    source_points[oid] = Point(p['x'], p['y'])
                    if table == 'population_200m':
                        source_population[oid] = p['ind']
    selected_ban, expected_counts = set(), Counter()
    with fiona.open(V02, layer='adresses_ban') as src:
        for f in src:
            p, attrs = shape(f['geometry']), dict(f['properties'])
            matching = [oid for oid, poly in case_polygons.items() if poly.covers(p)]
            if matching:
                oid = attrs['origin_id']
                selected_ban.add(oid)
                source_points[oid] = p
                for parent in matching:
                    expected_counts[origin_by_id[parent]['case_id']] += 1
                assert origin_by_id[oid]['nom_voie'] == attrs['nom_voie']
    assert len(case_polygons) == 12 and len(selected_ban) == 92
    assert selected_ban == {o['origin_id'] for o in origins if o['origin_kind'] == 'BAN_candidate_entrance'}
    assert all(origin_by_id[k]['cell_fiscal_ind'] == value for k, value in source_population.items())
    for oid, p in source_points.items():
        assert p.distance(Point(origin_by_id[oid]['x'], origin_by_id[oid]['y'])) < 1e-8
    checks['independent_fiona_selection'] = dict(BAN_by_case=dict(expected_counts), cells=12, BAN=92)
    with fiona.open(BASE, layer='reseau_calcul') as src:
        segments = [(shape(f['geometry']), dict(f['properties'])) for f in src]
    tree = STRtree([g for g, _ in segments])
    graph = nx.Graph()
    for line, e in segments:
        graph.add_edge(e['node_a'], e['node_b'])
    components, sizes = {}, {}
    for nodes in nx.connected_components(graph):
        cid = 'WCC:' + min(nodes)
        sizes[cid] = len(nodes)
        components.update({n: cid for n in nodes})
    assert len(sizes) == data['summary']['weak_component_count'] == 731
    assert graph.number_of_nodes() == data['summary']['physical_graph_nodes'] == 301806
    del graph
    transformer = Transformer.from_crs(2154, 4326, always_xy=True)
    max_snap_error = 0.
    for rec in origins + sites:
        p = Point(rec['x'], rec['y'])
        idx = int(tree.nearest(p))
        line, attrs = segments[idx]
        q = line.interpolate(line.project(p))
        max_snap_error = max(max_snap_error, abs(p.distance(line) - rec['snap_m']))
        assert q.distance(Point(rec['connector_x'], rec['connector_y'])) < 1e-8
        assert rec['segment_id'] == attrs['segment_id']
        assert rec['component_id'] == components[attrs['node_a']]
        assert rec['component_nodes'] == sizes[rec['component_id']]
        lon, lat = transformer.transform(p.x, p.y)
        assert abs(lon-rec['longitude']) < 1e-10 and abs(lat-rec['latitude']) < 1e-10
    assert max_snap_error < 1e-6
    checks['connector_and_component_verification'] = dict(max_snap_error_m=max_snap_error, weak_components=731)
    source_origins = [(source_points[o['origin_id']], {'origin_id': o['origin_id']}) for o in origins]
    with fiona.open(V02, layer='sites_routage_flux') as src:
        source_sites = [(shape(f['geometry']), dict(f['properties'])) for f in src if f['properties']['stream']=='Verre']
    max_reference_error, reference_times = 0., {}
    for ot, dt in [(50,50),(25,50),(50,25),(25,25)]:
        tick = time.perf_counter()
        reference = split_reference(segments, tree, source_origins, source_sites, ot, dt)
        for oid, (d, status, optimal_sites) in reference.items():
            r = keyed[oid, ot, dt]
            assert status == r['status'] and (d is None) == (r['network_m'] is None)
            if d is not None:
                max_reference_error = max(max_reference_error, abs(d-r['network_m']))
                assert r['destination_id'] in optimal_sites, (oid, r['destination_id'], optimal_sites)
            assert r['class_code'] == (7 if d is None else sum(d >= t for t in [100,250,500,750,1000,2000]))
        reference_times[f'o{ot}_d{dt}'] = round(time.perf_counter()-tick, 3)
        del reference
        gc.collect()
    assert max_reference_error < 1e-6
    checks['independent_graph_splitting_416_rows'] = dict(max_error_m=max_reference_error, seconds=reference_times)
    # Extract only unmodified function definitions from the archived builder.
    # No top-level mkdir, imports, main or writes in that module are executed.
    tree_ast = ast.parse((ROOT/'scripts/v02/build_analysis.py').read_text(encoding='utf-8'))
    definitions = [n for n in tree_ast.body if isinstance(n, ast.FunctionDef) and n.name in ['category','solve']]
    assert len(definitions) == 2
    scope = dict(defaultdict=defaultdict, nx=nx, cKDTree=cKDTree,
                 fiona=fiona, shape=shape, BASE=BASE, THRESH=[100,250,500,750,1000,2000], LineString=LineString)
    exec(compile(ast.Module(body=definitions, type_ignores=[]), '<archived-v02-functions-only>', 'exec'), scope)
    tick = time.perf_counter()
    archived_sites = [(p, {k: r[k] for k in ['id','stream','member_ids','inside_aix','address']})
                      for p, r in source_sites]
    archived_rows, _, _ = scope['solve'](segments, tree, source_origins, 'Verre', archived_sites, max_snap=50)
    archived_error = 0.
    for p, r in archived_rows:
        saved = keyed[r['origin_id'],50,50]
        assert r['status'].replace('snap_over_50m','origin_connector_over_threshold') == saved['status']
        assert (r['network_m'] is None) == (saved['network_m'] is None)
        if r['network_m'] is not None:
            archived_error = max(archived_error, abs(r['network_m']-saved['network_m']))
    assert archived_error < 1e-6
    checks['unmodified_archived_v02_solver_50_50'] = dict(max_error_m=archived_error, seconds=round(time.perf_counter()-tick,3))
    with sqlite3.connect(V02.as_uri()+'?mode=ro', uri=True) as c:
        c.row_factory = sqlite3.Row
        stored = {r['origin_id']: dict(r) for r in c.execute("SELECT * FROM distances_origines WHERE stream='Verre'") if r['origin_id'] in origin_by_id}
    for r in results:
        previous = stored[r['origin_id']]
        for oldkey, newkey in [('network_m','v02_network_m'),('status','v02_status'),('class_code','v02_class_code'),('snap_m','v02_snap_m'),('segment_id','v02_segment_id'),('boundary_uncertain','v02_boundary_uncertain'),('omitted_site_uncertain','v02_omitted_site_uncertain')]:
            assert r[newkey] == previous[oldkey]
        d = r['network_m']
        assert r['distance_delta_m'] == (None if d is None or previous['network_m'] is None else d-previous['network_m'])
        assert r['status_changed'] == (r['status'] != r['v02_status_normalized'])
        assert r['class_changed'] == (r['class_code'] != previous['class_code'])
        if d is None:
            assert r['destination_id'] is None and r['destination_snap_m'] is None
        else:
            dest = site_by_id[r['destination_id']]
            assert dest['snap_m'] <= r['destination_threshold_m']
            assert r['origin_snap_m'] <= r['origin_threshold_m']
            assert r['destination_snap_m'] == dest['snap_m']
            for key in ['x','y','connector_x','connector_y','segment_id']:
                assert r['destination_'+key] == dest[key]
            assert d + 1e-6 >= Point(origin_by_id[r['origin_id']]['x'], origin_by_id[r['origin_id']]['y']).distance(Point(dest['x'], dest['y']))
    losses, destination_changes = [], []
    for oid in origin_by_id:
        for dt in [25,50]:
            loose, strict = keyed[oid,50,dt], keyed[oid,25,dt]
            if origin_by_id[oid]['snap_m'] <= 25:
                assert loose['network_m'] == strict['network_m'] and loose['status'] == strict['status']
            else:
                assert strict['status'] == 'origin_connector_over_threshold' and strict['network_m'] is None
            if loose['network_m'] is not None and strict['network_m'] is None and dt == 50:
                losses.append(oid)
        for ot in [25,50]:
            loose, strict = keyed[oid,ot,50], keyed[oid,ot,25]
            if strict['network_m'] is not None:
                assert loose['network_m'] is not None and strict['network_m'] + 1e-6 >= loose['network_m']
            if loose['network_m'] != strict['network_m']:
                destination_changes.append([oid, ot])
    assert len(losses) == 3 and not destination_changes
    checks['threshold_decomposition_and_monotonicity'] = dict(origin_only_new_missing_ids=losses, destination_only_changes=destination_changes)
    assert not data['summary']['expected_checkpoint_discrepancies']
    checks['protected_after'] = protected()
    before = {n: (sha(OUT/n), (OUT/n).stat().st_mtime_ns) for n in TECHNICAL}
    tick = time.perf_counter()
    command = [sys.executable, '-B', str(ROOT/'scripts/audit_v03.py')]
    rerun = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True)
    after = {n: (sha(OUT/n), (OUT/n).stat().st_mtime_ns) for n in TECHNICAL}
    assert before == after
    rerun_result = json.loads(rerun.stdout)
    assert rerun_result['created'] == [] and rerun_result['unchanged'] == 5
    checks['producer_cli_idempotence'] = dict(command=command, seconds=round(time.perf_counter()-tick,3),
        byte_and_mtime_unchanged=True, stdout=rerun_result, stderr=rerun.stderr)
    checks['protected_after_cli_rerun'] = protected()
    report.update(status='PASS', elapsed_seconds=round(time.perf_counter()-start,3),
        verified_artifact_sha256={n: sha(OUT/n) for n in TECHNICAL},
        validator_sha256=sha(Path(__file__)), field_validation='NOT_EXECUTED',
        native_qgis_validation='NOT_RUN: tabular audit only; no new QGIS project',
        caution='PASS verifies implementation and disk data, not occupied entrances or legal walking access.')
    (OUT/'validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(json.dumps(dict(status='PASS', elapsed_seconds=report['elapsed_seconds'],
        independent_graph_splitting_max_error_m=max_reference_error, archived_solver_max_error_m=archived_error,
        protected=checks['protected_after_cli_rerun'], report='qgis/v03/validation.json'), ensure_ascii=False))


if __name__ == '__main__':
    main()
