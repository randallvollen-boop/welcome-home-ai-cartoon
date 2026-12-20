"""Welcome Home making-of. Run with .venv/bin/python -B tools/makingof.py on macOS.
All times are integer frames at 24 fps. All work files stay beside the deliveries.
"""
import ctypes as ct
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import time

import cv2
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT = Path("renders/makingof")
OUT.mkdir(exist_ok=True)
os.environ['TMPDIR'] = str(OUT.resolve())
WORK = OUT / ".work"
WORK.mkdir(exist_ok=True)
cv2.setNumThreads(2)
FILM = Path("output/Welcome_Home.mp4")
FLAG = Path("renders/c2/completion.md")
SCORE = Path("audio/home_cue.wav")
FX = Path("board/media/sfx_sampler.mp3")
NAME = "Making_of_Welcome_Home"
MOVIES = [OUT / (NAME + suffix + ".mp4") for suffix in ("", "_phone")]
FPS, SR, SPF = 24, 48000, 2000
W, H, PIC = 1920, 1080, 804
TOP = (H-PIC)//2
NAVY, AMBER, WHITE = (44,26,11), (71,179,255), (255,255,255)  # BGR
DUR = [5,5,12,10,8,12,8,8,8,10,8]
START = np.cumsum([0]+DUR).tolist()
TOTAL = START[-1]*FPS
RECUT = {1,6,7,9,11}
FF = ["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-y"]
RAW = ["-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","24","-i","pipe:0"]
TITLES = ["Welcome Home","3:27 pm · the idea","Step 1 · Acting reference",
          "Step 2 · Build the seal and igloo in code","Step 3 · Blocking",
          "Step 4 · Blocking → polish → final","Step 5 · Music and sound",
          "Step 6 · Reusing Keep Warm","Step 7 · Final render","The team","Welcome Home"]
STILLS = ["seal_turn_front","seal_turn_34","seal_turn_side","seal_turn_back",
          "seal_face_neutral","seal_face_curious","seal_face_blinkL","seal_face_happy",
          "together","igloo_wide"]
BOXES = set()


def probe(path):
    return json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-of","json",path]))["streams"]


def digest(path):
    with open(path,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def ready():
    return FLAG.is_file() and FLAG.stat().st_size > 0


# Use the installed SF NS Rounded variable font directly, without installing Python packages.
def framework(name):
    return ct.CDLL(f"/System/Library/Frameworks/{name}.framework/{name}")


def bind(lib,name,out,*args):
    func = getattr(lib,name)
    func.argtypes,func.restype = args,out
    return func


cf,cg,core = map(framework,["CoreFoundation","CoreGraphics","CoreText"])
P,D,I,L = ct.c_void_p,ct.c_double,ct.c_int,ct.c_long
release = bind(cf,"CFRelease",None,P)
string = bind(cf,"CFStringCreateWithCString",P,P,ct.c_char_p,ct.c_uint)
url = bind(cf,"CFURLCreateFromFileSystemRepresentation",P,P,ct.c_char_p,L,ct.c_bool)
get = bind(cf,"CFArrayGetValueAtIndex",P,P,L)
num = bind(cf,"CFNumberCreate",P,P,I,P)
fontlist = bind(core,"CTFontManagerCreateFontDescriptorsFromURL",P,P)
vary = bind(core,"CTFontDescriptorCreateCopyWithVariation",P,P,P,D)
makefont = bind(core,"CTFontCreateWithFontDescriptor",P,P,D,P)
dictionary = bind(cf,"CFDictionaryCreate",P,P,P,P,L,P,P)
attr = bind(cf,"CFAttributedStringCreate",P,P,P,P)
line = bind(core,"CTLineCreateWithAttributedString",P,P)
width = bind(core,"CTLineGetTypographicBounds",D,P,P,P,P)
draw = bind(core,"CTLineDraw",None,P,P)
gray = bind(cg,"CGColorSpaceCreateDeviceGray",P)()
bitmap = bind(cg,"CGBitmapContextCreate",P,P,L,L,L,L,P,I)
place = bind(cg,"CGContextSetTextPosition",None,P,D,D)
setgray = bind(cg,"CGContextSetGrayFillColor",None,P,D,D)
fontkey = P.in_dll(core,"kCTFontAttributeName")
colorflag = P.in_dll(core,"kCTForegroundColorFromContextAttributeName")
yes = P.in_dll(cf,"kCFBooleanTrue")
path = b"/System/Library/Fonts/SFNSRounded.ttf"
descriptors = fontlist(url(None,path,len(path),False))
weight = num(None,3,ct.byref(I(int.from_bytes(b"wght","big"))))


@lru_cache(None)
def font(size,boldness):
    desc = vary(get(descriptors,0),weight,boldness)
    result = makefont(desc,size,None)
    release(desc)
    return result


@lru_cache(None)
def ink(text,size,boldness):
    # Draw with fractional glyph advances, then measure the actual ink for placement.
    mask = np.zeros((size*3,4096),np.uint8)
    ctx = bitmap(mask.ctypes.data,4096,len(mask),8,4096,gray,0)
    setgray(ctx,1,1)
    keys = (P*2)(fontkey,colorflag)
    vals = (P*2)(font(size,boldness),yes)
    attrs = dictionary(None,keys,vals,2,None,None)
    s = string(None,text.encode(),0x08000100)
    rich = attr(None,s,attrs)
    run = line(rich)
    assert 0 < width(run,None,None,None) < 4000, text
    place(ctx,32,size)
    draw(run,ctx)
    for ptr in (run,rich,s,attrs,ctx):
        release(ptr)
    x,y,w,h = cv2.boundingRect(mask)
    assert x>0 and y>0 and w>0 and y+h<len(mask),text
    return mask[y:y+h,x:x+w].copy(), y-2*size


def canvas():
    return np.full((H,W,3),NAVY,np.uint8)


def write(img,text,size,weight,y,color=WHITE,x=W//2,align="center",baseline=False):
    mask,bearing = ink(text,size,weight)
    h,w = mask.shape
    left = int(x - {"right":w,"center":w//2,"left":0}[align])
    top = int(y+bearing if baseline else y-h//2)
    assert left>=90 and left+w<=W-90 and top>=32 and top+h<=H-32,(text,left,top,w,h)
    if y<TOP or y>=H-TOP:
        assert top+h<=TOP-16 or top>=H-TOP+16, text
    BOXES.add((text,left,top,left+w,top+h))
    dest = img[top:top+h,left:left+w]
    alpha = mask.astype(np.float32)[:,:,None]/255
    dest[:] = np.rint(dest*(1-alpha)+np.array(color)*alpha)


def team():
    card = canvas()
    write(card,"The team",72,720,163)
    credits = [("Randy","director"),("Claude Opus 5.5","briefs, checks, review page"),
               ("Codex Astra (gpt-6.3-astra)","modelling, animation, music, render, mix"),
               ("MiniMax H3","acting reference")]
    for i,(name,role) in enumerate(credits):
        y = 344+121*i
        write(card,name,42,680,y,x=816,align="right",baseline=True)
        write(card,"·",48,750,y,AMBER,x=854,baseline=True)
        write(card,role,38,490,y,x=892,align="left",baseline=True)
    write(card,"Blender 5.3.1 · keep-warm toolkit (github awesomeguy2323/keep-warm) · VSCO 2 CE samples",
          34,540,916)
    return card


def template(seg,part,count):
    if seg==10:
        return team()
    card = canvas()
    if seg in (1,11):
        write(card,"Welcome Home",72,750,70)
    else:
        write(card,TITLES[seg-1],44,680,70,AMBER)
    captions = {
        1:["How we made it in one evening"],
        2:["Randy: “How about we have the penguin go home to an igloo",
           "and he has a seal that greets him and he pets it.”"],
        3:(["AI acting reference (MiniMax H3). Randy judges the acting.",
            "These clips never appear in the film."] if part<2 else
           ["Randy’s note","“Seal needs to TURN and go inside, not get vacuumed in.”"]),
        4:["Codex Astra builds them in Python: sculpt, fur, rig, face shapes. 25 minutes."],
        5:["Key poses on a timing chart. Randy: 'Looks great.'"],
        6:[["Blocking","Polish","Final"][min(part,2)]],
        7:["Keep Warm's theme and orchestra, written in code from free orchestral samples (VSCO 2 CE).",
           "Effects as a swappable cue list."],
        8:["The opening reuses Keep Warm's walk and camera, without the blizzard."],
        9:[f"{count} frames at full quality on one GPU, motion blur, graded to match Keep Warm."],
        11:[]}
    lines = captions[seg]
    for i,s in enumerate(lines):
        note = s=="Randy’s note"
        write(card,s,34,660 if seg in (1,6) or note else 505,
              1009+(2*i-len(lines)+1)*22, AMBER if note else WHITE)
    return card


def edit(count):
    """Each item is (source, first zero-based frame, number of frames)."""
    s9 = count-428
    s10 = count-332
    s11 = count-200
    return {
        1:[(FILM,count-120,120)],
        2:[("board/media/chick.jpg",0,120)],
        3:[(f"reference/ref_{name}.mp4",0,96) for name in ("v1","door10","door5")],
        4:[(f"renders/a1/{name}.png",0,24) for name in STILLS],
        5:[("renders/b1/draft_full.mp4",14,192)],
        6:[("renders/b1/s10_blocking.mp4",12,96),("renders/b2/s10_polish_cycles.mp4",12,96),
           (FILM,s10+12,96)],
        7:[(FILM,s9,192)],
        8:[("renders/b1d/s12_compare.jpg",0,96),("board/media/reuse_compare.jpg",0,96)],
        9:[(FILM,s11-32,192)],
        10:[(None,0,240)],
        11:[(FILM,count-192,192)]}


def smooth(x):
    x = max(0,min(1,x))
    return x*x*(3-2*x)


def blend(a,b,t):
    return cv2.addWeighted(a,1-t,b,t,0)


def video(path,offset,frames,cache=False):
    # Honour BT.709 where tagged. Unspecified Workbench YUV uses FFmpeg's SD matrix.
    filt = [] if cache else ["-vf","scale=w=1920:h=804:force_original_aspect_ratio=decrease:flags=lanczos+accurate_rnd"]
    cmd = FF+["-threads","3","-ss",f"{offset/FPS:.9f}","-i",path,"-an","-frames:v",str(frames),
              "-filter_threads","2"]+filt+["-pix_fmt","bgr24","-f","rawvideo","pipe:1"]
    w,h = ((W,H) if cache else (1407,804) if "reference/" in str(path) else (W,PIC))
    with sp.Popen(cmd,stdout=sp.PIPE) as process:
        for i in range(frames):
            data = process.stdout.read(w*h*3)
            assert len(data)==w*h*3, (path,i,len(data))
            yield np.frombuffer(data,np.uint8).reshape(h,w,3)
        assert not process.stdout.read(1),path
    assert process.returncode==0,path


def composite(card,source):
    h,w = source.shape[:2]
    x,y = (W-w)//2,(H-h)//2
    assert w<=W and h<=PIC
    out = card.copy()
    out[y:y+h,x:x+w] = source
    return out


def assemble(seg,count):
    pos = 0
    for part,(path,offset,n) in enumerate(edit(count)[seg]):
        card = template(seg,part,count)
        if path is None:
            still = card
        elif Path(path).suffix==".mp4":
            still = None
            stream = video(path,offset,n)
        else:
            src = cv2.imread(str(path))
            h,w = src.shape[:2]
            ratio = min(W/w,PIC/h)
            if ratio!=1:
                src = cv2.resize(src,None,fx=ratio,fy=ratio,
                                 interpolation=cv2.INTER_AREA if ratio<1 else cv2.INTER_LANCZOS4)
            still = composite(card,src)
        for i in range(n):
            frame = composite(card,next(stream)) if still is None else still
            if seg==11 and i<152:
                frame[:TOP] = blend(blank[:TOP],frame[:TOP],smooth((i-112)/40))
            yield frame
            pos += 1
        if still is None:
            assert next(stream,None) is None
    assert pos==DUR[seg-1]*FPS


blank = canvas()


def cachefile(seg):
    return WORK/f"part-{seg:02}.mkv"


def render_parts(count,segments):
    for seg in sorted(segments):
        print(f"Building {seg}. {TITLES[seg-1]}",flush=True)
        tmp = WORK/"part.mkv"
        cmd = FF + RAW + ["-c:v","libx264rgb","-crf","0","-preset","ultrafast","-threads","3",tmp]
        with sp.Popen(cmd,stdin=sp.PIPE) as writer:
            for frame in assemble(seg,count):
                writer.stdin.write(frame)
        assert writer.returncode==0,seg
        tmp.replace(cachefile(seg))


def frames():
    """Eight-frame picture dissolves, with separate text dips to keep glyphs legible."""
    tail = []
    for seg,n in enumerate(DUR,1):
        stream = video(cachefile(seg),0,n*FPS,cache=True)
        head = [next(stream) for i in range(4)]
        if tail:
            for k in range(8):
                a,b = tail[min(k,3)],head[max(k-4,0)]
                f = blend(a,b,smooth((k+1)/9))
                for band in (slice(0,TOP),slice(-TOP,None)):
                    f[band] = (blend(a[band],blank[band],smooth((k+1)/4.5)) if k<4
                               else blend(blank[band],b[band],smooth((k-3.5)/4.5)))
                yield f
        else:
            for i,f in enumerate(head):
                yield blend(blank,f,smooth(i/8))
        for i in range(4,n*FPS-4):
            f = next(stream)
            if seg==1 and i<8:
                f = blend(blank,f,smooth(i/8))
            elif seg==11 and i>=n*FPS-8:
                f = blend(blank,f,smooth((n*FPS-i-1)/8))
            yield f
        tail = list(stream)
        assert len(tail)==4
    for i,f in enumerate(tail):
        yield blend(blank,f,smooth((3-i)/8))


def meter(path):
    cmd = ["ffmpeg","-nostdin","-hide_banner","-i",path,"-vn","-af","ebur128=peak=true","-f","null","-"]
    info = sp.run(cmd,stderr=sp.PIPE,check=True,text=True).stderr.split("Summary:")[-1]
    return [float(re.search(key+r":\s*([-.\d]+)",info)[1]) for key in ["I","Peak"]]


# Downbeats in the cue relative to the timeline, source in/out frames, fades in/out.
# The three joins use the releases after the door, the held pat and the turn.
MUSIC = [(0,192,730,6,11),(528,0,534,10,13),(1056,110,590,7,26),(1526,0,730,8,14)]


def edge(x,fadein,fadeout):
    for size,sl in ((fadein,slice(None)),(fadeout,slice(None,None,-1))):
        if size:
            x[sl][:size] *= np.sin(np.linspace(0,np.pi/2,size))[:,None]**2


def soundtrack():
    cue,sr = sf.read(SCORE,dtype="float32")
    assert sr==SR and cue.shape==(730*SPF,2)
    bed = np.zeros((TOTAL*SPF,2),np.float32)
    for start,a,b,fi,fo in MUSIC:
        music = cue[a*SPF:b*SPF].copy()
        edge(music,fi*SPF,fo*SPF)
        bed[start*SPF:(start+b-a)*SPF] += music
    # Cut only the specified takes from the board MP3 using its embedded chapter times.
    clips = json.loads(sp.check_output(["ffprobe","-v","error","-show_chapters","-of","json",FX]))["chapters"]
    data = sp.check_output(FF+["-i",FX,"-ar","48000","-ac","2","-f","f32le","pipe:1"])
    sampler = np.frombuffer(data,"<f4").reshape(-1,2)
    fx = np.zeros_like(bed)
    at = START[6]*SR
    for c in json.loads(Path("audio/sfx_cues.json").read_text()):
        if c["shot"] not in (9,10):
            continue
        number = int(Path(c["file"]).name[:2])
        if number not in (1,4,8,11,15):
            continue
        ch = clips[number-1]
        a = float(ch["start_time"])
        inpt = c.get("in",0)
        end = a+c["out"] if "out" in c else float(ch["end_time"])
        take = sampler[round(SR*(a+inpt)):round(SR*end)].copy()
        fade = round(SR*c.get("fade",.012))
        edge(take,fade,fade)
        off = (c["frame"]-1+(96 if c["shot"]==10 else 0))*SPF
        t = at+off+round((inpt-c.get("hit",0))*SR)
        fx[t:t+len(take)] += take * 10**((c["gain"]+6)/20)
    assert not fx[:at].any() and not fx[at+8*SR:].any()
    # Let the sampler come forward without stepping on the downbeat at the cut.
    duck = np.ones((8*SR,1),np.float32)
    edge(duck,SR//3,SR//2)
    bed[at:at+8*SR] *= 1-0.24*duck
    bed += fx
    wav = WORK/"mix.wav"
    sf.write(wav,bed,SR,subtype="FLOAT")
    level,peak = meter(wav)
    gain = min(-16-level,-1.4-peak)
    print("Bed and effects",level,peak,"gain",gain,flush=True)
    sp.run(FF+["-i",wav,"-af",f"volume={gain}dB","-c:a","aac","-b:a","256k",
               "-movie_timescale","48000",WORK/"mix.m4a"],check=True)
    print("AAC LUFS, dBTP",meter(WORK/"mix.m4a"),flush=True)


def film_count():
    v = probe(FILM)[0]
    assert (v["width"],v["height"],v["r_frame_rate"])==(1920,804,"24/1")
    return int(v["nb_frames"])


def encode():
    filt = ("[0:v]scale=w=1920:h=1080:out_color_matrix=bt709:out_range=tv:"
            "flags=lanczos+accurate_rnd,format=yuv420p,split=2[master][phone]")
    cmd = FF + RAW + ["-i",WORK/"mix.m4a","-filter_complex_threads","2","-filter_complex",filt]
    for mode,crf,path in zip(["master","phone"],[18,23],MOVIES):
        cmd += ["-map",f"[{mode}]","-map","1:a","-c:v","libx264","-crf",str(crf),
                "-preset","medium","-threads","4","-pix_fmt","yuv420p","-colorspace","bt709",
                "-color_trc","bt709","-color_primaries","bt709","-c:a","copy",
                "-metadata","title=Welcome Home — How we made it in one evening",
                "-movie_timescale","48000","-movflags","+faststart",WORK/path.name]
    refs = np.empty((TOTAL,90,160),np.uint8)
    with sp.Popen(cmd,stdin=sp.PIPE) as writer:
        for i,f in enumerate(frames()):
            if i%240==0:
                print("Encoding",i,"of",TOTAL,flush=True)
            writer.stdin.write(f)
            refs[i] = thumbnail(f)
        assert i==TOTAL-1
    assert writer.returncode==0
    np.save(WORK/"refs.npy",refs)


def thumbnail(bgr):
    return cv2.cvtColor(cv2.resize(bgr,(160,90),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)


# Relative, zero-based selection for the sheet and one decoded sample per caption state.
CONTACT = [63,56,67,181,151,244,75,145,171,110,173]


def caption_samples(count):
    BOXES.clear()
    states = {}
    for seg,parts in edit(count).items():
        start = START[seg-1]*FPS
        j = start
        for part,(_,_,n) in enumerate(parts):
            expected = template(seg,part,count)
            if seg==11:
                sample = start+CONTACT[seg-1]
            else:
                sample = j+n//2
            states[sample] = (seg,expected)
            j += n
        assert j==START[seg]*FPS
    return states


def verify(count):
    states = caption_samples(count)
    sheet = np.empty((H*len(DUR),W,3),np.uint8)
    chosen = {START[i]*FPS+f:i for i,f in enumerate(CONTACT)}
    refs = np.load(WORK/"refs.npy")
    readings = []
    audio_hashes = []
    for index,path in enumerate(MOVIES):
        target = WORK/path.name
        print("Checking",target,flush=True)
        v,a = probe(target)
        assert (v["codec_name"],v["pix_fmt"],v["width"],v["height"])==("h264","yuv420p",W,H)
        assert int(v["nb_frames"])==TOTAL and v["avg_frame_rate"]=="24/1"
        assert (a["codec_name"],a["sample_rate"],a["channels"])==("aac","48000",2)
        assert float(v["duration"])==float(a["duration"])==TOTAL/FPS,(v["duration"],a["duration"])
        pts = sp.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries",
                               "packet=pts","-of","csv=p=0",target],text=True)
        assert sorted(map(int,pts.split()))==[i*int(v["time_base"].split("/")[1])//FPS for i in range(TOTAL)]
        audio_hashes.append(sp.check_output(FF+["-i",target,"-vn","-c:a","copy","-f","hash","-"]))
        cmd = FF+["-xerror","-threads","4","-i",target,"-an","-filter_threads","2",
                  "-pix_fmt","bgr24","-f","rawvideo","pipe:1"]
        errors,ink_errors = [],[]
        with sp.Popen(cmd,stdout=sp.PIPE) as process:
            for i in range(TOTAL):
                frame = np.frombuffer(process.stdout.read(H*W*3),np.uint8).reshape(H,W,3)
                errors.append(cv2.absdiff(refs[i],thumbnail(frame)).mean())
                if i in states:
                    seg,expected = states[i]
                    # Test the decoded glyphs independently from the rest of the image.
                    y = slice(None) if seg==10 else np.r_[0:TOP-4,H-TOP+4:H]
                    mask = expected[y][:,:,2]>150
                    ink_errors.append(cv2.absdiff(expected[y],frame[y])[mask].mean())
                    assert ink_errors[-1]<24,(i,ink_errors[-1])
                if i in chosen and index==0:
                    k = chosen[i]
                    sheet[k*H:(k+1)*H] = frame
            assert not process.stdout.read(1)
        assert process.returncode==0 and max(errors)<5,(process.returncode,max(errors))
        level,peak = meter(target)
        assert abs(level+16)<0.5 and peak<-1
        readings.append((level,peak,max(errors),max(ink_errors)))
        print("LUFS, dBTP, max frame and text mean error",readings[-1],flush=True)
    assert len(set(audio_hashes))==1
    assert cv2.imwrite(str(WORK/"contact.jpg"),sheet,[cv2.IMWRITE_JPEG_QUALITY,96])
    assert cv2.imread(str(WORK/"contact.jpg")).shape==sheet.shape
    return readings


def clock(seconds):
    return f"{seconds//60:02}:{seconds%60:02}"


def report(count,source_hash,readings,complete):
    info = ("C2’s completion file was non-empty. Segments 1, 6, 7, 9 and 11 use the rebuilt movie."
            if complete else
            "C2’s completion file was still empty after 90 minutes. The edit uses the movie available at the deadline.")
    if complete:
        info += (f" The [C1 report](../c1/REPORT.md) accounts for 538 frames in shots 8–11. "
                 f"The [C2 report](../c2/REPORT.md) adds the {count-538}-frame opening. "
                 f"The standalone file contains **{count} frames**.")
    else:
        info += f" The standalone file contains **{count} frames**."
    rows = []
    for seg,parts in edit(count).items():
        t = START[seg-1]
        for i,(source,offset,n) in enumerate(parts):
            name = f"{seg} · {TITLES[seg-1]}" if not i else ""
            src = f"`{source}`" if source else "M1 team credits on one card"
            if source and Path(source).suffix==".mp4":
                src += f" · frames {offset+1}–{offset+n}"
            if seg==6:
                src += " · "+["Blocking","Polish","Final"][i]+" · shot 10, frames 13–108"
            if seg==3 and i==2:
                src += " · Randy’s turn note"
            if seg==11:
                src += " · closing title fades in"
            rows.append(f"| {clock(t)}–{clock(t+n//FPS)} | {name} | {src} |")
            t += n//FPS
    checks = []
    for movie,crf,(lu,pk,err,inkerr) in zip(MOVIES,[18,23],readings):
        size = (WORK/movie.name).stat().st_size / 1_000_000
        checks.append(f"| [{movie.stem}]({movie.name}) | {crf} | {size:.1f} MB | {lu:.1f} | {pk:.1f} | {err:.2f} | {inkerr:.2f} |")
    safe_x = min(min(x,W-r) for _,x,y,r,b in BOXES)
    safe_y = min(min(y,H-b) for _,x,y,r,b in BOXES)
    content = f"""# Welcome Home · How we made it in one evening

**{clock(START[-1])} · {TOTAL:,} frames · 1920 × 1080 · 24 fps**

[Contact sheet](contact.jpg) · [Editing script](../../tools/makingof.py) · [Brief](../../briefs/M1_making_of.md)

{info}

## Edit

Times show minutes and seconds in the making-of. Each row ends where the next begins. Source frames start at 1 and include both endpoints. The eight-frame dissolves straddle the segment boundaries. Text fades through night blue so consecutive captions stay separate.

| Time | Segment | Project source |
|---|---|---|
{chr(10).join(rows)}

Both pats land at the same point in each version, on shot frames 58 and 77. The final render excerpt ends just after the wave. The last eight seconds return to the door and let it close.

## Music and effects

The bed uses [home_cue.wav](../../audio/home_cue.wav). The first pass starts on the short walk. The longer piano opening enters under the first turnaround. The third pass matches the score to the greeting and pats, and the last pass runs to the door’s release. The mix fades out over the final 14 frames. No narration or source movie audio is present.

| Timeline start in frames | Cue frames | Fade in / out in frames |
|---:|---:|---:|
{chr(10).join(f"| {t+1} | {a+1}–{b} | {f} / {g} |" for t,a,b,f,g in MUSIC)}

Only the sound step at 00:52–01:00 adds [sampler](../../board/media/sfx_sampler.mp3) chapters 11, 01, 04, 15 and 08. The four bounds, greeting, nuzzle, two pats and sigh follow [the project cue list](../../audio/sfx_cues.json).

## Delivery checks

Both H.264 files decoded in full with {TOTAL:,} consecutive video timestamps, a duration of {START[-1]} seconds on each track and matching 48 kHz stereo AAC packets.

| Edition | CRF | Size | LUFS | dBTP | Picture error | Text error |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(checks)}

Picture error is the largest mean absolute difference for any frame at 160 × 90 in 8-bit grayscale. Text error is the largest mean absolute channel difference on the letterforms across all {len(caption_samples(count))} shot and card samples. Both compare the decoded movies with the uncompressed edit.

All SF Rounded text fits. The closest ink is {safe_x} px from a side and {safe_y} px from a horizontal edge. The titles use 72 px, the amber steps 44 px and captions 34 px. The movie window is 1920 × 804 with 138 px bands in #0b1a2c. Reference media and comparisons retain their original proportions.

The sheet stacks eleven full-resolution master frames in order. Their one-based frame numbers are {', '.join(str(START[i]*FPS+f+1) for i,f in enumerate(CONTACT))}.

Source SHA-256 for `output/Welcome_Home.mp4` is `{source_hash}`.

To rebuild locally from the project root, run `.venv/bin/python -B tools/makingof.py`.
"""
    (WORK/"REPORT.md").write_text(content)


def finish(complete):
    count = film_count()
    source_hash = digest(FILM)
    if complete:
        assert count>538 and Path("renders/c2/REPORT.md").stat().st_size>0
    render_parts(count,RECUT)
    assert source_hash==digest(FILM)
    encode()
    readings = verify(count)
    report(count,source_hash,readings,complete)
    for file in [*MOVIES, OUT/"contact.jpg", OUT/"REPORT.md"]:
        (WORK/file.name).replace(file)
    for tmp in [*(cachefile(i) for i in range(1,12)),WORK/"mix.wav",WORK/"mix.m4a",WORK/"refs.npy"]:
        tmp.unlink(missing_ok=True)
    if not any(WORK.iterdir()):
        WORK.rmdir()
    print("Delivered",MOVIES,flush=True)


def main():
    soundtrack()
    render_parts(film_count(),set(range(1,12))-RECUT)
    if not ready():
        render_parts(film_count(),RECUT)
        for i in range(45):
            if ready():
                break
            print("Waiting for C2",i*2,"minutes elapsed",flush=True)
            time.sleep(120)
    finish(ready())


if __name__=="__main__":
    main()
