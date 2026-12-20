"""Run from project root with /usr/bin/python3 -I tools/c1_render.py prepare|wb|bench|final|fetch [shot ...]."""
import sys, time, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_client as srv,b2
OUT=Path('renders/c1')
BUILD=Path('build/c1')
CODE=b2.CODE.replace("'b2_review')","'b2_review','c1_finish')").replace('import b2_review','import c1_finish').replace('result = b2_review.','result = c1_finish.')
SPP={8:48,9:48,10:48,11:48}
CHECK={8:[1,49,87],9:[6,32,83],10:[15,55,94],11:[135,140,192]}

def log(msg):
    line=time.strftime('%F %T ')+str(msg)
    print(line,flush=True)
    with (OUT/'render_log.txt').open('a') as fp: print(line,file=fp)

def get(p):
    temp=p.with_suffix('.part')
    srv.download('welcome-home/'+str(p),str(temp))
    assert temp.stat().st_size>1000
    temp.replace(p)

def submit(name,call):
    log(call)
    record=OUT/(name+'.json')
    if record.exists():
        j=json.loads(record.read_text())
    else:
        pending=record.with_suffix('.pending')
        with pending.open('x') as fp: print(call,file=fp)
        j=srv.job('/exec',{'code':CODE%call})
        record.write_text(json.dumps(j,indent=1))
        pending.unlink()
    r=(j.get('payload') or {}).get('result')
    if not r or 'err' in r or j['status']!='done':
        sys.exit(str(r or j)[-3000:])
    log(f"job {j['id']} {j['took_s']}s {r}")
    return r

def main(mode,*args):
    shots=list(map(int,args)) or list(CHECK)
    if mode=='upload':
        b2.main('upload','film','c1_finish')
        return
    if mode in ('wb','bench','final'):
        for s in CHECK:
            info=json.loads((OUT/f'prepare{s}.json').read_text())['payload']['result']
            assert info['blur'] and info['shutter']==.5 and info['approved']==info['saved']
    for s in shots:
        if mode=='prepare':
            submit(f'prepare{s}',f'prepare({s},{SPP[s]})')
        elif mode=='fetch':
            get(BUILD/f'shot{s}.blend')
        else:
            assert mode in ('wb','bench','final','spill')
            groups=[CHECK[s]] if mode!='final' else [list(range(a,min(a+12,b2.LEN[s]+1))) for a in range(1,b2.LEN[s]+1,12)]
            if mode=='spill': groups=[[174,179,181]]
            for frames in groups:
                wb=mode=='wb'
                files=[(BUILD/'wb'/f's{s}_{f:04}.png' if wb else OUT/f's{s}_{f:04}.exr') for f in frames]
                if all(p.exists() for p in files): continue
                # Keep the range's receipt key stable even if a benchmark or
                # spill check already supplied some of its frames.
                name=f'{mode}{s}_{frames[0]:03}'
                if mode=='final':
                    frames=[f for f,p in zip(frames,files) if not p.exists()]
                r=submit(name,f'render({s},{frames},"{mode}",{SPP[s]})')
                if not wb: assert r['blur'] and r['shutter']==.5 and r['samples']==SPP[s]
                for p in files:
                    if not p.exists(): get(p)
    log(mode+' complete')

if __name__=='__main__': main(*sys.argv[1:])
