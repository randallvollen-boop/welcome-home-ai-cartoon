"""Go On and Welcome Home shots. Load after setup, inside Blender."""
import os
import math
import bpy
import numpy as np
from film import (LEN, PAD, Rz, SealCtl, W, atmosphere, bake, base, breathing,
                  camera, eye_light, eye_mid, flakes, follow_through, gz, mesh_obj,
                  new_mat, plant_feet, resolve_flippers, sstep, star_anim, walk,
                  snow_layout, start_walk)


def _performance(c):
    if os.getenv("HOME_BLOCKING") != "1":
        from b2_motion import polish
        return polish(c)
    c.sc.render.use_motion_blur = False
    for act in bpy.data.actions:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        keys = fc.keyframe_points
                        values = [(f,fc.evaluate(f)) for f in c.steps]
                        keys.clear()
                        keys.add(len(values))
                        keys.foreach_set('co',np.asarray(values,np.float32).ravel())
                        for pt in keys:
                            pt.interpolation = 'CONSTANT'
                        fc.update()
    for ob in c.sc.objects:
        if ob.type == 'CURVES':
            ob.hide_viewport = False
    c.sc.frame_set(1)
    return c


# ============================================================================ SHOT 7 : go on
def shot7():
    # Face across the near (right) shoulder. The hand has its own space on screen left.
    heading = 17
    root = np.zeros(3)
    target = np.array([-.27, 0, 1.415])
    lens_pos = target + np.array([0, -4.79, .035])
    c = base(7, hollow=0, view=(*lens_pos[:2], 180, 26, 1.5, 450, 280), crumbs=False)
    k, ck = c.clip, c.ck
    # Keep the B2 vertical field of view on the wider gate.
    c.sc.cycles.samples = 64

    for frame, label in [(1, 'Hold'), (12, 'Lift'), (24, 'Follow'), (37, 'Alarm'), (47, 'Reach'),
                         (57, 'Turn'), (61, 'Freeze'), (71, 'Decision'), (80, 'Wave'), (115, 'Linger')]:
        c.sc.timeline_markers.new(label, frame=frame)

    K = k.c
    pos = k.v((11, (-.812, -.55, 1.096)), (16, (-.824, -.56, 1.16)),
              (24, (-.88, -.58, 1.375)), (36, (-.949, -.61, 1.542)),
              (47, (-.992, -.65, 1.69)), (57, (-1.01, -.70, 1.774)),
              (71, (-1.018, -.77, 1.865)), (90, (-1, -.87, 2.037)),
              (104, (-.96, -.99, 2.24)), (124, (-.91, -1.14, 2.56)))
    rot = k.v((11, (-4, -3, 0)), (36, (-8, -13, 10)), (64, (5, 5, 17)), (115, (0, 16, 5)))
    # Ease the final visible point across the matte on f103, as in B1.
    # Retime along the same flight arc between the f100 and f103 drawings.
    exit_time = K((98, 98), (100, 100), (102, 101.25), (103, 103), (104, 104))
    edge = (k.f > 100) & (k.f < 103)
    for track in (*pos.T, *rot.T):
        track[edge] = np.interp(exit_time[edge], k.f, track)
    glow = k.const(1)
    star_anim(c, pos, rot, glow, e_out=32)

    ck.set(heading=heading,
           hpitch=K((16, 12), (24, -1), (36, -6), (37, -6), (42, -15), (47, -18),
                    (56, -22), (61, -21), (71, -21), (74, -10), (80, -13), (93, -14), (115, -17)),
           hyaw=K((16, -48), (24, -46), (36, -44), (38, -46), (47, -39), (56, -40),
                  (71, -40), (76, -37), (86, -41), (112, -42)),
           hroll=K((16, -8), (24, -4), (36, 1), (40, 5), (50, 3), (57, 0), (71, 0),
                   (76, -8), (83, -9), (96, -12), (109, -10)),
           lean=K((19, 4), (28, 1), (38, 1), (44, 8), (50, 9), (59, 6), (72, 6), (80, 0), (96, -1)),
           twist=K((19, -4), (28, -2), (38, -2), (44, -8), (56, -9), (72, -9), (80, -5), (96, -3)),
           roll=K((19, -1), (28, 0), (38, 0), (44, -3), (50, -3), (59, -2), (72, -2), (80, 1), (93, 2)),
           swayx=K((38, 0), (44, -.114), (50, -.126), (59, -.072), (72, -.072), (79, .014), (93, .006)),
           bob=K((19, 0), (32, -.014), (38, -.014), (44, .029), (50, .034), (59, .016),
                 (61, .024), (72, .024), (76, -.035), (86, -.008), (103, -.019)))
    # The smile drops in a single exposure. Keep the inside brow up through the goodbye.
    ck.set(lidU=K((16, 36), (24, 40), (36, 39), (37, 58), (42, 62), (50, 59), (61, 46),
                  (71, 46), (79, 42), (90, 38), (112, 36)),
           lidD=K((16, -23), (24, -18), (36, -19), (37, -51), (47, -56), (61, -41),
                  (71, -41), (79, -30), (90, -14), (100, -13), (115, -15)),
           arcD=K((36, .53), (37, -.55), (71, -.55), (79, -.22), (90, .76)),
           lidUL=K((36, -2), (37, -1), (61, -3), (71, -3), (90, -7)),
           lidUR=1, lroll=K((36, -5), (37, -9), (56, -16), (71, -19), (79, -13), (93, -17)),
           up=K((36, .48), (37, 1.07), (47, .94), (61, .72), (71, .72), (76, .18), (90, .38)),
           upR=.16, dnL=K((36, .12), (37, 0), (71, .05), (90, .68)),
           sad=K((1, .14), (36, .23), (37, .61), (47, .8), (61, 1.12), (71, 1.12), (79, .59), (93, .93)),
           sadR=.19, sadL=K((71, -.05), (90, -.33)),
           cheek=K((1, .77), (24, .9), (36, .68), (37, .06), (61, .03), (71, .03), (79, .21), (90, .64)),
           cheekL=K((36, .16), (37, .02), (79, .13), (90, .62)), cheekR=-.03,
           squint=K((36, .15), (37, 0), (79, .06), (90, .28)),
           squintL=K((79, .03), (93, .41)),
           jaw=K((37, 0), (42, 3), (54, 2), (57, 2), (61, 8), (71, 8), (76, 0)),
           blink=K((71, 0), (72, .54), (74, 1), (75, 1), (76, .61), (78, 0)))
    # Keep the palm under the light. Unload, snatch, then turn broadside and arrest.
    ck.set(abdR=K((24, 58), (32, 53), (39, 53), (42, 92), (47, 115), (54, 120),
                  (56, 121), (59, 125), (61, 130), (74, 130), (79, 136), (86, 156),
                  (96, 128), (100, 141), (106, 151), (115, 135)),
           fwdR=K((24, 0), (32, 5), (39, 5), (44, -11), (54, -18), (56, -20),
                  (59, -38), (61, -44), (74, -44), (79, -51), (86, -60),
                  (96, -58), (106, -58), (115, -57)),
           twR=K((24, -38), (32, -35), (39, -35), (44, -12), (54, -6), (56, -2),
                 (59, 31), (61, 56), (74, 56), (79, 66), (86, 55),
                 (96, 68), (100, 60), (106, 56), (115, 65)),
           curlR=K((28, 9), (36, 6), (40, -4), (44, -5), (47, 3), (56, 3),
                   (59, 1), (61, 8), (76, 8), (80, 5), (90, 24), (98, -5), (100, 5), (109, 19), (115, 4)),
           abdL=K((39, 11), (47, 24), (57, 17), (74, 17), (83, 10)),
           fwdL=K((39, -8), (47, -26), (59, -16), (74, -16), (86, -9)),
           curlL=K((40, 3), (50, -6), (61, 0), (86, 4)))

    def arc(channel, anchors, *breakdowns):
        # Take the boundary poses from the original curve. Leave the rest of
        # the shot, including every intervening B1 drawing, exactly pinned.
        a = ck.ch[channel]
        keep = [(f, a[np.searchsorted(k.f, f)]) for f in anchors]
        span = (k.f > anchors[0]) & (k.f < anchors[-1])
        a[span] = K(*keep, *breakdowns)[span]

    # Roll through the check and slow into the palm-out silhouette.
    arc('curlR', (59, 61), (60, 5.55))
    # Let the proximal joint lead the second sweep. Ease out the forward
    # swing and lift before the tip relaxes into the last drawing.
    arc('abdR', (96, 98, 100), (97, 129), (99, 137.35))
    arc('fwdR', (112, 115), (113, -57))
    arc('abdR', (112, 115), (113, 136.9), (114, 135))
    arc('curlR', (112, 115), (113, 7.65), (114, 5.25))
    plant_feet(c, root, heading, ground=lambda x, y: gz(x, y, 0))
    breathing(c, .52, .17)
    ck.add(inhale=K((56, 0), (61, .92), (71, .92), (79, -.12), (93, 0)))
    # Lock the channels whose longer curves cross the stop. Only the chest
    # breathes here. Keep the approved f71 release and the two-frame blink.
    for name in ('lroll', 'dnL', 'cheekL', 'squint', 'curlL'):
        curve = ck.ch[name]
        curve[(k.f > 61) & (k.f <= 70)] = curve[k.f == 61]

    # The existing spring drives both the crown down and the long plumes.
    follow_through(c, .45)
    for name in ('tx', 'ty', 'tz'):
        ck.ch[name] *= K((59, 1), (61, 0), (70, 0), (72, 1))

    # B1 aim_eyes smoothed the stepped star against the stepped head. Solving
    # again on continuous targets changes the gaze and the lid follower.
    # Interpolate the approved solve instead (pitch, yaw, vergence in degrees).
    gaze = [
        (1, (-7.39111886, -14.00000000, 4.00000000)),
        (11, (-7.39111886, -14.00000000, 4.00000000)),
        (12, (-5.11309627, -14.00000000, 4.00000000)),
        (14, (3.69291233, -14.00000000, 4.00000000)),
        (16, (8.66168860, -14.00000000, 4.00000000)),
        (19, (7.14030239, -14.00000000, 4.00000000)),
        (22, (0.26442021, -14.00000000, 4.00000000)),
        (24, (-2.53099921, -14.00000000, 4.00000000)),
        (28, (-2.45158511, -14.00000000, 4.00000000)),
        (32, (-1.71283483, -14.00000000, 3.89481091)),
        (36, (-0.69887847, -14.00000000, 3.73146872)),
        (37, (4.87313025, -14.00000000, 3.71718372)),
        (38, (3.23515741, -14.00000000, 3.72933717)),
        (39, (0.79088031, -14.00000000, 3.72784474)),
        (40, (-2.05553528, -14.00000000, 3.75920194)),
        (42, (-3.69313074, -14.00000000, 3.93630385)),
        (44, (2.04616885, -14.00000000, 3.99680411)),
        (47, (10.37070159, -14.00000000, 3.91499000)),
        (50, (10.90915597, -14.00000000, 3.91169251)),
        (54, (9.67612376, -14.00000000, 3.90128022)),
        (56, (8.42907586, -14.00000000, 3.83935799)),
        (57, (8.38425796, -14.00000000, 3.79672253)),
        (59, (8.45052113, -14.00000000, 3.76235441)),
        (61, (9.32117381, -14.00000000, 3.74030388)),
        (70, (9.32117381, -14.00000000, 3.74030388)),
        (71, (2.26794599, -14.00000000, 3.68421039)),
        (72, (4.70996496, -14.00000000, 3.70718287)),
        (74, (12.67166270, -14.00000000, 3.82240264)),
        (76, (16.00000000, -14.00000000, 3.65517147)),
        (78, (16.72651372, -14.00000000, 3.35514933)),
        (79, (16.14174770, -14.00000000, 3.24231497)),
        (80, (15.65900936, -14.00000000, 3.21226805)),
        (83, (15.15131310, -14.00000000, 3.20001988)),
        (86, (15.10221824, -14.00000000, 3.18879591)),
        (90, (16.07913310, -14.00000000, 3.16367597)),
        (93, (17.24796357, -14.00000000, 3.13822988)),
        (96, (18.41752938, -14.00000000, 3.10506461)),
        (98, (19.18331540, -14.00000000, 3.07100468)),
        (100, (19.80494259, -13.50019983, 3.03359356)),
        (103, (20.54091072, -12.47892299, 2.97729116)),
        (106, (21.11358584, -11.42498398, 2.91443178)),
        (109, (21.56661784, -10.18879259, 2.84853066)),
        (112, (21.88179938, -8.79175410, 2.78247642)),
        (115, (22.00000000, -7.45972873, 2.72163518)),
    ]
    pitch, yaw, convergence = k.v(*gaze).T
    ck.set(epitch=pitch, eyaw=yaw, eyawL=-convergence, eyawR=convergence)
    ck.bake_all()
    cp = np.tile(lens_pos, (k.n, 1))
    camera(c, cp, np.tile(target, (k.n, 1)), 65 * 804 / 1080, eye_mid(c), 2.8)
    # Shot 6 clear night, with the broad lights aimed at Pip's new mark.
    W.set_world(c.sc, (.032, .066, .100), (.005, .011, .030), 1.15, .45, clear=1.)
    W.add_light(c.env, 'SUN', 'AuroraKey', (-.5, .85, .62), (0, 0, 0), .34, (.30, 1, .72), angle=.7)
    W.add_light(c.env, 'SUN', 'Moon', (-.95, -.15, .55), (0, 0, 0), .40, (.55, .72, 1), angle=.04)
    W.add_light(c.env, 'AREA', 'RimG', (-2.6, 3.6, 4.4), (0, 0, 1.3), 430, (.34, 1, .78), size=2.4)
    W.add_light(c.env, 'AREA', 'FillB', (-5, -6.5, 4.6), (0, 0, 1.1), 210, (.46, .72, 1), size=3.)
    eye_light(c, (-2, -4, 3), (0, 0, 1.4), 42, 1.1, (.65, .83, 1))
    W.build_mountains(c.env, W.mountain_mat())
    sky = W.build_sky(c.env)
    bake(sky, '["stime"]', k.bf, k.t + LEN[6] / 24)
    atmosphere(c, .0034, (.034, .078, .108), (.012, .030, .055), glowpos=pos,
               glow=.62 * glow, clouds=0., campos=cp, start=k.const(8.), clear=k.const(1.))
    # Keep passing flakes behind the eyes and the flipper.
    vel = np.stack([k.const(-.14), k.const(-.05), k.const(-.24)], -1)
    flakes(c, 'FlakesA', 540, (-5, 1, 0), (5, 8, 5), .0045, .0095, vel, .07, 1)
    resolve_flippers(c)
    return c


# ============================================================================ WELCOME HOME
def shot8():
    """Going home. Preserve the first three steps and change the thought at 44."""
    import igloo
    H1, fwd, side, start, prints = snow_layout()
    lens_pos = (1.15, -12.95, 1.30)
    c = base(8, hollow=0., prints=prints, view=(*lens_pos[:2],180,31,2.,800,660),
             crumbs=False, ice=False, snow_sss=False, sparkle=.5)
    # Discard the prop and both of its lights from the common setup.
    for obj in list(bpy.data.collections['STAR'].objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(bpy.data.collections['STAR'])
    del c.star, c.sl, c.si
    c.sc.render.use_motion_blur = True
    for o in c.cc.objects:
        if o.type == 'CURVES':
            o.hide_viewport = True
    door = start + 4.95*fwd
    angle = math.radians(-30)
    loc = (door[0]+igloo.DOOR_Y*math.sin(angle), door[1]-igloo.DOOR_Y*math.cos(angle), 0)
    home = igloo.build_igloo(c.env, loc, angle)
    # Pack the floor under the house, away from the original foot marks.
    mesh = c.ground.data
    v = np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',v.ravel())
    v[:,2] *= 1-sstep(.55,1.35,v[:,0])
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.update()
    k, ck = c.clip, c.ck; K = k.c
    g0, wk = start_walk(k, ck, start, H1)
    ck.feet = {}
    ck.set(roll=wk['roll'], twist=wk['twist'] * 0.7)
    # Retain the adjacent spline knots that determine the incoming tangents
    # at the cutover. No cold tremor or wind on the down.
    ck.set(bob=wk['bob']-.030,
           squash=wk['squash']*K((1,.975),(44,.97),(53,1.02)),
           sit=K((1,.22),(40,.30),(52,.05),(59.5,.35)),
           lean=K((1,14),(14,16),(26,13),(36,17),(43,15),(53,1),(56,2))+1.4*np.sin(k.t*3.1),
           clean=K((1,6),(40,8),(53,-1),(60,-5)),
           hpitch=K((1,15),(36,19),(41,18),(49,-17),(53,-15)),
           hyaw=K((1,-6),(40,-8),(47,-20),(50,-16)),
           hroll=K((1,3),(40,3),(50,-6),(58,4)),
           ctwist=K((1,0),(48,-6),(59,9)))
    sq = K((1,1),(40,1),(46.5,0),(78,0))
    ck.set(lidU=K((1,2),(40,2),(47,54),(56,56)), lidD=K((1,-2),(40,-2),(47,-48),(59,-26)),
           arcU=K((1,.25),(40,.25),(47,.55)), arcD=K((1,.25),(40,.25),(47,-.55)),
           lroll=K((1,4),(40,4),(47,-7)), dn=.9*sq, cheek=.5*sq,
           sad=K((1,.3),(46,.2),(78,.35)), up=K((40,0),(48,1.),(59,.2)),
           furpuff=.012)
    fw = K((1,10),(50,12),(62,-6))
    ck.set(abdL=-5, abdR=-5, fwdL=fw, fwdR=fw, curlL=-9, curlR=-9)

    # Eyes dart up first. The crown catches up, the body unfolds, then hold.
    # Use the last planted pair as the start of the quick, shorter steps.
    hurry = walk(k, wk['root'][-1], H1, 2.12, 64, 11, 4, lift=.136, ground=g0, roll=7, sink=.018)
    # The near snowbank extends past the jamb and into the last two
    # steps. Pack its edge below the walking surface on the approach.
    drift = bpy.data.objects['Wind drifts'].data
    bank_xyz = np.empty((len(drift.vertices),3),np.float32)
    drift.vertices.foreach_get('co',bank_xyz.ravel())
    xy = (bank_xyz @ np.array(home.rotation_euler.to_matrix()).T)[:,:2] + loc[:2]
    radius = np.linalg.norm(xy-hurry['root'][-1],axis=1)
    bank_xyz[:,2] -= .55*sstep(1.16,.62,radius)
    drift.vertices.foreach_set('co',bank_xyz.ravel())
    drift.update()
    contact = (k.f>=64) & ((k.f-64)%4==0)
    for sn in 'LR':
        # walk smooths the pitch a frame either side of toe-off. On fours
        # that can rock a planted foot, so land flat on the new contacts.
        pos, _, pitch = hurry['feet'][sn]
        pitch[contact] = 0
        pos[contact,2] = g0(pos[contact,0],pos[contact,1])-.018
        ck.feet[sn] = tuple(np.where((k.f[:,None] if a.ndim==2 else k.f)>44,b,a)
                            for a,b in zip(wk['feet'][sn],hurry['feet'][sn]))
    x, y = hurry['root'].T
    ck.set(rootx=np.where(k.f>44,x,ck.rootx), rooty=np.where(k.f>44,y,ck.rooty),
           rootz=np.where(k.f>44,g0(x,y),ck.rootz))

    def after(ch, *keys):
        old = ck.ch[ch]
        return np.where(k.f<=44, old, K((44,old[PAD+43]), *keys))

    bank = hurry['roll']
    ck.set(lean=after('lean',(47,14),(51,2),(55,2),(60,-3),(64,14),(68,9),(99,8),(110,5)),
           clean=after('clean',(47,6),(51,0),(55,0),(60,-3),(64,4),(70,1),(110,0)),
           hpitch=after('hpitch',(46,5),(49,-10),(52,-5),(55,-5),(60,4),(64,-6),(68,-12),(110,-7))-42*hurry['bob'],
           hyaw=after('hyaw',(46,-15),(52,-7),(55,-7),(60,-5),(65,-4),(110,-7))-.5*hurry['twist'],
           hroll=after('hroll',(49,-7),(52,-4),(55,-4),(60,7),(65,-3),(110,5))-.56*bank,
           ctwist=after('ctwist',(51,-3),(55,-3),(61,-7),(66,-1),(110,-3)),
           roll=ck.roll+bank, twist=ck.twist+.86*hurry['twist'],
           bob=after('bob',(47,-.03),(52,.015),(55,.015),(60,.046),(64,-.068),(67,.013),(108,0))+1.95*hurry['bob'],
           squash=after('squash',(51,1.013),(55,1.013),(60,1.045),(64,.944),(67,1.01),(110,1)) * hurry['squash'],
           sit=after('sit',(51,.04),(55,.04),(60,0),(64,.31),(68,.01),(110,.05)))
    # One blink on recognition, then the near cheek lifts first.
    ck.set(blink=K((55,0),(57,1),(59,0)),
           lidU=after('lidU',(46,41),(51,39),(55,39),(59,62),(64,49),(68,54),(110,49)),
           lidD=after('lidD',(47,-35),(55,-35),(59,-44),(62,-5),(70,-13),(110,-9)),
           lidUL=K((44,0),(46,-4),(55,-4),(59,-7),(68,-3)),
           arcU=after('arcU',(47,.6),(55,.6),(60,.78),(70,.58)),
           arcD=after('arcD',(47,-.51),(55,-.51),(61,1.08),(68,.9)),
           lroll=after('lroll',(52,-6),(55,-6),(61,-10),(70,-5)),
           dn=after('dn',(48,0)), sad=after('sad',(52,.14),(55,.14),(59,0)),
           up=after('up',(49,.31),(55,.31),(59,.91),(65,.65),(110,.48)),
           upR=K((44,0),(46,.14),(55,.14),(58,.26),(67,.18)),
           cheek=after('cheek',(49,.05),(55,.05),(61,.87),(66,.71),(110,.8)),
           cheekR=K((55,0),(59,.23),(68,.16)),
           squint=K((59,0),(62,.43),(68,.31)), squintR=K((58,0),(62,.17),(68,.09)),
           jaw=K((46,0),(51,3),(55,3),(57,0),(61,16),(64,10),(69,16),(110,12)),
           furpuff=after('furpuff',(55,.012),(60,.028),(67,.018)))
    spread = after('abdL',(52,5),(55,5),(61,11),(64,4),(69,47),(75,38),(101,42),(110,19))
    swing = after('fwdL',(52,6),(55,6),(61,3),(65,-19),(69,-9),(107,-6),(110,4))
    curl = after('curlL',(53,-7),(62,-7),(66,-13),(70,7),(77,-3),(110,-6))
    ck.set(abdL=spread+.48*bank, abdR=k.delay(spread,1.2)-.48*bank,
           fwdL=swing+1.6*bank, fwdR=swing-1.6*bank,
           curlL=curl, curlR=k.delay(curl,1.3))
    breathing(c,1.1,.25)
    follow_through(c)
    ck.bake_all()
    ck.aim_eyes(np.tile((*door,1.59),(k.n,1)), weight=K((44,0),(46,1)),
                conv=.53, maxyaw=17, maxpitch=23)
    resolve_flippers(c)

    # A locked view down the same track. Only the open house casts warm light.
    cp = np.tile(lens_pos,(k.n,1))
    camera(c, cp, np.tile((.89,0,1.76),(k.n,1)), 39, np.tile((0,-.5,1.3),(k.n,1)), 4.)
    W.set_world(c.sc,(.032,.066,.10),(.005,.011,.030),1.15,.45,clear=1.)
    W.build_mountains(c.env,W.mountain_mat(),hmax=30)
    W.build_ice(c.env,[(-10.3,15,3.2,2.6,1.6,.35,.25,.4,1),(-13,20,3.6,2.9,3.,-.4,-.5,1.1,2)],W.ice_mat())
    W.build_sky(c.env,n=9900)
    for i,o in enumerate(W.build_aurora(c.env,[
            ([(-310,200),(-125,273),(-56,203),(85,360),(300,230)],36,69,1.),
            ([(-310,400),(-124,369),(70,287),(300,418)],67,94,2.4)])):
        o['amp'],o['stime'] = .86*(1-.24*i),2.6
    W.add_light(c.env,'SUN','AuroraKey',(-.5,.85,.62),(0,0,0),.28,(.26,.82,1.),angle=.7)
    W.add_light(c.env,'SUN','Moon',(-.95,-.15,.55),(0,0,0),.42,(.40,.59,1.),angle=.07)
    W.add_light(c.env,'AREA','Sea rim',(-2.6,3.6,4.4),(0,0,.7),135,(.26,.92,.92),size=2.4)
    W.add_light(c.env,'AREA','Blue fill',(-5,-6.5,4.6),(0,0,.75),170,(.38,.57,1.),size=3.)
    eye_light(c,(-1.48,-3.7,2.29),(0,-.9,.52),110,.93,(.93,.98,1.))
    atmosphere(c,.0045,(.024,.056,.124),(.006,.017,.053),glowpos=np.tile((*door,1.12),(k.n,1)),
               glow=1.44,clouds=.09,campos=cp,clear=1.,start=9.)
    flakes(c,'FlakesA',410,(-7,-5,0),(8,9,5),.005,.014,np.tile((-.071,-.025,-.36),(k.n,1)),.033,45)

    for f,name in [(1,'Trudge'),(13,'Weight'),(24,'Last step'),(35,'Plant'),(44,'Catch the light'),
                   (46,'Eyes first'),(49,'Head up'),(52,'Home'),(57,'Blink'),(60,'Smile'),
                   (64,'Dip'),(66,'Push off'),(86,'Hurry'),(108,'At the door')]:
        c.sc.timeline_markers.new(name, frame=f)
    c.steps = [1,2,5,8,11,13,16,19,22,24,27,30,33,35,39,41,44,46,49,52,56,57,59,60,62]+list(range(64,111,2))
    return _performance(c)


# Right to left. Both shots share the floor, door, foot marks and match pose.
PIP_X = -1.25
DOOR = (2.65, 1.78, 0)
PIP_YAW = 36


def _welcome(shot, steps, beats):
    import igloo, seal
    close = shot == 10
    lens_pos = (-.37,-8.56,1.29) if close else (.94,-8.8,1.45)
    target = (-.37,-.14,.996) if close else (.94,0,1.06)
    W.MOUNDS[:] = [(-5,5,3.8,1.6,.58), (7,6,3,1.5,.46), (.9,12,5,1.8,.33)]
    c = base(shot, hollow=0, view=(*lens_pos[:2],180,33,1.6,460,310), crumbs=False)
    c.steps = steps
    for f, name in beats:
        c.sc.timeline_markers.new(name, frame=f)
    star = bpy.data.collections['STAR']
    star.hide_render = star.hide_viewport = True
    c.sc.render.use_motion_blur = True
    # Pack down the path across the threshold, feathering into the drifts.
    mesh = c.ground.data
    v = np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',v.ravel())
    v[:,2] *= sstep(4.9,6.8,np.hypot(v[:,0]-.85,v[:,1]-.8))
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.update()
    k = c.clip
    c.ck.set(rootx=PIP_X, heading=PIP_YAW, rootz=-.008, abdR=9, fwdR=7, curlR=-8,
             cheekR=.085, upL=.16, lidUR=-3, squintL=.07, sadR=.10)
    plant_feet(c, (PIP_X,0), PIP_YAW, ground=lambda x,y: x*0, splay=4, sink=.006)
    pup = seal.build()
    c.pup = SealCtl.from_build(k,pup)
    c.pup.set(rootx=.67,rooty=.11,heading=-69, neckPitch=-21, neckLift=.074,
              hpitch=-1,hyaw=19,hroll=6, smile=.72,cheek=.30,cheekL=.09,
              browUp=.40,browUpR=.20,squintL=.07,eyaw=-10,epitch=11,eyawR=4,
              lrollL=3, lrollR=-4, rearFanL=6)
    for o in c.sc.objects:
        if o.type == 'CURVES':
            o.hide_viewport = True
    for s in 'LR':
        c.eyecoll.objects.link(pup['cornea_'+s])
    angle = math.radians(-39)
    loc = (DOOR[0]+igloo.DOOR_Y*math.sin(angle),DOOR[1]-igloo.DOOR_Y*math.cos(angle),0)
    igloo.build_igloo(c.env,loc,angle)
    W.set_world(c.sc,(.032,.066,.10),(.005,.011,.030),1.15,.45,clear=1.)
    W.build_mountains(c.env,W.mountain_mat(),hmax=24)
    W.build_sky(c.env)
    for i,o in enumerate(W.build_aurora(c.env,[
            ([(-310,200),(-125,273),(-56,203),(85,360),(300,230)],16,69,1.),
            ([(-310,400),(-124,369),(70,287),(300,418)],29,94,2.4)])):
        o['amp'], o['stime'] = .72-.18*i, 2.6
    W.add_light(c.env,'SUN','AuroraKey',(-.5,.85,.62),(0,0,0),.28,(.26,.82,1.),angle=.7)
    W.add_light(c.env,'SUN','Moon',(-.95,-.15,.55),(0,0,0),.42,(.40,.59,1.),angle=.07)
    W.add_light(c.env,'AREA','Sea rim',(-2.6,3.6,4.4),(0,0,.7),210,(.26,.92,.92),size=2.4)
    W.add_light(c.env,'AREA','Blue fill',(-5,-6.5,4.6),(0,0,.75),170,(.38,.57,1.),size=3.)
    eye_light(c,(-1.48,-3.7,2.29),(0,-.9,.52),110,.93,(.93,.98,1.))
    cp = np.tile(lens_pos,(k.n,1))
    camera(c,cp,np.tile(target,(k.n,1)),65 if close else 43,np.tile((-.42,-.32,1.1),(k.n,1)),4.)
    atmosphere(c,.0045,(.024,.056,.124),(.006,.017,.053),glowpos=np.tile((*DOOR[:2],1.12),(k.n,1)),
               glow=1.44,clouds=.09,campos=cp,clear=1.,start=9.)
    return c


def _expose(c, gaze):
    import audit_contact
    follow_through(c,.72)
    c.ck.bake_all()
    c.ck.aim_eyes(gaze, conv=.46,maxyaw=12,maxpitch=18)
    c.pup.bake_all()
    if c.shot == 10:
        audit_contact.fit(c)
    return _performance(c)


def shot9():
    # The front end launches, the forefeet catch and stay put as the arch
    # travels down the back. Shorten the last reach to put on the brakes.
    hops = [(14,26,1.),(26,37,1.12),(37,48,.91),(48,60,.74)]
    steps = [1,4,7,10,12,14]
    for start,end,_ in hops:
        steps.extend([start+2,start+5,start+8,end-1,end])
    steps.extend([63,66,69,72,75,78,80,86,92,96])
    c = _welcome(9,steps,
                 [(1,'Nose first'),(7,'There!'),(14,'Load'),(19,'Out'),(26,'Catch'),
                  (31,'Bound'),(42,'Reach'),(53,'Brake'),(60,'Arrive'),(63,'Overshoot'),
                  (69,'Settle'),(72,'Eyes up'),(80,'Hello')])
    k, ck, pup = c.clip, c.ck, c.pup
    K = k.c
    # Root marks at each plant. The arc bends across the front of the door.
    marks = [(3.09,2.32,-39),(2.56,1.65,-40),(1.94,.96,-47),(1.22,.43,-58),(.63,.09,-69)]
    path = [(1,(3.37,2.67,-39)),(7,(3.03,2.25,-39)),(10,(3.01,2.23,-39)),(14,marks[0])]
    lift, reach, arch, bend, fan = [[(1,0)] for _ in range(5)]
    for i,(f,e,scale) in enumerate(hops):
        path.extend([(f+2,marks[i]),(e-1,marks[i+1]),(e,marks[i+1])])
        lift.extend([(f+2,0),(f+5,.21*scale),(f+8,.116*scale),(e-1,0)])
        reach.extend([(f+2,7),(f+5,30),(f+8,19),(e-1,7)])
        arch.extend([(f+2,0),(f+5,.208*scale),(f+8,.092*scale),(e-1,0)])
        bend.extend([(f+2,0),(f+5,(-1)**i*5*scale),(e-1,0)])
        fan.extend([(f+2,0),(f+5,13*scale),(e-1,0)])
    path.extend([(62,marks[-1]),(69,(.67,.11,-69))])
    px,py,yaw = k.v(*path).T
    wave, stroke, thrust, bank, kick = map(lambda keys:K(*keys),(arch,reach,lift,bend,fan))
    # Author absolute elevations, then difference them down the FK chain.
    prev = k.const(0)
    for j in range(1,7):
        z = k.delay(wave,(j-1)*1.39)*[.27,.68,1.,1.18,.91,.51][j-1]
        z += K((1,0),(10,0),(14,.046),(18,0),(58,0),(62,.045),(69,0))*(j in (3,4))
        pup.set(**{f'spine{j}Lift':z-prev, f'spine{j}Sway':k.delay(bank,j-1)*.0025})
        prev = z
    pup.set(rootx=px,rooty=py,heading=yaw,
            neckLift=K((1,.01),(7,.088),(10,.108),(14,-.015),(18,.043),(57,.013),
                       (63,-.009),(68,.026),(72,.014),(80,.074))+thrust*.58,
            neckPitch=K((1,-2),(8,-17),(14,3),(18,-12),(57,-6),(63,4),(68,-9),(72,-4),(78,-24),(82,-21))-thrust*24,
            hpitch=K((1,6),(5,-4),(10,-1),(14,-6),(17,-10),(26,1),(57,-3),(63,2),(71,0),(78,-4),(82,-1))+k.delay(thrust,2)*52,
            hroll=K((1,-8),(10,11),(16,1),(60,-3),(67,-8),(80,6))+bank,
            hyaw=K((1,9),(6,-11),(14,-10),(39,-2),(56,15),(64,18),(72,12),(79,19)),
            eyaw=K((1,2),(4,-12),(18,-10),(45,-8),(62,-12),(70,-9),(75,-10)),
            epitch=K((1,-5),(5,9),(12,4),(17,8),(60,13),(66,5),(72,16),(79,11)),
            browUp=K((1,.18),(7,.77),(14,.29),(19,.62),(58,.44),(63,.1),(74,.74),(81,.4)),
            squint=K((1,.11),(6,0),(14,.28),(18,0),(60,.21),(69,.02),(80,0)),
            smile=K((1,.19),(9,.86),(14,.61),(18,.97),(60,.81),(67,.53),(80,.72)),
            mouthOpen=K((1,0),(8,.22),(14,0),(18,.59),(47,.41),(61,0)),
            cheek=K((1,.08),(10,.33),(15,.14),(57,.32),(66,.19),(80,.30))+.95*k.delay(thrust,2),
            nose=K((1,.08),(6,.72),(13,0),(58,.22),(65,.41),(80,0)),
            rearLift=k.delay(kick,4),rearLiftR=k.delay(kick,5)*.34,rearFanL=6+kick*.43,
            fwd=stroke+K((1,0),(7,9),(14,0),(59,0),(65,-7)),
            curl=.36*kick,abd=kick*.48,abdL=kick*.29,
            windy=.22*thrust,windx=.26*thrust,flutter=thrust*.28,furpuff=.12*k.delay(wave,2))
    ck.set(hyaw=K((1,9),(10,21),(18,24),(38,20),(58,20),(65,21),(80,16)),
           twist=K((1,4),(14,7),(34,6),(63,0)),hpitch=K((1,7),(12,1),(29,7),(45,10),(62,19),(69,15),(79,23)),
           hroll=K((1,2),(12,-9),(28,3),(52,-3),(66,6),(80,-5)),
           lean=K((1,6),(12,-3),(22,0),(51,4),(64,1),(72,0),(80,1)),
           roll=K((1,-3),(14,1),(52,4),(69,-1),(80,0)),
           bob=K((1,-.02),(11,.026),(24,0),(54,.015),(65,-.028),(80,0)),
           blink=K((1,0),(10,0),(12,1),(14,.54),(16,0)),
           up=K((1,.19),(10,.68),(17,.82),(63,.59),(80,.36)),
           lidU=K((1,41),(9,58),(35,50),(60,46),(80,39)),
           lidD=K((1,-41),(15,-49),(61,-38),(80,-29)),arcD=K((1,-.55),(67,-.46),(80,-.2)),
           cheek=K((1,.1),(17,.21),(60,.36),(80,.43)),squint=K((1,.06),(16,0),(80,.1)),
           abdL=K((1,14),(15,23),(34,14),(62,10),(80,9)),curlL=-7,
           abdR=K((1,17),(13,10),(19,23),(48,12),(65,16),(80,9)),
           fwdR=K((1,-6),(14,11),(35,1),(68,9),(80,7)))
    breathing(c,.63,.23)
    lead = np.radians(yaw)
    gaze = np.stack([px+.91*np.sin(lead),py-.91*np.cos(lead),.52+thrust],axis=1)
    gaze[k.f>=72] = k.v((72,(-.21,-.24,.55)),(78,(-.22,-.25,.81)))[k.f>=72]
    return _expose(c,gaze)


def shot10():
    c = _welcome(10, [1,5,9,12,16,20,24,28,31,34,37,41,44,46,49,52,55,58,61,64,
                      68,71,74,77,82,87,93,99,105,111,117,123,129,132],
                 [(1,'Meet'),(9,'Turn the cheek'),(20,'Press'),(24,'Receive'),(31,'Blink'),
                  (41,'Fond'),(44,'Shoulder'),(49,'He knows'),(52,'Tip catches up'),
                  (58,'Pat one'),(64,'Melt'),(71,'Little lift'),(77,'Pat two'),(82,'Rest')])
    k, ck, pup = c.clip, c.ck, c.pup
    K = k.c
    breath = K((1,0),(82,0),(96,1),(112,-.75),(129,.78),(132,.74))
    ck.set(hpitch=K((1,23),(10,29),(20,22),(29,26),(36,23),(44,22),(51,14),(60,21),
                    (67,17),(76,21),(86,20),(132,21)),
           hyaw=K((1,16),(14,16),(26,10),(43,13),(51,10),(61,15),(82,12)),
           hroll=K((1,-5),(14,3),(25,-10),(38,-6),(51,-12),(63,-3),(72,-7),(84,-4)),
           lean=K((1,1),(12,2),(23,-6),(32,-3),(44,-2),(54,2),(62,5),(71,2),(78,4),(88,2))+.42*breath,
           roll=K((1,0),(23,-3),(41,0),(51,-4),(62,3),(71,0),(79,2),(89,1)),
           bob=K((1,0),(20,.028),(34,0),(50,.035),(62,-.025),(71,.011),(79,-.017),(90,-.002))+.008*breath,
           croll=K((1,0),(41,0),(46,-7),(53,-3),(61,1),(70,-2),(79,.5),(87,0)),
           ctwist=K((1,0),(39,0),(49,-10),(62,-15),(85,-12)),
           blink=K((1,0),(25,0),(28,.26),(31,1),(34,1),(37,.42),(41,0)),
           lidU=K((1,39),(17,48),(30,32),(41,41),(58,37),(86,34)),
           lidD=K((1,-29),(15,-39),(37,-19),(61,-13),(85,-16)),
           arcD=K((1,-.2),(24,-.37),(40,.27),(63,.51),(88,.35)),
           up=K((1,.36),(21,.76),(32,.21),(46,.55),(66,.31)),
           cheek=K((1,.43),(23,.28),(38,.77),(61,.91),(88,.8)),
           squint=K((1,.1),(19,0),(38,.19),(62,.34),(88,.21)),
           abdR=K((1,9),(24,17),(39,10),(55,22),(65,16),(78,18),(90,12)),
           fwdR=K((1,7),(26,-5),(45,6),(62,-7),(86,0)),
           abdL=K((1,9),(24,14),(42,11),(46,39),(49,81),(52,105),(55,94),(58,79),(64,68),
                   (68,82),(71,91),(74,85),(77,74),(82,71),(93,73)),
           twL=K((1,0),(40,3),(46,2),(49,-19),(52,-51),(55,-62),(61,-63),(71,-58),(82,-62)),
           fwdL=K((1,0),(24,-3),(43,0),(51,5),(57,3),(82,0)),
           curlL=K((1,-7),(42,-7),(47,-24),(49,-28),(52,-15),(55,2),(61,-6),(65,-12),
                    (69,-18),(73,-6),(77,0),(84,-11),(90,-8)))
    breathing(c,.46,.22)
    pup.set(rootx=K((1,.67),(5,.65),(9,.52),(12,.40),(24,.31)),
            rooty=K((1,.11),(10,.06),(20,-.012),(39,.014),(60,.027),(85,.025)),
            neckYaw=K((1,0),(9,6),(20,14),(34,11),(51,14),(62,17),(85,16)),
            hyaw=K((1,19),(8,15),(16,20),(25,22),(42,23),(53,30),(63,36),(82,35)),
            neckPitch=K((1,-21),(8,-8),(14,-12),(22,-20),(37,-17),(51,-19),(59,-11),
                         (64,-4),(71,-11),(78,-5),(85,-7))-.55*breath,
            neckLift=K((1,.074),(9,.013),(17,.066),(23,.09),(39,.065),(52,.08),(59,.04),
                        (64,.006),(71,.041),(78,.012),(86,.02))+.006*breath,
            hpitch=K((1,-1),(9,10),(18,4),(25,1),(39,3),(51,-2),(62,-4),(73,-6),(82,-3)),
            hroll=K((1,6),(10,1),(21,10),(38,8),(53,10),(64,15),(71,10),(81,13),(90,12)),
            eyaw=K((1,-10),(6,-16),(22,-12),(43,-16),(51,0)),
            epitch=K((1,11),(6,-8),(13,-3),(21,12),(40,14),(49,0)),
            blink=K((1,0),(13,.06),(20,.53),(26,.43),(39,.25),(46,.32),(49,0)),
            blinkR=K((1,0),(19,.07),(42,.04),(49,0)),
            happy=K((1,0),(44,0),(46,.46),(49,1)), happyL=K((44,0),(46,.13),(49,0)),
            browUp=K((1,.4),(17,.17),(34,.34),(49,.18),(64,.06)),
            smile=K((1,.72),(13,.37),(24,.78),(46,.85),(60,1),(132,1)),
            cheek=K((1,.3),(14,.18),(24,.46),(43,.37),(55,.48),(61,.91),(70,.62),(79,.89),(90,.77)),
            squint=K((1,0),(23,.16),(41,.05),(62,.4),(73,.21),(80,.32),(90,.24)),
            nose=K((1,0),(17,.53),(23,.18),(52,.13),(62,.52),(70,.28),(80,.42),(87,.29)),
            spine2Lift=K((1,0),(11,.06),(24,.008),(41,0),(62,.028),(84,.012))+.012*breath,
            spine4Lift=K((1,0),(13,-.047),(25,0),(62,-.020),(84,-.008))-.009*breath,
            rearLiftL=K((1,0),(14,12),(26,0),(56,5),(67,0)),
            fwdL=K((1,0),(9,12),(21,-6),(63,-9),(90,-6)), fwdR=K((1,0),(13,8),(23,-5)))
    gaze = k.v((1,(-.22,-.25,.81)),(7,(-.5,-.42,.55)),(22,(-.48,-.51,.8)),
               (40,(-.41,-.48,.72)),(44,(-.26,-.28,1.04)),(57,(-.28,-.3,.89)),
               (64,(-.37,-.53,.56)),(73,(-.35,-.41,.77)),(81,(-.37,-.55,.55)))
    return _expose(c,gaze)


def _turn_home(c):
    """Rock over alternate fore-flippers. Each new plant becomes the next pivot."""
    from audit_contact import surface
    k, p = c.clip, c.pup
    K = k.c
    yaw = K((1,-72),(17,-72),(22,-99),(27,-132),(32,-160),(37,-184),(40,-184))
    p.set(rootx=.17, rooty=-1.75, heading=yaw,
          neckYaw=K((1,6),(7,1),(13,2),(19,-24),(26,-19),(32,-12),(40,0)),
          hyaw=K((1,25),(7,12),(14,13),(18,-25),(23,-24),(30,-14),(37,-4),(44,0)),
          eyaw=K((1,-14),(12,-11),(14,-22),(19,-16),(34,0)),eyawR=3,
          epitch=K((1,10),(5,16),(12,13),(16,1),(30,6),(40,-3),(45,7)),
          hroll=K((1,12),(6,-8),(12,-6),(19,8),(28,-6),(38,3)),
          blink=K((1,0),(7,0),(9,1),(11,1),(14,0)),
          happy=K((1,.56),(5,.04),(12,0)),squintL=K((1,.18),(7,.31),(16,.04)),
          squint=K((1,.31),(7,.19),(14,.12),(19,0),(40,.23),(44,.03)),
          smile=K((1,1),(8,.88),(21,.67),(45,.9)),browUp=K((1,.2),(5,.52),(12,.32),(18,.73),(39,.22)),
          cheek=K((1,.76),(7,.55),(18,.28),(39,.47),(45,.27)),
          neckPitch=K((1,-14),(7,-27),(14,-20),(19,-12),(29,-7),(36,-13),(40,1),(45,-11)),
          neckLift=K((1,.056),(7,.10),(14,.072),(20,.03),(37,.06),(40,0),(45,.045)),
          hpitch=K((1,-3),(6,2),(12,4),(18,-6),(25,3),(36,-4),(40,5),(44,-3)))
    turns = [(17,22,'L'),(22,27,'R'),(27,32,'L'),(32,37,'R')]
    for sn in 'LR':
        raise_arm = sum(K((a,0),(a+2,1),(b,0)) for a,b,plant in turns if sn!=plant)
        p.set(**{'abd'+sn:18*raise_arm,'fwd'+sn:23*raise_arm,'curl'+sn:7*raise_arm})
    # Delay the sweep at the hips and let the rear fins fan apart.
    prev = 0
    for j in range(2,7):
        bend = (k.delay(yaw,(j-1)*.92)-yaw)*.92
        p.set(**{f'spine{j}Yaw':bend-prev})
        prev = bend
    p.set(rearFanR=K((1,0),(24,19),(36,9),(41,0)),rearLiftL=K((1,0),(30,4),(37,13),(42,0)))
    p.bake_all()
    # Measure relative to the fixed root before laying in the root path.
    x,y = p.rootx[0], p.rooty[0]
    for a,b,plant in turns:
        name = 'Seal.flip_'+plant
        c.sc.frame_set(a)
        anchor = surface(name)[:,:2].mean(0)
        for f in (a+2,b):
            c.sc.frame_set(f)
            delta = anchor-surface(name)[:,:2].mean(0)
            p.rootx[k.f>=f],p.rooty[k.f>=f] = x+delta[0],y+delta[1]
        x,y = x+delta[0],y+delta[1]

    # The chest launches first. Let the hump travel to the hips while both
    # fore-feet stay at their catch marks. Finish with just the tips in view.
    path = [(40,(x,y,-184))]
    reach, hump, fan = [[(40,0)] for _ in range(3)]
    for a,mark,size in [(40,(x*.54,-1.05,-184),.94),(51,(x*.17,.06,-181),1.08),
                        (62,(.02,1.39,-179),1.),(73,(.01,2.89,-180),.96)]:
        path.append((a+2,path[-1][1]))
        if a == 73:
            path.append((81,(.01,2.28,-180)))  # expose both fins before they clear the glow
        path.extend([(a+10,mark),(a+11,mark)])
        reach.extend([(a+2,0),(a+5,1*size),(a+8,.55*size),(a+10,0)])
        hump.extend([(a+2,0),(a+5,.24*size),(a+8,.10*size),(a+10,0)])
        fan.extend([(a+2,0),(a+5,12*size),(a+10,0)])
    for channel,values in zip((p.rootx,p.rooty,p.heading),k.v(*path).T):
        channel[k.f>=40] = values[k.f>=40]
    drive, arch, kick = (K(*keys) for keys in (reach,hump,fan))
    prev = 0
    for j,amp in enumerate((.32,.77,1.07,1.24,1.01,.61),1):
        z = k.delay(arch,(j-1)*1.37)*amp
        if j in (3,4):
            z += K((1,0),(17,.035),(33,.059),(37,.026),(40,.105),(45,0))
        p.set(**{f'spine{j}Lift':z-prev})
        prev = z
    p.add(neckLift=.133*drive,neckPitch=-9*drive,hpitch=11*k.delay(drive,2),
          hroll=5*drive,abd=.57*kick,fwd=28*drive,curl=.27*kick,
          cheek=.22*k.delay(drive,2),furpuff=.12*arch,
          rearLift=k.delay(kick,4),rearLiftR=K((1,0),(74,0),(78,34),(83,0)),
          rearLiftL=K((1,0),(75,0),(81,30),(86,0)),rearFanL=.45*kick,
          rearFanR=K((1,0),(73,0),(79,17),(86,0)))
    return np.stack([p.rootx+.88*np.sin(np.radians(p.heading)),
                     p.rooty-.88*np.cos(np.radians(p.heading)),.66+.29*drive],axis=1)


def _door_steps(c, jump):
    """World marks for the approach, turn on the sill and backward steps."""
    k, ck = c.clip, c.ck
    ck.feet = {}
    # Each mark gives the takeoff, landing and centre of the stance at contact.
    marks = {'L':[(86,90,91),(94,98,99),(102,106,106),(110,114,114),
                   (154,158,160),(162,166,168),(170,174,176),(178,182,182)],
             'R':[(90,94,95),(98,102,103),(106,110,111),(114,118,118),
                   (158,162,164),(166,170,172),(174,178,180)]}
    for sn,sg in [('L',1),('R',-1)]:
        def mark(f):
            i = np.searchsorted(k.f,f)
            h = np.radians(ck.heading[i])
            return (ck.rootx[i]+sg*.205*np.cos(h)+.06*np.sin(h),
                    ck.rooty[i]+sg*.205*np.sin(h)-.06*np.cos(h),ck.heading[i]+sg*5)
        poses = [(1,mark(1))]
        bed = [(1,0)]
        depth = {98:.008,102:.014,106:.014,110:.014,114:.014,118:.014,
                 158:.006,162:.014,166:.014,170:.009,174:.003}
        lift = k.const(0)
        for a,b,f in marks[sn]:
            poses.extend([(a,poses[-1][1]),(b,mark(f))])
            bed.extend([(a,bed[-1][1]),(b,depth.get(b,0))])
            lift += k.c((a,0),((a+b)/2,.123),(b,0))
        x,y,yaw = k.v(*poses).T
        # Let each foot plant in the packed trail, with the same
        # height from heel strike through toe-off.
        ck.feet[sn] = (np.stack([x,y,-.006-k.c(*bed)+lift+jump],axis=1),yaw,k.const(0))


def _door_pull(c, angle):
    """Keep the left tip against the inner cedar face beside the hinge.
    A sliding grip buys reach as the chick steps back through the jamb."""
    from audit_contact import surface
    k,ck = c.clip,c.ck
    ck.bake_all()
    for f,r in [(160,.112),(162,.155),(164,.19),(166,.234),(168,.30),
                (170,.30),(172,.31),(174,.34),(176,.374)]:
        i = np.searchsorted(k.f,f)
        rot = Rz(angle[i])[:2,:2]
        c.sc.frame_set(f)
        hand = (surface('Flip_L')[:,:2]-[1.106,-.115]) @ rot
        touch = hand[hand[:,1].argmin()]
        dx,dy = rot @ ([-r,.077]-touch)
        ck.rootx[i] += dx
        ck.rooty[i] += dy


def _door_snow(c):
    """Shallow prints in a close grid so the toes survive the low camera."""
    from audit_contact import coords
    k = c.clip
    bank = bpy.data.objects['Wind drifts'].data
    v = coords(bank)
    v[:,2] -= .78*sstep(1.42,.98,abs(v[:,0]))
    bank.vertices.foreach_set('co',v.ravel())
    bank.update()
    floor = c.ground.data
    v = coords(floor)
    v[:,2] -= .094*sstep(4.5,3.9,abs(v[:,0]))*sstep(-5,-4.5,v[:,1])*sstep(1.77,1.52,v[:,1])
    floor.vertices.foreach_set('co',v.ravel())
    floor.update()
    x,y = np.meshgrid(np.linspace(-4.85,4.85,626),np.linspace(-5.4,1.95,352))
    i = np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    faces = np.stack((i,i+1,i+1+x.shape[1],i+x.shape[1]),axis=1)
    x,y = x.ravel(),y.ravel()
    # The outbound trough remains from the greeting. The returning pup
    # widens it at the pivot and leaves pairs of flipper scoops.
    d = (x+.075+.086*np.sin(3.7*y))/.47
    run = sstep(-3.55,-2.24,y)*sstep(.4,-.3,y)
    track = np.exp(-d**4)*run
    for y0 in (-2.56,-1.53,-.46):
        for side in (-1,1):
            track += .95*np.exp(-((x+.07-side*.65)/.14)**2-((y-y0+.19*side*x)/.24)**2)
    v = np.stack((x,y,-.014*track),axis=1).astype(np.float32)
    v[:,2] -= .04*(1-sstep(4.82,4.54,abs(x))*sstep(-5.35,-5.03,y)*sstep(1.93,1.73,y))
    ob = mesh_obj('Sill snow',v,faces,coll=c.env,mats=[c.snow])
    ob.shape_key_add(name='Basis')
    marks = [(1,-3.76,-2.27,66),(1,-3.35,-1.86,79),(1,-2.92,-2.07,66),
             (1,-2.54,-1.69,83),(1,-2.15,-1.98,65)]
    for s,frames in [('L',[88,96,104,112,156]),('R',[92,100,108,116,160])]:
        pos,heading,_ = c.ck.feet[s]
        for f in frames:
            idx = np.searchsorted(k.f,f-2)
            marks.append((f,*pos[idx,:2],heading[idx]))
    for f in sorted({m[0] for m in marks}):
        snow = v.copy()
        for at,px,py,deg in marks:
            if at!=f:
                continue
            near = (abs(x-px)<.48)&(abs(y-py)<.48)
            dx,dy = x[near]-px,y[near]-py
            h = np.radians(deg)
            u,w = dx*np.sin(h)-dy*np.cos(h), dx*np.cos(h)+dy*np.sin(h)
            dist = np.hypot(u,w)-.102
            for toe in (-.47,0,.47):
                a,b = np.cos(toe),np.sin(toe)
                t = np.clip(u*a+w*b,0,.28-.05*abs(toe))
                dist = np.minimum(dist,np.hypot(u-t*a,w-t*b)-.063)
            snow[near,2] -= .027*sstep(.024,-.032,dist)
        key = ob.shape_key_add(name='Print %03d'%f,from_mix=False)
        key.data.foreach_set('co',snow.ravel())
        bake(ob.data.shape_keys,key.path_from_id('value'),k.bf,(k.f>=f).astype(float))

    # Blocking stand-in for the deep glow. The pup physically crosses it,
    # head first. The chick stays on the camera side of the light.
    mat,t = new_mat('Warm passage')
    out = t.n('ShaderNodeOutputMaterial')
    t.link(t.n('ShaderNodeEmission',Color=(1,.42,.11,1),Strength=2.7),out.inputs['Surface'])
    x,z = np.meshgrid(np.linspace(-1.13,1.13,32),np.linspace(-.06,2.36,33))
    i = np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    mesh_obj('Passage glow',np.stack([x.ravel(),np.full(x.size,1.40),z.ravel()],axis=1),
             np.stack((i,i+1,i+33,i+32),axis=1),coll=c.env,mats=[mat])
    # A narrow reveal between the cedar and the snow blocks.
    a = np.linspace(-np.pi/2,np.pi/2,96)
    edge = []
    for r in (1.09,1.117):
        edge.extend([(-r,-.057,.01),*[(r*np.sin(u),-.057,1.295+r*np.cos(u)) for u in a],(r,-.057,.01)])
    i = np.arange(len(a)+1)
    reveal = mesh_obj('Light at jamb',np.array(edge),np.stack((i,i+1,i+99,i+98),axis=1),coll=c.env,mats=[mat])
    bake(reveal,'location',k.bf,np.where(k.f<178,2.,0.),index=1)


def shot11():
    import igloo
    steps = [1,4,7,9,11,14,17,19,22,24,27,29,32,34,37,40]
    for a in (40,51,62,73):
        steps.extend([a+2,a+5,a+8,a+10,a+11])
    steps += list(range(86,119,2))+[122,126,130,132,134,136,138,140,142,145,148,151]
    steps += list(range(154,181,2))+[181,182,184,186,189,192,195,198,200]
    c = _welcome(11,steps,[(1,'Look back up'),(9,'Blink'),(14,'Eyes to the arch'),
                (17,'Step around'),(37,'Tail follows'),(40,'Load'),(45,'Bound'),
                (61,'Halfway'),(78,'Flick'),(86,'Follow'),(106,'Stop'),(110,'Turn out'),
                (116,'The sky'),(126,'Smile'),(132,'Dip'),(136,'Up'),(138,'Land'),
                (142,'Wave'),(148,'Smaller'),(154,'Reach'),(160,'Take edge'),
                (170,'Pull inside'),(176,'Last look'),(182,'Shut'),(186,'Still')])
    k,ck = c.clip,c.ck
    K = k.c
    # Stage on the arch axis, with the same night, assets and floor as 9/10.
    home = bpy.data.objects['Igloo']
    home.location = (0,-igloo.DOOR_Y,0)
    home.rotation_euler.z = 0
    cp = np.tile((-2.65,-12.2,1.36),(k.n,1))
    camera(c,cp,np.tile((.19,0,1.115),(k.n,1)),51,np.tile((0,-.64,1.),(k.n,1)),4.)
    hinge = bpy.data.objects['Door | right hinge']
    angle = K((1,166),(160,166),(162,157),(164,141),(166,123),(168,104),(170,89),
              (172,76),(174,64),(176,53),(178,41),(180,21),(181,8),(182,0),(184,1.2),(186,0))
    bake(hinge,'rotation_euler',k.bf,np.radians(angle),index=2)
    # The real door casts the shadow. Narrow the source with the aperture
    # as well, keeping the hearth lit behind the closed planks.
    aperture = np.sin(np.radians(np.minimum(angle,90)))
    lamp = bpy.data.objects['Threshold']
    bake(lamp.data,'energy',k.bf,148*aperture)
    bake(lamp.data,'size',k.bf,.03+1.41*aperture)
    bake(lamp,'location',k.bf,-.89*(1-aperture),index=0)
    atmosphere(c,.0045,(.024,.056,.124),(.006,.017,.053),glowpos=np.tile((0,.2,1.12),(k.n,1)),
               glow=1.44*aperture,clouds=.09,campos=cp,clear=1.,start=9.)
    # Carry a tall field down past the camera. Object keys keep the
    # snowfall visible in Workbench even on an otherwise identical hold.
    snow = W.build_snowfall(c.env,460,(-6,-6,0),(6,2,8),.004,.014,81,'Flakes11')
    bake(snow,'location',k.bf,np.stack([-.095*k.t+.034*np.sin(k.t*2.6),
                                      .02*k.t,-.44*k.t],axis=1))
    gaze = _turn_home(c)
    # Let the back foot catch up before looking out. Carry the gaze away
    # from the seal to the sky several frames ahead of the head.
    x,y,h = k.v((1,(-1.75,-1.61,53)),(36,(-1.75,-1.61,53)),(84,(-1.75,-1.61,53)),
                (90,(-1.51,-1.47,103)),(98,(-.71,-1.02,128)),(106,(-.08,-.56,105)),
                (110,(-.08,-.56,61)),(114,(-.08,-.56,11)),(118,(-.08,-.56,-9)),
                (152,(-.08,-.56,-9)),(156,(.01,-.63,9)),(160,(.14,-.62,21)),
                (166,(.06,-.34,6)),(172,(-.07,.08,-9)),(176,(-.12,.31,-14)),
                (178,(-.16,.52,-18)),(182,(-.13,.697,-12))).T
    jump = K((132,0),(134,.131),(136,.202),(138,0))
    rock = K((84,0),(88,-7),(92,8),(96,-9),(100,8),(104,-6),(108,5),(112,-5),(116,3),(118,0),
             (154,0),(156,-4),(160,4),(164,-4),(168,4),(172,-4),(176,3),(180,0))
    ck.set(rootx=x,rooty=y,heading=h,rootz=jump-.008,
           lean=K((1,2),(14,0),(24,-4),(46,4),(78,6),(84,1),(89,9),(101,5),(106,-2),
                  (115,0),(122,-4),(131,4),(135,-5),(138,6),(142,-2),(154,1),(161,5),(171,-3),(179,1)),
           roll=rock+K((1,2),(34,0),(63,4),(85,0),(121,-2),(132,1),(142,-5),(152,-2),(160,3),(172,0),(178,-5)),
           twist=K((1,0),(40,6),(76,18),(90,0),(103,-10),(110,-19),(118,0),(132,-5),(141,8),(150,4),(156,0))-.68*rock,
           bob=K((1,-.01),(18,.02),(44,0),(64,.035),(83,-.026),(89,.016),(106,-.022),(115,.012),
                 (130,0),(132,-.061),(134,.022),(136,.036),(138,-.054),(141,.008),(148,.012),(156,0))+.004*abs(rock),
           squash=K((1,1),(84,.97),(89,1),(106,.978),(116,1.01),(130,1),(132,.913),(134,1.082),
                    (136,1.032),(138,.91),(140,1.02),(143,1)),
           hpitch=K((1,22),(8,16),(20,24),(34,15),(48,8),(62,12),(77,17),(84,9),(104,5),
                    (110,-3),(116,-24),(122,-21),(129,-25),(132,-7),(135,-24),(138,-6),(142,-17),
                    (150,-19),(154,2),(160,9),(168,3),(174,-8),(180,-4)),
           hyaw=K((1,11),(10,15),(23,21),(44,24),(74,35),(88,13),(98,-1),(103,-12),(108,-38),
                  (113,-24),(119,-8),(132,-11),(143,-16),(151,-9),(156,29),(161,39),(167,22),(174,-2),(180,0)),
           hroll=K((1,-5),(11,5),(30,-7),(52,4),(80,-8),(102,2),(112,7),(122,-6),(129,-10),
                   (134,4),(138,9),(143,-9),(151,-5),(158,6),(171,-5),(178,-12))-.52*rock)
    ck.set(lidU=K((1,34),(17,46),(46,49),(76,39),(104,43),(116,55),(126,48),(132,35),(136,58),
                  (142,45),(154,43),(162,47),(177,41)),
           lidD=K((1,-16),(20,-34),(44,-40),(86,-28),(114,-39),(122,-34),(128,-9),(136,-17),
                  (141,-9),(151,-11),(158,-38),(172,-20),(178,-12)),
           arcD=K((1,.43),(30,-.35),(121,-.44),(128,.9),(150,.78),(161,-.26),(176,.74)),
           up=K((1,.34),(19,.66),(45,.4),(110,.38),(116,.84),(129,.45),(136,.84),(154,.4),(177,.52)),
           squint=K((1,.19),(21,.04),(118,0),(128,.31),(140,.36),(158,.02),(174,.22)),
           squintR=K((120,0),(126,.21),(133,.06),(155,0)),cheekR=K((1,.08),(121,.05),(126,.29),(143,.15),(161,.06)),
           cheek=K((1,.82),(25,.44),(78,.6),(116,.21),(122,.26),(128,.88),(140,.83),(161,.36),(176,.78)),
           jaw=K((1,0),(115,2),(122,1),(129,6),(132,1),(136,17),(145,10),(155,0)),
           blink=K((104,0),(106,1),(108,0)))
    # The shoulder leads. The two tip accents diminish after the landing.
    ck.set(abdL=K((1,59),(7,37),(16,12),(62,17),(83,12),(92,26),(107,13),(121,10),(132,24),
                  (136,51),(140,27),(149,13),(154,24),(158,58),(160,80),(168,77),(176,69),(178,35),(182,12))+.48*rock,
           fwdL=K((1,1),(15,8),(79,1),(115,7),(130,3),(137,-9),(149,3),(154,0),(160,-3),(176,1),(180,5))+1.15*rock,
           twL=K((1,-53),(14,0),(151,0),(160,6),(164,-8),(168,-25),(172,-32),(176,-39),(180,0)),
           curlL=K((1,-9),(9,-17),(16,-7),(132,-12),(138,5),(150,-6),(156,-22),(162,1),(176,6),(181,-6)),
           abdR=K((1,12),(35,19),(71,11),(90,28),(106,15),(123,10),(132,19),(136,65),(138,113),
                  (142,144),(145,110),(148,137),(151,117),(154,83),(158,24),(164,11),(178,10))-.43*rock,
           twR=K((1,0),(132,0),(136,14),(140,48),(144,58),(149,53),(154,32),(160,0)),
           fwdR=K((1,0),(85,6),(108,1),(130,4),(136,-15),(141,-43),(148,-39),(154,-16),(161,2))-1.1*rock,
           curlR=K((1,-8),(130,-8),(136,-24),(138,-15),(142,17),(145,-12),(148,11),(151,-4),(154,7),(160,-8)))
    breathing(c,.64,.22)
    _door_pull(c,angle)
    _door_steps(c,jump)
    _door_snow(c)
    sky = k.v((84,(0,.73,.86)),(102,(0,1.3,1.23)),(108,(-2,-5,4)),(114,(-4,-8,9)),
              (150,(-4,-8,9)),(154,(1.22,-.31,1.19)),(164,(1.22,-.4,1.1)),
              (168,(.83,-.87,1.12)),(172,(-2.9,-9,3.48)))
    gaze[k.f>=84] = sky[k.f>=84]
    return _expose(c,gaze)
