"""Run with --home or --goodbye. The downloaded orchestra uses audio-relative samples."""
import os
import sys
import re
from pathlib import Path

if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)

import score
from score import (Compressor, FPS, HighShelfFilter, HighpassFilter, LEN, MG, PAN,
                   PeakFilter, Pedalboard, SR, bp, chord, ens, fftconvolve, flute,
                   gl, hall, horn, hp, midi, noise, np, oboe, orchestra_mix, place,
                   pn, resample, sf, slow, violin, violinF)


# 7. GO ON. Count from the first frame after the master, including its black tail.
def goodbye():
    """Run from audio/ with home_score.py --goodbye. Leave the original mix untouched."""
    import subprocess as sp
    path = '../output/Keep_Warm.mp4'
    cut = sum(LEN.values()) + 29
    lead = 24
    samples = SR // int(FPS)
    n = (lead + 120) * samples

    def at(frame):
        return (lead + frame - 1) / FPS

    def shape(*points):
        frame = np.arange(n) / samples - lead + 1
        return np.interp(frame, *zip(*points))

    # Cross the black on the last chord's open fifth. A-D-E-F# from shot 5,
    # now on a soft upright with only a trace of the star in the high register.
    chord(['D3', 'A3'], at(-21), 1.75, .29, .43, .62, [.40, .70, .77, .64])
    for f, note, level in [(-6, 'A4', .38), (11, 'D5', .40), (24, 'E5', .39), (37, 'F#5', .48)]:
        pn(note, at(f), .54, level)
    hp('D4', at(9), .18, 1.0)
    gl('D6', at(12), .052, 1.0)
    # The strings grow into the reach, then release into the stop.
    chord(['B2', 'F#3', 'A3', 'D4'], at(22), .80, .40, .58, .47, [.30, .67, 1, .83])
    ens(violin, 'str', 'violin', 'F#4', at(25), .64, .41, .46, .44, [.36, 1, .91])
    hp('A4', at(35), .21, .40)
    # Answer the first phrase in reverse. Let D ring under the lifted hand.
    chord(['D3', 'A3', 'F#4'], at(77), 1.14, .29, .34, .63, [.45, 1, .92, .53])
    for f, note, level in [(80, 'F#5', .38), (90, 'E5', .31), (101, 'D5', .43)]:
        pn(note, at(f), .59, level)
    hp('A4', at(82), .16, .8)
    hp('D4', at(99), .20, .7)
    gl('D6', at(103), .073, .85)

    gains = dict(str=1.10, low=.85, harp=.95, glock=.95, piano=1.25)
    sends = dict(str=.50, low=.36, harp=.52, glock=.65, piano=.45)
    dry = sum(score.BUS[k][:n] * gains[k] for k in gains)
    wet = hall(sum(score.BUS[k][:n] * gains[k] * sends[k] for k in gains), 2.3, .024, 3)
    eq = Pedalboard([HighpassFilter(32), PeakFilter(320, -1.5, .8),
                     PeakFilter(2600, -1.2, .8), HighShelfFilter(8500, 1.8, .7)])
    music = eq((dry + wet).astype(np.float32).T, SR).T
    music *= shape((-23, 0), (-12, .52), (-5, .58), (10, .90), (37, 1), (45, .87),
                   (53, .29), (57, .032), (70, .032), (78, .76),
                   (84, .93), (103, .89), (113, .56), (121, 0))[:, None]
    # No new attacks during f57–70. Keep the air moving across the rest.
    wind = np.empty_like(music)
    for ch in (0, 1):
        wind[:, ch] = (bp(noise(n, 10 + ch), 90, 520) * slow(n, 1.1, 20, .35, 1)
                       + bp(noise(n, 12 + ch), 480, 1500) * slow(n, 1.7, 22 + ch, .08, .28))
    wind *= shape((-23, 0), (1, .012), (43, .018), (57, .009),
                  (70, .009), (87, .015), (109, .012), (121, 0))[:, None]
    cue = MG * music + wind
    raw = sp.check_output(['ffmpeg', '-v', 'error', '-i', path, '-vn',
                           '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'])
    original = np.frombuffer(raw, '<f4').reshape(-1, 2)

    def integrated(x):
        result = sp.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR),
                         '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                        input=x.astype('<f4').tobytes(), stderr=sp.PIPE, check=True)
        return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', result.stderr.decode())[-1])

    target = integrated(original)
    cue *= 10 ** ((target - integrated(cue[lead * samples:])) / 20)
    mix = np.zeros(((cut + 120) * samples, 2), dtype=np.float32)
    mix[:len(original)] = original
    mix[-n:] += cue
    print('Original, cue, joined LUFS', target, integrated(mix[cut * samples:]), integrated(mix))
    print('Peak dBFS', 20 * np.log10(np.abs(mix).max()))
    assert np.abs(mix).max() < .94
    for a, b in [(-23, 0), (1, 23), (24, 36), (37, 46), (47, 56), (57, 70), (71, 79), (80, 99), (100, 120)]:
        part = mix[(cut + a - 1) * samples:(cut + b) * samples]
        print(f'f{a}–{b}: {20 * np.log10(np.sqrt(np.mean(part**2))):.1f} dBFS RMS')
    sf.write('../build/go_on.wav', mix, SR, subtype='FLOAT')


# WELCOME HOME. Shot-local frames are one-based, including the snow hold.
HOME_OPENING = 192
HOME_LENGTHS = {8: 110, 9: 96, 10: 132, 11: 200}


def long_walk():
    # Stretch the cold phrase across the first four plants, then leave
    # space for the skid. Answer down to D as the chick finds its feet.
    for f, note, duration, gain in [
        (12, 'A2', .84, .30), (37, 'D3', 1.05, .38),
        (65, 'E3', .55, .25), (82, 'F3', .72, .29),
        (125, 'E3', .86, .26), (157, 'D3', 1.16, .32),
    ]:
        pn(note, (f - 1) / FPS, duration, gain)


def home_swell(peak):
    """Keep Warm's suspended cymbal and low timpani, sotto voce into the theme."""
    path = 'samples/VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_roll2_cresc.wav'
    x, sr = sf.read(path, always_2d=True)
    x = resample(x, int(len(x) * SR / sr))
    env = fftconvolve(np.abs(x).max(1), np.ones(SR // 10), mode='same')
    apex = int(np.argmax(env))
    start = max(0, apex - SR)
    y = x[start:apex + SR].copy()
    t = (np.arange(len(y)) + start - apex) / SR
    arc = np.where(t < 0, (1 + t) ** 1.8, np.exp(-t * 3.8))
    arc[-2000:] *= np.linspace(1, 0, 2000)
    place(score.BUS['perc'], y / np.abs(y).max() * arc[:, None] * .080, peak + t[0], .1)
    # Tune the same drum's 89.75 Hz principal mode down to the D2 pedal.
    drum, sr = sf.read('samples/Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav', always_2d=True)
    drum = resample(drum[:sr], round(SR * 89.75 / 73.416))
    drum[-SR:] *= np.linspace(1, 0, SR)[:, None]
    place(score.BUS['perc'], drum / np.abs(drum).max() * .14, peak, .1)


def home_parts():
    def at(shot, frame):
        return (sum(length for s, length in HOME_LENGTHS.items() if s < shot) + frame - 1) / FPS

    def roll(t, notes, gain, step=.075, length=1.0):
        for j, note in enumerate(notes.split()):
            hp(note, t + step * j, gain * (1 - .055 * j), length)

    # 8. The cold phrase from shot 1, now alone on the upright. Leave the
    # last third hanging in the air before the strings pick up its F and A.
    for f, note, d, g in [(4, 'A2', .48, .35), (16, 'D3', .60, .43),
                          (29, 'E3', .23, .29), (35, 'F3', .39, .31)]:
        pn(note, at(8, f), d, g)
    chord(['Bb2', 'F3', 'A3', 'D4'], at(8, 44), 1.47, .39, .49, .43, [.45, .98, .87])
    roll(at(8, 55), 'F3 A3 D4', .25, .144)
    gl('A5', at(8, 61), .092, 1.0)
    chord(['G2', 'D3', 'Bb3', 'F4', 'A4'], at(8, 79), .98, .35, .25, .38, [.7, 1, .79])
    # One note per quick footfall, with the alternating weight of shot 2.
    for i, note in enumerate('F4 A4 D5 A4 G4 Bb4 D5 F5 A5 E5 D5'.split()):
        hp(note, at(8, 68 + 4*i), .46 if i % 2 == 0 else .32, .46)
    chord(['A2', 'E3', 'G3', 'D4'], at(8, 103), .72, .34, .18, .36, [.85, .86, .5])
    for f, note, d in [(88, 'A4', .27), (96, 'D5', .30), (104, 'E5', .45)]:
        place(score.BUS['wood'], flute.note(midi(note), d, .34, .055, .19), at(8, f) - .04, PAN['flute'])

    # 9. Low pickups and high catches. Let the voice have the first look.
    chord(['D3', 'A3', 'F#4'], at(9, 14), .96, .36, .19, .25, [.75, 1, .7])
    chord(['G2', 'D3', 'B3', 'E4'], at(9, 38), .99, .33, .18, .35, [.7, 1, .76])
    for up, catch, low, high, g in [(16, 25, 'D4', 'A4', .58), (28, 36, 'F#4', 'D5', .66),
                                    (39, 47, 'G4', 'E5', .52), (50, 59, 'B4', 'D5', .48)]:
        hp(low, at(9, up), g * .44, .21)
        hp(high, at(9, catch), g, .24)
    chord(['A2', 'E3', 'G3'], at(9, 63), 1.42, .32, .33, .46, [.6, 1, .6])
    ens(violin, 'str', 'violin', 'D5', at(9, 65), .98, .34, .38, .31, [.7, 1, .82])
    ens(violin, 'str', 'violin', 'C#5', at(9, 88), .44, .26, .14, .38, [.9, .84, .44])

    # 10. Evade the cadence into B minor. The arpeggio leads into the
    # phrase so the pat itself lands between attacks, on the long E.
    chord(['B2', 'F#3', 'A3', 'D4'], at(10, 1), .85, .34, .23, .40, [.7, 1, .8])
    pn('D4', at(10, 3), .66, .35)
    pn('A4', at(10, 14), .61, .31)
    chord(['A2', 'E3', 'G3', 'C#4'], at(10, 20), .46, .34, .17, .28, [.65, 1, 1])
    bloom = at(10, 31)
    home_swell(bloom)
    roll(bloom - .26, 'D3 A3 D4 F#4 A4 D5 F#5 A5', .31, .052, .91)
    tonic = ['D2', 'A2', 'D3', 'F#3', 'A3', 'D4']
    chord(tonic, bloom - .04, .78, .43, .16, .33, [.7, .95, 1])
    chord(['G2', 'D3', 'G3', 'B3', 'D4'], at(10, 48), .52, .53, .16, .27, [.9, 1, .8])
    roll(at(10, 47), 'G3 B3 D4 G4', .25, .067, .63)
    chord(tonic, at(10, 60), 1.16, .55, .21, .67, [.95, 1, .64, .50])
    # Shot 5's three violin desks, octave flute and moving horn line.
    for f, end, note, counter, g in [(31, 41, 'A4', 'F#3', .61), (41, 50, 'D5', 'A3', .67),
                                     (50, 61, 'E5', 'B3', .75), (61, 83, 'F#5', 'D4', .94)]:
        t, d = at(10, f), (end - f) / FPS
        arc = [.85, 1.05, .94] if f < 61 else [1.22, 1.25, .67, .32]
        pn(note, t, d + .09, .40 if f < 50 else .55)
        ens(violinF, 'str', 'violin', note, t - .05, d + .06, g, .07, .26, arc, 3)
        place(score.BUS['wood'], flute.note(midi(note) + 12, d, .21, .05, .2, dyn=arc), t - .03, PAN['flute'])
        ens(horn, 'brass', 'horn', counter, t - .04, d + .05, .39, .09, .3, arc, 1)
    # Keep the second pat clear. One slower roll and a held ninth in the rest.
    roll(at(10, 86), 'D3 A3 D4 E4 F#4', .22, .115, 1.45)
    chord(['D3', 'A3', 'E4', 'F#4'], at(10, 86), 1.59, .29, .42, .63, [.58, 1, .69, .31])

    # 11. A smaller answer from the harp. The wiggle dissolves into the
    # same bounding rhythm, this time disappearing through the doorway.
    chord(['B2', 'F#3', 'A3', 'D4'], at(11, 4), 1.40, .29, .41, .43, [.45, .95, .77])
    roll(at(11, 17), 'F#4 A4 D5 F#5', .35, .205, .39)
    chord(['G2', 'D3', 'B3', 'D4'], at(11, 40), .91, .30, .22, .32, [.8, 1, .75])
    chord(['A2', 'E3', 'G3', 'D4'], at(11, 63), 1.00, .27, .27, .38, [.7, 1, .55])
    for f, note, g in [(42, 'G4', .26), (50, 'B4', .42), (53, 'D4', .22), (61, 'D5', .38),
                       (64, 'E4', .19), (72, 'A4', .31), (83, 'E5', .19)]:
        hp(note, at(11, f), g, .36)
    pn('A3', at(11, 87), .75, .27)
    pn('C#4', at(11, 97), .60, .24)

    # The falling reply keeps Go On's ten- and eleven-frame intervals.
    for f, note, g in [(109, 'F#5', .30), (119, 'E5', .26), (130, 'D5', .32)]:
        gl(note, at(11, f), g, .68)
    # Keep Warm's final progression. Thin out the upper desks and shorten
    # the rolls down to three quiet strings of the harp before the latch.
    for f, end, notes, arp, g, h in [
        (108, 134, 'D3 A3 F#4', 'D3 A3 D4', .25, .17),
        (134, 148, 'F#2 C#3 E3 A3 C#4', 'E3 A3 C#4 E4 F#4', .40, .28),
        (148, 162, 'G2 D3 G3 B3 D4 F#4', 'D3 G3 B3 D4 G4', .43, .28),
        (162, 180, 'G2 D3 Bb3 D4 E4', 'G3 Bb3 D4 E4', .34, .16),
        (180, 190, 'D2 A2 D3 F#3 A3 E4', 'D3 A3 E4', .31, .11),
    ]:
        t, d = at(11, f), (end - f) / FPS
        closing = f == 180
        chord(notes.split(), t - .06, d + .06, g, .18, .37 if closing else .31,
              [.78, 1, .63] if closing else [.76, 1, .85])
        roll(t - (.21 if closing else 0), arp, h, .066, .51)
    for note, dt, d in [('F#5', 0, .10), ('G5', .10, .10), ('A5', .20, .10), ('B5', .30, .31)]:
        t = at(11, 134) + dt - .04
        place(score.BUS['wood'], flute.note(midi(note), d, .47, .012, .10), t, PAN['flute'])
        place(score.BUS['wood'], oboe.note(midi(note) - 12, d, .19, .012, .10), t, PAN['oboe'])
    for f, note, g in [(135, 'A5', .18), (137, 'C#6', .20), (142, 'E6', .21), (148, 'D6', .17)]:
        gl(note, at(11, f), g, .89)
    for f, end, note, g in [(148, 162, 'B4', .45), (162, 180, 'Bb4', .35), (180, 189, 'A4', .26)]:
        ens(violin, 'str', 'violin', note, at(11, f) - .06, (end-f) / FPS + .06,
            g, .15, .31, [.85, 1, .53])


def home():
    """Render the standalone music stem with the original orchestra and room."""
    import subprocess as sp
    import json, home_mix
    opening = round(HOME_OPENING * SR / FPS)
    n = opening + round(sum(HOME_LENGTHS.values()) * SR / FPS)
    previous = score.BUS, score.rng
    try:
        # Render the original parts at their original sample offsets and
        # seed. Add the opening before processing the shared hall and EQ.
        score.BUS = {k: np.zeros((n - opening, 2)) for k in score.BUS}
        score.rng = np.random.default_rng(2024)
        home_parts()
        score.BUS = {k: np.pad(y, ((opening, 0), (0, 0))) for k, y in score.BUS.items()}
        score.rng = np.random.default_rng(1208)
        long_walk()
        x = MG * orchestra_mix()
    finally:
        score.BUS, score.rng = previous
    # Finish the room tail within the last shot.
    tail = round(.34 * SR)
    x[-tail:] *= np.cos(np.linspace(0, np.pi / 2, tail))[:, None] ** 2

    def integrated(signal):
        result = sp.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR),
                         '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                        input=signal.astype('<f4').tobytes(), stderr=sp.PIPE, check=True)
        return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', result.stderr.decode())[-1])

    x *= 10 ** ((-17 - integrated(x)) / 20)
    x = Pedalboard([Compressor(threshold_db=-17, ratio=1.7, attack_ms=25, release_ms=220)])(x.T, SR).T
    x *= 10 ** ((-16.7 - integrated(x)) / 20)
    home_mix.work.mkdir(parents=True, exist_ok=True)
    sf.write(home_mix.work / 'music.wav', x, SR, subtype='FLOAT')
    cues = json.loads((home_mix.audio / 'sfx_cues.json').read_text())
    wind = home_mix.render(c for c in cues if c.get('bed'))[home_mix.cut:]
    wind[:480] *= home_mix.ramp(480)
    x = x + wind
    x *= 10 ** ((-16.7 - integrated(x)) / 20)
    peak = 20 * np.log10(np.abs(x).max())
    print(f'Home: {n} stereo samples, {integrated(x):.1f} LUFS, {peak:.2f} dBFS peak')
    assert peak <= -1.2
    sf.write('home_cue.wav', x, SR, subtype='PCM_24')
    # LAME writes the full gapless end padding for this particular frame count.
    sp.run(['lame', '--silent', '--noreplaygain', '-b', '320', 'home_cue.wav', 'home_cue.mp3'], check=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--home"]:
        home()
    elif sys.argv[1:] == ["--goodbye"]:
        goodbye()
    else:
        raise SystemExit("Choose --home or --goodbye")
