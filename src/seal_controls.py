"""A1 seal animation channels."""
import numpy as np
from anim import ChickCtl, bake


class SealCtl(ChickCtl):
    """Seal rig channels in degrees and scene units, with ChickCtl's set/add/aim API.

    blinkL, happyR, browUpL, etc. are offsets from the shared value. The seal
    asset drives both lid rims and all secondary muzzle meshes from body keys.
    Spine indices run from chest (1) to hips (6). Raise the head with
    neckPitch=-35, neckLift=.161, hpitch=13.
    """
    FACE = ('blink', 'happy', 'browUp', 'browSad', 'squint', 'cheek')
    BONES = ('head', 'neck', 'jaw') + tuple('spine'+str(i) for i in range(1, 7)) + tuple(
        part+'_'+s for s in 'LR' for part in ('eye', 'socket', 'flip1', 'flip2', 'rear'))

    def __init__(self, clip, rig, body, furs, lids=None):
        self.k, self.rig, self.body, self.furs, self.lids = clip, rig, body, furs, lids
        self.rest = {b: np.array(rig.data.bones[b].matrix_local.to_3x3()) for b in self.BONES}
        names = ['rootx', 'rooty', 'rootz', 'heading', 'neckPitch', 'neckRoll', 'neckYaw', 'neckLift',
                 'hpitch', 'hroll', 'hyaw', 'jaw', 'smile', 'nose', 'mouthOpen',
                 'windx', 'windy', 'windz', 'flutter', 'furpuff']
        for i in range(1, 7):
            names.extend(f'spine{i}{ch}' for ch in ('Pitch', 'Yaw', 'Roll', 'Lift', 'Sway'))
        for stem in self.FACE + ('eyaw', 'epitch', 'lroll', 'abd', 'fwd', 'curl', 'tw', 'rearLift', 'rearFan'):
            names.extend([stem, stem+'L', stem+'R'])
        self.ch = {name: clip.const(0) for name in names}

    @classmethod
    def from_build(cls, clip, obs):
        furs = [o for o in obs['coll'].objects if o.type == 'CURVES' and o.modifiers.get('FurDeform')]
        return cls(clip, obs['rig'], obs['body'], furs,
                   {p+s: obs[f'lid{p}_{s}'] for p in 'UD' for s in 'LR'})

    def bake_all(self):
        c, f = self.ch, self.k.bf
        z = self.k.const(0)
        xyz = lambda x, y, z: np.stack([x, y, z], -1)
        self.rig.rotation_mode = 'XYZ'
        bake(self.rig, 'location', f, xyz(c['rootx'], c['rooty'], c['rootz']))
        bake(self.rig, 'rotation_euler', f, xyz(z, z, np.radians(c['heading'])))
        for i in range(1, 7):
            bn = 'spine'+str(i)
            self.rot(bn, c[bn+'Pitch'], c[bn+'Roll'], c[bn+'Yaw'])
            self.loc(bn, xyz(c[bn+'Sway'], z, c[bn+'Lift']))
        self.rot('neck', c['neckPitch'], c['neckRoll'], c['neckYaw'])
        self.loc('neck', xyz(z, z, c['neckLift']))
        self.rot('head', c['hpitch'], c['hroll'], c['hyaw'])
        self.rot('jaw', c['jaw'])
        keys = {n:c[n] for n in ('nose', 'smile', 'mouthOpen')}
        for s, sg in [('L',1), ('R',-1)]:
            def side(stem):
                return c[stem]+c[stem+s]
            for stem in self.FACE:
                keys[stem+'_'+s] = np.clip(side(stem), 0, 1)
            self.rot('eye_'+s, -side('epitch'), 0, side('eyaw'))
            self.rot('socket_'+s, 0, sg*side('lroll'), 0)
            self.rot('flip1_'+s, -side('tw'), -sg*side('abd'), -sg*side('fwd'))
            self.rot('flip2_'+s, 0, sg*side('curl'), 0)
            self.rot('rear_'+s, side('rearLift'), 0, -sg*side('rearFan'))
        for name, values in keys.items():
            bake(self.body.data.shape_keys, f'key_blocks["{name}"].value', f, values)
        h = np.radians(c['heading'])
        params = {'WindX': c['windx']*np.cos(h)+c['windy']*np.sin(h),
                  'WindY': c['windy']*np.cos(h)-c['windx']*np.sin(h),
                  'WindZ': c['windz'], 'Puff': c['furpuff'], 'Time': self.k.t, 'Flutter': c['flutter']}
        for fo in self.furs:
            md = fo.modifiers.get('FurDeform')
            if not md or 'Lid' in fo.name:
                continue
            for it in md.node_group.interface.items_tree:
                if it.name in params:
                    bake(fo, f'modifiers["FurDeform"]["{it.identifier}"]', f, params[it.name])
