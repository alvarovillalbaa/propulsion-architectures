"""Replay both blade-crossing studies in a bounded, read-only Gitless export."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

OWNER = Path(__file__).resolve().parents[1]
SUCCESSORS = Path("successors")
PARENT = SUCCESSORS / "blade-joint-scatter-v1"
OLD_EXPORT = SUCCESSORS / "blade-joint-scatter-v1.0.1/results/replay-0-1-export.json"
RUNS = (
    (SUCCESSORS / "blade-order-crossings-v1", "run_crossings.py",
     "8c4e25e9b26105ecbeed9d14867dd353a4986df6259d40edfecf552a39e3bedf",
     "bdf858c89956ad354c088acce18e560ca5d5a325d8af8f8dcc4ab1b5e59cb974"),
    (SUCCESSORS / "blade-order-crossings-v1.1", "run_refinement.py",
     "ed96c060b638494da371b9521227674cee1962a21f6ffc74d24d99e1fab8e8be",
     "3a9e82a358971dcb894bc5dd3a886b1608a86bcbb3c532df072077793ee3777b"),
)

WRAPPER = r'''
import os, pathlib, runpy, socket, sys
original, entry, *args = sys.argv[1:]
repo = pathlib.Path(original)
script = pathlib.Path(entry).resolve()
sys.path.insert(0, str(script.parent))

def original_path(path):
    return isinstance(path, (str, bytes, os.PathLike)) and pathlib.Path(os.fsdecode(path)).resolve().is_relative_to(repo)

def guard(event, args):
    if event.startswith('socket.') or event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.fork'):
        raise PermissionError(event)
    if event in ('os.mkdir', 'os.remove', 'os.rmdir', 'os.rename', 'os.link',
                 'os.symlink', 'os.truncate', 'os.chmod', 'os.utime'):
        raise PermissionError(event)
    if event == 'open':
        path, _, flags = args
        if original_path(path) or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
            raise PermissionError(event)
    if event in ('os.listdir', 'os.scandir') and original_path(args[0]):
        raise PermissionError(event)

sys.addaudithook(guard)
probes = (
    lambda: socket.socket(),
    lambda: socket.getaddrinfo('example.invalid', 443),
    lambda: (repo / 'README.md').read_bytes(),
    lambda: pathlib.Path('probe.txt').write_bytes(b'probe'),
    lambda: pathlib.Path('probe-dir').mkdir(),
    lambda: os.system(':'),
)
for probe in probes:
    try:
        probe()
    except PermissionError:
        continue
    raise RuntimeError('isolation probe allowed')
sys.argv = [str(script), *args]
runpy.run_path(str(script), run_name='__main__')
'''


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def ensure(condition, detail):
    if not condition:
        raise ValueError(detail)


def inputs():
    upstream = OWNER / OLD_EXPORT
    ensure(digest(upstream) == "75fd180f66988ec801867245b0f186af0fd2c08c06ba4bb474b1891495a82ed1",
           "pinned upstream export file list")
    files = {Path(name): pin for name, pin in json.loads(upstream.read_text())["files_sha256"].items()}
    files[PARENT / "results/study.json"] = "12f49fda373178bad3a17c0a25af596c5d094c863ef21ebafe09d976ee42d3e0"
    files[PARENT / "results/first-attempt.json"] = "5fc860bf2160fd36160dbaeaefe66cb093c0803d3b66dca4381896beae45b93f"
    for directory, _, freeze, study in RUNS:
        files[directory / "freeze.json"] = freeze
        files[directory / "results/study.json"] = study
        attempt = directory / "results/first-attempt.json"
        files[attempt] = digest(OWNER / attempt)
        for name, pin in json.loads((OWNER / directory / "freeze.json").read_text())["files_sha256"].items():
            files[directory / name] = pin
    return files


def replay(python):
    files = inputs()
    size = sum((OWNER / p).stat().st_size for p in files)
    ensure(size <= 16 * 1024**2, "export exceeds 16 MiB logical input limit")
    reports, replayed, refused = [], [], []
    with TemporaryDirectory(prefix="ae03-crossing-proof-", dir="/private/tmp") as name:
        stage = Path(name)
        for path, expected in files.items():
            src = OWNER / path
            ensure(not src.is_symlink() and src.resolve().is_relative_to(OWNER) and not path.is_absolute(), str(path))
            ensure(digest(src) == expected, f"changed input {path}")
            dest = stage / path
            ensure(dest.resolve().is_relative_to(stage), str(path))
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dest)
        ensure(not (stage / ".git").exists(), "unexpected Git metadata")
        for directory, runner, freeze, study in RUNS:
            for action in ("replay", "audit"):
                cmd = [python[action], "-I", "-B", "-c", WRAPPER, str(OWNER), str(directory / runner), action,
                       "--freeze-sha256", freeze, "--study-sha256", study]
                result = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=240)
                ensure(result.returncode == 0, result.stderr)
                if action == "replay":
                    ensure(result.stdout.strip() == study, "expected exact replay hash")
                    replayed.append(study)
                else:
                    report = json.loads(result.stdout)
                    ensure(report["status"] == "PASS" and report["study_sha256"] == study, "bound independent audit")
                    reports.append(report)
                cmd[-1 if action == "audit" else -3] = "0" * 64
                refused_result = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=20)
                ensure(refused_result.returncode != 0 and "pinned" in refused_result.stderr, "wrong pin was not refused")
                refused.append({"study": study, "wrong_pin": "study" if action == "audit" else "freeze"})
    ensure(not stage.exists() and all(digest(OWNER / p) == pin for p, pin in files.items()), "cleanup and retained source bytes")
    return {"status": "PASS", "source_files": len(files), "logical_bytes": size,
            "copied_payload_bytes": 0, "temporary_export_removed": True,
            "isolation": ["Git metadata absent", "network and DNS denied", "original-workspace reads denied",
                          "writes, mkdir and process creation denied"],
            "six_isolation_probes_per_process": True,
            "runtimes": {k: subprocess.check_output([v, "--version"], text=True).strip() for k, v in python.items()},
            "exact_replays": replayed, "independent_audits": reports, "negative_pin_controls": refused,
            "files_sha256": {str(p): h for p, h in files.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-python", required=True)
    parser.add_argument("--audit-python", default=sys.executable)
    args = parser.parse_args()
    print(json.dumps(replay({"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
