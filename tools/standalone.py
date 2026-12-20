"""Encode the five-shot film directly from the two grade folders and the C2 mix."""
import subprocess
from pathlib import Path
from c1_encode import convert, options
from c1_verify import verify

if __name__ == '__main__':
    dest = Path('output/Welcome_Home.mp4')
    if dest.exists():
        raise SystemExit(f'Move the existing {dest} before encoding.')
    inputs = []
    for folder, length in [('renders/c2/graded', 192), ('renders/graded', 538)]:
        for n in range(630, 630 + length):
            p = Path(folder) / f'f_{n:04d}.png'
            if not p.is_file():
                raise SystemExit(f'Missing grade {p}')
        inputs.extend(['-framerate', '24', '-start_number', '630', '-i', folder+'/f_%04d.png'])
    filters = ('[0:v]trim=end_frame=192[a];[1:v]trim=end_frame=538[b];'
               '[a][b]concat=n=2:v=1:a=0,'+convert+'[v]')
    staged = Path('build/c2/standalone.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *inputs, '-i', 'build/c2/home.wav',
                    '-filter_complex', filters, '-map', '[v]', '-map', '2:a', '-r', '24',
                    '-c:v', 'libx264', '-preset', 'slow', '-tune', 'grain', '-crf', '13',
                    '-colorspace', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '320k',
                    *options, staged], check=True)
    verify(staged, False, 730)
    staged.replace(dest)
    print(dest)
