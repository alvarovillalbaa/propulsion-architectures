"""Exclusive capture and exact replay of the complete sine-onset study."""
import argparse
import json
import kernel
import record

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    target = record.HERE / 'results/study.json'
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-study-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
    else:
        assert record.sha(target) == a.study_sha256
    d = kernel.execute(p)
    if a.mode == 'capture':
        record.write(target, d)
    else:
        assert target.read_bytes() == record.encoded(d)
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(target), 'counts': d['counts']}))
