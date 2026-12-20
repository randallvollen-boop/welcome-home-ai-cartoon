"""Render C2 from sfx_cues.json. File paths are relative to audio/.
time = seconds from shot 12 frame 1, gain = dB, pan = -1 left to 1 right.
bed = include this effect in the score audition as well as the film.
Optional hit = source sync offset in seconds, in/out = source trim in seconds,
rate = playback ratio, fade = edge ramp in seconds. For a new recording with
the attack at sample zero, retain name/time/gain/pan and remove those options.
"""
import json, re, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from fractions import Fraction

audio=Path(__file__).resolve().parent
work=audio.parent/'build/c2'
source=audio.parent/'output/Keep_Warm_Go_On.mp4'
sr=48000
cut=629*2000
n=730*2000

def meter(x):
    result=sp.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(sr),'-ac','2','-i','-',
                   '-af','ebur128=peak=true','-f','null','-'],input=x.astype('<f4').tobytes(),
                  stderr=sp.PIPE,check=True)
    txt=result.stderr.decode().split('Summary:')[-1]
    return tuple(float(v) for v in re.findall(r'(?:I|Peak):\s+(-?[\d.]+) (?:LUFS|dBFS)',txt))

def ramp(n):
    return (.5-.5*np.cos(np.linspace(0,np.pi,n)))[:,None]

def render(cues):
    out=np.zeros((cut+n,2))
    for c in cues:
        y,hz=sf.read(audio/c['file'],always_2d=True)
        a,b=round(c.get('in',0)*hz),round(c.get('out',len(y)/hz)*hz)
        rate=c.get('rate',1)
        pos=cut+round(c['time']*sr)-round((c.get('hit',0)-a/hz)*sr/rate)
        assert 0<=a<b<=len(y) and 0<=pos<len(out),c
        y=y[a:b].copy()
        if y.shape[1]==1: y=y.repeat(2,axis=1)
        if rate!=1 or hz!=sr:
            ratio=Fraction(sr/(rate*hz)).limit_denominator(1000)
            y=resample_poly(y,ratio.numerator,ratio.denominator,axis=0)
        pan=c['pan']
        assert -1<=pan<=1 and y.shape[1]==2
        y*=10**(c['gain']/20)*np.sqrt([1-pan,1+pan])
        k=min(len(y)//2,round(c.get('fade',.003)*sr))
        if k:
            y[:k]*=ramp(k)
            y[-k:]*=ramp(k)[::-1]
        end=min(pos+len(y),len(out))
        out[pos:end]+=y[:end-pos]
    out[-14400:]*=ramp(14400)[::-1]
    return out

def main():
    work.mkdir(exist_ok=True,parents=True)
    cues=json.loads((audio/'sfx_cues.json').read_text())
    assert len(set(c['name'] for c in cues))==len(cues)
    # Use the music-only stem so the replaceable wind plays exactly once.
    music,hz=sf.read(work/'music.wav')
    assert hz==sr and music.shape==(n,2)
    fx=render(cues)
    if not source.is_file():
        # No previous master is needed for a standalone mix.
        solo = music + fx[cut:]
        solo *= 10**((-16.7-meter(solo)[0])/20)
        solo[:480] *= ramp(480)
        assert np.isfinite(solo).all() and np.max(np.abs(solo)) < 1
        sf.write(work/'home.wav',solo,sr,subtype='FLOAT')
        sf.write(work/'effects.wav',fx[cut:],sr,subtype='PCM_24')
        print('Standalone only', meter(solo))
        return
    data=sp.check_output(['ffmpeg','-v','error','-i',source,'-vn','-ac','2','-ar',str(sr),'-f','f32le','-'])
    prev=np.frombuffer(data,'<f4').reshape(-1,2)[:cut]
    print(len(cues),'cues. Integrated LUFS and true peak dBTP')
    for name,x in [('original',prev),('score',music),('effects',fx[cut:])]:
        print(name,meter(x))
    sf.write(work/'effects.wav',fx[cut:],sr,subtype='PCM_24')
    fx[cut:]+=music
    # One linear gain leaves the approved performance dynamics intact.
    trim=-16.7-meter(fx[cut:])[0]
    mix=fx*10**(trim/20)
    mix[:cut]+=prev
    solo=mix[cut:].copy()
    solo[:480]*=ramp(480)
    for name,x in [('home',solo),('joined',mix)]:
        print(name,'trim dB',round(trim,2),'measured',meter(x),len(x),'samples')
        assert np.max(abs(x))<.96 and np.isfinite(x).all()
        sf.write(work/(name+'.wav'),x,sr,subtype='FLOAT')
    print('Join in 1/24 s intervals (RMS dBFS)')
    print(np.round(10*np.log10(np.mean(mix[cut-12000:cut+12000].reshape(12,-1)**2,axis=1)),1))

if __name__=='__main__': main()
