"""Exclusive complete source-pattern capture and exact replay."""
import argparse
import driver
import model
import record

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256')
    args = p.parse_args()
    protocol = record.checked(args.freeze_sha256)
    path = record.HERE / 'results/study.json'
    if args.mode == 'capture':
        record.write(record.HERE / 'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    elif record.sha(path) != args.study_sha256:
        raise ValueError('external study identity')
    obj = driver.build(model, protocol, args.freeze_sha256)
    if args.mode == 'capture':
        record.write(path, obj)
    elif path.read_bytes() != record.encoded(obj):
        raise ValueError('exact study replay')
    print({'status': 'PASS', 'counts': obj['counts'], 'study_sha256': record.sha(path)})
