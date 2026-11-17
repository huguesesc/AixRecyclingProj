"""Audit-only v0.3: paired origins and independent connector sensitivities.

Run from any directory: .venv/Scripts/python.exe -B scripts/audit_v03.py
Only qgis/v03 technical outputs are created. Existing differing files are refused.
No archived builder is imported and no historical source is modified.
"""
import csv
import hashlib
import heapq
import io
import json
import math
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx
from pyproj import Transformer
from shapely import from_wkb
from shapely.geometry import Point
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'qgis/v03'
POP_IDS = ['CRS3035RES200m' + s for s in [
    'N2276000E3943600', 'N2278400E3953000',
    'N2280800E3951600', 'N2276800E3944400']]
SCENARIOS = [(50, 50), (25, 50), (50, 25), (25, 25)]
THRESHOLDS = [100, 250, 500, 750, 1000, 2000]


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def ro(rel):
    c = sqlite3.connect((ROOT / rel).as_uri() + '?mode=ro', uri=True)
    c.row_factory = sqlite3.Row
    return c


def geometry(blob):
    envelope = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(blob[3] >> 1) & 7]
    return from_wkb(blob[8 + envelope:])


def rows(c, table, where=''):
    return [dict(r) for r in c.execute(
        'SELECT * FROM ' + table + (' WHERE ' + where if where else ''))]


def category(d):
    return 7 if d is None else sum(d >= b for b in THRESHOLDS)


def protected_hashes():
    result, counts = {}, {}
    for label, manifest, base in [
        ('original', ROOT / 'qgis/qa/input_hashes.json', ROOT),
        ('v02_delivery', ROOT / 'qgis/v02/qa/delivery_hashes.json', ROOT / 'qgis/v02')]:
        expected = json.loads(manifest.read_text(encoding='utf-8'))
        counts[label] = len(expected)
        for name, digest in expected.items():
            p = (base / name).resolve()
            actual = sha(p)
            if actual != digest:
                raise RuntimeError('Protected source hash mismatch: ' + str(p))
            result[p.relative_to(ROOT).as_posix()] = actual
    return result, counts


def csv_bytes(records):
    # Explicit NULL token preserves unknowns distinctly from empty text and zero.
    keys = list(dict.fromkeys(k for r in records for k in r))
    buffer = io.StringIO(newline='')
    w = csv.DictWriter(buffer, fieldnames=keys, lineterminator='\n')
    w.writeheader()
    for r in records:
        w.writerow({k: 'NULL' if r.get(k) is None else
                    json.dumps(r[k], ensure_ascii=False) if isinstance(r[k], (dict, list))
                    else r[k] for k in keys})
    return buffer.getvalue().encode('utf-8-sig')


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False,
                       sort_keys=True, separators=(',', ':')) + '\n').encode('utf-8')


def main():
    start = time.perf_counter()
    protected_before, counts = protected_hashes()
    source_paths = [
        'qgis/aix_recycling_access.gpkg', 'qgis/v02/aix_recycling_population_v02.gpkg',
        'qgis/v02/FIELD_CHECKS.csv', 'qgis/qa/input_hashes.json',
        'qgis/v02/qa/delivery_hashes.json', 'data/raw/v02/manifest.json',
        'data/raw/osm_manifest.json', 'data/raw/source_manifest.json',
        'scripts/v02/build_analysis.py', 'scripts/audit_v03.py']
    sources = {p: sha(ROOT / p) for p in source_paths}
    if (OUT / 'audit.json').exists():
        previous = json.loads((OUT / 'audit.json').read_text(encoding='utf-8'))
        if previous['source_hashes'] != sources:
            raise RuntimeError('Changed inputs or producer: use a distinct version; v03 is immutable.')
    manifest = json.loads((ROOT / 'data/raw/v02/manifest.json').read_text(encoding='utf-8'))
    provenance = {r['file']: r for r in manifest}
    osm = json.loads((ROOT / 'data/raw/osm_manifest.json').read_text(encoding='utf-8'))
    source_manifest = json.loads((ROOT / 'data/raw/source_manifest.json').read_text(encoding='utf-8'))
    b, v = ro('qgis/aix_recycling_access.gpkg'), ro('qgis/v02/aix_recycling_population_v02.gpkg')
    field = list(csv.DictReader((ROOT / 'qgis/v02/FIELD_CHECKS.csv').open(encoding='utf-8-sig')))
    pop = {r['origin_id']: r for r in rows(v, 'population_200m')}
    grid = {r['grid_id']: r for r in rows(b, 'grille_verre')}
    cases = []
    for i, key in enumerate(POP_IDS, 1):
        r = pop[key]
        cases.append(dict(case_id='P' + str(i), cell_id=key, origin_id=key,
            polygon=geometry(r['geom']), x=r['x'], y=r['y'],
            cell_fiscal_ind=r['ind'], cell_men=r['men'], i_est_200=r['i_est_200'],
            fully_inside=r['fully_inside'], boundary_cell=r['boundary_cell'],
            source_year=2021, origin_kind='population_cell_centre',
            source_acquired_utc=provenance['filosofi2021_200m_csv.zip']['downloaded_utc']))
    for f in field:
        if f['case_id'] == 'PAV_EXCLUDED':
            continue
        r = grid[f['origin_id']]
        cases.append(dict(case_id=f['case_id'], cell_id='BASE:' + r['grid_id'],
            origin_id='BASE:' + r['grid_id'], polygon=geometry(r['geom']),
            x=r['x'], y=r['y'], cell_fiscal_ind=None, cell_men=None,
            i_est_200=None, fully_inside=None, boundary_cell=None,
            source_year=None, source_acquired_utc=None, origin_kind='baseline_cell_centre'))
    origins = {r['origin_id']: {k: val for k, val in r.items() if k != 'polygon'} for r in cases}
    ban_counts = Counter({c['case_id']: 0 for c in cases})
    for r in rows(v, 'adresses_ban'):
        p = geometry(r['geom'])
        matches = [c for c in cases if c['polygon'].covers(p)]
        if not matches:
            continue
        assert r['population_weight'] is None
        for c in matches:
            ban_counts[c['case_id']] += 1
        origins[r['origin_id']] = dict(origin_id=r['origin_id'],
            origin_kind='BAN_candidate_entrance', case_id=';'.join(c['case_id'] for c in matches),
            cell_id=';'.join(c['cell_id'] for c in matches), x=p.x, y=p.y,
            cell_fiscal_ind=None, cell_men=None, i_est_200=None,
            fully_inside=None, boundary_cell=None, source_year=None,
            source_acquired_utc=provenance['ban_13.csv.gz']['downloaded_utc'],
            source_last_modified=provenance['ban_13.csv.gz']['last_modified'],
            ban_id=r['ban_id'], numero=r['numero'], nom_voie=r['nom_voie'],
            type_position=r['type_position'], residential_status=r['residential_status'])
    segments = rows(b, 'reseau_calcul')
    lines = [geometry(e.pop('geom')) for e in segments]
    tree, graph = STRtree(lines), nx.DiGraph()
    for e, line in zip(segments, lines):
        assert abs(line.length - e['length_m']) < 1e-6
        if e['allow_ab']:
            graph.add_edge(e['node_a'], e['node_b'], weight=line.length)
        if e['allow_ba']:
            graph.add_edge(e['node_b'], e['node_a'], weight=line.length)
    component, sizes = {}, {}
    for nodes in nx.weakly_connected_components(graph):
        cid = 'WCC:' + min(nodes)
        sizes[cid] = len(nodes)
        component.update({n: cid for n in nodes})
    reverse = graph.reverse(copy=False)
    lonlat = Transformer.from_crs(2154, 4326, always_xy=True)

    def attach(rec):
        p = Point(rec['x'], rec['y'])
        idx = int(tree.nearest(p))
        line, e = lines[idx], segments[idx]
        q = line.interpolate(line.project(p))
        cid = component[e['node_a']]
        lon, lat = lonlat.transform(p.x, p.y)
        qlon, qlat = lonlat.transform(q.x, q.y)
        return dict(segment_index=idx, segment_id=e['segment_id'],
            snap_m=p.distance(q), position_m=line.project(p),
            connector_x=q.x, connector_y=q.y, longitude=lon, latitude=lat,
            connector_longitude=qlon, connector_latitude=qlat,
            connector_wkt=f'LINESTRING ({p.x} {p.y}, {q.x} {q.y})',
            component_id=cid, component_nodes=sizes[cid],
            nearest_segment_osm_way_ids=e['osm_way_ids'], crs='EPSG:2154')

    collection = {r['id']: r for r in rows(b, 'collecte', "stream='Verre'")}
    sites = []
    for r in rows(v, 'sites_routage_flux', "stream='Verre'"):
        p = geometry(r['geom'])
        s = {k: val for k, val in r.items() if k not in ['geom', 'fid', 'routing_included']}
        s.update(x=p.x, y=p.y)
        a = attach(s)
        assert abs(a['snap_m'] - r['snap_m']) < 1e-6 and a['segment_id'] == r['segment_id']
        s.update(a)
        s.update(archived_v02_included_50m=r['routing_included'],
            included_50m=int(s['snap_m'] <= 50), included_25m=int(s['snap_m'] <= 25),
            source_record_date=collection[r['id']]['source_date'],
            field_status='NOT_VISITED', legal_access='UNVERIFIED')
        sites.append(s)
    sites.sort(key=lambda s: s['id'])
    for o in origins.values():
        o.update(attach(o))
        o.update(field_status='NOT_VISITED', assessment='UNRESOLVED',
            legal_access='UNVERIFIED', population_allocated_to_origin=None)
    old = {r['origin_id']: r for r in rows(v, 'distances_origines', "stream='Verre'")
           if r['origin_id'] in origins}
    assert len(old) == len(origins)

    # Seed physical endpoints with directed endpoint-to-destination costs.
    # Same-segment alternatives below avoid an artificial endpoint detour.
    def solve_destinations(threshold):
        best, destination, queue = {}, {}, []
        by_segment, counts = defaultdict(list), Counter()
        for s in sites:
            if s['snap_m'] > threshold:
                continue
            counts[s['component_id']] += 1
            by_segment[s['segment_index']].append(s)
            e, length = segments[s['segment_index']], lines[s['segment_index']].length
            q, seeds = s['position_m'], []
            if e['allow_ab']:
                seeds.append((e['node_a'], q + s['snap_m']))
            if e['allow_ba']:
                seeds.append((e['node_b'], length - q + s['snap_m']))
            for n, d in seeds:
                if d < best.get(n, math.inf):
                    best[n], destination[n] = d, s['id']
                    heapq.heappush(queue, (d, n, s['id']))
        while queue:
            d, n, sid = heapq.heappop(queue)
            if d != best[n] or sid != destination[n]:
                continue
            for other, e in reverse[n].items():
                nd = d + e['weight']
                if nd < best.get(other, math.inf):
                    best[other], destination[other] = nd, sid
                    heapq.heappush(queue, (nd, other, sid))
        return best, destination, by_segment, counts

    site_by_id = {s['id']: s for s in sites}
    results, summaries, errors = [], [], []
    dest_runs = {dt: solve_destinations(dt) for dt in [50, 25]}
    for ot, dt in SCENARIOS:
        distances, destinations, by_segment, counts_dest = dest_runs[dt]
        scenario = []
        for oid in sorted(origins):
            o, d, sid = origins[oid], None, None
            if o['snap_m'] > ot:
                status = 'origin_connector_over_threshold'
            else:
                idx, q = o['segment_index'], o['position_m']
                e, length, options = segments[idx], lines[idx].length, []
                if e['allow_ab'] and e['node_b'] in distances:
                    options.append((length - q + distances[e['node_b']], destinations[e['node_b']]))
                if e['allow_ba'] and e['node_a'] in distances:
                    options.append((q + distances[e['node_a']], destinations[e['node_a']]))
                for s in by_segment.get(idx, []):
                    dq = s['position_m'] - q
                    if (dq >= 0 and e['allow_ab']) or (dq <= 0 and e['allow_ba']):
                        options.append((abs(dq) + s['snap_m'], s['id']))
                if options:
                    d0, sid = min(options)
                    d, status = o['snap_m'] + d0, 'ok'
                else:
                    status = 'no_route_to_retained_destination'
            previous = old[oid]
            ps = previous['status'].replace('snap_over_50m', 'origin_connector_over_threshold')
            dest = site_by_id.get(sid, {})
            r = dict(origin_id=oid, case_id=o['case_id'], origin_kind=o['origin_kind'],
                scenario_id=f'o{ot}_d{dt}', origin_threshold_m=ot, destination_threshold_m=dt,
                network_m=d, status=status, class_code=category(d),
                origin_snap_m=o['snap_m'], origin_segment_id=o['segment_id'],
                component_id=o['component_id'], component_nodes=o['component_nodes'],
                retained_glass_sites_in_component=counts_dest[o['component_id']],
                destination_id=sid, destination_snap_m=dest.get('snap_m'),
                destination_x=dest.get('x'), destination_y=dest.get('y'),
                destination_connector_x=dest.get('connector_x'),
                destination_connector_y=dest.get('connector_y'),
                destination_segment_id=dest.get('segment_id'),
                v02_network_m=previous['network_m'], v02_status=previous['status'],
                v02_status_normalized=ps, v02_class_code=previous['class_code'],
                v02_snap_m=previous['snap_m'], v02_segment_id=previous['segment_id'],
                v02_boundary_uncertain=previous['boundary_uncertain'],
                v02_omitted_site_uncertain=previous['omitted_site_uncertain'],
                distance_delta_m=None if d is None or previous['network_m'] is None else d - previous['network_m'],
                status_changed=status != ps, class_changed=category(d) != previous['class_code'],
                field_status='NOT_VISITED', legal_access='UNVERIFIED')
            if ot == dt == 50:
                assert (d is None) == (previous['network_m'] is None)
                assert status == ps and category(d) == previous['class_code']
                assert abs(o['snap_m'] - previous['snap_m']) < 1e-6
                if d is not None:
                    errors.append(abs(d - previous['network_m']))
            scenario.append(r)
            results.append(r)
        summaries.append(dict(scenario_id=f'o{ot}_d{dt}',
            origin_threshold_m=ot, destination_threshold_m=dt, total=len(scenario),
            statuses=dict(Counter(r['status'] for r in scenario)),
            class_transitions=dict(Counter(f"{r['v02_class_code']}->{r['class_code']}" for r in scenario))))
    assert max(errors) < 1e-6
    expected = {'o50_d50': 90, 'o25_d50': 87, 'o50_d25': 90, 'o25_d25': 87}
    discrepancies = [s['scenario_id'] for s in summaries if s['statuses'].get('ok', 0) != expected[s['scenario_id']]]
    if (len(origins), len(cases), len(sites)) != (104, 12, 350):
        discrepancies.append('selection_count_changed')
    protected_after, _ = protected_hashes()
    assert protected_after == protected_before
    summary = dict(version='v0.3-audit', origin_count=len(origins), centre_count=len(cases),
        BAN_count=len(origins) - len(cases), BAN_case_counts=dict(ban_counts),
        scenario_rows=len(results), glass_sites=len(sites),
        physical_graph_nodes=graph.number_of_nodes(), physical_directed_edges=graph.number_of_edges(),
        weak_component_count=len(sizes), component_id_rule='WCC: plus lexicographically smallest physical node ID',
        scenarios=summaries, expected_checkpoint_discrepancies=discrepancies,
        v02_max_distance_error_m=max(errors), protected_file_counts=counts,
        field_status='NOT_VISITED', legal_access='UNVERIFIED', representative_sample=False)
    payload = dict(summary=summary, source_hashes=sources,
        provenance=dict(population=provenance['filosofi2021_200m_csv.zip'],
                        BAN=provenance['ban_13.csv.gz'], OSM=osm, baseline_sources=source_manifest),
        limitations=['2021 fiscal population versus October 2026 assets/network',
                     'BAN occupancy and connector legality unverified; no population allocation',
                     'PAV-only glass accessibility; other collection modes unresolved',
                     'Diagnostic purposive sample; no citywide error rate or behaviour estimate'],
        origins=[origins[k] for k in sorted(origins)], results=results, glass_sites=sites)
    files = {'audit.json': json_bytes(payload), 'origins.csv': csv_bytes(payload['origins']),
             'scenario_comparison.csv': csv_bytes(results), 'glass_sites.csv': csv_bytes(sites),
             'source_hashes.json': json_bytes(sources)}
    # Preflight every target before writing any. Equal existing bytes are not touched.
    for name, content in files.items():
        if (OUT / name).exists() and (OUT / name).read_bytes() != content:
            raise RuntimeError('Refusing differing existing output: ' + name + '; use a distinct version.')
    OUT.mkdir(parents=True, exist_ok=True)
    created = []
    for name, content in files.items():
        if not (OUT / name).exists():
            with (OUT / name).open('xb') as f:
                f.write(content)
            created.append(name)
    b.close()
    v.close()
    print(json.dumps(dict(status='PASS' if not discrepancies else 'CHECKPOINT_DISCREPANCY',
        elapsed_seconds=round(time.perf_counter() - start, 3), created=created,
        unchanged=len(files) - len(created), summary=summary), ensure_ascii=False))


if __name__ == '__main__':
    main()
