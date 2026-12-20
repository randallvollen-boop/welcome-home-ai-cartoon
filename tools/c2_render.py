"""Run from the project root with /usr/bin/python3 -IB tools/c2_render.py [final]."""
import sys, json, time, hashlib
from pathlib import Path
sys.path.insert(0,str(Path('tools').resolve()))
import render_client as srv, c1_render as c
D=Path('renders/c2')
c.OUT=D
source=hashlib.sha256(Path('build/shot12.blend').read_bytes()).hexdigest()
setup="""
import os, hashlib, bpy
import c1_finish as cf
cf.OUT=cf.BUILD=cf.ROOT+'/renders/c2/'
cf.LENGTH[12]=192
def prepare():
    src=cf.ROOT+'/build/shot12.blend'
    with open(src,'rb') as fp:
        digest=hashlib.sha256(fp.read()).hexdigest()
    assert digest=='SOURCE_HASH',digest
    os.makedirs(cf.OUT,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=src)
    sc=bpy.context.scene
    sc.frame_set(1)
    before=cf.motion(sc)
    cf.render_setup(sc,spp=48)
    cf.light(sc,12)
    sc.frame_set(1)
    ims=sc.render.image_settings
    ims.file_format='OPEN_EXR'
    ims.color_depth='16'
    ims.exr_codec='ZIP'
    ims.color_mode='RGB'
    bpy.ops.wm.save_as_mainfile(filepath=cf.OUT+'shot12.blend',compress=True)
    sc=cf.open_scene(12)
    after=cf.motion(sc)
    assert before==after and sc.frame_start==1 and sc.cycles.samples==48
    return dict(source=digest,approved=before,saved=after,blur=sc.render.use_motion_blur,
        shutter=sc.render.motion_blur_shutter,fur=sum(o.type=='CURVES' for o in sc.objects),
        static=[o.name for o in sc.objects if o.name.startswith(cf.STATIC)],
        samples=sc.cycles.samples,fps=sc.render.fps,engine=sc.render.engine,
        devices=[d.name for d in bpy.context.preferences.addons['cycles'].preferences.devices if d.use])
def wb(frames):
    import shot_intro
    sc=cf.open_scene(12)
    trail=shot_intro.workbench(sc)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_depth='8'
    for f in frames:
        sc.frame_set(f)
        trail(f)
        sc.render.filepath=cf.OUT+f'wb_{f:04d}.png'
        bpy.ops.render.render(write_still=True)
    return dict(frames=frames)
""".replace('SOURCE_HASH',source)
c.CODE=c.CODE.replace("'c1_finish')","'c1_finish','shot_intro')").replace('result = c1_finish.%s','exec('+repr(setup)+',globals())\n        result = %s')
def fetch(p):
    while not p.exists():
        try: c.get(p)
        except (OSError, SystemExit, __import__('http.client').client.HTTPException) as e:
            c.log('GET retry '+str(e))
            time.sleep(10)
def run():
    info=c.submit('prepare12','prepare()')
    assert info['approved']==info['saved'] and info['source']==source and info['blur'] and info['shutter']==.5
    fetch(D/'shot12.blend')
    checks=[1,98,192]
    c.submit('wb12',f'wb({checks})')
    for f in checks: fetch(D/f'wb_{f:04d}.png')
    for a in [0]+(list(range(1,193,12)) if 'final' in sys.argv else []):
        frames=list(range(a,a+12)) if a else checks
        name=f'final12_{a:03}' if a else 'bench12'
        todo=[f for f in frames if not (D/f's12_{f:04d}.exr').exists()]
        if not todo: continue
        r=c.submit(name,f'cf.render(12,{todo},"cycles",48)')
        assert r['blur'] and r['shutter']==.5 and r['samples']==48
        for f in todo: fetch(D/f's12_{f:04d}.exr')
    c.log('complete')
if __name__=='__main__': run()
