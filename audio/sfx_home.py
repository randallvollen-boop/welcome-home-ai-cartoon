"""Welcome Home • S1. Run with .venv/bin/python audio/sfx_home.py."""
import subprocess
from tempfile import NamedTemporaryFile
from pathlib import Path
from contextlib import chdir, contextmanager

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
OUT = HERE / "sampler"
# score indexes its instrument library relative to the working directory.
# Only its procedural effects are used here.
with chdir(HERE):
    import score
    from score import SR, bp, lp, noise, slow, place, tone, hall, crunch, rustle, whoosh, peep

TAU = 2 * np.pi
GAP = round(.8 * SR)


def clock(seconds):
    return np.arange(round(seconds * SR)) / SR


def curve(t, values):
    """Smooth control points on a common, normalized gesture timeline."""
    return PchipInterpolator(np.linspace(0, t[-1], len(values)), values)(t)


def unit(x):
    return x / np.sqrt(np.mean(x*x) + 1e-15)


def air(n, lo, hi, seed):
    return unit(bp(noise(n, seed), lo, hi))


def stereo(x):
    return np.column_stack((x, x))


def ramp(x):
    z = np.clip(x, 0., 1.)
    return z*z*(3 - 2*z)


def taper(t, attack, release):
    return ramp(t / attack) * ramp((t[-1]-t) / release)


@contextmanager
def track(seconds, name="fx"):
    """Temporarily route bus-writing Keep Warm helpers to one take."""
    old = score.SF[name]
    score.SF[name] = np.zeros((round(SR*seconds), 2))
    try:
        yield score.SF[name]
    finally:
        score.SF[name] = old


def finish(x, level, wet=.075, rt=.32):
    """Match the loudest 100 ms to a stem-level RMS target, preserving dynamics."""
    if wet:
        x = np.pad(x, ((0, round(rt*.38*SR)), (0, 0)))
        x += hall(x, rt, .009, 503, 3400, wet)
    x *= taper(np.arange(len(x))/SR, .002, .018)[:, None]
    w = SR // 10
    power = np.r_[0., np.cumsum((x*x).mean(axis=1))]
    rms = np.sqrt((power[w:] - power[:-w]).max() / w)
    x *= 10**(level/20) / rms
    if not np.isfinite(x).all() or np.max(abs(x)) > .80:
        raise ValueError("Check take level before exporting")
    return x


# The pup. Each row controls pitch, breath pressure and jaw opening separately.
# Mouth closed: soft nasal murmur. Open: a small, rounded 'aa' above the nose.
GREETINGS = [
    (.63, [335, 355, 368, 412, 457, 450, 448, 420, 383],
     [0, .52, .64, .93, 1, .9, .79, .41, 0], [0, .02, .03, .69, .98, .89, .88, .68, .1]),
    (.73, [341, 419, 443, 374, 347, 436, 502, 495, 467, 446, 397],
     [0, .6, .71, .24, .12, .8, 1, .89, .65, .23, 0], [0, .14, .5, .11, 0, .48, 1, .99, .81, .45, 0]),
    (.82, [285, 330, 365, 374, 416, 427, 401, 419, 423, 389],
     [0, .42, .69, .56, .98, 1, .84, .67, .48, 0], [0, .03, .04, .1, .83, .95, .84, .69, .57, .25]),
]
PURRS = [
    (1.14, [250, 304, 321, 299, 288, 279, 250, 210], [0, .86, 1, .85, .76, .61, .34, 0], 24),
    (1.52, [221, 267, 284, 267, 248, 281, 289, 260, 222, 196],
     [0, .69, .95, .74, .39, .76, .92, .67, .32, 0], 20),
    (.92, [258, 288, 337, 320, 305, 280, 267], [0, .69, 1, .82, .72, .49, 0], 28),
]
SIGHS = [
    (.89, [311, 396, 381, 322, 290, 258, 235, 214], [0, .9, 1, .71, .29, .11, 0, 0]),
    (1.12, [287, 306, 362, 345, 300, 279, 266, 232, 215], [0, .31, .93, 1, .64, .32, .13, 0, 0]),
    (.72, [330, 425, 392, 340, 282, 236, 201], [0, 1, .73, .31, .06, 0, 0]),
]


def pup(kind, v):
    seed = 8100 + 100*kind + 20*v
    rate = 0
    if kind == 0:
        dur, pitches, pressure, jaw = GREETINGS[v]
    elif kind == 1:
        dur, pitches, pressure, rate = PURRS[v]
        jaw = [0, .09, .18, .08, .04, 0]
    else:
        dur, pitches, pressure = SIGHS[v]
        jaw = [0, .19, .6, .54, .23, .08, 0]
    t = clock(dur)
    n = len(t)
    amp, mouth = curve(t, pressure), curve(t, jaw)
    # Small correlated instabilities in pitch, air pressure and glottal closure.
    trem = np.sin(TAU*np.cumsum(slow(n, 5, seed, 7.3, 11.4))/SR)
    wobble = slow(n, 30, seed+1, -1, 1)
    f = curve(t, pitches) * (1 + .016*wobble + .011*trem + .021*air(n, 55, 370, seed+2))
    roll = TAU*np.cumsum(rate*slow(n, 7, seed+3, .87, 1.1))/SR
    f *= 1 + .024*np.sin(roll)
    phi = TAU*np.cumsum(f)/SR
    pulse = (1+np.cos(roll))*.5
    amp *= (1 + .065*trem + .08*wobble) * slow(n, 95, seed+4, .87, 1.12)
    if rate:
        amp *= .45 + .55*pulse**2

    # Evaluate moving vocal-tract resonances at each glottal harmonic. Retain
    # a nasal pole as the jaw opens, with a dip between it and the first vowel peak.
    def resonance(freq, center, width):
        return 1 / (1 + ((freq-center)/width)**2)

    voice = np.zeros(n)
    for k in range(1, 17):
        h = f*k
        nasal = 1.5*resonance(h, 375, 215)
        vowel = (2.7*resonance(h, 565+460*mouth, 220)
                 + 2.52*resonance(h, 1270+330*mouth, 260)
                 + 1.77*resonance(h, 2970-160*mouth, 345))
        envelope = .20 + nasal*(1-.61*mouth) + (.10+1.26*mouth)*vowel
        envelope *= 1 - .58*resonance(h, 780-100*mouth, 105)
        voice += envelope * np.sin(k*phi + .44*(k-1)) / k**1.10
    voice += (.07+.12*mouth)*np.sin(.5*phi)*slow(n, 18, seed+5, .2, 1)
    voice = np.tanh(.85*voice) * amp
    breath = (.65*air(n, 430, 990, seed+6) + .4*air(n, 1200, 2050, seed+7)
              + .15*air(n, 2400, 4800, seed+8))
    breath *= (.85 + .32*np.sin(phi)) * slow(n, 28, seed+9, .72, 1.17)
    if kind == 2:
        # Let the periodic component dissolve into a warm unvoiced exhale.
        puff = curve(t, [0, .22, .63, 1, .86, .54, .29, .16, 0])
        voice = voice*(.66-.44*puff) + breath*puff*(.29, .21, .36)[v]
    elif rate:
        throat = air(n, 103, 330, seed+10)
        voice += amp*(.09*breath + (.10+.42*pulse**3)*throat)
    else:
        voice += .17*breath*np.maximum(amp, 0)**.7
    y = lp(voice, (4900, 2250, 3600)[kind])*taper(t, .017, .044)
    return finish(stereo(y), (-21.5, -26, -27)[kind], .095, .41)


# Fur, snow and footsteps
def cushion(seed, scale=1., pat=False):
    """Pressure pulse, soft tissue, then the short brush of guard hairs."""
    t = clock(.25)
    n = len(t)
    f = (144 if pat else 84)*scale
    fall = 1.42 if pat else 1
    phase = TAU*np.cumsum(f*(1+.82*np.exp(-t*65)))/SR
    weight = (.73*np.sin(phase) + .52*air(n, .78*f, 2.4*f, seed))
    weight *= np.exp(-t*25*fall)*ramp(t/(.004 if pat else .009))
    pad = air(n, f*2.3, f*5.7, seed+1)*np.exp(-t*40*fall)*ramp(t/.003)
    fur = air(n, 760, 3300, seed+2)*slow(n, 94, seed+3, .2, 1)
    fur *= np.exp(-t*24)*ramp(t/.003)
    return stereo((weight + .44*pad + (.54 if pat else .23)*fur)*taper(t, .002, .03))


def snow(t, gain, pan, seed, duration):
    # A short, coarse compression followed by finer grains as the weight shifts.
    crunch(t+.02, .76*gain, pan, seed, duration*.71)
    crunch(t+.045, .54*gain, pan+.02, seed+2, duration)
    rustle(t, duration, .65*gain, pan, seed+4, 300, 1770)


def hops(v):
    times = ([.118, .60, 1.045, 1.535], [.105, .514, .887, 1.237])[v]
    seed = 1200+v*100
    with track(times[-1]+.34) as x:
        for i, (hit, gain) in enumerate(zip(times, ([.78, .98, .77, 1.], [.69, .88, 1., .76])[v])):
            key = seed + 20*i
            pan = (-.18+.12*i)*(1-2*v)
            whoosh(hit-.095, hit+.032, .43*gain, pan-.035, pan, 530, 2800, key, .56)
            place(x, cushion(key+3, (.98, 1.09, 1.03, .9)[i]+.07*v)*.18*gain, hit, pan)
            snow(hit+.002, .91*gain, pan, key+8, .193-.024*v+.015*i)
            rustle(hit+.052, .224-.04*v+.02*i, .86*gain, pan, key+14, 470, 3900)
        x = np.column_stack([lp(c, 2750) for c in x.T])
    return finish(x, -26.5)


def pivot(v):
    seed = 1500+v*100
    length = (.75, .60)[v]
    with track(length+.16) as x:
        direction = 1-2*v
        whoosh(.014, length, .71, -.22*direction, .22*direction, 320, 2450, seed, .56)
        for i, (part, gain) in enumerate(zip([.02, .32, .58, .8], [.64, .91, .62, .41])):
            pan = (part-.43)*.46*direction
            start = part*length
            snow(start, gain*.73, pan, seed+10*i+3, .22-.045*v)
            rustle(start, .19, .58*gain, pan, seed+10*i+9, 970, 4350)
        place(x, cushion(seed+54)*.06, length-.114, .17*direction)
    return finish(np.column_stack([lp(c, 2800) for c in x.T]), -31)


def pats(v):
    gap = (.355, .474)[v]
    with track(.41+gap) as x:
        for j, gain in enumerate([1., (.63, .54)[v]]):
            seed = 1800 + 30*v + j*12
            hit = .084+j*gap
            pan = -.06 + .07*j
            rustle(hit-.081, .128, .49*gain, pan, seed, 690, 3100)
            place(x, cushion(seed+4, 1+.055*j-.13*v, True)*(.16*gain), hit, pan)
            rustle(hit+.008, .205, .86*gain, pan+.04, seed+9, 560, 2400)
    return finish(x, -29, .065)


# Snow-damped wood. Related sets of resonances couple the hinge and latch
# to the same little door panel. Each mode has its own decay in seconds.
PANEL = [(129, .92, .063), (218, .73, .043), (389, .52, .037),
         (583, .33, .025), (896, .22, .021), (1382, .13, .016)]


def modes(t, bank, scale, attack=.001):
    y = sum(a*np.sin(TAU*hz*scale*t)*np.exp(-t/decay) for hz, a, decay in bank)
    return y*taper(t, attack, .012)


def creak(v):
    dur = (.76, .61)[v]
    seed = 2200+v*100
    rng = np.random.default_rng(seed)
    t = clock(dur)
    # Stick-slip impulses speed up as the hinge frees, then catch again.
    speed = curve(t, ([11, 21, 41, 68, 29, 15, 9],
                      [17, 46, 88, 58, 24, 32, 13])[v])
    speed *= slow(len(t), 28, seed, .85, 1.14)
    force = curve(t, ([0, .91, 1, .63, .82, .38, .44, 0],
                      [0, .69, .96, .5, .33, .84, .35, 0])[v])
    grain = clock(.09)
    y = np.zeros(len(t)+len(grain))
    i = 0
    while i < len(t):
        scale = (1+.11*v)*rng.normal(1, .024)
        wood = modes(grain, PANEL, scale, .0009)
        hinge = modes(grain, [(442, .5, .017), (1031, .4, .024), (1620, .16, .011)],
                      scale*(.94+speed[i]*.001))
        y[i:i+len(grain)] += (wood*.26 + hinge) * force[i]*rng.uniform(.56, 1)
        i += round(SR/speed[i]*rng.normal(1, .16))
    y[:len(t)] += .026*air(len(t), 430, 2280, seed+1)*force
    friction = np.sin(TAU*np.cumsum(436+speed*1.85)/SR)
    y[:len(t)] += .11*force*friction*unit(lp(noise(len(t), seed+2), 23))
    return finish(stereo(lp(y, 2450)), -29, .11, .4)


def shut(v):
    seed = 2500+v*10
    t = clock(.365)
    strike = modes(t, PANEL, 1+v*.11, .002)
    contact = air(len(t), 140, 1660, seed)*np.exp(-t*48)*ramp(t/.002)
    with track(.465) as x:
        whoosh(.001, .114, .86, -.1, 0, 320, 1400, seed+1)
        place(x, stereo(lp(strike+.48*contact, 1920))*.12, .079)
        place(x, stereo(modes(t, PANEL, .83))*.043, .093+.009*v, -.04)
        place(x, cushion(seed+4, .89)*.12, .081)
    return finish(x, -23.5, .13, .48)


def latch(v):
    t = clock(.134)
    y = np.zeros((round(.21*SR), 2))
    spring = [(1090, .49, .011), (2012, .62, .008), (3385, .4, .012), (4200, .18, .005)]
    for i, gain in enumerate([.47, 1]):
        sound = modes(t, spring, 1.1-.13*i+.14*v, .00045)
        sound += .115*modes(t, PANEL, 1.04)
        sound += air(len(t), 730, 4400, 2700+v*2+i)*np.exp(-t*164)*ramp(t/.0006)
        place(y, stereo(lp(sound, 3340))*gain, .005+i*(.03+.018*v))
    return finish(y, -34, .083, .27)


def hup(v):
    dur = (.166, .195)[v]
    freq = ([970, 1180, 1960, 2130, 1700], [1090, 1360, 1860, 1750, 1440])[v]
    y = tone(dur, list(zip([0, .17, .56, .75, 1], freq)),
             [(0, 0), (.22, .35), (.49, 1), (.82, .84), (.935, .17), (1, 0)],
             (1, .25, .095, .025), .014, 20, .092, 3110+v)
    with track(dur+.132) as x:
        rustle(.001, .084, .81, 0, 3130+v, 960, 4550)
        place(x, y*.137, .019)
        place(x, cushion(3180+v, 1.72, True)*.034, dur-.005)
    return finish(x, -23, .095, .37)


def wave(v):
    with track((.245, .365)[v], "voice") as x:
        if not v:
            peep(.011, 1950, 3060, 2680, .187, .53, .02, .011, .054)
        else:
            peep(.016, 1870, 2470, 2210, .094, .36, -.05, .01)
            peep(.135, 2380, 3180, 2910, .146, .54, .04, .014)
    return finish(x*score.VG, -21.8, .11, .39)


def hurry(v):
    times = ([.035, .21, .36, .51, .645, .777, .932, 1.105],
             [.03, .158, .277, .398, .539, .72])[v]
    with track(times[-1]+.19) as x:
        for i, at in enumerate(times):
            pan = -.18 + .35*at/times[-1]+.045*(-1)**i
            gain = (.54, .46, .72, .53, .67, .43, .69, .47)[i]
            seed = 3500+100*v+8*i
            crunch(at, gain*.67, pan, seed, .136+.008*(i%3))
            rustle(at-.02, .13, gain*.83, pan, seed+6, 740, 3800)
            place(x, cushion(seed+2, 1.97, True)*gain*.026, at-.014, pan)
        x = np.column_stack([lp(c, 3970) for c in x.T])
    return finish(x, -34, .068)


# Air on opposite sides of the door
def night(v):
    t = clock(6.4)
    n = len(t)
    seed = 4100+100*v
    breeze = slow(n, .34, seed, .52, 1)
    body = air(n, 75, 330, seed+1)
    # Share the bass, let the upper eddies drift independently to either side.
    y = stereo(.7*body)
    for ch in range(2):
        key = seed+10*ch+2
        y[:, ch] += .53*air(n, 112, 515, key)
        y[:, ch] += (.54+.14*v)*air(n, 390, 1340, key+1)*slow(n, .7, key+2, .36, 1)
        y[:, ch] += .15*air(n, 1350, 4600, key+3)*slow(n, 1.1, key+4, .28, 1)
        drift = slow(n, .28, seed+34, 306+60*v, 473+85*v)
        veil = np.sin(TAU*np.cumsum(drift)/SR)*unit(lp(noise(n, key+5), 34))
        y[:, ch] += .31*veil*slow(n, .45, key+6, .1, 1)
    y *= (breeze*taper(t, .48, .62))[:, None]
    return finish(y, -32.5, 0)


def interior(v):
    close = (3.28, 3.74)[v]
    t = clock(close+1.31)
    n = len(t)
    seed = 4600+100*v
    rng = np.random.default_rng(seed)
    flame = slow(n, 1.3, seed, .48, 1)
    pitch = (117, 98)[v]
    glow = .34*np.sin(TAU*pitch*t) + .17*np.sin(TAU*(pitch*2+.56)*t)
    y = stereo(.52*air(n, 78, 248, seed+1)+glow)
    for ch in range(2):
        key = seed+10*ch+2
        y[:, ch] += .33*air(n, 93, 342, key)
        y[:, ch] += flame*(.36*air(n, 260, 920, key+1)+.17*air(n, 900, 3100, key+2))
    # Irregular clusters of individual embers, including a few behind the door.
    for j in range(20+8*v):
        at = rng.uniform(.06, t[-1]-.17)
        for _ in range(rng.integers(1, 5)):
            dt = clock(.062)
            freq = rng.uniform(780, 2400)
            crack = air(len(dt), freq*.52, 2.3*freq, rng.integers(100000))
            crack += .42*np.sin(TAU*freq*dt)
            crack *= np.exp(-dt/rng.uniform(.002, .010))*ramp(dt/.00045)
            place(y, stereo(crack)*rng.uniform(.26, 1.42), at, rng.uniform(-.36, .36))
            at += rng.uniform(.008, .032)
    y += hall(y, .53, .007, seed+32, 2650, .16)
    # The far side of the panel continues to sound while the direct path closes.
    muffled = np.column_stack([lp(c, 245, 3) for c in y.T])
    door = ramp((t-close+.025)/.039)[:, None]
    y = y*(1-door)+.21*muffled*door
    y *= taper(t, .16, .37)[:, None]
    return finish(y, -35, 0)


# Listening order. Each take has one WAV, a chapter and a row in the cue sheet.
CUES = [
    ("seal_greeting", "Pup greeting", lambda v: pup(0, v), [
        "A soft nasal start opens to a single rising “maa.” Moving vocal resonances shape the vowel.",
        "Two calls on one breath. A dip in air pressure separates the small pickup from the higher answer.",
        "A longer closed-mouth hum opens late into a low, wavering bleat with a slight lift at the end."]),
    ("seal_purr", "Nuzzle purr", lambda v: pup(1, v), [
        "The pup hums through a nearly closed mouth. A 24 Hz flutter rolls through the falling pitch.",
        "Two swells of the same low hum share a slower 20 Hz throat flutter.",
        "A shorter, higher hum with a quick 28 Hz flutter and filtered breath."]),
    ("seal_sigh", "Sigh at the pat", lambda v: pup(2, v), [
        "A small pitch lift relaxes into a falling coo. Filtered air outlasts the voice.",
        "A longer, lower release keeps the nasal tone audible deeper into the breath.",
        "A short, bright onset dissolves early into a soft puff of air."]),
    ("seal_hops", "Four hump-hops", hops, [
        "Four padded thumps move right. Two layers of snow crunch under each landing trail into a short skid.",
        "Four quicker landings move left. Higher thumps and shorter slides ease off on the last hop."]),
    ("seal_pivot", "Pivot", pivot, [
        "A low sweep carries four overlapping snow scrapes to the right, ending in a soft belly set-down.",
        "A tighter left turn uses shorter layers of compressed snow and fur brushing the surface."]),
    ("flipper_pats", "Two flipper pats", pats, [
        "A brush of fur surrounds each padded impact. The lighter second pat follows 355 ms later.",
        "Lower, rounder impacts with a longer pause of 474 ms and a gentler second touch."]),
    ("door_creak", "Door swing", creak, [
        "Irregular hinge slips excite the wooden panel. The creak speeds up, then catches as it slows.",
        "A shorter swing with higher resonances and a second small tug on the hinge."]),
    ("door_thud", "Door shut", shut, [
        "A puff of air leads into six damped wood resonances and a low, cushioned frame impact.",
        "A brighter panel strike with a slightly later frame response. A low-pass filter softens the edge."]),
    ("door_latch", "Latch tick", latch, [
        "A spring flick and catch 30 ms apart share a little of the door’s wooden resonance.",
        "A higher spring tone with a 48 ms gap before the catch and a short, muffled decay."]),
    ("chick_hup", "Chick hop", hup, [
        "A breathy rustle leads into a quick rising “hup” made with `tone`. A soft closure clips the vowel short.",
        "A broader, lower pitch arc with a longer breath and a soft stop."]),
    ("chick_wave", "Wave peep", wave, [
        "A single `peep` sweeps up to 3,060 Hz and curls back down with light vibrato.",
        "A short pickup `peep` leads into a brighter reply that reaches 3,180 Hz."]),
    ("chick_steps", "Hurrying feet", hurry, [
        "Eight alternating `crunch` sounds and fine snow brushes quicken, then slow to a stop.",
        "Six quicker steps with soft toe impacts, uneven spacing and a longer final stride."]),
    ("night_wind", "Night wind", night, [
        "Slow gusts shape a shared low band of noise under separate left and right wisps of air.",
        "A slightly brighter breeze with a higher, drifting band of softly resonant noise."]),
    ("interior", "Open door to closed", interior, [
        "A 117 Hz hum, soft fire and scattered ember ticks fall to a 245 Hz low-pass muffle at +3.28 s.",
        "A lower 98 Hz hum with more clusters of crackle. The door muffles the room at +3.74 s."]),
]


def timestamp(frame):
    minutes, ms = divmod(round(frame*1000/SR), 60000)
    return f"{minutes:02}:{ms//1000:02}.{ms%1000:03}"


def main():
    OUT.mkdir(exist_ok=True)
    mp3 = "welcome_home_sfx_sampler.mp3"
    audio, rows, chapters = [], [], []
    pos = 0
    for slug, label, render, notes in CUES:
        for v, note in enumerate(notes):
            if audio:
                audio.append(np.zeros((GAP, 2), dtype=np.float32))
                pos += GAP
            number = len(rows)+1
            take = "ABC"[v]
            name = f"{number:02}_{slug}_{take.lower()}.wav"
            path = OUT / name
            sf.write(path, render(v), SR, subtype="PCM_24")
            x, _ = sf.read(path, dtype="float32")
            audio.append(x)
            title = f"{label} {take}"
            rows.append(f"| {timestamp(pos)} | [{number:02} · {title}]({name}) | {note} |")
            chapters.append(f"[CHAPTER]\nTIMEBASE=1/{SR}\nSTART={pos}\nEND={pos+len(x)}\n"
                            f"title={number:02} {title}\n")
            pos += len(x)

    # Give compatible players a silent skip list matching the printed order.
    with NamedTemporaryFile(dir=HERE, mode="w", encoding="utf-8") as meta:
        meta.write(";FFMETADATA1\ntitle=Welcome Home — Sound effects sampler\n")
        meta.writelines(chapters)
        meta.flush()
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2",
            "-i", "pipe:0", "-f", "ffmetadata", "-i", meta.name, "-map", "0:a",
            "-map_metadata", "1", "-map_chapters", "1", "-c:a", "libmp3lame", "-b:a", "320k",
            str(OUT / mp3)
        ], input=np.concatenate(audio).astype("<f4", copy=False).tobytes(), check=True)

    intro = f"""# Welcome Home · Sound effects sampler

[Play the sampler]({mp3}) · {timestamp(pos)} · {len(rows)} takes · 0.8 s of silence between takes

**Listening order**  
01–09 Seal greeting, nuzzle and sigh · 10–13 Hops and pivots · 14–15 Flipper pats  
16–21 Door swing, shut and latch · 22–27 Chick hop, wave and footsteps · 28–31 Night wind and interior

The MP3 has chapter markers and no narration. Times mark the start of each WAV, including any lead-in.
Click a take for its 48 kHz, 24-bit stereo WAV. The door sounds are separate so you can time them against the change in the interior ambience.

| MP3 start | Take | How it was made |
| --- | --- | --- |
"""
    footer = """
All audio was synthesized from seeded noise and oscillators. The pup’s voice uses a nasal resonance, moving vowel resonances and breath. The chick keeps the higher voice from *Keep Warm*. Levels follow the loudest 100 ms of comparable *Keep Warm* effects, with a quieter wind bed.

To regenerate from the project root, run `.venv/bin/python audio/sfx_home.py` with FFmpeg on the path.
"""
    (OUT / "SAMPLER.md").write_text(intro+"\n".join(rows)+"\n"+footer, encoding="utf-8")
    print(f"{len(rows)} takes, {timestamp(pos)}, {OUT / mp3}")


if __name__ == "__main__":
    main()
