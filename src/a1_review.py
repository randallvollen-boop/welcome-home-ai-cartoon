"""A1 static look development and review renders."""
import bpy
import os
import time
import math
import numpy as np
from mathutils import Vector, Matrix
from bl import ROOT, reset, render_setup
import world as W
import chick
import seal
import igloo
from anim import Clip, SealCtl


def rotate(rig, name, pitch=0, roll=0, yaw=0):
    pb = rig.pose.bones[name]
    R = pb.bone.matrix_local.to_3x3()
    q = Matrix.Rotation(math.radians(yaw),3,'Z') @ Matrix.Rotation(math.radians(pitch),3,'X') @ Matrix.Rotation(math.radians(roll),3,'Y')
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (R.transposed() @ q @ R).to_quaternion()


def pose(pup, name):
    rig = pup['rig']
    rig.location = (0,0,0)
    rig.rotation_euler.z = 0
    for pb in rig.pose.bones:
        if not pb.name.startswith('lid'):
            pb.matrix_basis = Matrix.Identity(4)
    for k in pup['body'].data.shape_keys.key_blocks[1:]:
        k.value = 0
    def face(**kw):
        for nm,val in kw.items():
            pup['body'].data.shape_keys.key_blocks[nm].value = val
    if name.endswith('blinkL'):
        face(blink_L=1)
    if name.endswith('happy'):
        face(happy_L=1,happy_R=1,smile=1,cheek_L=.87,cheek_R=.87)
        rotate(rig,'head',-6)
    if name.endswith('curious'):
        face(browUp_L=1, nose=.43)
        rotate(rig,'head',-6,14,-3)
    if name in ('raised','together','stress'):
        rotate(rig,'neck',-35)
        rig.pose.bones['neck'].location = rig.data.bones['neck'].matrix_local.to_3x3().transposed() @ Vector((0,0,.161))
        rotate(rig,'head',13)
    if name=='stress':
        for i,v in enumerate((0,19,-31,6,25,-16)):
            rotate(rig,'spine'+str(i+1),v,0,(-1)**i*15)
        rotate(rig,'flip1_L',0,-37,19)
        rotate(rig,'flip2_L',0,22,-25)
        rotate(rig,'rear_L',36)
        face(mouthOpen=.85,nose=1,cheek_L=1,smile=.6,squint_R=.65)
    bpy.context.view_layer.update()


def environment(sc,env,wide):
    W.MOUNDS[:] = [(-7.3,5,3.6,1.7,.63),(6.8,6,3,1.5,.46),(.9,12,5,1.8,.33)] if wide else [
        (-4.3,4,2.6,1.7,.38),(4.8,5,3,1.5,.46),(.9,10,5,1.8,.28)]
    prints = []
    if wide:
        for i in range(13):
            prints.append((-2.15-.42*i,-.64-.16*i-.015*i*i+(-1)**i*.21,.39))
    W.build_ground(prints,W.snow_mat(False,1.35),N=740 if wide else 540,coll=env,hollow=0.)
    # The bright snow horizon otherwise cuts a hard stripe across both pupils.
    for o in sc.objects:
        if o.name=='Ground':
            o.visible_glossy = False
    W.set_world(sc,(.032,.066,.10),(.005,.011,.030),1.15,.45,clear=1.)
    W.build_sky(env,n=9900)
    if wide:
        W.build_mountains(env,W.mountain_mat(),hmax=34)
        W.build_ice(env,[(-8.5,15,3.2,2.6,1.6,.35,.25,.4,1),(-13.,20,3.6,2.9,3.,-.4,-.5,1.1,2),
                         (-5.4,20,2.,1.6,1.,.2,-.5,.6,7),(11.,17,3.,2.3,1.8,.5,-.3,.2,3)],W.ice_mat())
    else:
        W.build_snowfall(env,580,(-4,1.,0),(4.,7.,2.6),.002,.009,seed=45)
    aurora = W.build_aurora(env,[([(-310,200),(-125,273),(-56,203),(85,360),(300,230)],36 if wide else 12,69,1.),
                                 ([(-310,400),(-124,369),(70,287),(300,418)],67 if wide else 23,94,2.4)])
    for i,o in enumerate(aurora):
        o['amp'] = (.86 if wide else .38)*(1-.24*i)
        o['stime'] = 2.6
    W.add_light(env,'SUN','AuroraKey',(-.5,.85,.62),(0,0,0),.28,(.26,.82,1.),angle=.7)
    W.add_light(env,'SUN','Moon',(-.95,-.15,.55),(0,0,0),.42,(.40,.59,1.),angle=.07)
    W.add_light(env,'AREA','RimG',(-2.6,3.6,4.4),(0,0,.7),295 if not wide else 135,(.26,.92,.92),size=2.4)
    W.add_light(env,'AREA','FillB',(-5.,-6.5,4.6),(0,0,.75),170,(.38,.57,1.),size=3.)
    W.add_light(env,'AREA','Moon softbox',(2.4,-3.1,3.8),(0,0,.45),60 if wide else 135,(.70,.81,1.),size=2.8)
    if wide:
        W.add_light(env,'AREA','Blue bounce',(-3.4,-3.2,3.5),(-.8,-.1,1.24),83,(.59,.73,1.),size=2.7)
    ec = bpy.data.collections.new('Eye reflections')
    for o in sc.objects:
        if 'Cornea' in o.name:
            ec.objects.link(o)
    for i,(loc,e,size) in enumerate([((-1.48,-3.7,2.29),165,.93),((1.2,-3.3,1.2),32,.29)]):
        lamp = W.add_light(env,'AREA','Catch'+str(i),loc,(0,-.9,.52),e,(.93,.98,1.),size=size)
        lamp.light_linking.receiver_collection = ec
    if wide:
        for i,loc in enumerate(((2.1,-1.95,2.03),(-2.6,-2.27,2.47))):
            lamp = W.add_light(env,'AREA','Side glint '+str(i),loc,(0,-.48,1.12),124,(1.,.96,.91),size=.64)
            lamp.light_linking.receiver_collection = ec
    cam = bpy.data.cameras.new('Review')
    co = bpy.data.objects.new('Review',cam)
    env.objects.link(co)
    sc.camera = co
    cam.clip_end = 2500
    return co


def haze(sc,wide):
    W.apply_atmosphere()
    ng = bpy.data.node_groups['ATMOS']
    ng.nodes['START'].outputs[0].default_value = 13. if wide else 5.
    for tree in (ng,sc.world.node_tree):
        def val(name,v):
            tree.nodes[name].outputs[0].default_value = v
        val('SIGMA',.0045 if wide else .014)
        val('HAZE_LOW',(.024,.056,.124,1))
        val('HAZE_HIGH',(.006,.017,.053,1))
        if wide:
            val('GLOW',1.44)
    sc.world.node_tree.nodes['CLOUDS'].outputs[0].default_value = .09


def pair(name,pip,pup,cam):
    together = name=='together'
    rig = pip['rig']
    rig.location = (-.857,.042,-.012) if together else (-1.945,-.59,-.012)
    rig.rotation_euler.z = math.radians(59 if together else 57)
    rotate(rig,'head',16 if together else 4,-4,-3 if together else 1)
    for sn,s in chick.SIDES:
        for part,value in [('U',44),('D',-38)]:
            rig.pose.bones[f'lid{part}_{sn}'].rotation_euler.x = math.radians(value)
            pip[f'lid{part}_{sn}'].data.shape_keys.key_blocks['arch'].value = .51 if part=='U' else -.52
        rotate(rig,'eye_'+sn,5 if together else 0,0,3)
        rotate(rig,'flip1_'+sn,-7,-s*(14 if together and s==1 else 6))
    if together:
        pose(pup,name)
        pup['rig'].location = (.925,.22,0)
        pup['rig'].rotation_euler.z = math.radians(-67)
        rotate(pup['rig'],'head',13,4,10)
        for sn,s in chick.SIDES:
            rotate(pup['rig'],'eye_'+sn,-5,0,-3)
        frame(cam,(.22,-6.77,1.48),(.316,0,1.025),40,(0,-.42,1.16),1.28)
    else:
        frame(cam,(-.65,-11.65,1.06),(.32,1.54,2.03),32,(.6,0.,1.35),4.)


def frame(cam,pos,tgt,lens,focus,stop):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (Vector(focus)-Vector(pos)).length
    cam.data.dof.aperture_fstop = stop


def view(name,pup,cam):
    pose(pup,name)
    if 'face' in name:
        frame(cam,(0,-3.84,.515),(0,-.98,.464),43,(0,-1.116,.446),1.85)
    else:
        angle = {'34':44,'side':90,'back':180,'stress':61,'raised':74}.get(name.split('_')[-1],0)
        pup['rig'].rotation_euler.z = math.radians(-angle)
        z = .676 if name in ('raised','stress') else .426
        frame(cam,(0,-5.20, .834),(0,-.06,z),51,(0,-.5,.44),5.6)


def save_asset(name):
    prefs = bpy.context.preferences.filepaths
    old = prefs.save_version
    try:
        prefs.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/build/'+name+'.blend',copy=True,compress=True)
    finally:
        prefs.save_version = old


def check_rig(pup):
    """Evaluate independent static poses and measure the deformed surfaces."""
    dims = {}
    for nm in ('flat','raised','stress','blinkL'):
        pose(pup,nm)
        dg = bpy.context.evaluated_depsgraph_get()
        def mesh(name):
            obj = pup[name].evaluated_get(dg)
            co = np.empty((len(obj.data.vertices),3),np.float32)
            obj.data.vertices.foreach_get('co',co.ravel())
            assert np.isfinite(co).all()
            return co @ np.array(obj.matrix_world.to_3x3()).T + np.array(obj.matrix_world.translation)
        surface = mesh('body')
        if nm in ('flat','raised'):
            hair = pup['fur'].evaluated_get(dg).data.attributes['position']
            pts = np.empty((len(hair.data),3),np.float32)
            hair.data.foreach_get('vector',pts.ravel())
            cap = pts[pts[:,1]<-.48,2]
            dims[nm+'_crown'] = round(float(np.percentile(cap,99.95)),3)
            dims[nm+'_skin'] = round(float(surface[:,2].max()),3)
        if nm=='flat':
            dims['length'] = round(float(mesh('rear_L')[:,1].max()-mesh('Nose')[:,1].min()),3)
            for key in ('body','flip_L','flip_R'):
                w = np.array([sum(g.weight for g in v.groups) for v in pup[key].data.vertices])
                assert np.max(np.abs(1-w))<.005
        if nm=='stress':
            for key in ('flip_L','flip_R','rear_L','rear_R','Lip','Nose'):
                mesh(key)
        if nm=='blinkL':
            bones = pup['rig'].evaluated_get(dg).pose.bones
            for sn in 'LR':
                angles = [bones['lid'+part+'_'+sn].rotation_euler.x for part in 'UD']
                dims['lid_gap_deg_'+sn] = round(math.degrees(angles[0]-angles[1]),2)
    pose(pup,'flat')
    return dims


def run(names,final=False):
    reset()
    sc = bpy.context.scene
    render_setup(sc,1920,804,32 if final else 16,100 if final else 50)
    sc.render.use_motion_blur = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    out = ROOT+'/renders/a1/'+('' if final else 'checks/')
    os.makedirs(out,exist_ok=True)
    os.makedirs(ROOT+'/build',exist_ok=True)
    wide = names[0] in ('igloo_wide','together')
    if any((n in ('igloo_wide','together')) != wide for n in names):
        raise ValueError('Submit the set and the seal portraits in separate batches')
    stats = {}
    pip = chick.build() if wide else None
    if pip:
        stats['chick_hairs'] = sum(len(o.data.curves) for o in pip['coll'].objects if o.type=='CURVES')
    pup = seal.build() if names!=['igloo_wide'] else None
    if pup:
        stats['counts'] = {k:len(o.data.curves) for k,o in pup.items() if isinstance(o,bpy.types.Object) and o.type=='CURVES'}
        ctl = SealCtl.from_build(Clip(1),pup)
        ctl.set(blinkL=1)
        assert ctl.blinkL[0]==1 and ctl.blinkR[0]==0
        if not wide:
            save_asset('seal')
        stats['dimensions'] = check_rig(pup)
    env = bpy.data.collections.new('ENV')
    sc.collection.children.link(env)
    if wide:
        home = igloo.build_igloo(env)
    cam = environment(sc,env,wide)
    haze(sc,wide)
    for name in names:
        if wide:
            if pup:
                pup['coll'].hide_render = name=='igloo_wide'
                pup['coll'].hide_viewport = name=='igloo_wide'
            home.location = (2.75,7.37,0) if name=='together' else (3.45,4.23,0)
            home.rotation_euler.z = math.radians(-26 if name=='together' else -42)
            pair(name,pip,pup,cam)
            bpy.context.view_layer.update()
            glowpos = home.matrix_world @ Vector((0,-4.75,1.12))
            for nt in (sc.world.node_tree,bpy.data.node_groups['ATMOS']):
                for j,v in enumerate(glowpos):
                    nt.nodes['GLOWPOS'].inputs[j].default_value = v
        else:
            view(name,pup,cam)
        bpy.context.view_layer.update()
        assert not bpy.data.actions, 'Static review scenes must have no actions'
        sc.render.filepath = out+name+'.png'
        if wide and name==names[-1]:
            save_asset('igloo_test')
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        stats[name] = round(time.perf_counter()-start,2)
    return stats
