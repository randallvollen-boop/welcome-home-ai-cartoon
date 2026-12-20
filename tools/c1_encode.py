"""C1 deliveries. Keep the approved editions' original H.264 packets and AAC up to wind preroll."""
from pathlib import Path
import heapq, subprocess
import sys

source=Path('output/Keep_Warm_Go_On.mp4')
work=Path('build/c1')
grade=Path('renders/graded')
output=Path('output/Keep_Warm_Go_On_Welcome_Home.mp4')
solo=Path('output/Welcome_Home.mp4')
def phone(p): return p.with_stem(p.stem+'_phone')

options=['-movflags','+faststart','-movie_timescale','48000']
convert='scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p'
splice=(629-10)*2000//1024*1024
count=538

def run(*args):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*args],check=True)

def dissolve():
    subprocess.run([sys.executable,__file__,'dissolve'],check=True)

def make_dissolve():
    import cv2,numpy as np
    # The original plays through its very last frame. Hold that frame only on
    # the outgoing layer. The new walk and score start on the same boundary.
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',source,'-vf',
        'select=eq(n\\,628),scale=in_color_matrix=bt709:in_range=tv:out_range=full:flags=lanczos+accurate_rnd,format=rgb48le',
        '-frames:v','1','-f','rawvideo','-'])
    wave=np.frombuffer(raw,dtype='<u2').reshape(804,1920,3)[:,:,::-1].astype(np.float32)
    (work/'dissolve').mkdir(exist_ok=True)
    for f in range(1,13):
        name=f'f_{629+f:04d}.png'
        img=cv2.imread(str(grade/name),-1)
        t=f/13
        k=t*t*(3-2*t)
        frame=np.rint((1-k)*wave+k*img.astype(np.float32)).astype(np.uint16)
        assert cv2.imwrite(str(work/'dissolve'/name),frame,[cv2.IMWRITE_PNG_COMPRESSION,1])

def video(file,joined,mobile,frames=count):
    def pictures(folder,start):
        return ['-framerate','24','-start_number',str(start),'-i',folder/'f_%04d.png']
    inputs=pictures(grade,630)
    if joined:
        inputs=pictures(work/'dissolve',630)+pictures(grade,642)
        inputs+=['-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0,'+convert+'[v]','-map','[v]']
    else:
        inputs+=['-vf',convert]
    settings=['-preset','slow','-crf','20'] if mobile else ['-preset','veryslow','-tune','grain','-crf','13']
    run(*inputs,'-frames:v',str(frames),'-r','24','-c:v','libx264','-colorspace','bt709','-color_range','tv',
        *settings,*options,file)

def packets(file,stream,target,start=None,end=None,offset=0):
    assert stream.time_base==target.time_base
    for packet in file.demux(stream):
        if packet.dts is None or (start is not None and packet.pts<start): continue
        if end is not None and packet.pts>=end: break
        packet.pts+=offset
        packet.dts+=offset
        packet.stream=target
        yield packet

def assemble(path,tail,prefix,frames=count):
    import av
    with (av.open(prefix) as original,av.open(source) as soundtrack,
          av.open(tail) as ending,av.open(work/'joined.m4a') as score,
          av.open(path,'w',options={'movflags':'+faststart','movie_timescale':'48000'}) as dest):
        v,v8=original.streams.video[0],ending.streams.video[0]
        a,a8=soundtrack.streams.audio[0],score.streams.audio[0]
        assert v.frames==629 and v8.frames==frames
        assert v.codec_context.extradata==v8.codec_context.extradata, 'H.264 parameters differ'
        assert a.codec_context.extradata==a8.codec_context.extradata
        vo=dest.add_stream_from_template(v)
        ao=dest.add_stream_from_template(a)
        vo.time_base,ao.time_base=v.time_base,a.time_base
        def picture():
            yield from packets(original,v,vo)
            yield from packets(ending,v8,vo,offset=v.duration)
        def sound():
            yield from packets(soundtrack,a,ao,end=splice)
            yield from packets(score,a8,ao,start=splice,end=(629+frames)*2000)
        for packet in heapq.merge(picture(),sound(),key=lambda p:p.dts*p.time_base):
            dest.mux(packet)

def encode_audio():
    for name in ('joined','home'):
        run('-i',work/(name+'.wav'),'-c:a','aac','-b:a','320k',*options,work/(name+'.m4a'))

def mux(dest,pictures,music,frames):
    end=frames*2000
    run('-i',pictures,'-i',music,'-map','0:v:0','-map','1:a:0','-c','copy','-bsf:a',
        rf'setts=duration=min(DURATION\,{end}-PTS)',*options,dest)

def main():
    assert all((grade/f'f_{i:04d}.png').exists() for i in range(630,1168))
    dissolve()
    encode_audio()
    for mobile in [False,True]:
        prefix,dest,single=map(phone if mobile else lambda p:p,(source,output,solo))
        print('Encoding',dest,flush=True)
        video(work/'tail.mp4',True,mobile)
        assemble(work/'joined.mp4',work/'tail.mp4',prefix)
        mux(dest,work/'joined.mp4',work/'joined.mp4',1167)
        print('Encoding',single,flush=True)
        video(work/'standalone.mp4',False,mobile)
        mux(single,work/'standalone.mp4',work/'home.m4a',538)
    print('All four encoded',flush=True)

if __name__=='__main__':
    if sys.argv[1:]==['dissolve']: make_dissolve()
    else: main()
