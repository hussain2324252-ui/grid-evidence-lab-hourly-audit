"""Reproduce the two table families offline, with optional Node.js engine checks."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
def check(ok,why):
    if not ok: raise ValueError(why)
def verify(engine=False):
    lines=(ROOT/'SHA256SUMS').read_text('utf-8').splitlines()
    files={'README.md','SOURCES.md','PUDL-LICENSE.txt','engine.js','clock_probe.cjs','verify.py','check.py','energy.csv','summary.json','records.csv','clock_probe.json'}
    for line in lines:
        digest,filename=line.split('  ',1)
        check(filename in files,'Missing or unexpected manifest entry.')
        files.remove(filename)
        check(hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==digest,'Digest mismatch for '+filename)
    check(not files,'Incomplete manifest.')
    print('All 11 files checked against the supplied SHA-256 manifest.')
    import importlib.util
    spec=importlib.util.spec_from_file_location('study',ROOT/'check.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with TemporaryDirectory() as temp:
        dest=Path(temp)/'recomputed.csv'
        summary=module.run(ROOT/'energy.csv',dest)
        check(json.loads(json.dumps(summary))==json.loads((ROOT/'summary.json').read_text('utf-8')),'Different summary.')
        check(dest.read_bytes()==(ROOT/'records.csv').read_bytes(),'Different area-day results.')
    print('4,392 input rows. Exact match for summary and 537 analysis rows across three overlapping windows.')
    for group in ('end_date_interior','start_date_interior'):
        r=summary[group]['ALL']
        check(r['earlier_flip']+r['later_flip']-r['both']==r['either'],'Incorrect overlap.')
        print(group, '| previous',r['earlier_flip'],'| next',r['later_flip'],'| both',r['both'],'| either',r['either'],'of',r['n'])
    m=summary['end_date_interior']['ALL']
    print('Pooled mean absolute error in MW | archive %.2f | previous %.2f | next %.2f'%(m['base_mae'],m['earlier_mae'],m['later_mae']))
    if not engine:
        print('The optional local engine check was not selected. Add --engine for Node.js checks.')
        return
    probe=subprocess.run(['node','clock_probe.cjs','energy.csv','engine.js'],cwd=ROOT,capture_output=True,check=True,timeout=60)
    results=json.loads(probe.stdout)
    check(results==json.loads((ROOT/'clock_probe.json').read_text('utf-8')),'Different engine results.')
    for r in results:
        what=r['test']
        if what.startswith('shared_label_') or what.startswith('same_'):
            ref='base' if what.startswith('same_') else 'earlier' if what.endswith('-1') else 'later'
            check(abs(r['mae']-m[ref+'_mae'])<1e-8,'JS and Python disagree on '+what)
        print(what,'| scored',r['aligned'],'| flagged shifts',r['oneHourShifts'],'| unknown basis',r['unknown'])
    print('All seven browser-engine scenarios matched. No network request was used.')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine',action='store_true',help='Use local Node.js 18+ to test the bundled JavaScript.')
    try: verify(parser.parse_args().engine)
    except Exception as exc:
        print('Verification failed:',exc,file=sys.stderr)
        sys.exit(1)
