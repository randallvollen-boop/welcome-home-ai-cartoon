"""Whitecoat harp seal. Resting on z=0, forward -Y, anatomical left +X."""
import math
import os
import sys
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chick
from bl import ROOT, mesh_obj, point_attr, new_mat, rgb, reset
from geo import (smin, smax, sd_ellipsoid, sdf_mesh, Surf, groom, sstep, unit,
                 quadsphere, fbm, lerp)
from chick import SIDES, add_fur, fur_gn, fur_mat, set_fur

HC = np.array([0., -.68, .448])
PAD = np.array([.089, -1.083, .343])
NOSE = np.array([0., -1.207, .404])
ER, OPEN, IRIS, EYAW = .145, .87, .886, math.radians(19)
SPINE = (-.285, -.045, .19, .42, .63, .815, 1.015)


def eye_c(s):
    return np.array([s * .214, -.966, .469])


def eye_ax(s):
    return np.array([s * math.sin(EYAW), -math.cos(EYAW), 0.])


def f_body(p):
    # Flattened breast, taper the whole barrel towards the ankles.
    q = p.copy()
    t = sstep(-.34, 1.10, p[..., 1])
    q[..., 0] *= 1 + .44 * t
    q[..., 2] = (p[..., 2] - .395 + .218*t) * (1 + .46*t)
    d = sd_ellipsoid(q, (0, .10, 0), (.465, .944, .395))
    d = smin(d, sd_ellipsoid(p, (0, .814, .15), (.183, .207, .117)), .115)
    d = smin(d, sd_ellipsoid(p, HC, (.47, .438, .401)), .265)
    h = p.copy()
    h[..., 0] = np.abs(h[..., 0])
    d = smin(d, sd_ellipsoid(h, (.215, -.898, .331), (.211, .168, .188)), .11)
    d = smin(d, sd_ellipsoid(h, eye_c(1), (.164, .155, .165)), .073)
    d = smin(d, sd_ellipsoid(h, (0, -1.028, .261), (.165, .129, .105)), .075)
    d = smin(d, sd_ellipsoid(h, PAD, (.129, .136, .108)), .043)
    return smax(d, .034 - p[..., 2], .09)


def eye_dist(P, s):
    a = eye_ax(s)
    d = P - eye_c(s)
    dep = d @ a
    radial = d - dep[:, None]*a
    return dep, radial, np.linalg.norm(radial, axis=1) - ER*OPEN


def carve_sockets(V):
    for _, s in SIDES:
        dep, _, r = eye_dist(V, s)
        w = sstep(.003, -.018, r) * (dep > 0)
        V = V - (w * (dep + .013))[:, None] * eye_ax(s)
    return V


def color_at(P):
    x, y, z = P.T
    warmth = .85*sstep(.39, .035, z) + .10*fbm(P*4, 2) + .06
    col = lerp(np.array(rgb('fffaf1')[:3]), np.array(rgb('ffe5ad')[:3]), warmth[:, None])
    # Silvery shading around the eyes fades into the warm, pale pads.
    q = np.stack((np.abs(x), y, z), -1)
    def patch(center, radii):
        return np.exp(-np.sum(((q-center)/radii)**2, axis=1))
    col = lerp(col, np.array(rgb('88796b')[:3]), (.72*patch(eye_c(1), (.161,.215,.16)))[:,None])
    col = lerp(col, np.array(rgb('efd2be')[:3]), (.54*patch((.293,-1.01,.322), (.104,.125,.074)))[:,None])
    col = lerp(col, np.array(rgb('fffaf1')[:3]), (.94*patch(PAD, (.16,.265,.1)))[:,None])
    return col


def key(ob, name, V, delta):
    if not ob.data.shape_keys:
        ob.shape_key_add(name='Basis')
    k = ob.shape_key_add(name=name, from_mix=False)
    k.data.foreach_set('co', np.asarray(V+delta, np.float32).ravel())
    k.slider_min = -1 if name in ('nose','smile') else 0
    return k


def follow(target, prop, body, names, expr='a', index=-1):
    """Keep secondary geometry and lid bones responsive to the body sliders."""
    fc = target.driver_add(prop, index)
    d = fc.driver
    for symbol, name in zip('abc', names):
        var = d.variables.new()
        var.name = symbol
        var.targets[0].id_type = 'KEY'
        var.targets[0].id = body.data.shape_keys
        var.targets[0].data_path = f'key_blocks["{name}"].value'
    d.expression = expr


def pad_delta(P, s):
    d = (P - PAD * [s,1,1]) / [.131,.234,.122]
    w = np.exp(-np.sum(d*d, axis=1))*sstep(-.006,.065,P[:,0]*s)
    return w[:,None]*[.016*s,-.037,.029]


def mouth_z(x):
    return .257 - .018*np.sin(np.minimum(np.abs(x)/.157,1)*math.pi)


def smile_delta(P):
    x,y,z = P.T
    w = np.exp(-((np.abs(x)-.156)/.086)**2-((z-.256)/.069)**2)*sstep(-.965,-1.109,y)
    return w[:,None]*np.stack((np.sign(x)*.016, -.007+0*x, .044+0*x), -1)


def sniff(P):
    return np.exp(-np.sum(((P-NOSE)/[.102,.152,.082])**2,axis=1))[:,None]*[.008,-.012,.019]


def expressions(body, V):
    x,y,z = V.T
    for sn,s in SIDES:
        dep,_,r = eye_dist(V, s)
        def fall(x0,z0,w,h):
            return (np.exp(-((x*s-x0)/w)**2-((z-z0)/h)**2)*sstep(-.08,.08,dep)
                    *sstep(-.015,.024,r)*sstep(-.01,.09,x*s))[:,None]
        brow = fall(.197,.64,.147,.083)
        base = fall(.222,.316,.129,.081)
        def side(name, disp):
            key(body,name+'_'+sn,V,disp)
        side('browUp', brow*[0,-.029,.057])
        side('browSad', fall(.115,.621,.08,.107)*[-.014*s,-.019,.044]
             + fall(.317,.622,.105,.075)*[0,0,-.032])
        side('cheek', pad_delta(V,s))
        side('squint', base*[.005*s,-.026,.034])
        side('blink', brow*[0,0,-.014]+base*[0,0,.005])
        side('happy', base*[.004*s,-.016,.023]+brow*[0,.004,-.009])
    key(body,'smile',V,smile_delta(V))
    key(body,'nose',V,sniff(V))
    chin = sstep(.27,.199,z)*sstep(-.92,-1.085,y)*sstep(.18,.075,np.abs(x))
    key(body,'mouthOpen',V,chin[:,None]*[0,.005,-.044])


def coat(obs, S, dens):
    def density(P):
        return (.93+1.32*sstep(-.68,-1.,P[:,1]))*(.23+.77*sstep(.035,.135,P[:,2]))
    P,N,uv = S.sample(int(86000*dens),density,np.random.default_rng(731))
    x,y,z = P.T
    face = sstep(-.596,-1.02,y)
    d = np.full(len(P),2.)
    flow = lerp(np.broadcast_to([0.,1.,-.43],P.shape),unit(P-[0,-.955,.405]),face[:,None])
    for _,s in SIDES:
        dep,rad,r = eye_dist(P,s)
        r = np.where(dep > -.065,r,2)
        d = np.minimum(d,r)
        flow = lerp(flow,unit(rad),sstep(.095,0,r)[:,None])
    length = lerp(.173,.039,face)
    length *= (.52+.48*sstep(.04,.19,z))*(.40+.60*sstep(.0,.061,d))
    length *= 1-.54*sstep(-1.082,-1.18,y)
    keep = d > .001
    P,N,uv,flow,length,lean = [v[keep] for v in (P,N,uv,flow,length,.59+.17*face)]
    pts = groom(P,N,flow,length,lean,K=6,curl=.136,clump=.24,clump_n=3350,
                clump_pow=1.65,clump2=.31,clump2_n=16700,rand_dir=.23,rand_len=.35,droop=.10,seed=93)
    obs['fur'] = add_fur('SealDown',obs['body'],S,P,N,uv,pts,.00194,.00031,
                        color_at(P),obs['mats']['fur'],obs['ng'],obs['coll'],K=6)


def solid(name, hexcol, rough):
    m,t = new_mat(name)
    out = t.n('ShaderNodeOutputMaterial')
    p = t.n('ShaderNodeBsdfPrincipled',Base_Color=rgb(hexcol),Roughness=rough)
    t.link(p,out.inputs['Surface'])
    return m


def surface(x,z):
    """Find the facial surface from the front."""
    lo,hi = np.full_like(x,-1.32),np.full_like(x,-.94)
    for _ in range(18):
        mid = (lo+hi)*.5
        outside = f_body(np.stack((x,mid,z),-1))>0
        lo,hi = np.where(outside,mid,lo),np.where(outside,hi,mid)
    return hi


def muzzle(obs):
    M,coll,body = obs['mats'],obs['coll'],obs['body']
    def part(name,V,F,mat,delta=None):
        ob = mesh_obj('Seal.'+name,V,F,coll=coll,mats=[mat])
        obs[name] = ob
        if delta is not None:
            follow(key(ob,'nose',V,delta),'value',body,['nose'])
        return ob

    Q,F,_ = quadsphere(24)
    x,y,z = Q.T
    V = NOSE+np.stack((.070*x*(1+.46*z),.047*y+.013*z,.046*z+.006*x*x),-1)
    V[:,1] += .012*np.exp(-((np.abs(x)-.534)/.165)**2-((z-.07)/.395)**2)*sstep(.05,-.45,y)
    shift = np.array([.008,-.012,.019])
    part('Nose',V,F,M['nose'],shift)
    for sn,s in SIDES:
        v = np.stack((s*.036+.009*x+s*.005*z,-.028+.009*y+.012*z,.005+.019*z),-1)+NOSE
        part('Nostril'+sn,v,F,M['pit'],shift)
    # A thin curved lip follows both pads. The dark inner mouth broadens with gape.
    x = Q[:,0]*.152
    z = mouth_z(x)+.0066*Q[:,2]
    V = np.stack((x,surface(x,z)-.007+.008*Q[:,1],z),-1)
    lip = part('Lip',V,F,M['lip'])
    follow(key(lip,'smile',V,smile_delta(V)),'value',body,['smile'])
    gape = sstep(.158,.03,np.abs(x))*(1-Q[:,2])
    follow(key(lip,'mouthOpen',V,gape[:,None]*[0,.0,-.033]),'value',body,['mouthOpen'])
    for sn,s in SIDES:
        follow(key(lip,'cheek_'+sn,V,pad_delta(V,s)),'value',body,['cheek_'+sn])
    # Philtrum, from nose to lip.
    z = .313+.061*Q[:,2]
    x = Q[:,0]*.0032
    V = np.stack((x,surface(x,z)-.005+.005*Q[:,1],z),-1)
    part('Cleft',V,F,M['lip'],sniff(V))
    rng = np.random.default_rng(148)
    Q,F,_ = quadsphere(7)
    for sn,s in SIDES:
        # Three staggered rows of vibrissae with a dark follicle at each root.
        T,A = np.meshgrid(np.linspace(0,1,19),np.arange(7)*2*np.pi/7,indexing='ij')
        ids = np.arange(T.size).reshape(T.shape)
        nx = np.roll(ids,-1,1)
        faces = np.stack([ids[:-1],nx[:-1],nx[1:],ids[1:]],-1).reshape(-1,4)
        whisk,spots,weights = [],[],[]
        for i in range(12):
            row,col = divmod(i,4)
            x = s*(.079+col*.030+row*.008)
            z = .301+.028*row+.002*col+rng.uniform(-.004,.004)
            y = float(surface(np.array(x),np.array(z)))
            root = np.array([x,y,z])
            spots.append(root+[0,-.006,0]+Q*.0053)
            weights.append(pad_delta(root[None,:],s)[0])
            length = rng.uniform(.295,.421)+.034*col
            bend = -.042+.046*col+rng.uniform(-.018,.018)
            rise = -.092+.073*row+.014*col+rng.uniform(-.020,.020)
            r = .00215*(1-.94*T)**.78
            whisk.append(root+np.stack((s*length*T, -.006-.222*T+(bend+.095)*T*T+r*np.cos(A),
                                         (rise+.069)*T-.108*T*T+r*np.sin(A)), -1).reshape(-1,3))
        for nm,vs,fs,mat in [('Whiskers',whisk,faces,M['whisker']),('Pores',spots,F,M['pores'])]:
            V = np.concatenate(vs)
            FF = np.concatenate([fs+i*len(vs[0]) for i in range(len(vs))])
            ob = part(nm+sn,V,FF,mat)
            delta = np.repeat(weights,len(vs[0]),axis=0)
            follow(key(ob,'cheek_'+sn,V,delta),'value',body,['cheek_'+sn])


def limb(s, rear):
    if rear:
        return np.array([[s*.073,.883,.137],[s*.116,1.155,.087],[s*.191,1.418,.136]])
    return np.array([[s*.331,-.311,.314],[s*.551,-.373,.113],[s*.801,-.578,.054]])


def flippers(obs, dens):
    M,coll = obs['mats'],obs['coll']
    Q,F,UV = quadsphere(36)
    C,CF,_ = quadsphere(9)
    rng = np.random.default_rng(431)
    for rear in [False,True]:
        for sn,s in SIDES:
            nm = ('rear_' if rear else 'flip_')+sn
            a,b,c = limb(s,rear)
            along = unit((c-b)*[1,1,0])
            across = np.array([along[1],-along[0],0])
            def blade(x,t,z):
                mid = (1-t)[:,None]**2*a+2*(t*(1-t))[:,None]*b+t[:,None]**2*c
                wid = (.149 if rear else .151)*(.62+.67*t)
                groove = np.cos(4*np.pi*x)*sstep(.51,.94,t)
                dz = z*((.082 if rear else .127)*(1-.68*t)+.007*groove)
                mid[:,2] += dz+(.104 if rear else .0)*t**3-(.0 if rear else .039)*np.sin(np.pi*t)
                return mid+(wid*x)[:,None]*across+(.013*groove)[:,None]*along
            t = .5+.5*Q[:,1]
            V = blade(Q[:,0],t,Q[:,2])
            ob = mesh_obj('Seal.'+nm,V,F,UV,coll=coll,mats=[M['skin']])
            obs[nm] = ob
            def pigment(P):
                w = sstep(.97,1.393,P[:,1]) if rear else sstep(.485,.814,P[:,0]*s)
                return lerp(np.array(rgb('ffefce')[:3]),np.array(rgb('ad9380')[:3]),(.76*w)[:,None])
            point_attr(ob.data,'col',np.c_[pigment(V),np.ones(len(V))],'FLOAT_COLOR')
            S = Surf(V,F,UV)
            P,N,uv = S.sample(int((2750 if rear else 3700)*dens),lambda p: np.ones(len(p)),rng)
            L = lerp(.068,.021,sstep(.08,.47,(P-a)@along))
            pts = groom(P,N,np.broadcast_to(along,P.shape),L,.76,K=4,curl=.06,clump=.2,
                        clump_n=320,clump2_n=880,seed=37)
            obs[nm+'fur'] = add_fur('SealDown.'+nm,ob,S,P,N,uv,pts,.00155,.00032,
                                    pigment(P),M['fur'],obs['ng'],coll,K=4)
            if rear:
                continue
            for i,u in enumerate([-.50,-.25,0.,.25,.50]):
                start = blade(np.array([u]),np.array([.5+.5*math.sqrt(.94-u*u)]),np.array([.24]))[0]
                k = .5+.5*C[:,1]
                Vc = start + (.058*k)[:,None]*along + (.014*C[:,0]*(1-.61*k))[:,None]*across
                Vc[:,2] += .014*C[:,2]*(1-.56*k)-.016*k**2
                obs[f'claw{i}_{sn}'] = mesh_obj(f'SealClaw{i}_{sn}',Vc,CF,coll=coll,mats=[M['nose']])


def rig(obs):
    arm = bpy.data.armatures.new('SealRig')
    ao = bpy.data.objects.new('SealRig',arm)
    obs['coll'].objects.link(ao)
    obs['rig'] = ao
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name,h,t,parent='root'):
        b = arm.edit_bones.new(name)
        b.head,b.tail = h,t
        if parent:
            b.parent = arm.edit_bones[parent]
    bone('root',(0,0,0),(0,.31,0),None)
    prev = 'root'
    for i,(y0,y1) in enumerate(zip(SPINE,SPINE[1:])):
        name = 'spine'+str(i+1)
        bone(name,(0,y0,.346),(0,y1,.346),prev)
        prev = name
    bone('neck',(0,-.209,.365),(0,-.604,.448),'spine1')
    bone('head',(0,-.604,.448),(0,-.982,.448),'neck')
    bone('jaw',(0,-.938,.28),(0,-1.142,.227),'head')
    for sn,s in SIDES:
        e = eye_c(s)
        bone('eye_'+sn,e,e+[0,-.205,0],'head')
        bone('socket_'+sn,e,e+.19*eye_ax(s),'head')
        for part in 'UD':
            bone(f'lid{part}_{sn}',e,e+(.17 if part=='U' else .15)*eye_ax(s),'socket_'+sn)
        a,b,c = limb(s,False)
        bone('flip1_'+sn,a,b,'spine1')
        bone('flip2_'+sn,b,c,'flip1_'+sn)
        a,b,c = limb(s,True)
        bone('rear_'+sn,a,c,'spine6')
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ao.pose.bones:
        pb.rotation_mode = 'XYZ'

    def bind(ob,bn):
        b = arm.bones[bn]
        ob.parent,ob.parent_type,ob.parent_bone = ao,'BONE',bn
        ob.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0,b.length,0))).inverted()

    def coords(ob):
        V = np.empty((len(ob.data.vertices),3),np.float32)
        ob.data.vertices.foreach_get('co',V.ravel())
        return V

    def weights(ob,W):
        ob.parent = ao
        for name,w in W.items():
            vg = ob.vertex_groups.new(name=name)
            quant = np.round(w*500).astype(int)
            for v in np.unique(quant):
                if v>0:
                    vg.add(np.flatnonzero(quant==v).tolist(),float(v)/500,'REPLACE')
        mod = ob.modifiers.new('Armature','ARMATURE')
        mod.object = ao
        mod.use_deform_preserve_volume = True

    body = obs['body']
    x,y,z = coords(body).T
    jaw = sstep(-.893,-1.092,y)*sstep(.273,.205,z)*sstep(.213,.107,np.abs(x))
    head = sstep(-.395,-.787,y)
    neck = (1-head)*sstep(-.116,-.492,y)
    W = {'head':head-jaw,'neck':neck,'jaw':jaw}
    # Overlapping, partition-of-unity transitions along the column.
    remainder = 1-head-neck
    last = np.ones_like(y)
    for i,center in enumerate(SPINE[1:]):
        nxt = sstep(center-.192,center+.192,y) if i<5 else np.zeros_like(y)
        W['spine'+str(i+1)] = remainder*(last-nxt)
        last = nxt
    weights(body,W)
    obs['fur'].parent = ao
    for sn,s in SIDES:
        bind(obs['eye_'+sn],'eye_'+sn)
        bind(obs['cornea_'+sn],'eye_'+sn)
        bind(obs['ring_'+sn],'socket_'+sn)
        for part,sg in [('U',1),('D',-1)]:
            name = 'lid'+part+'_'+sn
            lid = obs[name]
            bind(lid,name)
            obs[f'lidfur{part}_{sn}'].parent = lid
            # Both rims meet at exactly the same angle and arc at full closure.
            names = ['blink_'+sn,'happy_'+sn,'squint_'+sn]
            opened = '(.867-.29*c)' if sg==1 else '(-.789+.39*c)'
            expr = f'(1-max(a,b))*{opened}+max(a,b)*(-.184+.44*b)'
            follow(ao.pose.bones[name],'rotation_euler',body,names,expr,0)
            follow(lid.data.shape_keys.key_blocks['arch'],'value',body,names,
                   f'(1-max(a,b))*{sg*.60}+max(a,b)*(-.65+2.15*b)')
        ob = obs['flip_'+sn]
        a,b,c = limb(s,False)
        w = sstep(-.161,.14,(coords(ob)-b)@unit(c-a))
        weights(ob,{'flip1_'+sn:1-w,'flip2_'+sn:w})
        obs['flip_'+sn+'fur'].parent = ao
        for i in range(5):
            bind(obs[f'claw{i}_{sn}'],'flip2_'+sn)
        bind(obs['rear_'+sn],'rear_'+sn)
        obs['rear_'+sn+'fur'].parent = obs['rear_'+sn]
    # Roll the lower lip with the chin, leaving the top edge fixed under the pads.
    lip = coords(obs['Lip'])
    lower = sstep(.005,-.006,lip[:,2]-mouth_z(lip[:,0]))*sstep(.149,.05,np.abs(lip[:,0]))
    weights(obs['Lip'],{'head':1-lower,'jaw':lower})
    for name in ('Nose','NostrilL','NostrilR','Cleft','WhiskersL','WhiskersR','PoresL','PoresR'):
        bind(obs[name],'head')
    bpy.context.view_layer.update()
    return ao


def build(dens=1.0):
    coll = bpy.data.collections.new('SEAL')
    bpy.context.scene.collection.children.link(coll)
    M = dict(skin=chick.skin_mat(),eye=chick.eye_mat(IRIS,.652,(.159,.279,.49),(.026,.028,.035)),
             lid=chick.lid_mat(),cornea=chick.cornea_mat(),fur=fur_mat('Lanugo',.44,.67),
             furF=fur_mat('LidDown',.47,.72),nose=solid('Nose leather','201c22',.285),
             lip=solid('Mouth line','401e27',.49),pit=solid('Nares','080509',.84),
             pores=solid('Follicles','8e796b',.72),whisker=solid('Vibrissae','f2e7d7',.32))
    M['eye'].node_tree.nodes['IRIS_LIFT'].outputs[0].default_value=.19
    obs = dict(coll=coll,mats=M,ng=fur_gn())
    V,F,uv = sdf_mesh(f_body,(0,-.448,.371),n=72,rmax=1.83,relax=108)
    V = carve_sockets(V)
    body = mesh_obj('SealBody',V,F,uv,coll=coll,mats=[M['skin']])
    obs['body'] = body
    point_attr(body.data,'col',np.c_[color_at(V),np.ones(len(V))],'FLOAT_COLOR')
    expressions(body,V)
    coat(obs,Surf(V,F,uv),dens)
    chick.build_eyes(obs,coll,M,obs['ng'],dens,eye_c,ER,EYAW,IRIS,2200,.67)
    for nm,ob in obs.items():
        if nm.startswith(('eye_','cornea_','ring_','lid')):
            ob.name = 'Seal.'+ob.name
    muzzle(obs)
    flippers(obs,dens)
    rig(obs)
    return obs


if __name__ == '__main__':
    reset()
    build()
    os.makedirs(ROOT+'/build',exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/build/seal.blend')
