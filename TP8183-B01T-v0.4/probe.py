"""Run three single-fault variants on temporary copies of the timing model."""
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
MODES = ('immediate', 'window', 'untilSettlement')


def require(test, message):
    if not test:
        raise SystemExit('FAIL  ' + message)


def run(source):
    with TemporaryDirectory() as folder:
        temp = Path(folder)
        (temp / 'vectors.json').write_bytes((ROOT / 'vectors.json').read_bytes())
        (temp / 'replay.py').write_text(source, encoding='utf-8')
        simulate = runpy.run_path(str(temp / 'replay.py'))['simulate']
        traces = json.loads((temp / 'vectors.json').read_bytes())['traces']
        return {(label, mode): simulate(events, mode)
                for label, _, events in traces for mode in MODES}


def variant(source, original, replacement):
    require(source.count(original) == 1, 'unrecognized replay source')
    return source.replace(original, replacement)


def models():
    source = (ROOT / 'replay.py').read_text(encoding='utf-8')
    voided = "                note = 'VOID_NO_CHANGE'"
    clear = """                void = False
                note = 'RESTORED'"""
    restart = """                void = False
                first, close = event, t + wait
                note = 'RESTART'"""
    return {
        'correct': run(source),
        'late': run(variant(source, 'if first is None and t > latest:',
                            'if first is None and t >= expiry:')),
        'clear': run(variant(source, voided, clear)),
        'restart': run(variant(source, voided, restart)),
    }


def main():
    if not __debug__:
        raise SystemExit('Run Python with assertions enabled.')
    expected = json.loads((ROOT / 'expected.json').read_bytes())
    require(expected['columns'] == list(MODES), 'policy order')
    target = {(label, m): row[i] for label, row in expected['terminals'].items()
              for i, m in enumerate(MODES)}
    require(len(target) == 54, 'expected 18 traces under three policies')
    # Pin the exact failures and times so that incidental failures cannot pass.
    wrong = {
        'correct': {},
        'late': {('G1', m): 'COMPLETE@91' if m == 'immediate' else 'COMPLETE@97'
                 for m in MODES},
        'clear': {(g, m): 'COMPLETE@97' for g in ('G2', 'G3') for m in MODES[1:]},
        'restart': {('G3', m): 'COMPLETE@97' for m in MODES[1:]},
    }
    outcomes = models()
    for fault, results in outcomes.items():
        require(set(results) == set(target), 'missing cases in ' + fault)
        errors = {k: r['terminal'] for k, r in results.items() if r['terminal'] != target[k]}
        require(errors == wrong[fault], 'unexpected terminal differences for ' + fault)
        print(f"{fault:8} {len(errors)}/54 changed  " +
              ', '.join(f'{g}/{m} {out}' for (g, m), out in errors.items()))
    for mode in MODES[1:]:
        for fault, pair in [('correct', ('VOID', 'VOID')),
                            ('clear', ('COMPLETE', 'COMPLETE')),
                            ('restart', ('WAIT', 'COMPLETE'))]:
            for g, state in zip(('G2', 'G3'), pair):
                step = outcomes[fault][g, mode]['steps'][4]
                require(step == [97, 'SETTLE', state], f'{fault} {g} {mode} at S97')
    print('PASS  All three injected faults detected by terminal outcomes alone.')


if __name__ == '__main__':
    main()
