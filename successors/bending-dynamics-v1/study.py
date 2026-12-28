"""Exclusive first dynamic study capture and exact replay."""
import argparse
import json
import kernel
import record


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    path = record.HERE / 'results/study.json'
    if a.mode == 'capture':
        record.exclusive(record.HERE / 'results/first-study-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
    elif record.sha(path) != a.study_sha256:
        raise ValueError('external study differs')
    result = kernel.build(p, a.freeze_sha256)
    if a.mode == 'capture':
        record.exclusive(path, result)
    elif path.read_bytes() != record.encoded(result):
        raise ValueError('exact dynamics replay differs')
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(path), 'counts': result['counts']}))


if __name__ == '__main__':
    main()
