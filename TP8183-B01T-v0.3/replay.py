"""TP8183-B01T. Deterministic policy examples. No network or external packages."""
import json
from pathlib import Path

folder = Path(__file__).resolve().parent
data = json.loads((folder/'vectors.json').read_text())
cfg = data['creation']
policies = data['policies']
end = cfg['primaryEndExclusive']
latest = end + cfg['reviewBudget']
expiry = cfg['expiredAt']

def admit(deadline, wait):
    return deadline > latest + wait + cfg['margin']

def simulate(events, mode):
    wait = policies[mode]
    assert admit(expiry, wait)
    result = None
    activated = False
    first = None
    close = None
    void = False
    history = []
    previous = -1
    commits = 0
    for t,event in events + data['tail']:
        assert t >= previous
        previous = t
        if result:
            note = 'TERMINAL_NO_CHANGE'
        elif event == 'PRIMARY_CONFLICT':
            assert t < end and not activated
            activated = True
            note = 'BACKUP_ACTIVE'
        elif event == 'EXPIRY_CHECK':
            assert t == expiry
            note = 'REFUND_ELIGIBLE'
        elif event == 'CLAIM':
            assert t >= expiry
            note = 'REFUND'
        elif t >= expiry:
            note = 'TIMEOUT'
        elif event in ('YES', 'NO'):
            assert activated
            if first is None and t > latest:
                # An overdue initial response never starts a window.
                note = 'LATE_FIRST_IGNORED'
            elif first is None:
                first, close = event, t+wait
                note = ('COMPLETE' if event=='YES' else 'REJECT') if wait==0 else 'PENDING'
            elif void:
                # Further statements cannot restore a disqualified backup.
                note = 'VOID_NO_CHANGE'
            elif event == first:
                note = 'RETRY'
            elif mode == 'untilSettlement' or t < close:
                void = True
                note = 'VOID_BACKUP'
            else:
                note = 'LATE_EVIDENCE'
        elif event == 'SETTLE':
            if void:
                note = 'VOID'
            elif first is None:
                note = 'NO_VERDICT'
            elif t < close:
                note = 'WAIT'
            else:
                note = 'COMPLETE' if first=='YES' else 'REJECT'
        else:
            raise ValueError(event)
        if note in ('COMPLETE','REJECT','REFUND'):
            assert not result
            assert (t >= expiry) == (note == 'REFUND')
            if note!='REFUND':
                assert not void and first and t>=close
            result = note+'@'+str(t)
            commits += 1
        history.append([t,event,note])
    assert commits==1
    return {'terminal':result,'steps':history}

def main():
    rows = {}
    for label, title, events in data['traces']:
        assert label not in rows
        rows[label] = {mode:simulate(events,mode) for mode in policies}
    admission={str(t): [admit(t,w) for w in policies.values()] for t in (92,93,97,98)}
    expected = json.loads((folder/'expected.json').read_text())
    outputs = {k:[x[m]['terminal'] for m in policies] for k,x in rows.items()}
    if expected != dict(columns=list(policies),terminals=outputs,admitBackupWhenExpiredAtIs=admission):
        raise SystemExit('Outcomes differed from the proposed expectations')
    for mode in policies:
        assert rows['C1'][mode]['steps'][-2][2]=='REFUND_ELIGIBLE'
        assert rows['C1'][mode]['steps'][-1][2]=='REFUND'
    for mode in ('window','untilSettlement'):
        assert rows['E3'][mode]['steps'][2][2]=='WAIT'
        assert rows['E1'][mode]['steps'][2][2]=='RETRY'
        assert rows['E4'][mode]['steps'][2][2]=='TIMEOUT'
        assert rows['B1'][mode]['steps'][2][2]==rows['B2'][mode]['steps'][2][2]=='VOID_BACKUP'
    print(json.dumps(dict(columns=list(policies),admission=admission,runs=rows),indent=2))

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run Python with assertions enabled.')
    main()
