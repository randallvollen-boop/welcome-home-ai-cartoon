"""Encode native 24 fps previews, then verify picture, timestamps and shot order."""
from pathlib import Path
from subprocess import run, check_output
import sys,json

LENGTH={8:110,9:96,10:132,11:200}
BASE=Path('build/b2')
OUT=Path('renders/b2')
FF=['ffmpeg','-nostdin','-v','error','-y']

def check(movie,n):
    info=json.loads(check_output(['ffprobe','-v','error','-show_streams','-show_frames',
        '-show_entries','stream=width,height,codec_type,avg_frame_rate,duration,pix_fmt:frame=pts_time',
        '-of','json',movie]))
    stream,=info['streams']
    assert stream['codec_type']=='video' and stream['pix_fmt']=='yuv420p'
    assert (stream['width'],stream['height'],stream['avg_frame_rate'])==(960,402,'24/1')
    assert len(info['frames'])==n
    assert all(abs(float(f['pts_time'])-i/24)<.00001 for i,f in enumerate(info['frames']))
    assert abs(float(stream['duration'])-n/24)<.00001
    print(movie,n,'frames at 24 fps',stream['duration'],'seconds',flush=True)

def encode(s,mode):
    n=LENGTH[s]
    stills=BASE/mode
    series=sorted(stills.glob(f's{s}_*.png'))
    assert len(series)==n
    for frame,p in enumerate(series,1):
        assert p.name==f's{s}_{frame:03}.png'
        with p.open('rb') as file:
            hdr=file.read(24)
        assert hdr[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(hdr[16:20],'big')==960 and int.from_bytes(hdr[20:24],'big')==402
    movie=OUT/f's{s}_polish_{mode}.mp4'
    run(FF+['-framerate','24','-start_number','1','-i',stills/f's{s}_%03d.png','-an',
            '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-c:v','libx264','-preset','slow','-crf','14','-movflags','+faststart',movie],check=True)
    check(movie,n)

def pictures(movie):
    data=check_output(FF+['-i',movie,'-f','framehash','-']).decode()
    return [row.split(',')[-1].strip() for row in data.splitlines() if not row.startswith('#')]

def join():
    movies=[OUT/f's{s}_polish_cycles.mp4' for s in LENGTH]
    lst=BASE/'concat.txt'
    lst.write_text(''.join(f"file '{m.resolve()}'\n" for m in movies))
    full=OUT/'full_polish_cycles.mp4'
    run(FF+['-f','concat','-safe','0','-i',lst,'-c','copy','-movflags','+faststart',full],check=True)
    check(full,sum(LENGTH.values()))
    assert pictures(full)==[v for p in movies for v in pictures(p)]
    print('Decoded pictures match the four Cycles shots in order.')

if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg=='join':
            join()
        else:
            for mode in ('wb','cycles'):
                encode(int(arg),mode)
