"""Build and verify the two cuts in both formats before replacing any movie."""
import sys, shutil, subprocess
from pathlib import Path
import av
import numpy as np
import c1_encode as enc
from c1_verify import packets, verify

work = Path('build/c2')
archive = Path('output/c1_without_opening')
opening = 192
home = opening + 538
joined = 629 + home


def append_c1(start, body, path):
    """The standalone C1 starts at shot 8 with no dissolve. Copy all of it."""
    with (av.open(start) as a, av.open(body) as b,
          av.open(path, 'w', options={'movie_timescale':'48000'}) as dest):
        intro, rest = a.streams.video[0], b.streams.video[0]
        assert intro.frames == opening and rest.frames == home - opening
        assert intro.codec_context.extradata == rest.codec_context.extradata
        stream = dest.add_stream_from_template(intro)
        stream.time_base = intro.time_base
        for packet in enc.packets(a, intro, stream):
            dest.mux(packet)
        for packet in enc.packets(b, rest, stream, offset=intro.duration):
            dest.mux(packet)


def check(path, full, body):
    verify(path, full, home)
    offset = opening + (629 if full else 0)
    old = packets(body, 0)
    new = packets(path, 0)[offset:]
    delta = new[0][0] - old[0][0]
    assert [(p+delta,d+delta,t,h) for p,d,t,h in old] == new
    print('Verified all 538 C1 pictures in order')
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-vn','-f','f32le','-'])
    at = offset * 2000
    cut = np.frombuffer(raw,'<f4').reshape(-1,2)[at-480:at+480]
    rms = 10*np.log10(np.mean(cut**2))
    print('Shot 12 to 8 RMS %.2f dBFS, maximum sample delta %.6f' %
          (rms, np.max(np.abs(np.diff(cut,axis=0)))), flush=True)
    assert rms > -60
    meter = subprocess.run(['ffmpeg','-hide_banner','-i',path,'-vn','-af','ebur128=peak=true','-f','null','-'],
                           stderr=subprocess.PIPE,check=True).stderr.decode().split('Summary:')[-1]
    assert '-16.7 LUFS' in meter


def main():
    enc.work = work
    enc.grade = Path('renders/c2/graded')
    targets = []
    if '--verify' not in sys.argv:
        assert all((enc.grade/f'f_{f:04}.png').exists() for f in range(630,822))
        enc.make_dissolve()
        enc.encode_audio()
    for mobile in [False,True]:
        prefix, dest, single = map(enc.phone if mobile else lambda p:p, (enc.source,enc.output,enc.solo))
        body = archive/single.name
        assert (archive/dest.name).is_file() and body.is_file()
        for full, name in [(True,dest),(False,single)]:
            path = work/name.name
            if '--verify' not in sys.argv:
                print('Encoding',name,flush=True)
                enc.video(work/'opening.mp4', full, mobile, opening)
                append_c1(work/'opening.mp4',body,work/'complete.mp4')
                if full:
                    enc.assemble(work/'full.mp4',work/'complete.mp4',prefix,home)
                    enc.mux(path,work/'full.mp4',work/'full.mp4',joined)
                else:
                    enc.mux(path,work/'complete.mp4',work/'home.m4a',home)
            check(path, full, body)
            targets.append((path,name))
    for name in (enc.solo,enc.output):
        assert packets(work/name.name,1) == packets(work/enc.phone(name).name,1)
    subprocess.run(['shasum','-a','256','-c','renders/c2/archived.sha256'],check=True)
    for path, name in targets:
        staged = name.with_suffix('.c2.tmp')
        shutil.copyfile(path,staged)
        staged.replace(name)
    print('PASS. Four deliveries verified and installed. Each pair has identical audio.')


if __name__ == '__main__':
    main()
