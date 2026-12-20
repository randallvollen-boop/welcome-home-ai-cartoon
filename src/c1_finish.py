"""C1 lighting and render pass over the signed-off B2 files. Run via tools/c1_render.py."""
import os, time, math, hashlib
import bpy, numpy as np
from bl import ROOT, gpu, render_setup, mesh_obj, new_mat
from anim import bake, channelbag
import b2_review, b1_walk, b1_door, b1_review

BUILD=ROOT+'/build/c1/'
OUT=ROOT+'/renders/c1/'
STATIC=('Ground','Ice','Crumb','Mountains','Stars')
LENGTH={8:110,9:96,10:132,11:200}

def motion(sc):
    # Include all action channels except the lamps, atmosphere and light reveal.
    skip={ob.animation_data.action.name for ob in [
        sc.world.node_tree,bpy.data.node_groups['ATMOS'],sc.objects['Threshold'],
        sc.objects['Threshold'].data,sc.objects.get('Light at jamb'),sc.objects.get('Amber seam')]
          if ob and ob.animation_data and ob.animation_data.action}
    h=hashlib.sha256()
    n=0
    for key,fc in sorted(b2_review.curves(),key=lambda item:item[0]):
        if key[0] in skip: continue
        h.update(repr(key).encode())
        a=np.empty(len(fc.keyframe_points)*2,np.float32)
        fc.keyframe_points.foreach_get('co',a)
        h.update(a.tobytes())
        n+=len(a)//2
    h.update(repr((tuple(sc.camera.location),tuple(sc.camera.rotation_quaternion),sc.camera.data.lens)).encode())
    return [n,h.hexdigest()]

def seam(sc):
    # The door overlaps the arch. Let a sliver of lamplight catch on its
    # bevel as it seats. Use a camera-only reveal to avoid a second light.
    sc.objects['Passage glow'].hide_render=True
    sc.objects['Light at jamb'].hide_render=True
    mat,t=new_mat('Light through cedar rebate')
    out=t.n('ShaderNodeOutputMaterial')
    t.link(t.n('ShaderNodeEmission',Color=(1,.30,.036,1),Strength=1.58),out.inputs['Surface'])
    mat.cycles.emission_sampling='NONE'
    a=np.linspace(-np.pi/2,np.pi/2,129)
    verts=[]
    for r in (1.080,1.093):
        pts=[(-r,.183)]+[(r*np.sin(u),1.295+r*np.cos(u)) for u in a]+[(r,.183)]
        pts.extend((x,.014+(1.093-r)+.175*np.clip((abs(x)-.74)/.353,0,1)**3)
                   for x in np.linspace(r,-r,101)[1:-1])
        verts.extend((x-1.106,-.067,z) for x,z in pts)
    n=len(pts)
    i=np.arange(n); j=(i+1)%n
    ob=mesh_obj('Amber seam',verts,np.stack((i,j,j+n,i+n),-1),coll=bpy.data.collections['ENV'],mats=[mat])
    ob.parent=sc.objects['Door | right hinge']
    ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False
    bake(ob,'scale',[1,179,180,181,182,200],np.array([0,0,.18,.58,1,1]),index=1)

def light(sc,s):
    for name,power,col in [
        ('AuroraKey',.34,(.30,1,.72)),('Moon',.40,(.55,.72,1)),
        ('Sea rim',430,(.34,1,.78)),('Blue fill',210,(.46,.72,1)),
        ('EyeLight',42,(.65,.83,1)),('Hearth',172,(1,.213,.029)),
        ('Vault glow',23,(1,.236,.032)),('Threshold',55,(1,.257,.044))]:
        d=sc.objects[name].data
        d.energy=power
        d.color=col
    sc.objects['Moon'].data.angle=.04
    sc.objects['EyeLight'].data.size=1.1
    if s==11:
        seam(sc)
        lamp=sc.objects['Threshold']
        fc=next(fc for fc in channelbag(sc.objects['Door | right hinge']).fcurves if fc.array_index==2)
        frames=np.arange(1,201)
        fraction=np.clip([fc.evaluate(int(f))/1.84 for f in frames],0,1)
        bake(lamp.data,'energy',frames,55*fraction**1.35)
        bake(lamp.data,'size',frames,.025+1.415*fraction)
        bake(lamp,'location',frames,-.91*(1-fraction),index=0)
    for tree in (sc.world.node_tree,bpy.data.node_groups['ATMOS']):
        for fc in channelbag(tree).fcurves:
            for name,val in [('SIGMA',(.0034,)),('HAZE_LOW',(.034,.078,.108)),
                             ('HAZE_HIGH',(.012,.030,.055)),('CLOUDS',(0.,)),('GLOW',None)]:
                if fc.data_path.startswith('nodes["'+name+'"]'):
                    for p in fc.keyframe_points:
                        p.co.y=val[fc.array_index] if val else p.co.y*.32
                    fc.update()
    for ob in sc.objects:
        if ob.name.startswith(STATIC):
            ob.cycles.use_motion_blur=False

def open_scene(s):
    bpy.ops.wm.open_mainfile(filepath=BUILD+f'shot{s}.blend')
    sc=bpy.context.scene
    gpu()
    r=sc.render
    assert r.use_motion_blur and r.motion_blur_shutter==.5
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base,sc.frame_end)==(1920,804,100,24,1,LENGTH[s])
    assert r.engine=='CYCLES' and sc.cycles.device=='GPU' and sc.cycles.use_denoising
    assert sc.cycles.denoiser=='OPENIMAGEDENOISE' and sc.cycles.denoising_quality=='HIGH'
    assert all(not o.cycles.use_motion_blur for o in sc.objects if o.name.startswith(STATIC))
    fur=[o for o in sc.objects if o.type=='CURVES']
    assert fur and all(not o.hide_render for o in fur)
    assert sc.objects['Body'].cycles.use_motion_blur
    return sc

def prepare(s,spp):
    os.makedirs(BUILD,exist_ok=True)
    os.makedirs(OUT,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ROOT+('/build/shot12.blend' if s==12 else f'/build/b2/shot{s}.blend'))
    sc=bpy.context.scene
    sc.frame_set(1)
    before=motion(sc)
    render_setup(sc,spp=spp)
    light(sc,s)
    sc.frame_set(1)
    ims=sc.render.image_settings
    ims.file_format='OPEN_EXR'; ims.color_depth='16'; ims.exr_codec='ZIP'; ims.color_mode='RGB'
    bpy.ops.wm.save_as_mainfile(filepath=BUILD+f'shot{s}.blend',compress=True)
    sc=open_scene(s)
    after=motion(sc)
    assert before==after,(before,after)
    return dict(shot=s,approved=before,saved=after,blur=sc.render.use_motion_blur,
                shutter=sc.render.motion_blur_shutter,fur=sum(o.type=='CURVES' for o in sc.objects),
                static=[o.name for o in sc.objects if o.name.startswith(STATIC)],
                spp=sc.cycles.samples,fps=sc.render.fps,engine=sc.render.engine,
                devices=[d.name for d in bpy.context.preferences.addons['cycles'].preferences.devices if d.use])

def render(s,frames,mode,spp):
    assert 0<len(frames)<=12
    sc=open_scene(s)
    wb=mode=='wb'
    if wb:
        {8:b1_walk.preview,11:b1_door.preview}.get(s,b1_review.prepare)(sc)
        sc.render.resolution_percentage=100
        sc.render.image_settings.color_depth='8'
        sc.render.image_settings.compression=15
    else:
        assert sc.cycles.samples==spp
    times={}
    for f in frames:
        path=(BUILD+'wb/' if wb else OUT)+f's{s}_{f:04d}'+('.png' if wb else '.exr')
        if os.path.exists(path) and os.path.getsize(path)>1000: continue
        start=time.perf_counter()
        sc.frame_set(f)
        if s==11 and wb: b1_door.spill(sc)
        tmp=path.replace('/s'+str(s)+'_', '/tmp_s'+str(s)+'_')
        sc.render.filepath=tmp
        bpy.ops.render.render(write_still=True)
        os.replace(tmp,path)
        times[f]=round(time.perf_counter()-start,3)
    return dict(shot=s,frames=frames,times=times,blur=sc.render.use_motion_blur,
                shutter=sc.render.motion_blur_shutter,samples=sc.cycles.samples)
