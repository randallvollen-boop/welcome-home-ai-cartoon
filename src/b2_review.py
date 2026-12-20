"""Build, compare against B1, audit, record paths and render independent batches."""
import bpy, os, time, json
import numpy as np
from bl import ROOT, gpu
from anim import channelbag
from audit_contact import surface, coords
import film, b1_review, b1_walk, b1_door, audit_contact

BASE = ROOT+'/build/b2/'
STILLS = {8:[47,65,87],9:[17,33,61],10:[57,67,101],11:[21,137,161]}


def curves():
    for act in bpy.data.actions:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        yield (act.name,fc.data_path,fc.array_index),fc


def compare(old, steps):
    channels = dict(curves())
    errors = {}
    for name,keys in old.items():
        fc = channels[name]
        assert [f for f,v in keys]==steps
        err = max(abs(fc.evaluate(f)-v) for f,v in keys)
        if err:
            errors[str(name)]=err
    return dict(count=sum(map(len,old.values())),max=max(errors.values(),default=0),
                differences=sorted(errors.items(),key=lambda x:-x[1])[:8])


def paths(sc,s):
    from bpy_extras.object_utils import world_to_camera_view
    indices = {n:np.argmin(coords(sc.objects[n].data)[:,axis])
               for n,axis in [('Flip_L',2),('Flip_R',2),('BeakU',1)]}
    def head(rig):
        ob = sc.objects[rig]
        bones = ob.pose.bones
        return ob.matrix_world @ ((bones['eye_L'].head+bones['eye_R'].head)*.5)
    from mathutils import Vector
    out = []
    for f in range(1,sc.frame_end+1):
        sc.frame_set(f)
        pts = {'Chick':head('ChickRig')}
        for n,i in indices.items():
            pts[n] = Vector(surface(n)[i])
        if s!=8:
            pts.update(Seal=head('SealRig'),Nose=Vector(surface('Seal.Nose').mean(0)))
        row = {}
        for name,v in pts.items():
            u,w,_ = world_to_camera_view(sc,sc.camera,v)
            row[name] = [*v,960*u,402*(1-w)]
        for name in ('ChickRig','SealRig'):
            if name in sc.objects:
                b = sc.objects[name].pose.bones
                row[name] = [b['lidU_'+sn].rotation_euler.x-b['lidD_'+sn].rotation_euler.x for sn in 'LR']
        out.append(row)
    with open(BASE+f's{s}_paths.json','w') as fp:
        json.dump(out,fp)


def render(s, mode, frames, sc=None):
    assert 1<=len(frames)<=12
    if sc is None:
        bpy.ops.wm.open_mainfile(filepath=BASE+f'shot{s}.blend')
        sc = bpy.context.scene
    if mode=='cycles':
        gpu()
        sc.render.engine='CYCLES'
        sc.cycles.device='GPU'
        sc.cycles.samples=16
        sc.cycles.use_denoising=True
        sc.render.use_persistent_data=True
        sc.render.resolution_percentage=50
        fur = [o for o in sc.objects if o.type=='CURVES']
        assert fur and not any(o.hide_render for o in fur)
        assert any(o.name.startswith('Aurora') and not o.hide_render for o in sc.objects)
        assert 'Threshold' in sc.objects
    else:
        {8:b1_walk.preview,11:b1_door.preview}.get(s,b1_review.prepare)(sc)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    sc.render.image_settings.compression=15
    sc.render.use_motion_blur=False
    folder = BASE+mode+'/'
    os.makedirs(folder,exist_ok=True)
    times = []
    for f in frames:
        t=time.perf_counter()
        sc.frame_set(f)
        if s==11 and mode!='cycles':
            b1_door.spill(sc)
        sc.render.filepath=folder+f's{s}_{f:03}.png'
        bpy.ops.render.render(write_still=True)
        times.append(round(time.perf_counter()-t,3))
    return dict(times=times,frames=frames)


def build(s, stills=None):
    os.makedirs(BASE,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ROOT+f'/build/shot{s}.blend')
    old = {name:[tuple(pt.co) for pt in fc.keyframe_points] for name,fc in curves()}
    c = getattr(film,'shot'+str(s))()
    sc = c.sc
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.fps,sc.frame_end)==(1920,804,24,film.LEN[s])
    check=compare(old,c.steps)
    for ob in (sc.camera,sc.camera.data):
        for fc in channelbag(ob).fcurves:
            assert len({p.co.y for p in fc.keyframe_points})==1
    assert not any(p.interpolation=='CONSTANT' for _,fc in curves() for p in fc.keyframe_points)
    bpy.ops.wm.save_as_mainfile(filepath=BASE+f'shot{s}.blend',compress=True)
    bpy.ops.wm.open_mainfile(filepath=BASE+f'shot{s}.blend')
    sc = bpy.context.scene
    csv=BASE+f's{s}_audit.csv'
    poses=list(range(1,sc.frame_end+1))
    if s in (8,11):
        stats=(b1_walk if s==8 else b1_door).audit(sc,csv,poses)
    else:
        stats=audit_contact.audit(csv)
    paths(sc,s)
    review=render(s,'checks',stills or STILLS[s],sc)
    return dict(keys=check,stats=stats,**review)


def anchors():
    """Separate true foot translation from the centroid change due to toe roll."""
    import csv
    result = {}
    for s in (8,9,10,11):
        bpy.ops.wm.open_mainfile(filepath=BASE+f'shot{s}.blend')
        sc = bpy.context.scene
        for o in sc.objects:
            if o.type=='CURVES':
                o.hide_viewport=True
        rig = sc.objects['ChickRig']
        prev,peak={},dict(L=0.,R=0.)
        with open(BASE+f's{s}_audit.csv') as fp:
            for row in csv.DictReader(fp):
                sc.frame_set(int(row['frame']))
                for sn in 'LR':
                    plant = float(row.get('planted_'+sn,1)) and float(row['sole_'+sn])<.03
                    pos = np.array(rig.matrix_world @ rig.pose.bones['foot_'+sn].head)[:2]
                    if plant and prev.get(sn) is not None:
                        peak[sn]=max(peak[sn],float(np.linalg.norm(pos-prev[sn])))
                    prev[sn]=pos if plant else None
        result[str(s)]=peak
    return result
