"""Grade each frame as soon as both adjacent EXRs are available."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys,time
sys.path.insert(0,'src')
import final as F

def main():
    rd=Path('renders/c1')
    od=Path('renders/graded')
    od.mkdir(exist_ok=True)
    pending={(s,f) for s,length in F.HOME.items() for f in range(1,length+1)
             if not (od/f'f_{F.START[s]+f:04d}.png').exists()}
    def ready(s,f):
        return all((rd/f's{s}_{i:04d}.exr').exists() for i in (f-1,f,f+1) if 1<=i<=F.LEN[s])
    with ProcessPoolExecutor(4) as pool:
        while pending:
            batch=[(str(rd),str(od),s,f) for s,f in sorted(pending) if ready(s,f)]
            if not batch:
                if '--watch' not in sys.argv: raise RuntimeError('Waiting on missing EXRs')
                time.sleep(8)
                continue
            for idx,(_,_,s,f) in zip(pool.map(F.job,batch),batch):
                pending.remove((s,f))
            print(time.strftime('%T'),len(batch),'processed,',len(pending),'remaining',flush=True)
if __name__=='__main__': main()
