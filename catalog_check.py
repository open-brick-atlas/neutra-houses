"""Offline part/colour gate and import files. No API credentials or network."""
import argparse
import csv
import io
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from audit import read_inventory

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'catalog'


def table(path, keys):
    with path.open(encoding='utf-8', newline='') as stream:
        result = {}
        for row in csv.DictReader(stream, strict=True):
            key = tuple(row[k] for k in keys)
            if None in row or None in row.values() or key in result or not all(key):
                raise ValueError(f'{path}: invalid or duplicate {key}')
            result[key] = row
        return result


def mappings(folder):
    parts = {p: r for (p,), r in table(folder/'parts.csv', ['ldraw']).items()}
    colors = {int(c): r for (c,), r in table(folder/'colors.csv', ['ldraw']).items()}
    return parts, colors


def changes(path):
    rules = {}
    for (p, c), row in table(path, ['id', 'color']).items():
        factor = int(row['factor'])
        if factor < 1 or str(int(c)) != c or not row['target']:
            raise ValueError(f'Invalid rule {row}')
        rules[p, int(c)] = row['target'], factor, row['layout']
    return rules


def csv_text(header, rows):
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(header.split())
    writer.writerows(rows)
    return buf.getvalue()


def evidence(folder):
    parts, colors = mappings(folder)
    result = {}
    for (p, c), r in table(folder/'evidence.csv', ['id', 'color']).items():
        part, color = parts[p], colors[int(c)]
        for site, prefix in [('rebrickable', 'rb'), ('bricklink', 'bl')]:
            if (r[prefix+'_part'], r[prefix+'_color']) != (part[site], color[site]):
                raise ValueError(f'Mapping changed for {p}/{c}, refresh evidence')
        n = int(r['set_count'])
        if (n < 0 or bool(n) != bool(r['example_set']) or r['bl_known'] not in ('yes', 'no')
                or r['color_name'] != color['name'] or not r['name']
                or not r['bl_part'] or not r['bl_color'].isdecimal() or int(r['bl_color']) == 0
                or not r['rb_color'].isdecimal() or str(int(c)) != c):
            raise ValueError(f'Invalid evidence for {p}/{c}')
        result[p, int(c)] = r
    return result


def status(row):
    if not row['rb_part']:
        return 'mould-review'
    if int(row['set_count']):
        return 'confirmed' if row['bl_known'] == 'yes' else 'set-only'
    if row['elements']:
        return 'element-only'
    if row['special']:
        return 'special-only'
    return 'no-set'


def wanted(counts):
    root = ET.Element('INVENTORY')
    for (part, color), qty in sorted(counts.items()):
        item = ET.SubElement(root, 'ITEM')
        for tag, value in [('ITEMTYPE', 'P'), ('ITEMID', part), ('COLOR', color), ('MINQTY', qty)]:
            ET.SubElement(item, tag).text = str(value)
    ET.indent(root)
    return ET.tostring(root, encoding='unicode') + '\n'


def exports(bom, catalog, rules):
    if not bom or any(n <= 0 for n in bom.values()):
        raise ValueError('Empty bill or non-positive count')
    resolved, rb, bl = Counter(), Counter(), Counter()
    audit, errors = [], []
    for (p, c), count in sorted(bom.items()):
        target, factor, layout = rules.get((p, c), (p, 1, 'keep'))
        if (p, c) not in catalog or (target, c) not in catalog:
            errors.append(f'{p}/{c} -> {target}/{c}: missing evidence')
            continue
        src, dst = catalog[p, c], catalog[target, c]
        if (p, c) in rules and status(src) == 'confirmed':
            errors.append(f'{p}/{c}: reconsider redundant rule')
        if status(dst) != 'confirmed' or factor < 1:
            errors.append(f'{p}/{c} -> {target}/{c}: unconfirmed target or invalid quantity')
            continue
        qty = count * factor
        resolved[target, c] += qty
        rb[dst['rb_part'], int(dst['rb_color'])] += qty
        bl[dst['bl_part'], int(dst['bl_color'])] += qty
        audit.append([p, c, count, src['name'], src['color_name'], src['rb_part'],
                      src['rb_color'], src['bl_part'], src['bl_color'], src['set_count'],
                      src['example_set'], src['elements'], src['special'], src['bl_known'],
                      status(src), layout, target, factor, qty, dst['name'], dst['rb_part'],
                      dst['bl_part'], dst['example_set']])
    if errors:
        raise ValueError('\n'.join(errors))
    return {
        'audit.csv': csv_text(
            'id color count name color_name rb_part rb_color bl_part bl_color set_count '
            'example_set elements special bl_known status action target factor quantity '
            'target_name target_rb target_bl target_set', audit),
        'resolved.csv': csv_text('id color count', [(p, c, n) for (p, c), n in sorted(resolved.items())]),
        'rebrickable.csv': csv_text('Part Color Quantity', [(p, c, n) for (p, c), n in sorted(rb.items())]),
        'bricklink.xml': wanted(bl),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bom', nargs='?', type=Path, default=ROOT/'cytron.csv')
    parser.add_argument('--catalog', type=Path, default=DATA)
    parser.add_argument('--rules', type=Path, help='Use explicit replacements for a different bill')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', type=Path, help='Write all four files to a directory')
    mode.add_argument('--check', type=Path, help='Compare all four files byte for byte')
    args = parser.parse_args()
    rules = args.rules
    if not rules and args.bom.resolve() == ROOT/'cytron.csv':
        rules = args.catalog/'changes.csv'
    bill = read_inventory(args.bom.read_text(encoding='utf-8'))
    files = exports(bill, evidence(args.catalog), changes(rules) if rules else {})
    if args.check:
        for name, content in files.items():
            if (args.check/name).read_bytes() != content.encode():
                raise SystemExit(f'Stale export: {name}')
    if args.write:
        args.write.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            (args.write/name).write_bytes(content.encode())
    result = read_inventory(files['resolved.csv'])
    print(f'{len(bill)} lots / {bill.total()} pieces -> {len(result)} lots / {result.total()} pieces')


if __name__ == '__main__':
    main()
