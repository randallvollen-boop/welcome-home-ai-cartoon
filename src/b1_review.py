"""Workbench playblast. Colour the existing surfaces for solid mode only,
after saving the untouched production meshes and materials."""
import bpy
import os
import numpy as np
from bl import ROOT
from audit_contact import coords, audit


def paint(o, rgb):
    me = o.data
    a = me.color_attributes.new(name="Blocking",type='FLOAT_COLOR',domain='POINT')
    rgba = np.ones((len(me.vertices),4),np.float32)
    rgba[:,:3] = rgb
    a.data.foreach_set('color',rgba.ravel())
    me.color_attributes.active_color = a
    me.color_attributes.render_color_index = me.color_attributes.active_color_index


def prepare(sc):
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_percentage = 50
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.use_motion_blur = False
    sc.display.render_aa = '16'
    sh = sc.display.shading
    sh.light = 'STUDIO'
    sh.studio_light = 'paint.sl'
    sh.color_type = 'VERTEX'
    sh.show_specular_highlight = False
    sh.show_cavity = True
    sh.cavity_type = 'WORLD'
    sc.display.matcap_ssao_distance = .20
    sh.curvature_ridge_factor = .35
    sh.curvature_valley_factor = .65
    sc.world.color = (.012,.03,.079)
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0
    for o in sc.objects:
        n = o.name
        if o.type=='CURVES' or 'Eye_' in n:
            o.hide_render = True
        if o.type != 'MESH' or o.hide_render:
            continue
        if n in ('Body','SealBody') or n.startswith(('Flip_', 'Seal.flip','Seal.rear')):
            o.data.color_attributes.active_color = o.data.color_attributes['col']
            continue
        v = coords(o.data)
        x,y,z = v.T
        col = (.08,.14,.245)
        if 'Cornea_' in n:
            seal = n.startswith('Seal.')
            x,y,z = (v/(.145 if seal else .19)).T
            r = np.hypot(x,z)
            iris = .886 if seal else .775
            col = np.tile([.14,.165,.21] if seal else [.94,.97,1.],(len(v),1))
            col[(r<iris)&(y<0)] = [.012,.018,.037]
            ring = (r<iris-.06)&(r>(.62 if seal else .455))&(y<0)
            col[ring] = np.clip(.62-z[ring,None],.1,1.5)*([.065,.146,.245] if seal else [.48,.159,.029])
            col[((x+.23)**2+(z-.31)**2<.022)&(y<0)] = [2.,2.,2.]
            col[((x-.14)**2+(z-.19)**2<.004)&(y<0)] = [.84,.95,1.]
        elif 'Lid' in n:
            edge = np.empty(len(x),np.float32)
            o.data.attributes['edge'].data.foreach_get('value',edge)
            col = np.where(edge[:,None]>.72,[.024,.019,.033],[.82,.79,.75] if n.startswith('Seal') else [.74,.77,.84])
        elif 'EyeRing' in n:
            col = (.15,.12,.14)
        elif n.startswith('Foot_'):
            col = (.062,.054,.073)
        elif n.startswith('Beak'):
            col = (.92,.31,.047) if n=='BeakU' else (.66,.137,.025)
        elif n.startswith(('Tongue','Throat')):
            col = (.38,.042,.049)
        elif 'Whiskers' in n:
            col = (.62,.61,.58)
        elif n.startswith(('Seal.', 'Claw','SealClaw')):
            col = (.026,.014,.027) if 'Pores' not in n else (.31,.16,.095)
        elif n.startswith(('Ground','Passage','Dome','Wind drifts')):
            local = v if n!='Ground' else (v-np.array(bpy.data.objects['Igloo'].location)) @ np.array(bpy.data.objects['Igloo'].matrix_world.to_3x3())
            u,w,h = local.T
            lamp = np.exp(-((u/1.58)**2+((w+4.38)/1.98)**2+((h-.81)/2.1)**2))
            if n.startswith('Dome'):
                lamp = np.maximum(lamp,np.clip((w+2.8)*.6,0,1))
            if n.startswith('Passage'):
                lamp *= np.clip(2.3-np.abs(u),.1,1)*np.clip(2.65-h,.1,1)
            if 'seam' in n:
                lamp = .46+.54*lamp
            snow = [.225,.365,.594] if n=='Ground' else [.16,.28,.51]
            col = (1-lamp[:,None])*snow+lamp[:,None]*[1.9,.62,.12]
        elif n.startswith('Door'):
            col = (.37,.108,.037) if 'cedar' in n else ((.52,.68,.92) if 'dusting' in n else (.043,.038,.055))
        elif 'Aurora' in n:
            t = np.clip((z-10)/52,0,1)
            col = np.array([.012,.03,.079]) + ((1-t)**3*(.63+.29*np.sin(.18*x)))[:,None]*[.015,.42,.29]
        elif 'Stars' in n:
            col = (.74,.88,1.)
        paint(o,col)


def run(shot, frames=None):
    import film
    path = ROOT+'/renders/b1/'
    os.makedirs(path+'checks',exist_ok=True)
    if frames:
        c = getattr(film,'shot'+str(shot))()
        film.finish(c)
    else:
        bpy.ops.wm.open_mainfile(filepath=ROOT+f'/build/shot{shot}.blend')
    sc = bpy.context.scene
    assert sc.render.resolution_x == 1920 and sc.render.resolution_y == 804
    assert sc.render.fps == 24 and sc.frame_end == film.LEN[shot]
    assert all(pt.interpolation == 'CONSTANT' for act in bpy.data.actions
               for layer in act.layers for strip in layer.strips for bag in strip.channelbags
               for fc in bag.fcurves for pt in fc.keyframe_points)
    for obj in (sc.camera,sc.camera.data):
        for fc in film.channelbag(obj).fcurves:
            values = [pt.co.y for pt in fc.keyframe_points]
            assert max(values) == min(values)
    stats = audit(path+f's{shot}_audit.csv')
    prepare(sc)
    if not frames:
        rig = bpy.data.objects['ChickRig']
        keys = film.channelbag(rig).fcurves[0].keyframe_points
        frames = [int(p.co.x) for p in keys]
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = path+f'checks/s{shot}_{f:03}.png'
        bpy.ops.render.render(write_still=True)
    return dict(frames=frames,stats=stats)
