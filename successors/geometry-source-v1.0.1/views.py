"""Two narrow ephemeral separator views; raw files and original line IDs remain."""
import re
import common

primary_kernel = common.module('_geometry_frozen_primary', 'model.py')
independent_kernel = common.module('_geometry_frozen_independent', 'audit.py')


def primary(raw, spec):
    if spec['kind'] != 'apc': return primary_kernel.parse(raw, spec), None
    lines = raw.decode('ascii').splitlines()
    indices = [i for i, line in enumerate(lines) if line.split()[:2] == ['STATION', 'CHORD'] and 'TWIST' in line]
    if len(indices) != 1: raise ValueError('primary view header')
    position = indices[0]+2; removed = None
    if not lines[position].strip():
        if not lines[position+1].strip(): raise ValueError('primary view allows at most one leading separator')
        removed = position+1
    kept = [(i+1, line) for i, line in enumerate(lines) if i+1 != removed]
    geometry = primary_kernel.parse(('\n'.join(line for _, line in kept)+'\n').encode('ascii'), spec)
    mapping = {i+1: original for i, (original, _) in enumerate(kept)}
    for row in geometry['rows']:
        row['line'] = mapping[row['line']]; row['record_id'] = spec['id']+':line:'+str(row['line'])
    return geometry, removed


def independent(raw, spec):
    if spec['kind'] != 'apc': return independent_kernel.parse(raw, spec), None
    lines = raw.decode('ascii').splitlines()
    headers = [i for i, line in enumerate(lines) if re.match(r'^\s*STATION\s+CHORD\s', line) and 'TWIST' in line]
    if len(headers) != 1: raise ValueError('independent view header')
    first = headers[0]+2; skipped = None
    if lines[first].strip() == '':
        skipped = first+1
        if lines[first+1].strip() == '': raise ValueError('independent view rejects multiple leading separators')
        del lines[first]
    geometry = independent_kernel.parse(('\n'.join(lines)+'\n').encode('ascii'), spec)
    if skipped is not None:
        for row in geometry['rows']:
            if row['line'] >= skipped: row['line'] += 1
            row['record_id'] = spec['id']+':line:'+str(row['line'])
    return geometry, skipped
