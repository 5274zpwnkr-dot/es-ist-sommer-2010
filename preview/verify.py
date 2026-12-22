from pathlib import Path
import json
import subprocess as sp

info = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json','preview.mp4']))
video,audio = info['streams']
assert (video['codec_name'],video['width'],video['height'])==('h264',540,960)
assert video['nb_frames']=='300' and video['avg_frame_rate']=='30/1'
assert audio['codec_name']=='aac'
assert all(abs(float(s['duration'])-10)<.035 for s in (video,audio))
sp.run(['ffmpeg','-v','error','-xerror','-i','preview.mp4','-f','null','-'],check=True)
seconds = Path('seconds.txt').read_text()
engine = json.load(open('timing.json'))['engine']
Path('notes.md').write_text(f'10 s · 540 × 960 · 30 fps · H.264 + AAC · {engine} · Render time {seconds} s')
