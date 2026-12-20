"""Adapt a fresh local Keep Warm checkout. No upstream source is bundled here."""
from pathlib import Path
import hashlib
import subprocess

# Zero-context patches need a known layout. These are the unedited source digests.
EXPECTED = {
    'src/anim.py': '8d4454c6ec86016e774c3ec60f560afbfb3aaef61c3837c6a3a2770a8130b253',
    'src/film.py': '5be6f45049910ddf9a57f2178a4917912cd3a01fe6e77702f551371251a1d858',
    'src/chick.py': 'f15aa2dfb875cea0d3f15e84e453d3fe44d43c164c62fdcb804e3c5a4f0736cc',
    'audio/score.py': '424111c721842ee30bb3d24497940a7ce5cd00904ddc9dc36f2ae04d36ff05e3',
    'src/comp.py': '19f2a06f6e12cdb1b9dbe598f05fb950bf353a8594aee3d4e12e16b0f909b46c',
    'src/final.py': 'd02167aceb3de27efce4eead8a481886c192ad6dccc1c75f0968a2d1c014f24e',
    'src/flicker.py': '7b9ac3fefcd3b7c956ee0b3ac381c1102456e503b5dcdd13aa10272debfa3e2c',
    'src/qc.py': 'a7e3daed3798f2ce83d7d21552cab88f7570ccd1574b5146c652bf2695c750a2',
}


def adapt(name, text):
    """Expose existing local code as helpers after the additive patches."""
    rows = text.splitlines(True)
    if name == 'src/chick.py':
        # The four new tint lines precede the socket construction in build().
        rows[146] = 'def eye_mat(IRIS=IRIS, PUPIL=PUPIL, tint=None, sclera=None):\n'
        block = rows[518:635]
        block[104] = block[104].replace('5200', 'lid_count')
        block[113] = block[113].replace(', 0.76,', ' * fuzz_scale, 0.76,')
        assert 'lid_count' in block[104] and 'fuzz_scale' in block[113]
        rows[518:635] = ['    build_eyes(obs, coll, M, ng, dens)\n']
        rows[348:348] = ['\ndef build_eyes(obs, coll, M, ng, dens, eye_c=eye_c, ER=ER, '
                         'EYAW=EYAW, IRIS=IRIS, lid_count=5200, fuzz_scale=1.):\n', *block, '\n\n']
    elif name == 'src/film.py':
        # Reuse setup, terrain and gait directly from the downloaded shot 1.
        rows[431:431] = ['def snow_layout():\n', *rows[432:441],
                         '    return H1, fwd, side, start, prints\n\n',
                         'def opening_ice(c):\n', *rows[442:445],
                         '\ndef start_walk(k, ck, start, H1):\n', *rows[447:450],
                         '    return g0, wk\n\n']
    elif name == 'audio/score.py':
        # Preserve main() and reuse its exact bus gains, sends, hall and EQ.
        rows.extend(['\n\ndef orchestra_mix():\n', *rows[479:485], '    return music\n'])
    elif name == 'src/final.py':
        # Patches above job() added 35 lines, seven above stabilise().
        rows[48] = rows[48].replace('):', ', motion_scale=22., preset=cv2.DISOPTICAL_FLOW_PRESET_FAST):')
        rows[51] = rows[51].replace('cv2.DISOPTICAL_FLOW_PRESET_FAST', 'preset')
        rows[58] = rows[58].replace('/ 22.0', '/ motion_scale')
        rows[125] = '    x = temporal(prv, cur, nx, shot, f)\n'
        rows[126] = '''    y = C.grade(x, shot, gain(shot, f))
    y = C.grain(C.soften_glints(y) if shot >= 7 else y, idx)
    if shot in HOME:
        white = y.min(axis=2)
        high = white > .996
        y[high] *= ((.996 + .003*np.tanh((white[high]-.996)/.003))/white[high])[:, None]
    if shot == 7:
        y *= ss(1, 11, f)
'''
        rows[127] = ('    tmp = out + ".tmp.png"\n' +
                     rows[127].replace('    cv2.imwrite(out,', '    if not cv2.imwrite(tmp,').rstrip() +
                     ': raise OSError(out)\n    os.replace(tmp, out)\n')
    elif name == 'src/qc.py':
        rows[1] += 'import os\n'
        rows[6] = rows[6].replace('renders/graded', '{os.environ.get("GRADE_DIR", "renders/graded")}')
        rows[13] = '''    shots = list(map(int, sys.argv[1:])) or list(range(1, 7))
    ids = [F.START[s]+k+1 for s in shots for k in range(F.LEN[s])]
''' + rows[13].replace('range(1, F.TOTAL + 1)', 'ids')
        rows[15] = '    cuts = {ids.index(F.START[s]+1)+1 for s in shots}\n'
        for i, expr in [(18, 'hot.argmax()'), (19, 'clip.argmax()'), (20, 'i'), (25, 'i')]:
            rows[i] = rows[i].replace(expr + ' + 1', 'ids[' + expr + ']')
    elif name == 'src/flicker.py':
        rows[4] = '''checks = {7:[14,41,64,85,102,116], 8:[14,49,87], 9:[10,32,83],
          10:[15,55,94], 11:[32,59,135,140,179,192], 12:[5,54,98,122,150,175]}
windows = [(int(s), f-2) for s in sys.argv[2:] for f in checks[int(s)]]
''' + rows[4].replace(' in ', ' in windows or ')
        rows[6] = rows[6].replace('F.stabilise(', 'F.temporal(').replace('L[i+1])', 'L[i+1],shot,a+i)')
        rows[15] = rows[15].replace("shot,'motion", "shot,'frame',a+2,'motion")
    output = ''.join(rows)
    compile(output, name, 'exec')
    return output


if __name__ == '__main__':
    for name, digest in EXPECTED.items():
        if hashlib.sha256(Path(name).read_text().encode()).hexdigest() != digest:
            raise SystemExit(f'Incompatible Keep Warm file {name}. No patch applied. See BUILD_NOTES.md.')
    for patch in sorted(Path(__file__).parent.joinpath('patches').glob('*.patch')):
        subprocess.run(['patch', '-f', '-p1', '-i', str(patch.resolve())], check=True)
    for name in EXPECTED:
        file = Path(name)
        file.write_text(adapt(name, file.read_text()))
