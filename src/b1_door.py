"""Shot 11 Workbench review and evaluated contact audit."""
import bpy
import csv
import os
import numpy as np
from audit_contact import coords, surface, topology, Skin
from bl import ROOT
import b1_review
import film


def audit(sc, path, poses):
    for o in sc.objects:
        if o.type == 'CURVES':
            o.hide_viewport = True
    rest = {n:coords(sc.objects[n].data) for n in ('Flip_L','Flip_R','BeakU','BeakD')}
    walls = [Skin(surface(n),topology(n)) for n in ('Wind drifts','Passage | arch and jambs')]
    chick = ('Body','Flip_L','Flip_R','Foot_L','Foot_R','BeakU','BeakD','Cornea_L','Cornea_R')
    seal = ('SealBody','Seal.Nose','Seal.flip_L','Seal.flip_R','Seal.rear_L','Seal.rear_R')
    wood = 'Door | cedar boards'
    iron = tuple(o.name for o in sc.objects if o.name.startswith(('Door | iron','Door | straps')))
    names = chick+seal+(wood,)+iron
    tri = {n:topology(n) for n in names}
    rows, prev, cache = [], {}, {}
    def hits(a,b):
        if (a.hi<b.lo).any() or (b.hi<a.lo).any():
            return 0
        return len(a.tree.overlap(b.tree))
    for f in range(1,sc.frame_end+1):
        sc.frame_set(f)
        points = {n:surface(n) for n in names}
        pose_key = tuple(hash(v.tobytes()) for v in points.values())
        if pose_key not in cache:
            part = {n:Skin(p,tri[n]) for n,p in points.items()}
            b,hand,door = [part[n] for n in ('Body','Flip_L',wood)]
            beak = np.concatenate([points[n][rest[n][:,1]<-.17] for n in ('BeakU','BeakD')])
            hinge = sc.objects['Door | right hinge']
            gap,j = door.gap(hand.v)
            result = dict(angle=np.degrees(hinge.rotation_euler.z),
                          root_x=sc.objects['ChickRig'].location.x,root_y=sc.objects['ChickRig'].location.y,
                          pup_x=sc.objects['SealRig'].location.x,pup_y=sc.objects['SealRig'].location.y,
                          wood_gap=min(gap,hand.gap(door.v)[0]),
                          tip_wood=door.gap(hand.v[rest['Flip_L'][:,2]<.55])[0],touch_rest_z=rest['Flip_L'][j,2],
                          grip_radius=np.linalg.norm((hand.v[j]-np.array(hinge.matrix_world.translation))[:2]),
                          beak_body=b.gap(beak)[0],seal_body=b.gap(points['SealBody'])[0],
                          seal_min_z=points['SealBody'][:,2].min(),
                          tail_y=min(points['Seal.rear_'+s][:,1].min() for s in 'LR'),
                          wood_hits=sum(hits(door,part[n]) for n in chick+seal),
                          iron_hits=sum(hits(part[i],part[n]) for i in iron for n in chick+seal),
                          character_hits=sum(hits(part[a],part[d]) for a in chick for d in seal),
                          drift_hits=sum(hits(walls[0],part[n]) for n in chick+seal),
                          arch_hits=sum(hits(walls[1],part[n]) for n in chick+seal))
            snow = surface('Sill snow')[:,2].reshape(352,626)
            for side in 'LR':
                n = 'Flip_'+side
                result['self_'+side] = b.gap(points[n][rest[n][:,2]<.72])[0]
                for prefix,label in [('Foot_', 'sole_'),('Seal.flip_', 'fore_'),('Seal.rear_', 'rear_')]:
                    foot = points[prefix+side]
                    x,y,z = foot.T
                    # Same diagonal as the two triangles of the regular sill grid.
                    u,w = (x+4.85)*625/9.70, (y+5.4)*351/7.35
                    ix,iy = u.astype(int), np.minimum(350,w.astype(int))
                    du,dw = u-ix,w-iy
                    height = ((1-np.maximum(du,dw))*snow[iy,ix]+np.minimum(du,dw)*snow[iy+1,ix+1]
                              +np.maximum(du-dw,0)*snow[iy,ix+1]+np.maximum(dw-du,0)*snow[iy+1,ix])
                    height = np.where(y>1.52,0.,height)
                    result[label+side] = np.min(z-height)
                for rig in ('ChickRig','SealRig'):
                    bones = sc.objects[rig].pose.bones
                    result[rig+'_lid_'+side] = np.degrees(bones['lidU_'+side].rotation_euler.x-bones['lidD_'+side].rotation_euler.x)
            cache[pose_key] = result
        row = dict(frame=f,pose=max(p for p in poses if p<=f),**cache[pose_key])
        for side in 'LR':
            for prefix,label,groundkey in [('Foot_','slide_','sole_'),('Seal.flip_','fore_slide_','fore_')]:
                xy = points[prefix+side][:,:2].mean(0)
                held = row[groundkey+side]<.03
                old,was = prev.get(prefix+side,(xy,False))
                row[label+side] = np.linalg.norm(xy-old) if held and was else 0
                prev[prefix+side] = xy,held
        rows.append({k:round(float(v),6) if k not in ('frame','pose') else v for k,v in row.items()})
    with open(path,'w',newline='') as fp:
        writer = csv.DictWriter(fp,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return {key:[min(r[key] for r in rows),max(r[key] for r in rows)] for key in rows[0]}


def preview(sc):
    """Workbench cannot cast the lamp. Use the evaluated hinge for its spill."""
    b1_review.prepare(sc)
    b1_review.paint(sc.objects["Sill snow"],[.21,.345,.59])
    for name in ('Dome | staggered courses','Dome | cornices','Dome | seam light',
                 'Wind drifts','Passage glow','Light at jamb','Ground','Door | cedar boards'):
        o = sc.objects[name]
        x,y,z = coords(o.data).T
        rgb = [.16,.28,.51]
        if name.startswith('Dome'):
            lamp = np.clip((3.45-np.sqrt(x*x+y*y+(z-.09)**2))*7,0,1)*np.clip(y+2.7,0,1)
            if 'seam' in name:
                lamp = np.maximum(lamp,.46*np.clip(1-z/3.6,0,1))
            rgb = (1-lamp[:,None])*rgb+lamp[:,None]*[2.25,.83,.28]
        elif name=='Ground':
            rgb = [.21,.345,.59]
        elif name=='Passage glow':
            glow = np.exp(-1.49*x*x-1.14*(z-1.26)**2)
            rgb = [1.74,.405,.06]+glow[:,None]*[1.36,.73,.31]
        elif name=='Light at jamb':
            rgb = [2.95,1.15,.29]
        elif name=='Door | cedar boards':
            rgb = (.92+.11*np.sin(19*x)+.037*np.cos(131*x+.47*z))[:,None]*[.316,.094,.042]
        b1_review.paint(o,rgb)


def spill(sc):
    angle = sc.objects['Door | right hinge'].rotation_euler.z
    opening = np.clip(angle/1.82,0,1)
    for name in ('Sill snow','Passage | arch and jambs'):
        ob = sc.objects[name]
        if name=='Sill snow':
            x,y,z = surface(name).T
            cold = np.array([.21,.345,.59])
            centre = -.94*(1-opening)
            width = (.97-.24*np.minimum(y,0))*max(opening,.001)
            beam = np.exp(-((x-centre)/width)**4-(y/2.96)**2)*min(1,opening*14)
            beam += .41*np.exp(-((y+.13)/.067)**2-(x/.97)**8)
            beam = np.maximum(beam,np.clip(y*2.7,0,1)*np.exp(-(x/1.4)**4))
            track = np.clip(-z*35,0,.68)*film.sstep(4.4,3.9,abs(x))*film.sstep(-4.45,-4,y)
            rgb = cold+np.clip(beam,0,1)[:,None]*[1.82,.38,-.43]
            rgb *= 1-.82*track[:,None]
            # Contact shadows for the solid-mode preview. They lighten as
            # the chick jumps, and the pup carries its shadow into the arch.
            cx,cy,cz = sc.objects['ChickRig'].location
            shadow = np.exp(-((x-cx)/.57)**2-((y-cy)/.42)**2)*np.clip(.55-cz*1.7,0,1)
            if sc.frame_current<83:
                seal = sc.objects['SealRig']
                sx,sy,_ = seal.location
                h = seal.rotation_euler.z
                u = (x-sx)*np.cos(h)+(y-sy)*np.sin(h)
                w = (y-sy)*np.cos(h)-(x-sx)*np.sin(h)
                shadow += .45*np.exp(-(u/.47)**2-(w/.96)**2)
            rgb *= 1-shadow[:,None]
            rim = np.exp(-((abs(x+.075+.086*np.sin(3.7*y))-.50)/.088)**2)
            rgb += (.16*rim*film.sstep(-3.65,-2.6,y)*film.sstep(.15,-.3,y))[:,None]*[.7,.8,1.]
        else:
            x,y,z = coords(ob.data).T
            r = np.hypot(x,np.maximum(z-1.295,0))
            lamp = (.08+.92*np.clip((1.52-r)*2.12,0,1))*(.3+.7*opening)
            rgb = (1-lamp[:,None])*[.16,.28,.51]+lamp[:,None]*[2.20,.72,.18]
        rgba = np.ones((len(x),4),np.float32)
        rgba[:,:3] = rgb
        ob.data.color_attributes.active_color.data.foreach_set('color',rgba.ravel())
        ob.data.update()


def run(frames=None):
    path = ROOT+'/renders/b1/'
    os.makedirs(path+'checks',exist_ok=True)
    if frames:
        c = film.shot11()
        film.finish(c)
    else:
        bpy.ops.wm.open_mainfile(filepath=ROOT+'/build/shot11.blend')
    sc = bpy.context.scene
    keys = film.channelbag(sc.objects['ChickRig']).fcurves[0].keyframe_points
    poses = [int(p.co.x) for p in keys]
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.fps,sc.frame_end)==(1920,804,24,200)
    assert all(pt.interpolation=='CONSTANT' for act in bpy.data.actions
               for layer in act.layers for strip in layer.strips for bag in strip.channelbags
               for fc in bag.fcurves for pt in fc.keyframe_points)
    for obj in (sc.camera,sc.camera.data):
        for fc in film.channelbag(obj).fcurves:
            assert len({p.co.y for p in fc.keyframe_points})==1
    stats = audit(sc,path+'s11_audit.csv',poses)
    preview(sc)
    if not frames:
        frames = poses
    for f in frames:
        assert f in poses
        sc.frame_set(f)
        spill(sc)
        sc.render.filepath = path+f'checks/s11_{f:03}.png'
        bpy.ops.render.render(write_still=True)
    return dict(frames=frames,stats=stats)
