"""Prepare exact direct GET commands; record terminal results offline."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import shlex
import tempfile
import record


def command(spec, folder):
    prefix = Path(folder)/spec['id']
    return ['curl', '-LsS', '--max-redirs', '0', '--retry', '0', '--connect-timeout', '10', '--max-time', '45', '--max-filesize', '65536',
        '--proto', '=https', '--proto-redir', '=https', '--dump-header', str(prefix)+'.headers', '--output', str(prefix)+'.body', '--stderr', str(prefix)+'.stderr', spec['url']]


def headers(raw):
    code = None; selected = {}
    for line in raw.decode('iso-8859-1').splitlines():
        if line.startswith('HTTP/'): code = int(line.split()[1]); selected = {}
        elif ':' in line:
            key, value = line.split(':', 1)
            if key.lower() in ['content-type', 'content-length', 'last-modified', 'etag', 'date']: selected[key.lower()] = value.strip()
    return code, selected


def prepare(pin):
    record.checked(pin)
    if (record.HERE/'raw').exists() or (record.HERE/'results').exists(): raise ValueError('preserve first acquisition')
    folder = Path(tempfile.mkdtemp(prefix='ae03-geometry-source-', dir='/private/tmp'))
    specs = record.load(record.HERE/'requests.json')['sources']
    plan = {'freeze_sha256': pin, 'temporary_folder': str(folder), 'rows': [{'id': s['id'], 'command': command(s, folder)} for s in specs]}
    record.write(record.HERE/'results/transfer-plan.json', plan)
    for row in plan['rows']: print({'id': row['id'], 'command': shlex.join(row['command'])})


def capture(pin, source_id, returncode):
    record.checked(pin); plan = record.load(record.HERE/'results/transfer-plan.json'); specs = record.load(record.HERE/'requests.json')['sources']
    index = next(i for i, s in enumerate(specs) if s['id'] == source_id); folder = Path(plan['temporary_folder']); prefix = folder/source_id
    if any(not (record.HERE/('results/transfer-'+s['id']+'.json')).exists() for s in specs[:index]): raise ValueError('serial source order')
    if plan['rows'][index]['command'] != command(specs[index], folder): raise ValueError('changed transfer command')
    paths = [Path(str(prefix)+suffix) for suffix in ['.headers', '.body', '.stderr']]
    code, hs = headers(paths[0].read_bytes() if paths[0].exists() else b''); raw = paths[1].read_bytes() if paths[1].exists() else b''
    ok = returncode == 0 and code == 200 and 0 < len(raw) <= 65536 and hs.get('content-type', '').split(';')[0] in ['text/plain', 'application/octet-stream']
    body = record.HERE/'raw'/(source_id+('.txt' if ok else '.failed-body')); body.parent.mkdir(exist_ok=True)
    with body.open('xb') as f: f.write(raw[:65536])
    result = {'id': source_id, 'url': specs[index]['url'], 'status': 'ACQUIRED' if ok else 'RETAINED_SOURCE_FAILURE',
        'curl_returncode': returncode, 'http_status': code, 'headers': hs, 'recorded_at': datetime.now(timezone.utc).isoformat(),
        'body': {'path': str(body.relative_to(record.HERE)), 'sha256': record.sha(body), 'bytes': body.stat().st_size}}
    if not ok: result['stderr'] = paths[2].read_text()[:4096] if paths[2].exists() else ''
    record.write(record.HERE/('results/transfer-'+source_id+'.json'), result)
    for p in paths:
        if p.exists(): p.unlink()
    print({'id': source_id, 'status': result['status'], 'bytes': result['body']['bytes']})


def finish(pin):
    record.checked(pin); plan = record.load(record.HERE/'results/transfer-plan.json')
    rows = [record.load(record.HERE/('results/transfer-'+s['id']+'.json')) for s in plan['rows']]
    Path(plan['temporary_folder']).rmdir()
    result = {'freeze_sha256': pin, 'status': 'PASS' if all(r['status'] == 'ACQUIRED' for r in rows) else 'INCOMPLETE',
        'rows': rows, 'direct_GET_attempts': len(rows), 'automatic_retries': 0, 'redirects': 0,
        'raw_bytes': sum(r['body']['bytes'] for r in rows), 'temporary_directory_removed': True, 'browser_exposure_before_freeze': True}
    record.write(record.HERE/'results/acquisition.json', result)
    print({'status': result['status'], 'raw_bytes': result['raw_bytes'], 'acquisition_sha256': record.sha(record.HERE/'results/acquisition.json')})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['prepare', 'record', 'finish']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--id'); p.add_argument('--returncode', type=int); a = p.parse_args()
    if a.mode == 'prepare': prepare(a.freeze_sha256)
    elif a.mode == 'record': capture(a.freeze_sha256, a.id, a.returncode)
    else: finish(a.freeze_sha256)
