import asyncio
import av
import json
import re
import subprocess as sp
from pathlib import Path
import edge_tts

script = Path('../PROMPT.md.md').read_text().split('SCRIPT (exact):\n')[1].split('\n')[0]
words = script.split()


async def conrad():
    marks = []
    opening = script.split('350 Newtonmeter')[0].rstrip(', ')
    opening = (opening.replace('2014.', '2014!').replace('unterwegs. Du','unterwegs – du')
               .replace('7 GTI','sieben Geh Tee I').replace('220 PS','zweihundertzwanzig PS!'))
    voice = edge_tts.Communicate(opening, 'de-DE-ConradNeural', rate='-6%', pitch='+3Hz',
                                 boundary='WordBoundary')
    with open('speech.mp3','wb') as out:
        async for part in voice.stream():
            if part['type'] == 'audio':
                out.write(part['data'])
            elif part['type'] == 'WordBoundary':
                marks.append((part['text'],part['offset']/1e7,part['duration']/1e7))
    if len(marks)<23:
        raise ValueError('Incomplete speech')
    return 'speech.mp3', marks


def thorsten():
    sp.run(['pip','install','piper-tts==1.3.0','faster-whisper==1.2.1','huggingface_hub<1'],check=True)
    sp.run(['python','-m','piper.download_voices','de_DE-thorsten-medium'],check=True)
    sp.run(['python','-m','piper','-m','de_DE-thorsten-medium','-f','speech.wav',
            '--length-scale','1.08','--',script],check=True)
    from faster_whisper import WhisperModel
    model = WhisperModel('base', device='cpu', compute_type='int8')
    segments,_ = model.transcribe('speech.wav', language='de',word_timestamps=True,
                                  initial_prompt=script,beam_size=3)
    marks = [(w.word.strip(), w.start) for seg in segments for w in seg.words]
    if len(marks)<65:
        raise ValueError('Incomplete alignment')
    return 'speech.wav', marks


def align(marks, ratio):
    # Match the spoken tokens to the exact script, including split numbers and acronyms.
    from difflib import SequenceMatcher
    clean = lambda w: re.sub(r'[^\w]', '', w.lower())
    matches = SequenceMatcher(None, list(map(clean,words)),[clean(w) for w,t in marks],autojunk=False)
    anchors = {i+k:marks[j+k][1] for i,j,n in matches.get_matching_blocks() for k in range(n)}
    import numpy as np
    if len(anchors)<45:
        raise ValueError('Too few matching words')
    starts = np.interp(range(len(words)), list(anchors), list(anchors.values()))/ratio
    return [(re.sub('[.:,]$','',w),round(t,3)) for w,t in zip(words,starts)]


try:
    audio, marks = asyncio.run(asyncio.wait_for(conrad(),timeout=60))
    engine = 'Conrad'
except Exception as error:
    print('Using Piper:',error,flush=True)
    audio, marks = thorsten()
    engine = 'Thorsten'
if engine == 'Conrad':
    from delivery import delivery
    timeline = delivery(audio, marks, words)
else:
    with av.open(audio) as stream:
        length = stream.duration / av.time_base
    ratio = length/61.85
    timeline = align(marks,ratio)
    sp.run(['ffmpeg','-loglevel','error','-y','-i',audio,'-af',
            f'atempo={ratio},loudnorm=I=-12:TP=-1.5:LRA=7,afade=t=out:st=9.86:d=0.14',
            '-t','10','-ar','48000','voice.wav'],check=True)
Path('timing.json').write_text(json.dumps(dict(engine=engine,words=timeline),ensure_ascii=False))
