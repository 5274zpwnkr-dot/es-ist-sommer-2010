from pathlib import Path
import json
import av
import subprocess as sp

with av.open('preview.mp4') as container:
    video = container.streams.video[0]
    audio = container.streams.audio[0]
    assert (video.codec_context.name,video.width,video.height)==('h264',540,960)
    assert video.frames==300 and video.average_rate==30
    assert audio.codec_context.name=='aac'
    assert all(abs(float(s.duration*s.time_base)-10)<.035 for s in (video,audio))
sp.run(['ffmpeg','-v','error','-xerror','-i','preview.mp4','-f','null','-'],check=True)
seconds = Path('seconds.txt').read_text()
engine = json.load(open('timing.json'))['engine']
Path('notes.md').write_text(f'10 s · 540 × 960 · 30 fps · H.264 + AAC · {engine} · Render time {seconds} s')
