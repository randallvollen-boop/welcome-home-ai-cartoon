"""Polish after the original FK, eye aim and contact keys have been calculated."""
import bpy
import numpy as np
from anim import bake, PAD
from audit_contact import surface, coords, topology, Skin


def through(c, channel):
    """Non-overshooting interpolation through B1's exposed poses only."""
    return c.clip.c(*[(f,channel[f+PAD-1]) for f in c.steps])


def overlap(c):
    k, ck = c.clip, c.ck
    # Offset the distal bend from the shoulder. Keep the original curl
    # accents exactly, correcting just the curvature between them.
    def residual(a):
        return a-through(c,a)
    for sn,delay in [('L',2),('R',2.5)]:
        lift = ck.ch['abd'+sn]
        swing = ck.ch['fwd'+sn]
        tail = k.delay(lift+.28*swing,delay)
        trailing = residual(tail)
        free = (k.f>44) if c.shot==8 else (k.f>=1)
        if c.shot==10:
            free &= k.f<82
            if sn=='L':
                free &= (k.f<58) | ((k.f>67)&(k.f<77))
        if c.shot==11 and sn=='L':
            free &= k.f<158
        ck.ch['curl'+sn] += free*.38*trailing
    # The existing spring carries the tuft. Light down flexes behind it.
    for axis in 'xyz':
        a = k.delay(ck.ch['t'+axis],1.5)
        ck.ch['wind'+axis] += .24*residual(a)*(k.f>44 if c.shot==8 else True)


def polish(c):
    k,ck = c.clip,c.ck
    if c.shot==8:
        # Preserve all of the incoming walk, including pitch compensation.
        ck.blink[k.f==58] = 1
    else:
        seal_motion(c)
    overlap(c)
    ck.bake_all()
    if c.shot==11:
        extend_reach(c)
    for ob in c.sc.objects:
        if ob.type=='CURVES':
            ob.hide_viewport = False
    c.sc.frame_set(1)
    return c


def seal_motion(c):
    k,p,ck = c.clip,c.pup,c.ck
    # Keep the shut exposures through the last held drawing of each blink.
    if c.shot==9:
        ck.blink[k.f==13] = 1
    if c.shot==10:
        ck.blink[(k.f>=31)&(k.f<=36)] = 1
        pat(c)
    if c.shot==11:
        ck.blink[k.f==107] = 1
        p.blink[(k.f>=9)&(k.f<=13)] = 1
        pivot(c)
        door(c)
    if c.shot in (9,11):
        # The keyed launch, apex, descent and catch bound each stroke.
        # Sharpen the release between launch and apex and keep the front
        # off the floor until the catch. The travelling spine itself is FK.
        hops = [(16,25),(28,36),(39,47),(50,59)] if c.shot==9 else [(a,a+8) for a in (42,53,64,75)]
        for a,b in hops:
            i=a+PAD-1
            end=b+PAD-1
            # Chest first, then neck. Push off the snow a beat before
            # the fastest horizontal travel.
            for ch in ('spine1Lift','neckLift','abd'):
                v=p.ch[ch]
                peak=v[i+3]-v[i]
                v[i+1:i+3] += peak*np.array([.086,.045])
            p.abd[end-1] += 3.3 if c.shot==9 else 3.8
            if b-a==9:
                p.abd[end-2] += 1.65
            if b==59:
                # Match the last catch through the end of the planted beat.
                # The small wrist rotation at 60 is an approved key.
                p.fwd[end+2:end+4] = p.fwd[end+1]
            # The neck absorbs the catch, recovering behind the shoulders.
            if b+2 not in c.steps and b+2<=c.N:
                p.neckLift[end+2] -= .006
        # Bring the rear fins down successively, after the last chest catch.
        for sn,delay in [('L',2.),('R',2.75)]:
            tail=p.ch['rearLift']+p.ch['rearLift'+sn]
            lag=k.delay(tail,delay)
            p.ch['rearLift'+sn] += .25*(lag-through(c,lag))
        for axis,motion in zip('xyz',(p.rootx,p.rooty,p.neckLift+p.spine1Lift)):
            lag=k.spring(motion,3.2,.55)-motion
            p.ch['wind'+axis] += .16*(lag-through(c,lag))
    p.bake_all()
    whiskers(c)


def whiskers(c):
    """Bake secondary flex on the strands, retaining the driven pad roots.
    Only the existing whisker meshes deform. No new rig input or bone."""
    k,p = c.clip,c.pup
    z = p.spine1Lift+p.neckLift-.012*p.neckPitch-.009*p.hpitch
    for sn,offset in [('L',0.),('R',.3)]:
        obj = bpy.data.objects['Seal.Whiskers'+sn]
        rest = coords(obj.data)
        # Twelve tapered tubes, 19 sections of 7 vertices, from seal.muzzle.
        u = np.tile(np.repeat(np.linspace(0,1,19),7),12)
        for axis,driver in [(2,z),(1,(1 if sn=='L' else -1)*.006*(p.heading+p.neckYaw+p.hyaw))]:
            delta = k.spring(k.delay(driver,.65+offset),3.8,.43)-driver
            flex = .030*np.tanh(3*delta)
            if c.shot==10:
                flex *= np.clip((82-k.f)/7,0,1)
            # Relative shape is a baked mesh displacement, independent of the pad.
            key = obj.shape_key_add(name='Flex '+str(axis),from_mix=False)
            key.slider_min = -1
            moved = rest.copy()
            moved[:,axis] += .03*u**2
            key.data.foreach_set('co',moved.ravel())
            bake(obj.data.shape_keys,key.path_from_id('value'),k.bf,flex/.03)


def pat(c):
    """Spline through fitted B1 poses, then close the residual skin gaps.
    Ease into the fur on both strokes. Release only at the smaller lift."""
    k,ck,p = c.clip,c.ck,c.pup
    from audit_contact import masks
    _,head = masks()
    bt,st = topology('Body'),topology('SealBody')
    p.rootx[:] = through(c,p.rootx)
    ck.abdL[:] = through(c,ck.abdL)
    inbetweens=[(f,f+PAD-1) for f in range(20,c.N+1) if f not in c.steps]
    p.bake_all()
    for f,i in inbetweens:
        c.sc.frame_set(f)
        body=Skin(surface('Body'),bt)
        face=surface('SealBody')[head]
        dx=0.
        for _ in range(4):
            d=body.gap(face,(dx,0,0))[0]
            dx += 1.04*(.014-d)
            if abs(.014-d)<.0001:
                break
        p.rootx[i]+=dx
    p.bake_all()
    targets={56:.090,57:.040,65:.014,66:.016,67:.024,75:.082,76:.037}
    for _ in range(4):
        ck.bake_all()
        peak=0.
        for f,i in inbetweens:
            if f not in targets and not (58<f<65 or f>77):
                continue
            c.sc.frame_set(f)
            flip=surface('Flip_L')
            gap,j=Skin(surface('SealBody'),st).gap(flip)
            correction=targets.get(f,.014)-gap
            base=c.rig.matrix_world @ c.rig.pose.bones['flip1_L'].head
            radius=np.linalg.norm(flip[j,:2]-np.array(base)[:2])
            ck.abdL[i]+=np.degrees(correction/max(radius,.25))
            peak=max(peak,abs(correction))
        if peak<.0003:
            break


def pivot(c):
    """Interpolate around the loaded fore-flipper, not around the rig origin."""
    p,k=c.pup,c.clip
    for a,sn in [(17,'L'),(22,'R'),(27,'L'),(32,'R')]:
        name='Seal.flip_'+sn
        c.sc.frame_set(a)
        mark=surface(name)[:,:2].mean(0)
        for f in range(a+1,a+5):
            if f in c.steps:
                continue
            c.sc.frame_set(f)
            dx,dy=mark-surface(name)[:,:2].mean(0)
            p.rootx[f+PAD-1]+=dx
            p.rooty[f+PAD-1]+=dy
            # Ensure the loose limb clears the snow before it swings.
            if f==a+4:
                p.ch['abd'+('R' if sn=='L' else 'L')][f+PAD-1]+=3.


def door(c):
    from anim import channelbag, Rz
    ck,k=c.ck,c.clip
    # Short airborne arc. Preserve the exact world stance and keyed stretch,
    # apex and squash, including the take-off and landing foot positions.
    for f,h in [(133,.056),(135,.194),(137,.133)]:
        i=f+PAD-1
        dz=h-.008-ck.rootz[i]
        ck.rootz[i]+=dz
        for sn in 'LR':
            ck.feet[sn][0][i,2]+=dz
    ck.rootx[:] = through(c,ck.rootx)
    ck.rooty[:] = through(c,ck.rooty)
    # Hold the cedar through 161. Shift back over the supporting foot
    # while the shoulder opens. The hinge leaves its stop on the next frame.
    hinge=c.sc.objects['Door | right hinge']
    fc=channelbag(hinge).fcurves[0]
    keys=[(f,np.degrees(fc.evaluate(f))) for f in c.steps if 160<=f<=186]
    angle=k.c((161,166.),*keys)
    bake(hinge,'rotation_euler',k.bf,np.radians(angle),index=2)
    ck.rooty[161+PAD-1]=-.636
    # At release keep the twist into the board as the elbow folds.
    ck.abdL[177+PAD-1]=57.
    ck.twL[177+PAD-1]=-41.
    # The derivative of hand distance with respect to forward sweep
    # vanishes near 90 degrees. Fit in hinge space instead, so the
    # rotating surface remains the reference through the entire pull.
    ck.bake_all()
    radii=[.112,.1335,.1725,.212,.267,.30,.305,.325,.357,.389]
    c.reach = {}
    for f,r in zip(range(159,178,2),radii):
        i=f+PAD-1
        c.sc.frame_set(f)
        rot=Rz(angle[i])[:2,:2]
        points=(surface('Flip_L')[:,:2]-[1.106,-.115]) @ rot
        touch=points[points[:,1].argmin()]
        d=np.array([-r,.101 if f==159 else .077])-touch
        if f in (159,161):
            # Keep the planted root trajectory at first contact and use
            # the shoulder to take up the last few millimetres.
            ck.twL[i] += np.degrees(d[1]/-.68)
        else:
            dx,dy=rot@d
            if f in (163,177):
                # A short reach buys the last frame on the board without
                # jerking the face sideways as the chick steps inside.
                c.reach[f] = np.array([dx,dy,0])*.90
                dx,dy=.10*dx,.10*dy
            ck.rootx[i]+=dx
            ck.rooty[i]+=dy
    ck.bake_all()
    for f in (159,161):
        i=f+PAD-1
        c.sc.frame_set(f)
        rot=Rz(angle[i])[:2,:2]
        points=(surface('Flip_L')[:,:2]-[1.106,-.115]) @ rot
        dx,dy=rot[:,1]*((.101 if f==159 else .077)-points[:,1].min())
        ck.rootx[i]+=dx
        ck.rooty[i]+=dy


def extend_reach(c):
    # Distribute the world-space offset down the existing chain, leaving
    # the shoulder buried in the down. Local channels sum at the tip.
    for bone,share in [('flip1_L',.4),('flip2_L',.6)]:
        local=np.zeros((c.clip.n,3))
        for f,delta in c.reach.items():
            c.sc.frame_set(f)
            # Pose translation is applied before this bone's own rotation.
            pb=c.rig.pose.bones[bone]
            basis=(c.rig.matrix_world @ pb.matrix @ pb.matrix_basis.inverted()).to_3x3()
            local[f+PAD-1]=np.linalg.solve(np.array(basis),share*delta)
        bake(c.rig,'pose.bones["'+bone+'"].location',c.clip.bf,local)
