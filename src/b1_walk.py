"""Shot 8 only. Build and check three Workbench poses, or reopen for delivery."""
import bpy
import csv
import os
import numpy as np
from mathutils.bvhtree import BVHTree
from audit_contact import coords, surface, topology, Skin
from bl import ROOT
import b1_review
import film


def audit(sc, path, poses):
    for o in sc.objects:
        if o.type == 'CURVES':
            o.hide_viewport = True
    dg = bpy.context.evaluated_depsgraph_get()
    ground = BVHTree.FromObject(sc.objects['Ground'],dg)
    rest = {n:coords(sc.objects[n].data) for n in ('Flip_L','Flip_R','BeakU','BeakD')}
    walls = [Skin(surface(n),topology(n)) for n in ('Wind drifts','Passage | arch and jambs')]
    parts = ('Body','Flip_L','Flip_R','Foot_L','Foot_R','BeakU','BeakD')
    tri = {n:topology(n) for n in parts}
    rows, prev = [], {}
    # The walk starts at -9, plants at 2, 13, 24 and 35, then alternates
    # every four frames. Count only consecutive plants as slide, never a landing.
    starts = [(-9+11*i,11) for i in range(4)] + [(64+4*i,4) for i in range(11)]
    for f in range(1,sc.frame_end+1):
        sc.frame_set(f)
        points = {n:surface(n) for n in parts}
        b = Skin(points['Body'],tri['Body'])
        beak = np.concatenate([points[n][rest[n][:,1]<-.17] for n in ('BeakU','BeakD')])
        row = dict(frame=f,pose=max(p for p in poses if p<=f),beak_body=b.gap(beak)[0])
        for wall,key in zip(walls,('drift_hits','arch_hits')):
            row[key] = 0
            for name,p in points.items():
                if (p.max(0)<wall.lo).any() or (p.min(0)>wall.hi).any():
                    continue
                part = b if name=='Body' else Skin(p,tri[name])
                row[key] += len(wall.tree.overlap(part.tree))
        for i,side in enumerate('LR'):
            name = 'Flip_'+side
            row['flip_'+side] = b.gap(points[name][rest[name][:,2]<.72])[0]
            foot = points['Foot_'+side]
            xy = foot[:,:2].mean(0)
            # A single ray can fall inside an old print while the sole is
            # in contact at its edges. Sample across the whole foot.
            row['sole_'+side] = min(z-ground.ray_cast((x,y,4),(0,0,-1))[0].z for x,y,z in foot)
            held = not any(a < row['pose'] < a+d for a,d in starts[i::2])
            bones = sc.objects['ChickRig'].pose.bones
            row['lid_gap_'+side] = np.degrees(bones['lidU_'+side].rotation_euler.x-bones['lidD_'+side].rotation_euler.x)
            old, was = prev.get(side,(xy,False))
            row['planted_'+side] = int(held)
            row['slide_'+side] = np.linalg.norm(xy-old) if held and was else 0
            prev[side] = xy,held
        rows.append({k:round(float(v),6) if k not in ('frame','pose') else v for k,v in row.items()})
    with open(path,'w',newline='') as fp:
        writer = csv.DictWriter(fp,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return {key:[min(r[key] for r in rows),max(r[key] for r in rows)] for key in rows[0]}


def preview(sc):
    """Show the cool shell, luminous passage and aurora in solid colour."""
    b1_review.prepare(sc)
    home = sc.objects['Igloo']
    for o in sc.objects:
        name = o.name
        if o.type != 'MESH' or not name.startswith(('Ground','Aurora','Dome','Passage')):
            continue
        v = coords(o.data)
        x,y,z = v.T
        if name.startswith('Aurora'):
            t = np.empty(len(v),np.float32)
            o.data.attributes['av'].data.foreach_get('value',t)
            bands = .72+.15*np.sin(.21*x)+.09*np.sin(.8*x)+.04*np.sin(3*x)
            glow = np.minimum(1,13*t)*np.exp(-4*t)*bands
            rgb = [.012,.03,.079]+glow[:,None]*[.047,.88,.59]
        elif name=='Ground':
            u,w,h = ((v-np.array(home.location)) @ np.array(home.matrix_world.to_3x3())).T
            pool = np.exp(-((u/1.58)**2+((w+4.62)/3.3)**2))
            track = np.exp(-(((x-.63)/2.27)**2+((y+1.09)/.84)**2))
            lamp = np.maximum(pool,track*.56)[:,None]
            rgb = (1-lamp)*[.225,.365,.594]+lamp*[1.85,.72,.23]
        else:
            if name.startswith('Dome'):
                r = np.linalg.norm(v-[0,0,.09],axis=1)
                lamp = np.clip((3.45-r)*7,0,1)*np.clip(y+2.7,0,1)
                if 'seam' in name:
                    lamp = np.maximum(lamp,.58*np.clip(1-z/3.6,0,1))
            else:
                r = np.hypot(x,np.maximum(z-1.295,0))
                lamp = .06+.94*np.clip((1.5-r)*2.1,0,1)
            lamp = lamp[:,None]
            rgb = (1-lamp)*[.16,.28,.51]+lamp*[2.25,.83,.28]
        b1_review.paint(o,rgb)


def run(frames=None, rebuild=False):
    path = ROOT+'/renders/b1/'
    os.makedirs(path+'checks', exist_ok=True)
    if rebuild:
        c = film.shot8()
        film.finish(c)
    else:
        bpy.ops.wm.open_mainfile(filepath=ROOT+'/build/shot8.blend')
    sc = bpy.context.scene
    keys = film.channelbag(sc.objects['ChickRig']).fcurves[0].keyframe_points
    poses = [int(p.co.x) for p in keys]
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.fps,sc.frame_end)==(1920,804,24,110)
    assert not any(o.name in ('Star','StarInner','StarLight','Trail','Drift','Burst') for o in sc.objects)
    assert all(pt.interpolation=='CONSTANT' for act in bpy.data.actions
               for layer in act.layers for strip in layer.strips for bag in strip.channelbags
               for fc in bag.fcurves for pt in fc.keyframe_points)
    for obj in (sc.camera,sc.camera.data):
        for fc in film.channelbag(obj).fcurves:
            assert len({p.co.y for p in fc.keyframe_points})==1
    stats = audit(sc,path+'s8_audit.csv',poses)
    preview(sc)
    if not frames:
        frames = poses
    for f in frames:
        assert f in poses
        sc.frame_set(f)
        sc.render.filepath = path+f'checks/s8_{f:03}.png'
        bpy.ops.render.render(write_still=True)
    return dict(frames=frames,stats=stats)
