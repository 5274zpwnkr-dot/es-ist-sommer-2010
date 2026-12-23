"""Mux the verified H.264 sections without another lossy video pass."""
from pathlib import Path
import subprocess as sp
import shutil
import av


def ffmpeg(*args):
    sp.run(['ffmpeg','-loglevel','error','-xerror','-y',*args],check=True)


def check(name,frames):
    with av.open(name) as movie:
        v = movie.streams.video[0]
        assert v.average_rate==30 and v.frames==frames and v.codec_context.name=='h264'
        assert (v.width,v.height)==(1080,1920)
        assert abs(float(v.duration*v.time_base)-frames/30)<.001
        if frames==1800:
            audio = movie.streams.audio[0]
            assert audio.codec_context.name=='aac' and audio.rate==48000
            assert abs(float(audio.duration*audio.time_base)-60)<.03


parts = [f'film{i}.mp4' for i in range(10)]
for part in parts:
    check(part,180)
Path('edit.txt').write_text(''.join(f"file '{part}'\n" for part in parts))
ffmpeg('-i','voice.wav','-c:a','aac','-b:a','192k','voice.m4a')
ffmpeg('-f','concat','-safe','1','-i','edit.txt','-i','voice.m4a','-map','0:v:0','-map','1:a:0',
       '-c','copy','-movflags','+faststart','voice_only.mp4')
# No music file was supplied in the source release.
shutil.copyfile('voice_only.mp4','final.mp4')
for name in ('final.mp4','voice_only.mp4'):
    check(name,1800)
    ffmpeg('-i',name,'-f','null','-')
