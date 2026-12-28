"""Offline terminal recording for three exclusive direct static-data GETs."""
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
            if key.lower() in ('content-type', 'content-length', 'last-modified', 'etag', 'date'): selected[key.lower()] = value.strip()
    return code, selected

def prepare(pin):
    record.checked(pin)
    if (record.HERE/'raw').exists() or (record.HERE/'results').exists(): raise ValueError('preserve first static acquisition')
    folder = Path(tempfile.mkdtemp(prefix='ae03-uiuc-static-', dir='/private/tmp')); specs = record.load(record.HERE/'requests.json')['curves']
    plan = {'freeze_sha256': pin, 'temporary_folder': str(folder), 'rows': [{'id': s['id'], 'command': command(s, folder)} for s in specs]}
    record.write(record.HERE/'results/transfer-plan.json', plan)
    for row in plan['rows']: print({'id': row['id'], 'command': shlex.join(row['command']).replace('=https', "'=https'")})

def capture(pin, curve_id, returncode):
    record.checked(pin); plan = record.load(record.HERE/'results/transfer-plan.json'); specs = record.load(record.HERE/'requests.json')['curves']
    index = next(i for i, s in enumerate(specs) if s['id'] == curve_id); prefix = Path(plan['temporary_folder'])/curve_id
    if any(not (record.HERE/('results/transfer-'+s['id']+'.json')).exists() for s in specs[:index]): raise ValueError('serial source order')
    if plan['rows'][index]['command'] != command(specs[index], prefix.parent): raise ValueError('source command changed')
    hp, bp, ep = (Path(str(prefix)+suffix) for suffix in ('.headers', '.body', '.stderr'))
    code, selected = headers(hp.read_bytes() if hp.exists() else b''); raw = bp.read_bytes() if bp.exists() else b''
    complete = returncode == 0 and code == 200 and 0 < len(raw) <= 65536 and selected.get('content-type', '').split(';')[0] in ('text/plain', 'application/octet-stream')
    path = record.HERE/'raw'/(curve_id+('.txt' if complete else '.failed-body')); path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream: stream.write(raw[:65536])
    obj = {'id': curve_id, 'url': specs[index]['url'], 'http_status': code, 'curl_returncode': returncode, 'status': 'ACQUIRED' if complete else 'RETAINED_SOURCE_FAILURE',
        'body': {'path': str(path.relative_to(record.HERE)), 'sha256': record.sha(path), 'bytes': path.stat().st_size}, 'headers': selected, 'recorded_at': datetime.now(timezone.utc).isoformat()}
    if not complete: obj['stderr'] = ep.read_text()[:4096] if ep.exists() else ''
    record.write(record.HERE/('results/transfer-'+curve_id+'.json'), obj)
    for path in (hp, bp, ep):
        if path.exists(): path.unlink()
    print({'id': curve_id, 'status': obj['status'], 'bytes': obj['body']['bytes']})

def finish(pin):
    record.checked(pin); plan = record.load(record.HERE/'results/transfer-plan.json'); rows = [record.load(record.HERE/('results/transfer-'+s['id']+'.json')) for s in plan['rows']]
    Path(plan['temporary_folder']).rmdir()
    record.write(record.HERE/'results/acquisition.json', {'status': 'PASS' if all(r['status'] == 'ACQUIRED' for r in rows) else 'INCOMPLETE', 'freeze_sha256': pin,
        'rows': rows, 'data_GETs': 3, 'automatic_retries': 0, 'raw_bytes': sum(r['body']['bytes'] for r in rows), 'temporary_directory_removed': True})
    print({'status': record.load(record.HERE/'results/acquisition.json')['status'], 'acquisition_sha256': record.sha(record.HERE/'results/acquisition.json')})

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=('prepare', 'record', 'finish')); p.add_argument('--freeze-sha256', required=True); p.add_argument('--id'); p.add_argument('--returncode', type=int); a = p.parse_args()
    if a.mode == 'prepare': prepare(a.freeze_sha256)
    elif a.mode == 'record': capture(a.freeze_sha256, a.id, a.returncode)
    else: finish(a.freeze_sha256)
