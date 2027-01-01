"""Rebuild the small offline snapshot from local Rebrickable and BrickLink inputs."""
import argparse
import csv
import gzip
import hashlib
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

from catalog_check import DATA, ROOT, changes, csv_text, mappings, read_inventory


def known_colors(page, part):
    if f' : Part {part} | BrickLink</title>' not in page:
        raise ValueError(f'Wrong or missing BrickLink page for {part}')
    entries = re.findall(r'data-tab="Known"\s+data-color="(\d+)" data-name="([^"]+)"', page)
    if not entries:
        raise ValueError(f'No Known colours parsed for {part}')
    return dict(entries)


def rebrickable(folder, wanted):
    def records(name):
        with gzip.open(folder/f'{name}.csv.gz', 'rt', encoding='utf-8-sig', newline='') as f:
            yield from csv.DictReader(f)

    names = {r['part_num']: r['name'] for r in records('parts')}
    colors = {r['id']: r['name'] for r in records('colors')}
    themes = {r['set_num']: r['theme_id'] for r in records('sets')}
    inventories = {r['id']: r['set_num'] for r in records('inventories')}
    elements, sets, special = (defaultdict(set) for _ in range(3))
    for row in records('elements'):
        key = row['part_num'], row['color_id']
        if key in wanted:
            elements[key].add(row['element_id'])
    for row in records('inventory_parts'):
        key = row['part_num'], row['color_id']
        if key not in wanted or int(row['quantity']) < 1:
            continue
        try:
            number = inventories[row['inventory_id']]
        except KeyError as exc:
            raise ValueError(f'Inconsistent inventory snapshots, missing ID {exc}') from exc
        if number not in themes:  # e.g. a minifigure inventory
            continue
        # Theme 746 includes Pick-a-Brick and unused parts database entries.
        group = special if themes[number] == '746' else sets
        group[key].add(number)
    return names, colors, elements, sets, special


def refresh(folder, pairs, rb, bl):
    parts, colors = mappings(folder)
    wanted = {(parts[p]['rebrickable'], colors[c]['rebrickable']) for p, c in pairs}
    names, rb_colors, elements, sets, special = rebrickable(rb, wanted)
    pages = {}
    rows = []
    for p, c in sorted(pairs):
        part, color = parts[p], colors[c]
        key = part['rebrickable'], color['rebrickable']
        bp, bc = part['bricklink'], color['bricklink']
        if bp not in pages:
            page = (bl/bp).read_text(encoding='utf-8', errors='replace')
            pages[bp] = known_colors(page, bp)
        if (rb_colors[key[1]] != color['name']
                or bc in pages[bp] and pages[bp][bc] != color['name']):
            raise ValueError(f'Conflicting colour mapping for {p}/{c}')
        name = names[key[0]] if key[0] else part['ldraw_name']
        rows.append([p, c, name, color['name'], *key, bp, bc, len(sets[key]),
                     min(sets[key], default=''), '|'.join(sorted(elements[key])),
                     '|'.join(sorted(special[key])), 'yes' if bc in pages[bp] else 'no'])
    return csv_text('id color name color_name rb_part rb_color bl_part bl_color '
                    'set_count example_set elements special bl_known', rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rebrickable', type=Path)
    parser.add_argument('bricklink', type=Path)
    parser.add_argument('--catalog', type=Path, default=DATA)
    parser.add_argument('--bom', type=Path, default=ROOT/'cytron.csv')
    parser.add_argument('--date', type=date.fromisoformat, required=True)
    args = parser.parse_args()
    pairs = set(read_inventory(args.bom.read_text(encoding='utf-8')))
    for (p, c), (target, _, _) in changes(args.catalog/'changes.csv').items():
        pairs.add((target, c))
    snapshot = refresh(args.catalog, pairs, args.rebrickable, args.bricklink)
    files = ['colors', 'parts', 'sets', 'inventories', 'inventory_parts', 'elements']
    hashes = [f'# {args.date.isoformat()} UTC']
    for name in files:
        path = args.rebrickable/f'{name}.csv.gz'
        hashes.append(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}')
    (args.catalog/'evidence.csv').write_bytes(snapshot.encode())
    (args.catalog/'rebrickable.sha256').write_bytes(('\n'.join(hashes)+'\n').encode())


if __name__ == '__main__':
    main()
