"""Word onsets measured on the approved B session, before modest tempo changes."""
import json
from pathlib import Path
import subprocess as sp
import numpy as np

script = Path('../PROMPT.md.md').read_text().split('SCRIPT (exact):\n')[1].split('\n')[0]
words = [word.rstrip('.,:') for word in script.split()]
opening = [.08,.55,2.44,2.56,2.8,2.92,3.54,3.66,3.81,4.27,
           5.34,5.47,5.79,6.0,6.28,6.9,8.04,8.24,9.04,9.78,10.64]
golf = [.28,1.12,2.52,2.65,3.54,3.96,4.12,4.74,4.88,5.17,6.22,6.58,
        7.24,8.28,8.42,8.74,9.08,9.19,10.22,10.45,10.82]
audi = [.18,1.08,1.74,2.41,3.31,4.,4.91,5.59,5.77,6.03,6.43,7.02,7.16,
        7.97,8.49,8.6,9.2,9.31,9.54]
end = [.4,.54,1.37,1.8,1.95,2.74,3.06,3.22,3.45,3.64,5.08,5.22,5.49,5.78,6.08,6.88,7.23]
porsche = [.29,.48,.77,.94,2.06,2.32,2.75,3.04,3.86,4.27,5.04,5.44,5.67,6.43,6.69,7.44,
           8.53,9.49,10.26,10.94]
sections = [('B',opening,0,1),('part1',golf,11.38,.91),('part2',audi,24.62,.864),
            ('part3',porsche,36.73,.91),('part4',end,50.08,.88)]
rate = 48000
mix = np.zeros(60*rate,dtype='f4')
starts = []
for name,marks,offset,tempo in sections:
    raw = sp.check_output(['ffmpeg','-v','error','-i',name+'.m4a','-af',f'atempo={tempo}',
                           '-ar',str(rate),'-ac','1','-f','f32le','-'])
    samples = np.frombuffer(raw,'f4')
    if name=='part4':
        # Leave one extra beat before the last two words.
        samples = np.insert(samples,round(6.6*rate/tempo),np.zeros(round(.61*rate)))
    start = round(offset*rate)
    assert not mix[start:start+len(samples)].any()
    mix[start:start+len(samples)] = samples
    starts.extend(round(offset+m/tempo+(.61 if name=='part4' and m>6.6 else 0),3) for m in marks)
assert len(starts)==len(words)==98 and starts[-1]<59.5
Path('timing.json').write_text(json.dumps({'engine':'Voice B','words':list(zip(words,starts))},ensure_ascii=False))
sp.run(['ffmpeg','-v','error','-y','-ar',str(rate),'-ac','1','-f','f32le','-i','-',
        '-af','loudnorm=I=-12:TP=-1.5:LRA=6,aresample=48000,asetpts=N/SR/TB,apad=whole_len=2880000,atrim=end_sample=2880000',
        'voice.wav'],input=mix.tobytes(),check=True)
