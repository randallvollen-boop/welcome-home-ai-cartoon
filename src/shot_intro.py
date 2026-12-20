"""The long walk. Build with Blender -b -P src/shot_intro.py.
The render server calls finish(shot12()), audit() and render() independently.
"""
import csv
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from anim import Clip, walk, channelbag, bake
from bl import ROOT, gpu, NT, point_attr
from geo import sstep
import film
import igloo
import world as W
from audit_contact import coords, surface, topology, Skin

LEN = 192
BLEND = ROOT+'/build/shot12.blend'
OUT = ROOT+'/renders/b1d/'
# Carry the gait through both handles. Alternating L/R contacts, starting with L.
LAND = (-43, -19, 5, 29, 54, 80, 98, 122, 150, 175, 201, 225, 249)
ORIGIN = np.array([-2.55, .25])
H = 70.
FWD = np.array([math.sin(math.radians(H)), -math.cos(math.radians(H))])
SIDE = np.array([-FWD[1], FWD[0]])
# Register the slower walk against the screen position at frame 8.
START = ORIGIN + .36*FWD


def ground(x, y):
    return W.height(x, y, (), False, 0.)


def stage():
    film.snow_layout()
    prints = []
    for i in range(13):
        p = START - FWD*(.16+i*.36) + SIDE*(.205 if i%2 else -.205)
        p[1] += .02*i*math.sin(i*.9)
        prints.append((*p,math.atan2(FWD[1],FWD[0])))
    c = film.base(12, hollow=0.0, prints=prints, view=(0.6, -13.4, 180, 34, 2.0, 800, 520), crumbs=False, ice=False, snow_sss=False, sparkle=0.5)
    c.trail = prints
    film.opening_ice(c)
    for obj in list(bpy.data.collections['STAR'].objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(bpy.data.collections['STAR'])
    del c.star, c.sl, c.si
    for obj in c.cc.objects:
        if obj.type == 'CURVES':
            obj.hide_viewport = True
    return c


def trudge(c):
    k, ck = c.clip, c.ck
    K = k.c
    # Change the clock, keeping the original 0.66 / 3 spacing between steps.
    # The four-step walk eases to rest. The cut here is inside a longer walk.
    clock = Clip(LEN)
    clock.f = K(*[(f, 24*i) for i, f in enumerate(LAND)])
    gait = walk(clock, START-.44*FWD, H, .22*(len(LAND)-2), 0,
                len(LAND)-1, 24, first="R", lift=.080, ground=ground, roll=5.5, sink=.018)
    # Mean of the two contacts at double support, with a slight overbalance
    # into the quicker catch. The foot targets remain independent of the hips.
    advance = .22*(clock.f/24-2.5) + K((79,0),(95,.047),(101,.028),(115,0))
    root = START + advance[:,None]*FWD
    ck.set(heading=H, rootx=root[:,0], rooty=root[:,1], rootz=ground(*root.T))
    ck.feet = gait['feet']
    for i, sn in enumerate('LR'):
        p, _, pitch = ck.feet[sn]
        # The gait's smoothing kernel leaks a fraction of toe roll at the
        # endpoints. Flatten it on both contacts and restore the planted sink.
        held = np.logical_or.reduce([(k.f>=a)&(k.f<=b)
                   for a,b in zip(LAND[i::2],LAND[i+1::2])])
        pitch[held] = 0
        p[held,2] = ground(*p[held,:2].T)-.018

    weight = K((19,0),(29,.2),(39,0),(46,0),(55,.70),(66,0),
               (89,0),(99,1),(107,-.17),(117,0),(140,0),(151,.43),(167,0),(193,.1))
    bank = gait['roll']
    ck.set(roll=bank+K((1,0),(35,.4),(55,-1),(68,-2.3),(86,1.3),(97,3.4),
                       (105,-2.1),(119,0),(140,.9),(161,-1.1),(194,.2)),
           twist=.70*gait['twist'], swayx=.004*bank,
           bob=gait['bob']-.030-.029*weight,
           squash=gait['squash']*K((1,.975),(44,.97),(84,.978),(125,.973),(176,.968),(203,.976))-.012*weight,
           sit=K((1,.22),(40,.30),(68,.25),(86,.23),(100,.35),(116,.22),(153,.31),(186,.26),(205,.28)),
           lean=K((1,14),(14,16),(26,13),(36,17),(43,15),(56,17),(73,13),(85,15),
                  (96,21),(100,19),(110,12),(124,15),(143,14),(152,17),(170,14),(183,16),(201,14))
                +1.4*np.sin(k.t*3.1),
           clean=K((1,6),(40,8),(70,6),(87,7),(98,10),(111,5),(133,7),(154,8),(185,6),(202,7)),
           hpitch=K((1,15),(36,19),(43,18),(60,20),(79,15),(93,16),(101,24),(107,19),
                    (115,14),(126,16),(153,19),(168,17),(181,15),(201,18)),
           hyaw=K((1,-6),(40,-8),(59,-5),(74,-10),(92,-7),(102,-12),(117,-6),
                  (135,-4),(153,-8),(174,-9),(201,-6)),
           hroll=K((1,3),(40,3),(58,1),(72,-3),(90,1),(99,5),(109,-2),(125,2),(153,-1),(184,3),(201,2)),
           ctwist=K((1,0),(48,-6),(72,-2),(90,-4),(98,-7),(115,0),(145,-5),(177,-2),(202,-4)),
           croll=K((1,0),(51,0),(68,-1.3),(90,0),(98,2),(108,-1.4),(121,0),(201,0)))
    # Hold the tired slit of the reference. No blink or recognition on the catch.
    ck.set(lidU=K((1,2),(40,2),(71,4),(100,1),(121,4),(161,2),(202,3)),
           lidD=-2, lidUL=-.45, arcU=.25, arcD=.25, lroll=4, epitch=-2,
           dn=.9, cheek=.5, sad=K((1,.3),(46,.2),(102,.37),(147,.24),(196,.31)), furpuff=.012)
    brace = K((87,0),(93,.16),(99,1),(104,.63),(115,0))
    fw = K((1,10),(44,12),(68,9),(88,11),(99,4),(108,14),(125,10),(154,12),(180,9),(202,11))
    for sn, sign in [('L',1),('R',-1)]:
        delay = 0 if sn=='L' else 1.5
        sweep = fw+sign*.57*bank
        open_arm = -5 + (14-4*sign)*brace + sign*.18*bank
        ck.set(**{'abd'+sn:k.delay(open_arm,delay), 'fwd'+sn:k.delay(sweep,delay),
                  'curl'+sn:-9+k.delay(7*brace-sign*.24*bank,delay+2.4)})
    film.breathing(c,1.1,.25)
    film.follow_through(c)
    ck.bake_all()
    film.resolve_flippers(c)


def tracks(c):
    """Shade compressed snow in the old prints and reveal fresh ones underfoot."""
    xy = coords(c.ground.data)[:,:2].astype(float)
    marks = [(p[:2],-60) for p in c.trail]
    for i,f in enumerate(LAND):
        if 1<=f<=LEN:
            foot = c.ck.feet['LR'[i%2]][0]
            marks.append((foot[np.flatnonzero(c.clip.f==f)[0],:2],f))
    depth = np.zeros(len(xy))
    stamp = np.zeros(len(xy))
    for p,f in marks:
        ids = np.flatnonzero(np.max(np.abs(xy-p),axis=1)<.50)
        delta = xy[ids]-p
        x,y = delta@FWD, delta@SIDE
        d = np.hypot(x*.85,y)-.119
        for a,length in ((-.52,.22),(0,.26),(.52,.22)):
            u,v = math.cos(a),math.sin(a)
            t = np.clip(x*u+y*v,0,length)
            d = np.minimum(d,np.hypot(x-t*u,y-t*v)-.063)
        strength = sstep(.10,-.04,d)
        take = strength>depth[ids]
        depth[ids[take]] = strength[take]
        stamp[ids[take]] = f
    point_attr(c.ground.data,'Compression',depth)
    point_attr(c.ground.data,'Landing',stamp)
    t = NT(c.snow.node_tree)
    bsdf = next(n for n in t.t.nodes if n.type=='BSDF_PRINCIPLED')
    def attr(name):
        return t.n('ShaderNodeAttribute',{'attribute_name':name}).outputs['Fac']
    clock = t.n('ShaderNodeValue')
    clock.name = 'Footfall'
    bake(t.t,'nodes["Footfall"].outputs[0].default_value',c.clip.bf,c.clip.f)
    age = t.math('SUBTRACT',clock.outputs[0],attr('Landing'))
    dark = t.math('MULTIPLY',attr('Compression'),t.maprange(age,0,3))
    old = bsdf.inputs['Base Color'].links[0].from_socket
    t.set(bsdf,'Base Color',t.mix(dark,old,(.069,.137,.23,1)))
    normal = bsdf.inputs['Normal'].links[0].from_socket
    dent = t.n('ShaderNodeBump',Height=t.math('SUBTRACT',1,dark),Normal=normal,
               Strength=.83,Distance=.045)
    t.set(bsdf,'Normal',dent.outputs[0])


def vista(c):
    # The original camera pushes in. Lock the frame used for the side-by-side.
    e = sstep(-8,92,8)
    cp = np.array([.60,-14.3,.86])*(1-e)+np.array([.35,-12.3,.92])*e
    tg = np.array([.95,0,2.02])*(1-e)+np.array([.95,0,1.86])*e
    def fixed(v):
        return np.tile(v,(c.clip.n,1))
    old = walk(Clip(78), ORIGIN,H,.66,-9,4,11,lift=.080,ground=ground,roll=5.5,sink=.018)
    x,y = old['root'][np.flatnonzero(Clip(78).f==8)[0]]
    film.camera(c,fixed(cp),fixed(tg),36,fixed((x,y-.4,1.2)),.55)

    # Set the open passage in the notch between the two right-hand ice
    # clusters. Pack a low shelf into the distant terrain under the house.
    loc = (32., 88., 1.28)
    angle = math.radians(-34)
    igloo.build_igloo(c.env,loc,angle)
    mesh = c.ground.data
    v = coords(mesh)
    r = np.linalg.norm(v[:,:2]-loc[:2],axis=1)
    v[:,2] += (loc[2]-v[:,2])*sstep(29,8,r)
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.update()
    door = (loc[0]-igloo.DOOR_Y*math.sin(angle), loc[1]+igloo.DOOR_Y*math.cos(angle), loc[2]+1.12)
    W.add_light(c.env,'AREA','Moon on dome',(loc[0]-4,loc[1]+2,loc[2]+7),
                loc,580,(.42,.72,1),size=4.)
    W.set_world(c.sc,(.032,.066,.10),(.005,.011,.030),1.15,.45,clear=1.)
    W.build_mountains(c.env,W.mountain_mat(),hmax=30)
    W.build_sky(c.env,n=9900)
    for i,o in enumerate(W.build_aurora(c.env,[
            ([(-310,200),(-125,273),(-56,203),(85,360),(300,230)],36,69,1.),
            ([(-310,400),(-124,369),(70,287),(300,418)],67,94,2.4)])):
        o['amp'],o['stime'] = .86*(1-.24*i),2.6
    W.add_light(c.env,'SUN','AuroraKey',(-.5,.85,.62),(0,0,0),.34,(.30,1,.72),angle=.7)
    W.add_light(c.env,'SUN','Moon',(-.95,-.15,.55),(0,0,0),.40,(.55,.72,1),angle=.04)
    W.add_light(c.env,'AREA','Sea rim',(-2.6,3.6,4.4),(0,0,.7),430,(.34,1,.78),size=2.4)
    W.add_light(c.env,'AREA','Blue fill',(-5,-6.5,4.6),(0,0,.75),210,(.46,.72,1),size=3.)
    film.eye_light(c,(-1.48,-3.7,2.29),(0,-.9,.52),42,1.1,(.65,.83,1.))
    film.atmosphere(c,.0034,(.034,.078,.108),(.012,.030,.055),glowpos=fixed(door),
                    glow=3.2,clouds=0,campos=fixed(cp),clear=1.,start=9.)
    film.flakes(c,'FlakesA',410,(-7,-5,0),(8,9,5),.005,.014,fixed((-.071,-.025,-.36)),.033,45)


def shot12():
    lengths = film.LEN
    try:
        film.LEN = {**lengths, 12:LEN}
        c = stage()
    finally:
        film.LEN = lengths
    trudge(c)
    tracks(c)
    vista(c)
    for f,name in [(5,'Trudge'),(54,'Heavy landing'),(68,'Far sway'),(94,'Pitch forward'),
                   (98,'Catch'),(101,'Head follows'),(122,'Recover'),(175,'Last plant'),(192,'Cut in stride')]:
        c.sc.timeline_markers.new(name,frame=f)
    return c


def finish(c):
    for o in c.sc.objects:
        if o.name.startswith(('Ground','Ice','Mountains','Stars')):
            o.cycles.use_motion_blur = False
    c.sc.frame_set(1)
    prefs = bpy.context.preferences.filepaths
    versions = prefs.save_version
    try:
        prefs.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=BLEND,compress=True)
    finally:
        prefs.save_version = versions
    return dict(size=os.path.getsize(BLEND),frames=c.N)


def reopen():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    r = sc.render
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(1920,804,100,24,1)
    assert (sc.frame_start,sc.frame_end)==(1,LEN)
    assert not {'Star','StarInner','StarLight','Trail','Drift','Burst'}.intersection(sc.objects.keys())
    for ob in (sc.camera,sc.camera.data):
        for fc in channelbag(ob).fcurves:
            assert len({p.co.y for p in fc.keyframe_points})==1
    return sc


def workbench(sc):
    import b1_walk, b1_review
    b1_walk.preview(sc)
    # Shot 8 has a painted pool at the chick's destination in the foreground.
    # Replace that pass with the spill at this shot's actual threshold.
    obj = sc.objects['Ground']
    home = sc.objects['Igloo']
    u,v,_ = ((coords(obj.data)-np.array(home.location)) @ np.array(home.matrix_world.to_3x3())).T
    lamp = np.exp(-((u/1.58)**2+((v+4.62)/3.3)**2))[:,None]
    base = (1-lamp)*[.225,.365,.594]+lamp*[1.85,.72,.23]
    b1_review.paint(obj,base)
    paint = obj.data.color_attributes.active_color
    depth, stamp = (np.empty(len(u),np.float32) for _ in range(2))
    obj.data.attributes['Compression'].data.foreach_get('value',depth)
    obj.data.attributes['Landing'].data.foreach_get('value',stamp)
    rgba = np.ones((len(u),4),np.float32)
    def trail(f):
        rgba[:,:3] = base*(1-.75*depth*sstep(0,3,f-stamp))[:,None]
        paint.data.foreach_set('color',rgba.ravel())
        obj.data.update()

    for ob in sc.objects:
        if ob.name.startswith('Ice'):
            b1_review.paint(ob,(.094,.22,.38))
    return trail


def render(frames, mode='both'):
    assert 0<len(frames)<=12 and min(frames)>=1 and max(frames)<=LEN
    assert mode in ('checks','both','stills','wb','cycles')
    sc = reopen()
    gpu()
    r = sc.render
    sc.cycles.samples = 16 if mode!='stills' else 32
    assert r.engine=='CYCLES' and sc.cycles.use_denoising and sc.cycles.device=='GPU'
    assert r.use_motion_blur and r.motion_blur_shutter==.5 and sc.objects['Body'].cycles.use_motion_blur
    fur = [o for o in sc.objects if o.type=='CURVES']
    assert fur and all(not o.hide_render for o in fur)
    r.resolution_percentage = 100 if mode=='stills' else 50
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.image_settings.compression = 15
    result = dict(frames=frames,fur=len(fur),spp=sc.cycles.samples,blur=r.use_motion_blur,
                  shutter=r.motion_blur_shutter,denoise=sc.cycles.use_denoising)
    for part in (['cycles','wb'] if mode=='both' else [mode]):
        if part=='wb':
            trail = workbench(sc)
        folder = OUT + (part+'/' if part!='stills' else '')
        os.makedirs(folder,exist_ok=True)
        times = []
        for f in frames:
            t = time.perf_counter()
            sc.frame_set(f)
            if part=='wb':
                trail(f)
            r.filepath = folder+f's12_{f:03}.png'
            bpy.ops.render.render(write_still=True)
            times.append(round(time.perf_counter()-t,4))
        result[part] = times
    return result


def audit():
    """Shot 8's signed skin tests, with this walk's actual support intervals."""
    sc = reopen()
    rig = sc.objects['ChickRig']
    for ob in sc.objects:
        if ob.type=='CURVES':
            ob.hide_viewport = True
    floor = BVHTree.FromObject(sc.objects['Ground'],bpy.context.evaluated_depsgraph_get())
    walls = [Skin(surface(n),topology(n)) for n in ('Wind drifts','Passage | arch and jambs')]
    parts = ('Body','Flip_L','Flip_R','Foot_L','Foot_R','BeakU','BeakD')
    rest = {n:coords(sc.objects[n].data) for n in parts}
    tri = {n:topology(n) for n in parts}
    prev, rows = {}, []
    for f in range(1,LEN+1):
        sc.frame_set(f)
        pt = {n:surface(n) for n in parts}
        body = Skin(pt['Body'],tri['Body'])
        beak = np.concatenate([pt[n][rest[n][:,1]<-.17] for n in ('BeakU','BeakD')])
        row = dict(frame=f,beak=body.gap(beak)[0],wall_hits=0)
        for wall in walls:
            for n,v in pt.items():
                if (v.max(0)<wall.lo).any() or (v.min(0)>wall.hi).any():
                    continue
                row['wall_hits'] += len(wall.tree.overlap(Skin(v,tri[n]).tree))
        for i,sn in enumerate('LR'):
            n = 'Flip_'+sn
            row['flip_'+sn] = body.gap(pt[n][rest[n][:,2]<.72])[0]
            bones = rig.pose.bones
            row['lid_'+sn] = math.degrees(bones['lidU_'+sn].rotation_euler.x-bones['lidD_'+sn].rotation_euler.x)
            foot = pt['Foot_'+sn]
            row['sole_'+sn] = min(z-floor.ray_cast((x,y,4),(0,0,-1))[0].z for x,y,z in foot)
            planted = any(a<=f<=b for a,b in zip(LAND[i::2], LAND[i+1::2]))
            row['plant_'+sn] = int(planted)
            anchor = np.array(rig.matrix_world @ bones['foot_'+sn].head)
            old = prev.get(sn) if planted else None
            row['slide_'+sn] = float(np.linalg.norm(foot[:,:2].mean(0,dtype=np.float64)-old[0])) if old else 0.
            row['anchor_'+sn] = float(np.linalg.norm(anchor-old[1])) if old else 0.
            prev[sn] = (foot[:,:2].mean(0,dtype=np.float64),anchor) if planted else None
        rows.append(row)
    os.makedirs(OUT,exist_ok=True)
    with open(OUT+'s12_audit.csv','w',newline='') as fp:
        writer = csv.DictWriter(fp,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return {n:[float(min(r[n] for r in rows)),float(max(r[n] for r in rows))] for n in rows[0]}


if __name__ == '__main__':
    finish(shot12())
