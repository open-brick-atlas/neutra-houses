"""Recompute the Rebrickable columns of a pinned evidence file, offline.

Input mappings, LDraw identifiers and BrickLink columns are retained. The
calculation follows PR #11, including spares, every inventory version, and
one vote per distinct ordinary set number. No product or stock queries.
"""
import argparse
from collections import defaultdict
import csv
from datetime import datetime, timezone
import gzip
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re

SCHEMA = {
    'parts': 'part_num name part_cat_id part_material',
    'colors': 'id name rgb is_trans num_parts num_sets y1 y2',
    'sets': 'set_num name year theme_id num_parts img_url',
    'inventories': 'id version set_num',
    'elements': 'element_id part_num color_id design_id',
    'inventory_parts': 'inventory_id part_num color_id quantity is_spare img_url',
}
FIELDS = ('id color name color_name rb_part rb_color bl_part bl_color '
          'set_count example_set elements special bl_known').split()


def verify_files(folder, manifest):
    expected = {}
    for line in manifest.read_text(encoding='ascii').splitlines():
        if line.startswith('#') or not line.strip():
            continue
        match = re.fullmatch(r'([a-f0-9]{64})  ([a-z_]+)\.csv\.gz', line)
        if not match or match[2] in expected:
            raise ValueError(f'Bad or repeated checksum line: {line}')
        expected[match[2]] = match[1]
    if expected.keys() != SCHEMA.keys():
        raise ValueError('Expected exactly six table checksums')
    times = {}
    for table, digest in expected.items():
        path = folder / f'{table}.csv.gz'
        with path.open('rb') as raw:
            h = sha256()
            for chunk in iter(lambda: raw.read(1024**2), b''):
                h.update(chunk)
        if h.hexdigest() != digest:
            raise ValueError(f'{path.name}: SHA-256 mismatch')
        with gzip.open(path) as raw:
            raw.read(1)
            times[table] = raw.mtime
    return times


def check_mappings(rows, folder):
    """Match both catalogues against the reviewed LDraw mapping tables."""
    def read(name):
        with (folder / name).open(encoding='utf-8-sig', newline='') as stream:
            records = list(csv.DictReader(stream, strict=True))
        index = {record['ldraw']: record for record in records}
        if len(records) != len(index):
            raise ValueError(f'Duplicate LDraw ID in {name}')
        return index

    parts, colors = read('parts.csv'), read('colors.csv')
    known = {}
    for row in rows:
        key = row['id'], row['color']
        p, c = parts[key[0]], colors[key[1]]
        if (row['rb_part'], row['rb_color'], row['bl_part'], row['bl_color'], row['color_name']) != (
                p['rebrickable'], c['rebrickable'], p['bricklink'], c['bricklink'], c['name']):
            raise ValueError(f'Catalogue mapping mismatch at {key}')
        if not p['rebrickable'] and row['name'] != p['ldraw_name']:
            raise ValueError(f'Missing original LDraw name at {key}')
        pair = row['bl_part'], row['bl_color']
        flag = row['bl_known']
        if flag not in ('yes', 'no') or known.setdefault(pair, flag) != flag:
            raise ValueError(f'Conflicting historical Known entries at {key}')
    return len(known)


def audit(folder, evidence, manifest, mappings=None):
    times = verify_files(folder, manifest)
    counts = {}
    def rows(name):
        with gzip.open(folder / f'{name}.csv.gz', 'rt', encoding='utf-8-sig', newline='') as inp:
            data = csv.reader(inp, strict=True)
            columns = SCHEMA[name].split()
            if next(data, None) != columns:
                raise ValueError(f'{name}: unexpected header')
            n = 0
            for n, row in enumerate(data, 1):
                if len(row) != len(columns) or not row[0]:
                    raise ValueError(f'{name}: malformed record {n}')
                yield row
            if not n:
                raise ValueError(f'{name} is empty')
            counts[name] = n

    def lookup(name, index):
        result = {}
        for record in rows(name):
            key = record[0]
            if key in result or not record[index]:
                raise ValueError(f'{name}: repeated ID or missing value for {key}')
            result[key] = record[index]
        return result

    with evidence.open(encoding='utf-8-sig', newline='') as inp:
        data = csv.DictReader(inp, strict=True)
        if data.fieldnames != FIELDS:
            raise ValueError('Unexpected evidence columns')
        original = list(data)
    if not original or len({(r['id'], r['color']) for r in original}) != len(original):
        raise ValueError('Empty evidence or duplicate LDraw pairs')
    bl_pairs = check_mappings(original, mappings or Path(__file__).parent)
    names = lookup('parts', 1)
    colors = lookup('colors', 1)
    themes = lookup('sets', 3)
    wanted = set()
    for r in original:
        if None in r or None in r.values():
            raise ValueError('Malformed evidence row')
        part, color = r['rb_part'], r['rb_color']
        # The LDraw part 2454b and the nominally identical Rebrickable
        # identifier denote different moulds. Never substitute by spelling.
        if not part and r['id'] == '2454b' and r['color'] == '47':
            continue
        if part not in names or color not in colors:
            raise ValueError(f'Unknown mapping {part!r}/{color!r}')
        wanted.add((part, color))

    inventories = {}
    versions = set()
    figures = 0
    for ident, version, number in rows('inventories'):
        if ident in inventories or (number, version) in versions or int(version) <= 0:
            raise ValueError(f'Duplicate inventory or invalid version {ident}')
        if number not in themes:
            # The minifigs table is not one of these six source tables.
            if not re.fullmatch(r'fig-\d+', number):
                raise ValueError(f'Inventory {ident} references missing set {number}')
            figures += 1
        inventories[ident] = number
        versions.add((number, version))
    if not themes.keys() <= set(inventories.values()):
        raise ValueError('A set has no inventory')

    elements, sets, special = (defaultdict(set) for _ in range(3))
    element_ids = set()
    for ident, part, color, _ in rows('elements'):
        if ident in element_ids or part not in names or color not in colors:
            raise ValueError(f'Invalid element {ident} ({part}/{color})')
        element_ids.add(ident)
        if (part, color) in wanted:
            elements[part, color].add(ident)
    # Pack four unique ordinals in one integer, rather than storing millions
    # of four-string tuples. The spare flag participates in this key.
    p, c, i = ({key: n for n, key in enumerate(d)} for d in (names, colors, inventories))
    seen = set()
    for inv, part, color, qty, spare, _ in rows('inventory_parts'):
        if inv not in i or part not in p or color not in c:
            raise ValueError(f'Dangling inventory part {inv} ({part}/{color})')
        if int(qty) < 1 or spare not in ('True', 'False'):
            raise ValueError(f'Invalid quantity or spare flag in inventory {inv}')
        signature = ((i[inv] * len(p) + p[part]) * len(c) + c[color]) * 2 + (spare == 'True')
        if signature in seen:
            raise ValueError(f'Duplicate inventory part {inv} ({part}/{color}/{spare})')
        seen.add(signature)
        key = part, color
        number = inventories[inv]
        if key in wanted and number in themes:
            target = special if themes[number] == '746' else sets
            target[key].add(number)

    result, changes = [], []
    missing_examples = []
    for r in original:
        key = r['rb_part'], r['rb_color']
        if r['example_set'] and r['example_set'] not in sets[key]:
            missing_examples.append([r['id'], r['color'], r['example_set']])
        row = dict(r, name=names[key[0]] if key[0] else r['name'],
                   color_name=colors[key[1]], set_count=str(len(sets[key])),
                   example_set=min(sets[key], default=''),
                   elements='|'.join(sorted(elements[key])), special='|'.join(sorted(special[key])))
        result.append(row)
        for field in FIELDS:
            if row[field] != r[field]:
                changes.append((r['id'], r['color'], field, r[field], row[field]))
    info = {
        'rows': counts,
        'missing_previous_examples': missing_examples,
        'historical_bricklink_pairs': bl_pairs,
        'status_changes': sum((int(r['set_count']) > 0) != (int(n['set_count']) > 0)
                              for r, n in zip(original, result)),
        'set_count_increases': sum(int(n['set_count']) > int(r['set_count'])
                                   for r, n in zip(original, result)),
        'gzip_utc': {name: datetime.fromtimestamp(t, timezone.utc).isoformat()
                     for name, t in times.items()},
        'gzip_span_seconds': max(times.values()) - min(times.values()),
        'external_minifigure_inventories': figures,
        'evidence_rows': len(result),
        'mapped_rows': sum(bool(r['rb_part']) for r in result),
        'positive_set_count': sum(int(r['set_count']) > 0 for r in result),
        'changed_rows': len({c[:2] for c in changes}),
        'changed_fields': len(changes),
    }
    return result, changes, info


def serialize(rows, changes, info):
    evidence = StringIO(newline='')
    writer = csv.DictWriter(evidence, FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    delta = StringIO(newline='')
    writer = csv.writer(delta, lineterminator='\n')
    writer.writerow(('id', 'color', 'field', 'before', 'after'))
    writer.writerows(changes)
    return (evidence.getvalue().encode(), delta.getvalue().encode(),
            (json.dumps(info, indent=2, sort_keys=True) + '\n').encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    root = Path(__file__).resolve().parent
    parser.add_argument('--manifest', type=Path, default=root/'rebrickable.sha256')
    parser.add_argument('--evidence', type=Path, default=root/'baseline-36be371'/'evidence.csv')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--changes', type=Path)
    parser.add_argument('--verify', action='store_true',
                        help='compare all three results byte for byte with this snapshot')
    args = parser.parse_args()
    data = audit(args.folder, args.evidence, args.manifest)
    results = serialize(*data)
    if args.verify:
        for name, actual in zip(('evidence.csv', 'recheck-diff.csv', 'recheck.json'), results):
            if (root / name).read_bytes() != actual:
                parser.error(f'{name} does not match the recalculated snapshot')
    if args.output:
        args.output.write_bytes(results[0])
    if args.changes:
        args.changes.write_bytes(results[1])
    print(results[2].decode(), end='')


if __name__ == '__main__':
    main()
