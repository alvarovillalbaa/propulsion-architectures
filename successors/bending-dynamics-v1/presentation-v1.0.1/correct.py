"""Exclusive outward-display correction; do not edit original scientific bytes."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
OWNER = PARENT.parents[1]
OUT = OWNER / 'docs/results/2026/11-20'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def load(path):
    def unique(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def result(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external correction freeze differs')
    for name, h in load(HERE / 'freeze.json')['files_sha256'].items():
        if sha(HERE / name) != h:
            raise ValueError('frozen correction source differs')
    binding = load(HERE / 'parent-binding.json')
    for name, h in binding['owner_files'].items():
        if sha(OWNER / name) != h:
            raise ValueError('first presentation/science differs')
    study = load(PARENT / 'results/study.json')
    analysis = load(OUT / 'bending-dynamics-analysis.json')
    rows = [dict(row) for row in analysis['outward_operator_intervals']]
    changed = []
    for row, exact in zip(rows, study['operators'], strict=True):
        if row['operator_id'] != exact['operator_id']:
            raise ValueError('operator order differs')
        x = F(exact['frequency_Hz_interval'][1]) * 10 ** 6
        n = -((-x.numerator) // x.denominator)
        upper = str(n // 10 ** 6) + '.' + str(n % 10 ** 6).zfill(6)
        old = row['frequency_upper_up_6dp_Hz']
        row['frequency_upper_up_6dp_Hz'] = upper
        if old != upper:
            changed.append({'operator_id': row['operator_id'], 'first_inward_display_Hz': old, 'corrected_outward_display_Hz': upper})
        if F(upper) < F(exact['frequency_Hz_interval'][1]):
            raise ValueError('correction remains inward')
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    raw = stream.getvalue().encode()
    p = load(HERE / 'protocol.json')
    report = {'version': p['version'], 'status': 'PASS', 'freeze_sha256': pin, 'parent_binding_sha256': sha(HERE / 'parent-binding.json'),
        'parent_study_sha256': sha(PARENT / 'results/study.json'), 'parent_analysis_sha256': sha(OUT / 'bending-dynamics-analysis.json'),
        'canonical_operator_rows': rows, 'changed_displays': changed, 'counts': {'operators': len(rows), 'corrected_displays': len(changed)},
        'corrected_csv': {'path': 'docs/results/2026/11-20/bending-dynamics-operators-v1.0.1.csv', 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)},
        'supersedes_only': ['operators CSVfrequency_upper_up_6dp_Hz', 'analysis outward_operator_intervals upper display'],
        'original_bytes_preserved': True, 'limits': p['limits']}
    return report, raw


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--report-sha256')
    args = cli.parse_args()
    report, raw = result(args.freeze_sha256)
    path = HERE / 'results/correction.json'
    table = OWNER / report['corrected_csv']['path']
    if args.mode == 'capture':
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(encoded(report))
        with table.open('xb') as stream:
            stream.write(raw)
    elif sha(path) != args.report_sha256 or path.read_bytes() != encoded(report) or table.read_bytes() != raw:
        raise ValueError('presentation correction exact replay differs')
    print(json.dumps({'status': 'PASS', 'report_sha256': sha(path), 'counts': report['counts']}))


if __name__ == '__main__':
    main()
