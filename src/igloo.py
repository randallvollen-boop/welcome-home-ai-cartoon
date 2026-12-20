"""A snow-block shelter with a clear vaulted passage. Local entrance faces -Y."""
import math
import numpy as np
import bpy
from bl import new_mat, mesh_obj
from geo import quadsphere, unit, fbm, sstep
import world

RADIUS = 3.60
DOOR_Y = -4.87
SPRING = 1.295
CLEAR = 1.035
WALL = .405


def seam_mat():
    m,t = new_mat('Lamplight in packed snow')
    out = t.n('ShaderNodeOutputMaterial')
    p = t.n('ShaderNodeTexCoord').outputs['Object']
    n = t.noise(p,1.24,4,.52).outputs[0]
    z = t.n('ShaderNodeSeparateXYZ',Vector=p).outputs[2]
    gain = t.math('MULTIPLY', t.maprange(n,.28,.73,.13,2.3),t.maprange(z,.25,3.58,1.,.14))
    light = t.n('ShaderNodeEmission',Color=(1.,.365,.092,1),Strength=gain)
    t.link(light,out.inputs['Surface'])
    m.cycles.emission_sampling = 'NONE'
    return m


def build_igloo(coll, loc=(0,0,0), rot=0.):
    """Return one movable parent. rot is Z yaw in radians or an XYZ Euler."""
    root = bpy.data.objects.new('Igloo',None)
    coll.objects.link(root)
    root.location = loc
    root.rotation_euler = (0,0,float(rot)) if np.isscalar(rot) else rot
    rng = np.random.default_rng(61)
    snow = world.snow_mat(False,.58)
    glow = seam_mat()
    Q,F,_ = quadsphere(16)
    # Sample straight faces and fillets using the same welded cube topology.
    box = Q/np.max(np.abs(Q),axis=1,keepdims=True)
    box = np.sin(box*np.pi*.5)
    def rounded(size,r):
        h = np.array(size)/2
        raw = box*h
        core = np.clip(raw,-h+r,h-r)
        return core+unit(raw-core)*r

    def batch(name,pieces,mat,noise=0.):
        V = np.concatenate(pieces)
        faces = np.concatenate([F+i*len(Q) for i in range(len(pieces))])
        if noise:
            V += noise*np.stack([fbm(V*2.6+i*7,3) for i in range(3)],-1)
        ob = mesh_obj(name,V,faces,coll=coll,mats=[mat])
        ob.parent = root
        return ob

    R = RADIUS
    def polar(a,p,r):
        return np.stack((r*np.cos(p)*np.sin(a),-r*np.cos(p)*np.cos(a),.09+r*np.sin(p)), -1)

    def seat(V, row):
        # Fit the jamb blocks to the cylindrical passage at every depth.
        # The central course above the keystone bridges over the full arch.
        x,y,z = V.T
        if row < 5:
            side = np.sqrt(np.maximum(.11,1.24**2-np.maximum(0,z-SPRING)**2))
            w = sstep(2.24,1.24,np.abs(x))*(y<0)
            edge = np.sin(a0)*np.hypot(x,y)
            x += np.sign(x)*w*(side-edge)
        elif row == 5:
            w = sstep(1.22,.2,np.abs(x))*(y<0)
            z += w*np.maximum(0,2.386-z)
        return V

    blocks, bedding, ledges = [],[],[]
    step = .158
    # Each row breaks joint with the previous one. Ramp the edge of the
    # opening inwards above spring height so the vault seats into the wall.
    for row,count in enumerate([21,20,20,19,18,16,14,11,8]):
        lo,hi = -.068+row*step,-.068+(row+1)*step
        mid = (lo+hi)*.5
        z0 = .09+(R-.34)*np.sin(lo)
        arc = R*np.cos(mid)
        opening = row < 5
        cut = max(1.14,1.224-.19*max(0,z0-SPRING))
        if opening:
            a0 = math.asin(cut/arc)
            edges = np.linspace(a0,2*math.pi-a0,count+1)
            edges[1:-1] += ((row%2-.5)*.39+rng.uniform(-.068,.068,count-1))*(edges[1]-edges[0])
        else:
            edges = (np.arange(count+1)+.46*(row%2))*2*np.pi/count
        for j,(l,h) in enumerate(zip(edges,edges[1:])):
            half = (l+h)/2
            width = arc*(h-l)
            thick = .351+rng.uniform(-.022,.022)
            x,y,d = rounded([width-.014,step*R-.013,thick],rng.uniform(.049,.084)).T
            a = half+x/arc
            p = mid+y/R
            radius = R-.175+d+.011*np.sin(4*a+row)
            blocks.append(seat(polar(a,p,radius),row))
            # A recessed layer only appears between the wind-rounded faces.
            x,y,d = rounded([width+.008,step*R+.009,.053],.009).T
            bedding.append(seat(polar(half+x/arc,mid+y/R,R-.105+d),row))
            if rng.random()<.49 and abs(math.sin(half))*arc>1.47 and row in (1,2,3,4,5,6,7):
                x,y,d = Q.T
                ledges.append(polar(half+(.37*x+rng.uniform(-.1,.1))*width/arc,
                                     hi+(.04*y-.038)/R,R-.011+.042*d))
    # A gently domed plug caps the last course.
    x,y,z = rounded([1.65,1.65,.295],.139).T
    x,y = x*np.sqrt(1-.5*(y/.825)**2), y*np.sqrt(1-.5*(x/.825)**2)
    blocks.append(np.stack((x,y,.09+R-.119+z-.13*(x*x+y*y)),-1))
    batch('Dome | staggered courses',blocks,snow,.016)
    batch('Dome | seam light',bedding,glow)
    batch('Dome | cornices',ledges,snow,.009)
    tunnel, caps = [],[]
    rm = CLEAR+WALL/2
    for i,(start,end) in enumerate(zip([DOOR_Y,-4.24,-3.55,-2.84],[-4.24,-3.55,-2.84,-1.95])):
        depth = end-start
        front = i==0
        # The front voussoirs project slightly to form a continuous rounded lip.
        thick = WALL+(.082 if front else 0.)
        for s in [-1,1]:
            dz = (SPRING+.23)/3
            for j in range(3):
                x,y,z = rounded([thick,depth-.009,dz-.014],.064).T
                tunnel.append(np.stack((s*(CLEAR+thick/2)+x,start+.5*depth+y,SPRING+(j-2.5)*dz+z),-1))
        count = 9 if front else 10
        for j in range(count):
            a0 = -math.pi*.5+(j+.5)*math.pi/count
            x,y,d = rounded([math.pi*rm/count-.013,depth-.009,thick],.057).T
            a = a0+x/rm
            radius = CLEAR+thick/2+d
            tunnel.append(np.stack((radius*np.sin(a),start+.5*depth+y,SPRING+radius*np.cos(a)), -1))
            if i<3 and abs(a0)<1.13:
                x,y,d = Q.T
                a = a0+x*.227
                radius = CLEAR+thick-.01+d*.075
                caps.append(np.stack((radius*np.sin(a),start+.5*depth+.65*depth*y,
                                      SPRING+radius*np.cos(a)), -1))
    batch('Passage | arch and jambs',tunnel,snow,.014)
    batch('Passage | fresh snow',caps,snow,.023)

    drifts = []
    for a in np.linspace(.423,2*math.pi-.423,34):
        radius = R+rng.uniform(-.16,.24)
        w = rng.uniform(.69,1.42)
        h = .33+.29*math.sin(a*2+.9)**2+rng.uniform(-.068,.09)
        x,y,z = (Q*[w,rng.uniform(.65,1.2),h]).T
        drifts.append(np.stack(((radius-y)*np.sin(a)+x*np.cos(a),
                                -(radius-y)*np.cos(a)+x*np.sin(a),z-.158),-1))
    for s in [-1,1]:
        for i in range(8):
            pos = np.array([s*rng.uniform(1.57,1.87),-4.96+i*.23,-.104])
            drifts.append(pos+Q*[rng.uniform(.39,.62),.56,.295+i*.044])
    batch('Wind drifts',drifts,snow,.076)
    # Warm indirect light on the inner shell, a lower source in the vault and
    # a broad, soft throw across the threshold. No geometry closes the passage.
    for kind,name,pos,tgt,energy,col,size in [
        ('POINT','Hearth',(.25,-.28,1.04),(0,0,0),600,(1.,.249,.039),.75),
        ('POINT','Vault glow',(-.11,-3.38,1.18),(0,0,0),85,(1.,.306,.061),.56),
        ('AREA','Threshold',(0,-4.43,1.48),(0,-6.44,0),148,(1.,.322,.069),1.44)]:
        light = world.add_light(coll,kind,name,pos,tgt,energy,col,size=size)
        light.parent = root
    wooden_door(coll,root,snow)
    return root


def wooden_door(coll,root,snow):
    """Rounded plank door. Local Z on the right pintle is the opening angle."""
    from bl import rgb
    hinge = bpy.data.objects.new('Door | right hinge',None)
    coll.objects.link(hinge)
    hinge.parent = root
    hinge.location = (1.106,DOOR_Y-.115,0)
    hinge.rotation_euler.z = math.radians(166)
    wood,t = new_mat('Weathered cedar')
    out = t.n('ShaderNodeOutputMaterial')
    uv = t.n('ShaderNodeTexCoord').outputs['Object']
    g = t.vmath('MULTIPLY',uv,(14.,10.,.75))
    grain = t.noise(g,2.2,5,.62,dist=.48).outputs[0]
    c = t.mix(t.maprange(grain,.245,.715),rgb('603423'),rgb('c77b43'))
    p = t.n('ShaderNodeBsdfPrincipled',Base_Color=c,Roughness=.58)
    bump = t.n('ShaderNodeBump',Strength=.29,Distance=.006,Height=grain)
    t.link(bump,p.inputs['Normal'])
    t.link(p,out.inputs['Surface'])
    iron,t = new_mat('Hammered iron')
    out = t.n('ShaderNodeOutputMaterial')
    p = t.n('ShaderNodeBsdfPrincipled',Base_Color=rgb('4e4850'),Metallic=.68,Roughness=.36)
    t.link(p,out.inputs['Surface'])
    Q,F,_ = quadsphere(12)
    grid = np.sin((Q/np.max(np.abs(Q),axis=1,keepdims=True))*math.pi*.5)
    def block(size,r):
        h = np.array(size)*.5
        raw = grid*h
        core = np.clip(raw,-h+r,h-r)
        return core+unit(raw-core)*r
    def mount(name,V,faces,mat):
        o = mesh_obj(name,V,faces,coll=coll,mats=[mat])
        o.parent = hinge
        return o
    def group(name,parts,mat):
        f = np.concatenate([F+len(Q)*i for i in range(len(parts))])
        mount(name,np.concatenate(parts),f,mat)

    r = 1.106
    planks,metal = [],[]
    for i in range(7):
        x,y,z = block([2*r/7-.007,.129,2.36],.019).T
        x += (i-3)*2*r/7
        top = SPRING+np.sqrt(np.maximum(0,r*r-x*x))
        # Round the feet while keeping the slide path flush with the snow.
        bottom = .012+.19*sstep(.74,1.12,np.abs(x))**3
        z = bottom+(top-bottom)*(.5+z/2.36)
        planks.append(np.stack((x-r,y,z),-1))
    group('Door | cedar boards',planks,wood)
    for z in (.58,1.79):
        for s in (-1,1):
            metal.append(block([1.94,.041,.158],.017)+[-1.035,s*.083,z])
            for x in (-.21,-.62,-1.07,-1.49,-1.878):
                metal.append(Q*[.031,.022,.031]+[x,.107*s,z])
        metal.append(Q*[.064,.064,.179]+[0,0,z])
    for side in (-1,1):
        metal.append(Q*[.102,.026,.127]+[-1.87,side*.072,1.295])
        metal.append(Q*[.046,.085,.048]+[-1.87,side*.136,1.29])
        a,b = np.meshgrid(np.arange(56)*math.tau/56,np.arange(12)*math.tau/12,indexing='ij')
        rad = .143+.022*np.cos(b)
        ring = np.stack((-1.87+rad*np.sin(a),side*.176+.022*np.sin(b),1.156+rad*np.cos(a)),-1)
        I = np.arange(a.size).reshape(a.shape)
        J = np.roll(I,-1,0)
        quads = np.stack((I,J,np.roll(J,-1,1),np.roll(I,-1,1)),-1).reshape(-1,4)
        mount('Door | iron pull',ring.reshape(-1,3),quads,iron)
    group('Door | straps and studs',metal,iron)
    x,y,z = Q.T
    angle = x*1.04+.13
    rr = r+.012+.055*z
    cap = np.stack((rr*np.sin(angle)-r,y*.134,SPRING+rr*np.cos(angle)),-1)
    mount('Door | dusting',cap,F,snow)
    return hinge
