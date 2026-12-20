"""B1 skin audit. Run audit_contact.audit() with a saved shot open in Blender.
Distances are scene units. Negative means inside. Fur never enters the BVHs.
"""
import bpy
import csv
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def coords(mesh):
    p = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get('co', p.ravel())
    return p


def surface(name):
    ob = bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    M = np.array(ob.matrix_world)
    return coords(ob.data) @ M[:3, :3].T + M[:3, 3]


def topology(name):
    mesh = bpy.data.objects[name].data
    tri = np.empty((len(mesh.loop_triangles), 3), np.int32)
    mesh.loop_triangles.foreach_get('vertices', tri.ravel())
    return tri


class Skin:
    def __init__(self, points, triangles):
        self.v = points
        self.tri = triangles
        self.tree = BVHTree.FromPolygons(points.tolist(), triangles.tolist(), all_triangles=True)
        self.lo = points.min(0)
        self.hi = points.max(0)

    def inside(self, point):
        # A nearest normal can face away at creases or a socket rim.
        direction = Vector((.613,-.344,.718)).normalized()
        count = 0
        while count < 70:
            hit = self.tree.ray_cast(point,direction)[0]
            if hit is None:
                break
            count += 1
            point = hit + direction * .000002
        return count % 2

    def gap(self, points, shift=0):
        # Cull by the box only after obtaining an upper bound. Also test
        # every point inside the box to retain the deepest penetration.
        p = points + shift
        bounds = np.maximum(0, np.maximum(self.lo - p, p - self.hi))
        d2 = np.sum(bounds**2, axis=1)
        guess = np.argmin(np.sum((p-(self.lo+self.hi)*.5)**2, axis=1))
        limit = self.tree.find_nearest(Vector(p[guess]))[3]
        ids = np.flatnonzero(d2 <= limit**2 + 1e-8)
        best, idx = 1e6, guess
        for i in ids:
            q = Vector(p[i])
            v, n, _, d = self.tree.find_nearest(q)
            if d2[i] == 0 and (q-v).dot(n) < 0 and self.inside(q):
                d = -d
            if d < best:
                best, idx = d, i
        return best, idx


def masks():
    x, y, z = coords(bpy.data.objects['SealBody'].data).T
    return (x < -.065) & (y < -.57) & (z < .49), y < -.44


def fit(c):
    """Sample FK only at exposed poses. Adjust existing placement and shoulder
    channels, then re-evaluate the actual meshes in the independent audit."""
    k, pup, ck = c.clip, c.pup, c.ck
    _, head = masks()
    body_tri, seal_tri = topology('Body'), topology('SealBody')
    held = [(f, int(np.where(k.bf == f)[0][0])) for f in c.steps if f >= 12]
    for f, i in held:
        c.sc.frame_set(f)
        b = Skin(surface('Body'), body_tri)
        s = surface('SealBody')
        dx = 0.
        for _ in range(5):
            gap, _ = b.gap(s[head], (dx,0,0))
            dx += (.014-gap)*1.04
            if abs(.014-gap) < .0003:
                break
        # Leave air until the muzzle turns into the belly.
        pup.rootx[i] += dx + {12:.078, 16:.032}.get(f, 0)
    pup.bake_all()
    for _ in range(5):
        worst = 0.
        for f, i in held:
            if f < 58 or f in (68,71,74):
                continue
            c.sc.frame_set(f)
            skin = Skin(surface('SealBody'), seal_tri)
            flip = surface('Flip_L')
            gap, j = skin.gap(flip)
            correction = .014 - gap
            worst = max(worst, abs(correction))
            base = c.rig.matrix_world @ c.rig.pose.bones['flip1_L'].head
            arm = np.linalg.norm(flip[j,:2] - np.array(base)[:2])
            ck.abdL[i] += np.clip(np.degrees(correction/max(.25,arm)), -14, 14)
        ck.bake_all()
        if worst < .0006:
            break


def audit(path):
    sc = bpy.context.scene
    for o in sc.objects:
        if o.type == 'CURVES':
            o.hide_viewport = True
    ground = BVHTree.FromObject(bpy.data.objects['Ground'], bpy.context.evaluated_depsgraph_get())
    cheek, head = masks()
    rest = {n:coords(bpy.data.objects[n].data) for n in ('Flip_L','Flip_R','BeakU','BeakD','SealBody')}
    names = ['Body', 'SealBody', 'Flip_L', 'Flip_R']
    tri = {n:topology(n) for n in names}
    previous, rows, cache = {}, [], {}
    for frame in range(1,sc.frame_end+1):
        sc.frame_set(frame)
        # Reuse results only for numerically identical evaluated geometry.
        p = {n:surface(n) for n in names + ['Foot_L','Foot_R','BeakU','BeakD','Seal.Nose',
                                             'Seal.flip_L','Seal.flip_R','Seal.rear_L','Seal.rear_R']}
        pose_key = tuple(hash(v.tobytes()) for v in p.values())
        if pose_key not in cache:
            b, s, hand, other = [Skin(p[n],tri[n]) for n in names]
            def both(a, b):
                return min(a.gap(b.v)[0], b.gap(a.v)[0])
            cap = Skin(s.v,tri['SealBody'][head[tri['SealBody']].all(axis=1)])
            flip, j = cap.gap(hand.v)
            face, idx = b.gap(s.v)
            tip = rest['Flip_L'][:,2] < .72
            beak = np.concatenate([p[n][rest[n][:,1]<-.17] for n in ('BeakU','BeakD')])
            result = dict(flipper_head=min(flip,hand.gap(s.v[head])[0]),
                          tip_head=cap.gap(hand.v[tip])[0], cheek_body=b.gap(s.v[cheek])[0],
                          seal_body=min(face,s.gap(b.v)[0]), nose_body=b.gap(p['Seal.Nose'])[0],
                          beak_seal=s.gap(beak)[0], beak_self=b.gap(beak)[0],
                          free_seal=both(s,other), seal_min_z=s.v[:,2].min(),
                          intersections=sum(len(s.tree.overlap(obj.tree)) for obj in (b,hand,other)),
                          touch_rest_z=rest['Flip_L'][j,2], cheek_rest_z=rest['SealBody'][idx,2])
            result['crown_z'] = s.v[head,2].max()
            for side in 'LR':
                bones = bpy.data.objects['SealRig'].pose.bones
                result['lid_gap_deg_'+side] = np.degrees(
                    bones['lidU_'+side].rotation_euler.x - bones['lidD_'+side].rotation_euler.x)
                n = 'Flip_'+side
                result['self_'+side] = b.gap(p[n][rest[n][:,2]<.72])[0]
                for prefix,label in [('Foot_', 'sole_'), ('Seal.flip_', 'plant_'), ('Seal.rear_', 'rear_')]:
                    foot = p[prefix+side]
                    pt = foot[foot[:,2].argmin()]
                    h = ground.ray_cast(Vector((pt[0],pt[1],4)),Vector((0,0,-1)))[0]
                    result[label+side] = pt[2]-h.z
            cache[pose_key] = result
        row = dict(frame=frame, **cache[pose_key])
        for side in 'LR':
            xy = p['Foot_'+side][:,:2].mean(0)
            row['slide_'+side] = np.linalg.norm(xy-previous.get(side,xy))
            previous[side] = xy
            fore = p['Seal.flip_'+side][:,:2].mean(0)
            row['fore_step_'+side] = np.linalg.norm(fore-previous.get('fore'+side,fore))
            previous['fore'+side] = fore
        rows.append({k:round(float(v),6) if k!='frame' else v for k,v in row.items()})
    with open(path,'w',newline='') as fp:
        writer = csv.DictWriter(fp,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return {key: [min(r[key] for r in rows),max(r[key] for r in rows)] for key in rows[0]}
