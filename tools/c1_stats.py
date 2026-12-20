"""Check all the render receipts against the frame files and show per-shot times."""
from pathlib import Path
import json,statistics,datetime,sys
folder=Path('renders/c1')
durations={8:110,9:96,10:132,11:200}
totals=[]
for s,n in durations.items():
    checks={}
    stages={}
    for mode in ('bench','spill','final'):
        jobs=sorted(folder.glob(f'{mode}{s}_*.json'))
        for p in jobs:
            j=json.loads(p.read_text())
            item=j['payload']['result']
            assert j['status']=='done' and item['shot']==s and item['blur'] and item['shutter']==.5 and item['samples']==48
            assert len(item['frames'])<=12
            for k,v in item['times'].items():
                f=int(k)
                assert f not in checks and f in item['frames'] and 1<=f<=n
                checks[f]=v
        stages[mode]=len(jobs)
    files={int(p.stem.split('_')[1]) for p in folder.glob(f's{s}_*.exr')}
    if '--partial' not in sys.argv:
        assert files==set(checks)==set(range(1,n+1))
    a=list(checks.values())
    print('shot',s,'jobs',stages,'rendered',len(a),'downloaded',len(files))
    print('sum %.3f mean %.3f median %.3f range %.3f-%.3f'%(sum(a),statistics.mean(a),statistics.median(a),min(a),max(a)))
    totals+=a
print('total',len(totals),'sum %.3f mean %.3f median %.3f range %.3f-%.3f'%(sum(totals),statistics.mean(totals),statistics.median(totals),min(totals),max(totals)))
lines=(folder/'render_log.txt').read_text().splitlines()
start=next(l for l in lines if '"bench"' in l)
print('benchmark',start[:19],'last',lines[-1][:19],'elapsed',datetime.datetime.fromisoformat(lines[-1][:19])-datetime.datetime.fromisoformat(start[:19]))
