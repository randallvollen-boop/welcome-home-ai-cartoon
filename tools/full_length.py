"""M2 • run locally with .venv/bin/python -B tools/full_length.py [--cards]."""
import ast
import ctypes as ct
from functools import lru_cache
import hashlib
import heapq
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
WORK = Path('renders/full')
WORK.mkdir(exist_ok=True)
os.environ['TMPDIR'] = str(WORK.resolve())
import av
import cv2
import numpy as np
import soundfile as sf

cv2.setNumThreads(2)
M1 = Path('tools/makingof.py')
FLAG = Path('renders/c2/completion.md')
FILM = Path('output/Keep_Warm_Go_On_Welcome_Home.mp4')
MASTER = Path('output/Full_Length.mp4')
PHONE = Path('output/Full_Length_phone.mp4')
W, H, FPS, SR, SPF = 1920, 804, 24, 48000, 2000
TITLE, CREDIT, TEAM = 5*FPS, 5*FPS, 8*FPS
FF = ['ffmpeg','-hide_banner','-nostdin','-v','error','-y']


def artwork():
    """Load only the typography and card code. M1's module writes on import."""
    tree = ast.parse(M1.read_text())
    first = next(i for i,s in enumerate(tree.body) if getattr(s,'name',None)=='framework')
    last = next(i for i,s in enumerate(tree.body) if getattr(s,'name',None)=='team')
    constants = [s for s in tree.body[:first] if isinstance(s,ast.Assign)
                 and ast.unparse(s.targets[0]) in ('(W, H, PIC)','TOP','(NAVY, AMBER, WHITE)','BOXES')]
    tree.body = constants + tree.body[first:last+1]
    env = dict(ct=ct, cv2=cv2, lru_cache=lru_cache, np=np)
    exec(compile(tree,str(M1),'exec'),env)
    return SimpleNamespace(**env)


def cards():
    art = artwork()
    assert (art.W,art.PIC,art.NAVY,art.AMBER)==(W,H,(44,26,11),(71,179,255))
    frames, metrics = [], []
    def crop(frame,top):
        boxes = [(txt,x,y-top,r,b-top) for txt,x,y,r,b in art.BOXES]
        margin = (min(x for _,x,y,r,b in boxes),min(y for _,x,y,r,b in boxes),
                  min(W-r for _,x,y,r,b in boxes),min(H-b for _,x,y,r,b in boxes))
        assert min(margin)>=0, (margin,boxes)
        frames.append(frame[top:top+H].copy())
        metrics.append(margin)
        art.BOXES.clear()
    title = art.canvas()
    art.write(title,'Keep Warm',132,750,art.TOP+342)
    art.write(title,'Go On · Welcome Home',58,680,art.TOP+489,art.AMBER)
    crop(title,art.TOP)
    credit = art.canvas()
    art.write(credit,'Based on Keep Warm by awesomeguy2323',72,750,art.TOP+293)
    art.write(credit,'github.com/awesomeguy2323/keep-warm',48,680,art.TOP+402,art.AMBER)
    art.write(credit,'Original film and Blender toolkit. Go On and Welcome Home are new.',
              40,505,art.TOP+517)
    crop(credit,art.TOP)
    original = art.team()
    assert len(art.BOXES)==14
    y0 = min(y for _,x,y,r,b in art.BOXES)
    y1 = max(b for _,x,y,r,b in art.BOXES)
    print('Original team ink',y0,y1,'height',y1-y0,flush=True)
    if y1-y0<=H:
        top = (y0+y1-H)//2
        crop(original,top)
        assert np.array_equal(frames[-1],original[top:top+H])
    else:
        # Move just the two outer lines inward. Keep all letterforms and columns.
        def fitted(img,text,size,weight,y,*args,**kwargs):
            y = {163:211,916:869}.get(y,y)
            art.write(img,text,size,weight,y,*args,**kwargs)
        art.BOXES.clear()
        art.team.__globals__['write'] = fitted
        crop(art.team(),art.TOP)
    print('Margins (L,T,R,B)',metrics,flush=True)
    return frames,metrics,(y0,y1)


def sheet(path,frames):
    assert cv2.imwrite(str(path),np.vstack(frames),[cv2.IMWRITE_JPEG_QUALITY,98])
    assert cv2.imread(str(path)).shape==(3*H,W,3)


def ready():
    return (FLAG.is_file() and FLAG.stat().st_size>0 and FILM.is_file()
            and FILM.stat().st_mtime_ns>FLAG.stat().st_mtime_ns)


def ramp(t):
    t = np.clip(t,0,1)
    return t*t*(3-2*t)


def render_cards(stills,first,mobile):
    """Confine both sides of the opening transition to the title's 120 frames."""
    title,credit,team = stills
    black = np.zeros_like(title)
    def blend(a,b,p):
        k = ramp(p)
        return cv2.addWeighted(a,1-k,b,k,0)
    def intro():
        for i in range(TITLE):
            if i<18:
                yield blend(black,title,i/18)
            elif i>=TITLE-16:
                yield blend(title,first,(i-TITLE+17)/17)
            else:
                yield title
    def outro():
        for _ in range(CREDIT):
            yield credit
        for i in range(TEAM):
            left = TEAM-i-1
            yield team if left>=24 else blend(black,team,left/24)
    settings = ['-preset','slow','-crf','20'] if mobile else ['-preset','veryslow','-tune','grain','-crf','13']
    paths = []
    for part,frames in [('title',intro()),('closing',outro())]:
        dest = WORK/(part+('_phone' if mobile else '')+'.mp4')
        cmd = FF+['-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','bgr24','-r',str(FPS),'-i','-',
                  '-filter_threads','2','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p',
                  '-c:v','libx264','-colorspace','bt709','-color_range','tv','-threads','4',*settings,
                  '-movie_timescale',str(SR),dest]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for frame in frames:
                proc.stdin.write(frame)
        assert proc.returncode==0
        paths.append(dest)
    return paths


def pcm(path):
    data = sp.check_output(FF+['-xerror','-i',path,'-vn','-f','f32le','-'])
    return np.frombuffer(data,'<f4').reshape(-1,2)


def db(x):
    return 10*np.log10(max(np.mean(x.astype(float)**2),1e-16))


def aac(path,data):
    sp.run(FF+['-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','aac','-b:a','320k',
               '-aac_pns','0','-movie_timescale',str(SR),path],input=data.astype('<f4').tobytes(),check=True)


def sound_cards():
    wind,hz = sf.read('audio/sampler/28_night_wind_a.wav')
    assert hz==SR and wind.shape[1]==2
    # Align the title's AAC blocks with the film's original priming block.
    # The extra leading samples disappear via the MP4 audio edit list.
    n = TITLE*SPF
    extra = -n%1024
    wind = wind[:n].copy()
    t = np.arange(n)/SR
    wind *= (ramp(t/1.1)*(.29+.56*ramp(t/5)))[:,None]
    wind[-1024:] *= ramp(np.arange(1023,-1,-1)/1024)[:,None]
    aac(WORK/'wind.m4a',np.pad(wind,((extra,0),(0,0))))
    aac(WORK/'silence.m4a',np.zeros(((CREDIT+TEAM)*SPF,2)))


def remux(dest,clips,source,n):
    """Copy coded pictures and AAC, offsetting both tracks by precisely 5 seconds."""
    from contextlib import ExitStack
    raw = WORK/'assembled.mp4'
    with ExitStack() as stack:
        def reader(path):
            return stack.enter_context(av.open(path))
        pictures = [reader(p) for p in (clips[0],source,clips[1])]
        sounds = [reader(p) for p in (WORK/'wind.m4a',source,WORK/'silence.m4a')]
        out = stack.enter_context(av.open(raw,'w',options={'movie_timescale':str(SR)}))
        v = pictures[1].streams.video[0]
        a = sounds[1].streams.audio[0]
        assert v.frames==n and v.average_rate==FPS and a.time_base*SR==1
        vo,ao = out.add_stream_from_template(v),out.add_stream_from_template(a)
        vo.time_base,ao.time_base = v.time_base,a.time_base
        def video():
            base = 0
            for file,count in zip(pictures,(TITLE,n,CREDIT+TEAM)):
                s = file.streams.video[0]
                assert s.time_base==v.time_base and s.frames==count
                assert s.codec_context.extradata==v.codec_context.extradata,'H.264 SPS/PPS mismatch'
                assert s.duration*s.time_base*FPS==count
                for p in file.demux(s):
                    if p.size:
                        p.pts += base
                        p.dts += base
                        p.stream = vo
                        yield p
                base += s.duration
        def audio():
            start = TITLE*SPF
            end = (TITLE+n+CREDIT+TEAM)*SPF
            extra = -start%1024
            pos = -1024-extra
            for index,file in enumerate(sounds):
                s = file.streams.audio[0]
                assert s.time_base==a.time_base and s.codec_context.extradata==a.codec_context.extradata
                offset = [-extra,start,pos][index]
                for p in file.demux(s):
                    if not p.size or (index==2 and p.pts<0):
                        continue
                    pts = p.pts+offset
                    if pts>=end or (index==0 and pts>=start-1024):
                        break
                    assert pts==pos,(index,pts,pos)
                    # Interior packets are full blocks. Only the very last one
                    # has a partial duration in the new MP4 sample table.
                    p.pts = p.dts = pts
                    p.duration = min(1024,end-pts)
                    pos += p.duration
                    p.stream = ao
                    yield p
            assert pos==end
        for p in heapq.merge(video(),audio(),key=lambda p:p.dts*p.time_base):
            out.mux(p)
    # libavformat may pad the final AAC block. Constrain its duration at
    # the sample-table level, preserving both elementary streams.
    end = (TITLE+n+CREDIT+TEAM)*SPF
    sp.run(FF+['-i',raw,'-map','0','-c','copy','-bsf:a',rf'setts=duration=min(DURATION\,{end}-PTS)',
               '-movie_timescale',str(SR),'-movflags','+faststart',dest],check=True)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def packets(path,index):
    with av.open(path) as file:
        return [(p.pts,p.dts,p.duration,hashlib.sha256(p).digest())
                for p in file.demux(file.streams[index]) if p.size]


def meter(x):
    r = sp.run(['ffmpeg','-nostdin','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2',
                '-i','-','-af','ebur128=peak=true','-f','null','-'],
               input=x.astype('<f4').tobytes(),stderr=sp.PIPE,check=True)
    summary = r.stderr.decode().split('Summary:')[-1]
    return tuple(float(re.search(k+r':\s+([-.0-9]+)',summary)[1]) for k in ('I','Peak'))


def verify(path,source,n,stills,reference):
    total = TITLE+n+CREDIT+TEAM
    starts = [TITLE,TITLE+n,TITLE+n+CREDIT]
    samples = [TITLE//2,TITLE+n+CREDIT//2,TITLE+n+CREDIT+TEAM//2]
    decoded = []
    with av.open(path) as file:
        v,a = file.streams.video[0], file.streams.audio[0]
        assert (v.width,v.height,v.average_rate,v.frames)==(W,H,FPS,total)
        assert (v.name,v.pix_fmt,a.name,a.rate,a.channels)==('h264','yuv420p','aac',SR,2)
        assert v.duration*v.time_base*FPS==a.duration*a.time_base*FPS==total
        assert v.start_time==a.start_time==0
        assert v.time_base*12288==1 and a.time_base*SR==1
        v.codec_context.thread_count = 4
        v.thread_type = 'AUTO'
        for i,frame in enumerate(file.decode(v)):
            assert frame.pts*frame.time_base*FPS==i and not frame.is_corrupt
            if i in (0,total-1):
                y = frame.to_ndarray(format='yuv420p')[:H]
                assert np.abs(y.astype(float)-16).mean()<1
            if i in samples:
                expected = stills[len(decoded)]
                bgr = frame.reformat(format='bgr24',src_colorspace='ITU709').to_ndarray()
                ink = expected[:,:,2]>150
                assert cv2.absdiff(expected,bgr)[ink].mean()<20
                decoded.append(bgr)
        assert i+1==total and len(decoded)==3
        offset = int(TITLE/FPS/v.time_base)

    # Require identical payloads in decode order, and unchanged PTS and DTS
    # spacing. The original first AAC packet primes the first audible block.
    vp = packets(path,0)
    assert len(vp)==total
    assert [(p+offset,d+offset,t,h) for p,d,t,h in packets(source,0)]==vp[TITLE:TITLE+n]
    ap = packets(path,1)
    assert ap[0][0]==-1024-(-(TITLE*SPF)%1024)
    assert all(p[0]+p[2]==q[0] for p,q in zip(ap,ap[1:]))
    assert ap[-1][0]+ap[-1][2]==total*SPF
    old = packets(source,1)
    part = [p for p in ap if (TITLE*SPF-1024)<=p[0]<(TITLE+n)*SPF]
    assert [(p+TITLE*SPF,d+TITLE*SPF,h) for p,d,t,h in old]==[(p,d,h) for p,d,t,h in part]
    data = pcm(path)
    assert 0<=len(data)-total*SPF<1024 and np.isfinite(data).all()
    src = data[TITLE*SPF:(TITLE+n)*SPF]
    assert np.array_equal(reference,src), ('PCM difference',db(src-reference))
    level,peak = meter(src)
    assert (level,peak)==meter(reference)
    levels = []
    for frame in starts:
        s = frame*SPF
        levels.append((db(data[s-480:s+480]),float(np.abs(data[s]-data[s-1]).max())))
    assert levels[0][0]>-75 and not data[(TITLE+n)*SPF+2048:].any()
    print(path,total,'frames. Audio',level,peak,'joins',levels,flush=True)
    return SimpleNamespace(stills=decoded,frames=samples,joins=levels,level=level,peak=peak,
                           packets=len(old),audio=ap,size=path.stat().st_size)


def report(n,metrics,bounds,results,hashes):
    m,p = results
    last = TITLE+n
    total = last+CREDIT+TEAM
    y0,y1 = bounds
    if y1-y0<=H:
        team_note = (f"All 14 text elements fit in {y1-y0} pixels of height. "
                     f"The uncompressed closing card is pixel-identical to rows {(y0+y1-H)//2} through "
                     f"{(y0+y1-H)//2+H-1} of M1’s `team()` output, counting from zero. "
                     "Only background was cropped.")
    else:
        team_note = "Only the heading and footer were moved inward to fit the 804-pixel frame."
    joins = []
    for i,(name,at) in enumerate(zip(('Title to film','Film to source credit','Source credit to team'),
                                    (TITLE,last,last+CREDIT))):
        rms,step = m.joins[i]
        joins.append(f'| {name} | {at*SPF:,} | {rms:.1f} | {step:.8f} |')
    text = f"""# Keep Warm · Go On · Welcome Home

**{total/FPS:.6f} s · {total:,} frames · 1920 × 804 · 24 fps**

[Master](../../{MASTER}) · [Phone](../../{PHONE}) · [Full-size card frames](contact.jpg) · [Build script](../../tools/full_length.py)

## Running order

Frame ranges are inclusive and start at 1. Each card’s margins give the clear space in pixels to the left, top, right and bottom of its outermost lettering.

| Section | Frames | Seconds | Text margins |
|---|---:|---:|---|
| Title | 1–{TITLE} | 5 | {metrics[0]} |
| [C2 film](../../{FILM}) | {TITLE+1}–{last} | {n/FPS:.6f} | |
| Original project credit | {last+1}–{last+CREDIT} | 5 | {metrics[1]} |
| The team | {last+CREDIT+1}–{total} | 8 | {metrics[2]} |

The title fades in from black over 18 frame intervals and dissolves toward the opening picture over the last 16 title frames. The film plays in full. The closing card fades to black over the final second.

[Making-of segment 10](../../tools/makingof.py) supplies the SF Rounded renderer, weights, #0b1a2c background and #ffb347 accent. {team_note} The contact sheet stacks decoded master frames {', '.join(str(f+1) for f in m.frames)} at native size.

## Picture and sound checks

Both files passed a complete video and audio decode. Each has {total:,} consecutive picture timestamps and {total*SPF:,} presented stereo samples per channel at 48 kHz. The film begins at sample {TITLE*SPF:,} and ends immediately before sample {last*SPF:,}. Both audio and video tracks start at zero and end together.

| Edition | Size | H.264 CRF | Film LUFS | Film dBTP |
|---|---:|---:|---:|---:|
| Master | {m.size/1e6:.1f} MB | 13 | {m.level:.1f} | {m.peak:.1f} |
| Phone | {p.size/1e6:.1f} MB | 20 | {p.level:.1f} | {p.peak:.1f} |

Every one of the {n:,} film picture packets matches its corresponding C2 edition byte for byte, with both presentation and decode times shifted by five seconds. Both files contain the same audio. All {m.packets:,} original AAC packets, including priming, were preserved. The decoded film samples match the source master exactly. FFmpeg’s EBU R128 meter measured the film interval alone.

The title uses [Night wind A](../../audio/sampler/28_night_wind_a.wav), rising quietly into the opening. The new AAC blocks use a 320 kb/s target. The film retains the complete final chord and its recorded hall decay. The [score](../../audio/home_score.py) finishes that release within the last shot. The credits hold silence after the release.

AAC timestamps are continuous through every join. The table gives zero-based sample positions, RMS over 10 ms on either side and the largest absolute channel step at the cut. The measurement floor is −160 dBFS.

| Boundary | First sample | RMS dBFS | Step |
|---|---:|---:|---:|
{chr(10).join(joins)}

## Rebuild

Run `.venv/bin/python -B tools/full_length.py` from the project root. The script checks the C2 completion marker and movie modification times every two minutes. Use `--cards` to preview the artwork alone.

C2 source SHA-256 values

- Master `{hashes[0]}`
- Phone `{hashes[1]}`
"""
    (WORK/'REPORT.md').write_text(text)


def build():
    assert ready()
    sources = [FILM,FILM.with_stem(FILM.stem+'_phone')]
    hashes = list(map(digest,sources))
    with av.open(FILM) as file:
        n = file.streams.video[0].frames
    assert n==629+192+538,n
    raw = sp.check_output(FF+['-xerror','-i',FILM,'-frames:v','1','-pix_fmt','bgr24','-f','rawvideo','-'])
    first = np.frombuffer(raw,np.uint8).reshape(H,W,3)
    stills,metrics,bounds = cards()
    sound_cards()
    reference = pcm(FILM)[:n*SPF]
    assert meter(reference)[0]==-16.7
    results = []
    for source,target in zip(sources,[MASTER,PHONE]):
        dest = WORK/target.name
        print('Preparing',target,flush=True)
        clips = render_cards(stills,first,target==PHONE)
        remux(dest,clips,source,n)
        results.append(verify(dest,source,n,stills,reference))
    assert results[0].audio==results[1].audio
    assert ready() and hashes==list(map(digest,sources))
    sheet(WORK/'contact.jpg',results[0].stills)
    report(n,metrics,bounds,results,hashes)
    for target in (MASTER,PHONE):
        (WORK/target.name).replace(target)
    for name in ('title.mp4','closing.mp4','title_phone.mp4','closing_phone.mp4',
                 'wind.m4a','silence.m4a','assembled.mp4'):
        (WORK/name).unlink(missing_ok=True)
    print('Verified and delivered',MASTER,PHONE,flush=True)


if __name__=='__main__':
    if sys.argv[1:]==['--cards']:
        sheet(WORK/'contact.jpg',cards()[0])
    else:
        if not ready():
            sheet(WORK/'contact.jpg',cards()[0])
            sound_cards()
            while not ready():
                print(time.strftime('%Y-%m-%d %T'),'Waiting for C2',flush=True)
                time.sleep(120)
        build()
