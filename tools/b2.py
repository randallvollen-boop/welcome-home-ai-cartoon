"""Run with /usr/bin/python3 -I tools/b2.py. One async job at a time.
upload | build SHOT [F F F] | cycles/wb SHOT [FIRST LAST] | fetch SHOT
"""
import sys,json,time,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_client as srv

OUT=Path('build/b2')
REMOTE='welcome-home/build/b2/'
LEN={8:110,9:96,10:132,11:200}
CODE="""
import contextlib, io, sys, traceback
old_path = sys.path[:]
mods = ('seal_controls','welcome_home_shots','bl','geo','world','chick','seal','anim','igloo','film','b1_review','audit_contact','b1_door','b1_walk','b2_motion','b2_review')
saved = {m:sys.modules.pop(m) for m in mods if m in sys.modules}
sys.path.insert(0,REMOTE_SRC)
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        import b2_review
        result = b2_review.%s
except Exception:
    result = {'err':traceback.format_exc(), 'log':buf.getvalue()[-1200:]}
finally:
    sys.path[:] = old_path
    for m in mods:
        sys.modules.pop(m,None)
    sys.modules.update(saved)
""".replace("REMOTE_SRC", repr(srv.project + "/src").replace("%", "%%"))

def submit(call, name):
    j=srv.job('/exec',{'code':CODE%call})
    r=(j.get('payload') or {}).get('result')
    (OUT/(name+'.json')).write_text(json.dumps(j,indent=1))
    if not r or 'err' in r:
        sys.exit(json.dumps(r or j,indent=1)[-3200:])
    print(name,r,flush=True)
    return r

def get(rel):
    srv.download(REMOTE+rel,str(OUT/rel))

def main(mode,*args):
    if mode=='upload':
        for n in args or [p.stem for p in sorted(Path('src').glob('*.py'))]:
            p=Path('src',n+'.py')
            r=srv.req('PUT','/files/welcome-home/src/'+p.name,raw=p.read_bytes())
            if not r.get('ok'): sys.exit(r)
            print(n,r)
        return
    if mode=='anchors':
        submit('anchors()','anchors')
        return
    s,*frames=map(int,args)
    if mode=='build':
        r=submit(f'build({s},{frames})',f'build{s}')
        for suffix in ['audit.csv','paths.json']:
            get(f's{s}_{suffix}')
        for f in r['frames']:
            get(f'checks/s{s}_{f:03}.png')
    elif mode=='fetch':
        get(f'shot{s}.blend')
    else:
        assert mode in ('wb','cycles')
        a,b=frames or (1,LEN[s])
        for first in range(a,b+1,12):
            batch=list(range(first,min(b+1,first+12)))
            name=f'{mode}{s}_{first:03}'
            if (OUT/(name+'.json')).exists():
                sys.exit('Job already recorded, inspect '+name)
            submit(f"render({s},'{mode}',{batch})",name)
            for f in batch:
                get(f'{mode}/s{s}_{f:03}.png')

if __name__=='__main__':
    main(*sys.argv[1:])
