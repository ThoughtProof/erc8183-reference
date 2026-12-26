"""Verify this offline example bundle with Python 3.10+ and the standard library."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
FILES = {'README.md', 'expected.json', 'replay.py', 'results.json', 'vectors.json', 'verify.py'}
MODES = ['immediate', 'window', 'untilSettlement']
IDS = 'A1 B1 B2 C1 D1 D2 D3 D4 E1 E2 E3 E4 E5 F1 F2'.split()


def require(condition, message):
    if not condition:
        raise SystemExit('FAIL  ' + message)


def read(name):
    return (ROOT / name).read_bytes()


def check_manifest():
    seen = set()
    for line in read('SHA256SUMS').decode('ascii').splitlines():
        digest, sep, name = line.partition('  ')
        require(sep and name in FILES and name not in seen, 'unexpected or duplicate manifest entry')
        seen.add(name)
        require(hashlib.sha256(read(name)).hexdigest() == digest, 'SHA-256 mismatch for ' + name)
    require(seen == FILES, 'incomplete manifest')


def main():
    check_manifest()
    vectors = json.loads(read('vectors.json'))
    expect = json.loads(read('expected.json'))
    require(vectors['case_set'] == 'TP8183-B01T v0.2', 'unexpected version')
    require([row[0] for row in vectors['traces']] == IDS, 'trace list changed')
    require(list(vectors['policies']) == MODES == expect['columns'], 'policy order changed')
    require(vectors['policies'] == dict(immediate=0, window=5, untilSettlement=5), 'windows changed')
    require(vectors['creation'] == dict(primaryEndExclusive=80, reviewBudget=10,
                                         margin=2, expiredAt=100), 'timing parameters changed')
    require(vectors['tail'] == [[100, 'EXPIRY_CHECK'], [101, 'CLAIM']], 'refund timing changed')
    # Capturing text normalizes the host newline before the byte comparison.
    proc = subprocess.run([sys.executable, '-I', '-B', str(ROOT / 'replay.py')],
                          cwd=ROOT, stdout=subprocess.PIPE, text=True, check=True)
    require(proc.stdout.encode('utf-8') == read('results.json'), 'replay differs from results.json')
    data = json.loads(proc.stdout)
    require(data['columns'] == MODES and list(data['runs']) == IDS, 'missing runs or policies')
    require(sorted(data['admission']) == ['92', '93', '97', '98'], 'admission times changed')
    require(data['admission'] == expect['admitBackupWhenExpiredAtIs'], 'admission mismatch')
    for t, row in data['admission'].items():
        require(row == [int(t) > bound for bound in (92, 97, 97)], 'incorrect admission at ' + t)
    for label, _, events in vectors['traces']:
        result = data['runs'][label]
        require(list(result) == MODES, 'unexpected policy set for ' + label)
        for col, mode in enumerate(MODES):
            key = label + '/' + mode
            rec = result[mode]
            steps = rec['steps']
            require([step[:2] for step in steps] == events + vectors['tail'], 'event order ' + key)
            ends = [f'{op}@{t}' for t, _, op in steps if op in ('COMPLETE', 'REJECT', 'REFUND')]
            require(ends == [rec['terminal']] == [expect['terminals'][label][col]], 'outcome ' + key)
            if rec['terminal'] == 'REFUND@101':
                require(steps[-2:] == [[100, 'EXPIRY_CHECK', 'REFUND_ELIGIBLE'],
                                       [101, 'CLAIM', 'REFUND']], 'refund sequence ' + key)
    # F1 and F2 differ only in processing order at the first eligible settlement tick.
    f1, f2 = [row[2] for row in vectors['traces'][-2:]]
    require(f1 == [[79, 'PRIMARY_CONFLICT'], [90, 'YES'], [95, 'NO'], [95, 'SETTLE']]
            and f2 == f1[:2] + f1[:1:-1], 'F1/F2 input mismatch')
    for label, mode, pair in [
        ('F1', 'window', ['LATE_EVIDENCE', 'COMPLETE']),
        ('F2', 'window', ['COMPLETE', 'TERMINAL_NO_CHANGE']),
        ('F1', 'untilSettlement', ['VOID_BACKUP', 'VOID']),
        ('F2', 'untilSettlement', ['COMPLETE', 'TERMINAL_NO_CHANGE']),
    ]:
        steps = data['runs'][label][mode]['steps']
        require([step[2] for step in steps[2:4]] == pair, 'boundary ' + label + '/' + mode)
    print('PASS  TP8183-B01T v0.2')
    print('6 files verified | 15 traces x 3 policies = 45 outcomes | 12 admission checks')
    print('F1/F2 ordering verified | replay matches results.json (LF)')


if __name__ == '__main__':
    main()
