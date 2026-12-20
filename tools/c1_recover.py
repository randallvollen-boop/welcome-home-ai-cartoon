"""Record a completed existing C1 async job after a polling interruption.
Run via /usr/bin/python3 -I tools/c1_recover.py RANGE_NAME JOB_NUMBER.
GET only. Use after the original client has stopped.
"""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from c1_render import OUT,log,srv

def recover(name,job_id):
    record=OUT/(name+'.json')
    marker=record.with_suffix('.pending')
    if record.exists():
        print('Already recorded',record)
        return
    expected=marker.read_text().strip()
    j=srv.req('GET',f'/jobs/{int(job_id)}')
    r=(j.get('payload') or {}).get('result')
    if j.get('status')!='done' or not r or 'err' in r:
        sys.exit(str(j)[-1000:])
    assert str(j['id'])==job_id
    assert expected==f'render({r["shot"]},{r["frames"]},"final",{r["samples"]})'
    assert r['blur'] and r['shutter']==.5
    with record.open('x') as handle: json.dump(j,handle,indent=1)
    marker.unlink()
    log(f'Recovered {name} from job {job_id} by GET')

if __name__=='__main__': recover(*sys.argv[1:])
