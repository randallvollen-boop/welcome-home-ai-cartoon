"""Submit a small self-contained A1 batch to the shared queue and retrieve the PNGs.
python3 tools/a1.py [--final] seal_turn_front seal_face_happy
"""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_client as srv

ROOT = Path(__file__).resolve().parents[1]
SERVER = srv.project
CODE = """
import contextlib, io, sys, traceback
old_path = sys.path[:]
mods = ('seal_controls','welcome_home_shots','bl','geo','world','chick','seal','anim','igloo','a1_review')
saved = {m:sys.modules.pop(m) for m in mods if m in sys.modules}
sys.path.insert(0, %r+'/src')
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        import a1_review
        result = a1_review.run(%r,%r)
except Exception:
    result = {'err':traceback.format_exc(), 'log':buf.getvalue()[-1200:]}
finally:
    sys.path[:] = old_path
    for m in mods:
        sys.modules.pop(m,None)
    sys.modules.update(saved)
"""


def main(args):
    final = '--final' in args
    names = [n for n in args if n!='--final']
    for mod in ('seal','seal_controls','anim','chick','igloo','a1_review'):
        path = ROOT/'src'/(mod+'.py')
        if path.exists():
            r = srv.req('PUT','/files/welcome-home/src/'+path.name,raw=path.read_bytes())
            if not r.get('ok'):
                sys.exit(r)
    j = srv.job('/exec',{'code':CODE%(SERVER,names,final)})
    result = (j.get('payload') or {}).get('result')
    if not result or 'err' in result:
        sys.exit(json.dumps(result or j,indent=2)[-4500:])
    print(json.dumps(result,indent=2),flush=True)
    for name in names:
        rel = 'renders/a1/'+('' if final else 'checks/')+name+'.png'
        srv.download('welcome-home/'+rel,str(ROOT/rel))


if __name__ == '__main__':
    main(sys.argv[1:])
