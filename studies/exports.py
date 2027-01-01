"""LDraw downloads in world coordinates, shared by both house pages."""
import re

if __package__:
    from . import validation
else:
    import validation

IDENTITY = '1 16 0 0 0 1 0 0 0 1 0 0 0 1 '


def _detail(slug, steps):
    """Keep designed steps and within-step order, irrespective of plate height."""
    if not steps or not all(steps):
        raise ValueError(f'Empty detail or step in {slug}')
    rows = [validation.ldraw([], slug)]
    for i, step in enumerate(steps):
        if i:
            rows.append('0 STEP\r\n')
        # Reuse the canonical encoder without its sorting and course markers.
        for part in step:
            rows.append(validation.ldraw([part], slug).splitlines()[-1] + '\r\n')
    return ''.join(rows)


def _mpd(name, models):
    # LDraw MPD language extension. All submodels retain the full model origin.
    # Their sequence is a parts breakdown, not a physical assembly instruction.
    main = name + '-main'
    rows = [f'0 FILE {main}.ldr\r\n', validation.ldraw([], main)]
    refs = [IDENTITY + filename + '\r\n' for filename, _ in models]
    rows.append('0 STEP\r\n'.join(refs))
    for filename, body in models:
        rows.extend([f'0 FILE {filename}\r\n', body])
    rows.append('0 NOFILE\r\n')
    return ''.join(rows)


def outputs(name, parts, details, terrain=()):
    """Keep the site in the overall inventory and split it out once in the MPD."""
    details = list(details)
    parts = list(parts)
    terrain = list(terrain)
    ids = [name, name+'-main', name+'-shell', name+'-roof'] + [d['id'] for d in details]
    if terrain:
        ids.append('terrain')
    if len(set(ids)) != len(ids) or not all(re.fullmatch('[a-z0-9_-]+', key) for key in ids):
        raise ValueError('Unsafe or duplicate export name')
    files = {name+'.ldr': validation.ldraw(parts, name),
             name+'.csv': validation.inventory(parts)}
    # The roof flag is not part of a physical placement in LDraw.
    if len({tuple(p[:8]) for p in parts}) != len(parts):
        raise ValueError('Duplicate placement in the complete model')
    remaining = {tuple(p) for p in parts if not p[8]}

    def claim(slug, rows):
        for p in rows:
            key = tuple(p)
            if key not in remaining:
                raise ValueError(f'{slug} contains a missing or duplicated part')
            remaining.remove(key)

    modules = []
    if terrain:
        claim('terrain', terrain)
        files['terrain.ldr'] = validation.ldraw(terrain, 'terrain')
        files['terrain.csv'] = validation.inventory(terrain)
        modules.append(('terrain.ldr', files['terrain.ldr']))
    for detail in details:
        slug = detail['id']
        rows = [p for step in detail['steps'] for p in step]
        claim(slug, rows)
        files[slug+'.ldr'] = _detail(slug, detail['steps'])
        files[slug+'.csv'] = validation.inventory(rows)
        modules.append((slug+'.ldr', files[slug+'.ldr']))
    shell = [p for p in parts if tuple(p) in remaining]
    roof = [p for p in parts if p[8]]
    models = [(name+'-shell.ldr', validation.ldraw(shell, name+'-shell')),
              *modules, (name+'-roof.ldr', validation.ldraw(roof, name+'-roof'))]
    files[name+'.mpd'] = _mpd(name, models)
    return {path: text.encode('utf8') for path, text in files.items()}
