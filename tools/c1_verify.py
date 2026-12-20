"""Verify the decoded editions and preservation of the approved film."""
from c1_encode import source,output,solo,phone,splice
import hashlib,subprocess,re
import numpy as np
import av

def packets(path,stream):
    with av.open(path) as reader:
        return [(p.pts,p.dts,p.duration,hashlib.sha256(p).digest())
                for p in reader.demux(reader.streams[stream]) if p.size]

def verify(path,joined,n=538):
    prefix=629 if joined else 0
    with av.open(path) as reader:
        v,a=reader.streams.video[0],reader.streams.audio[0]
        assert (v.codec_context.width,v.codec_context.height,v.average_rate,v.frames)==(1920,804,24,n+prefix)
        assert v.codec_context.name=='h264' and v.codec_context.pix_fmt=='yuv420p'
        assert v.duration*v.time_base==a.duration*a.time_base and v.duration*v.time_base*24==n+prefix
        assert a.codec_context.name=='aac' and a.codec_context.rate==48000 and a.codec_context.channels==2
        print(path,v.frames,v.average_rate,'fps',float(v.duration*v.time_base),'s',v.codec_context.bit_rate,a.codec_context.bit_rate,'bps')
        seen=set()
        levels=[]
        v.thread_type='AUTO'
        for i,frame in enumerate(reader.decode(v)):
            assert frame.pts*frame.time_base*24==i
            if i>=prefix-1:
                x=frame.to_ndarray(format='yuv420p')
                if i>=prefix: seen.add(hashlib.sha256(x).digest())
                levels.append(float(x[:804].mean()))
        print('Unique new pictures',len(seen),'opening luma',np.round(levels[:14],2))
        assert i==n+prefix-1 and len(seen)==n
        if joined: assert abs(levels[0]-levels[1])<1.5
    ap=packets(path,1)
    assert all(p[0]+p[2]==q[0] for p,q in zip(ap,ap[1:]))
    assert ap[-1][0]+ap[-1][2]==(prefix+n)*2000
    if joined:
        prev=phone(source) if 'phone' in path.stem else source
        assert packets(path,0)[:629]==packets(prev,0)
        old=[p for p in packets(source,1) if p[0]<splice]
        assert ap[:len(old)]==old
        print('Verified original packets video 629 audio',len(old))
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-vn','-f','f32le','-'])
    y=np.frombuffer(raw,'<f4').reshape(-1,2)
    assert 0<=len(y)-(prefix+n)*2000<1024
    if joined:
        for mark in (splice,prefix*2000):
            z=y[mark-480:mark+480]
            db=10*np.log10(np.mean(z*z))
            print('Sample',mark,'20 ms RMS dBFS %.2f'%db,'maximum sample delta %.6f'%np.max(np.abs(np.diff(z,axis=0))))
            assert db>-60
    result=subprocess.run(['ffmpeg','-hide_banner','-i',path,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,check=True)
    txt=result.stderr.decode().split('Summary:')[-1]
    lu,peak=[float(v) for v in re.findall(r'(?:I|Peak):\s+(-?[\d.]+) (?:LUFS|dBFS)',txt)]
    print('Integrated LUFS',lu,'true peak dBTP',peak,flush=True)
    if n==538: assert lu==-16.7 and peak<=-1.

if __name__=='__main__':
    for path in (output,solo):
        for edition in (path,phone(path)):
            verify(edition,path==output)
        assert packets(path,1)==packets(phone(path),1)
    print('PASS. Master and phone audio packet identity in both pairs.')
