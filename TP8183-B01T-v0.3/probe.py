"""Optional G3 experiment. Mutate only temporary copies of the local Python model."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import runpy

ROOT = Path(__file__).resolve().parent
MODES = ('immediate', 'window', 'untilSettlement')
G3 = [[79, 'PRIMARY_CONFLICT'], [85, 'YES'], [89, 'NO'], [90, 'YES'], [97, 'SETTLE']]


def require(test, message):
    if not test:
        raise SystemExit('FAIL  ' + message)


def run(source):
    with TemporaryDirectory() as folder:
        temp = Path(folder)
        (temp/'vectors.json').write_bytes((ROOT/'vectors.json').read_bytes())
        (temp/'replay.py').write_text(source, encoding='utf-8')
        simulate = runpy.run_path(str(temp/'replay.py'))['simulate']
        traces = json.loads((temp/'vectors.json').read_bytes())['traces']
        events = {key: seq for key, _, seq in traces}
        events['G3'] = G3
        return {key: [simulate(seq, m) for m in MODES] for key, seq in events.items()}


def terminals(row):
    return [r['terminal'] for r in row]


def main():
    if not __debug__:
        raise SystemExit('Run Python with assertions enabled.')
    source = (ROOT/'replay.py').read_text(encoding='utf-8')
    fixed = "                note = 'VOID_NO_CHANGE'"
    restart = """                void = False
                first, close = event, t + wait
                note = 'RESTART'"""
    require(source.count(fixed) == 1, 'unknown implementation')
    correct = run(source)
    faulty = run(source.replace(fixed, restart))
    wanted = json.loads((ROOT/'expected.json').read_bytes())['terminals']
    require(len(wanted) == 17 and set(correct) == set(wanted) | {'G3'}, 'trace set')
    for key, expected in wanted.items():
        require(terminals(correct[key]) == terminals(faulty[key]) == expected, key)
    require(terminals(correct['G3']) == ['COMPLETE@85', 'REFUND@101', 'REFUND@101'], 'G3 control')
    require(terminals(faulty['G3']) == ['COMPLETE@85', 'COMPLETE@97', 'COMPLETE@97'], 'G3 restart')
    for i in (1, 2):
        require(correct['G2'][i]['steps'][4] == [97, 'SETTLE', 'VOID'], 'G2 control')
        require(faulty['G2'][i]['steps'][4] == [97, 'SETTLE', 'WAIT'], 'G2 restart')
    print('PASS  Both versions match all 51 terminal results in the main set.')
    print('G2    At S97 the waiting policies report VOID in the control and WAIT after restart.')
    print('G3    Control  ', *terminals(correct['G3']))
    print('G3    Restart  ', *terminals(faulty['G3']))


if __name__ == '__main__':
    main()
