"""From root: .venv/bin/python -B tools/c2_grade.py watch | qc | flicker | bench"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys,time,os
sys.path.insert(0,'src')
import final as F,comp as C,cv2,numpy as np
D=Path('renders/c2')
G=D/'graded'
F.HOME[12]=F.LEN[12]=192
F.START[12]=629
C.GRADE[12]=C.GRADE[8].copy()

def check_frame(f):
    import OpenEXR
    p=D/f's12_{f:04d}.exr'
    with OpenEXR.File(str(p)) as src:
        im=src.channels()['RGB'].pixels
        assert im.shape==(804,1920,3) and im.dtype==np.float16 and np.isfinite(im).all(),f
    return F.job((str(D),str(G),12,f))

def watch():
    G.mkdir(exist_ok=True)
    pending={f for f in range(1,193) if not (G/f'f_{629+f:04d}.png').exists()}
    with ProcessPoolExecutor(3) as ex:
        while pending:
            ready=[f for f in sorted(pending) if all((D/f's12_{i:04d}.exr').exists() for i in (f-1,f,f+1) if 1<=i<=192)]
            if not ready:
                time.sleep(5)
                continue
            for idx in ex.map(check_frame,ready): pending.remove(idx-629)
            print(time.strftime('%T'),ready,'remaining',len(pending),flush=True)

def bench():
    for f in [1,98,192]:
        img=C.grade(C.load(str(D/f's12_{f:04d}.exr')),12)
        assert cv2.imwrite(str(D/f'bench_{f:04d}.png'),np.rint(img[:,:,::-1]*255).astype('uint8'))
        print(f,img.mean(axis=(0,1)),img.mean(),img.min(),img.max())

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='watch': watch()
    elif mode=='bench': bench()
    elif mode=='qc':
        import qc
        os.environ['GRADE_DIR']=str(G)
        sys.argv=['qc.py','12']
        qc.main()
    elif mode=='flicker':
        import runpy
        sys.argv=['src/flicker.py',str(D),'12']
        runpy.run_path(sys.argv[0])
