"""Join the rendered sections without re-encoding, and verify every finished file."""
from pathlib import Path
import subprocess as sp
import sys

import av

from timeline import length

total = round(length*30)


def check(name, frames, sound):
    with av.open(name) as movie:
        v = movie.streams.video[0]
        assert (v.width, v.height, v.frames) == (1080, 1920, frames) and v.average_rate == 30, name
        assert v.codec_context.name == 'h264', name
        if sound:
            a = movie.streams.audio[0]
            assert a.codec_context.name == 'aac' and a.rate == 48000, name
            assert abs(float(a.duration*a.time_base)-frames/30) < .05, name
    sp.run(['ffmpeg', '-v', 'error', '-xerror', '-i', name, '-f', 'null', '-'], check=True)
    print(name, 'verified', frames, 'frames', flush=True)


if sys.argv[1:]:
    for name in sys.argv[1:]:
        check(name, total, True)
else:
    parts = [f'film{i}.mp4' for i in range(10)]
    for part in parts:
        check(part, total//10, False)
    Path('edit.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
    sp.run(['ffmpeg', '-v', 'error', '-xerror', '-y', '-f', 'concat', '-i', 'edit.txt', '-c', 'copy', 'final.mp4'], check=True)
    check('final.mp4', total, False)
