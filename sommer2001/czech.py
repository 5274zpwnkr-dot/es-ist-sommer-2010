"""Czech narration. Every sentence starts exactly where its German counterpart does."""
import json
from pathlib import Path
import subprocess as sp
import sys

import numpy as np

session = 'voice2001-cs'
tempo = .95
same = {'levý': 'linke', 'čtyři': 'vier', 'diesel': 'Diesel'}      # Czech caption -> German cue
# (caption, spoken); one row per German sentence, in the same order.
sentences = [
    [('Léto', 'Léto'), ('2001', 'dva tisíce jedna.')],
    [('Jsi', 'Jsi'), ('v', 'v'), ('Německu', 'Německu'), ('a', 'a'), ('jedeš', 'jedeš'), ('po', 'po'), ('dálnici', 'dálnici.')],
    [('Řídíš', 'Řídíš'), ('Ferrari', 'Ferrari'), ('360', 'tři sta šedesát'), ('Modena', 'Modena.')],
    [('V8', 'Vé osm,'), ('3,6', 'tři celé šest'), ('litru', 'litru,'), ('400', 'čtyři sta'), ('koní', 'koní,'),
     ('373', 'tři sta sedmdesát tři'), ('newtonmetrů', 'newtonmetrů.')],
    [('Za', 'Za'), ('4,5', 'čtyři a půl'), ('sekundy', 'sekundy'), ('na', 'na'), ('stovce', 'stovce.')],
    [('Jedeš', 'Jedeš'), ('280', 'dvě stě osmdesát,'), ('levý', 'levý'), ('pruh', 'pruh.')],
    [('Najednou', 'Najednou:')],
    [('Dálková', 'Dálková'), ('světla', 'světla'), ('ve', 've'), ('zpětném', 'zpětném'), ('zrcátku', 'zrcátku.')],
    [('Bugatti', 'Bugatti'), ('Veyron', 'Veyron.')],
    [('W16', 'Dvojité vé šestnáct,'), ('8', 'osm'), ('litrů', 'litrů,'), ('čtyři', 'čtyři'), ('turba', 'turba.')],
    [('1001', 'Tisíc jedna'), ('koní', 'koní,'), ('1250', 'tisíc dvě stě padesát'), ('newtonmetrů', 'newtonmetrů.')],
    [('Za', 'Za'), ('2,5', 'dvě a půl'), ('sekundy', 'sekundy'), ('na', 'na'), ('stovce', 'stovce.')],
    [('Uhneš', 'Uhneš'), ('mu', 'mu'), ('z', 'z'), ('cesty', 'cesty.')],
    [('Jenže', 'Jenže'), ('i', 'i'), ('Veyron', 'Veyron'), ('musí', 'musí'), ('najednou', 'najednou'),
     ('uhnout', 'uhnout'), ('doprava', 'doprava.')],
    [('Volkswagen', 'Volkswagen'), ('Passat', 'Passat'), ('kombi', 'kombi.')],
    [('1,9', 'Jedna celá devět'), ('litru', 'litru,'), ('diesel', 'diesel.')],
    [('130', 'Sto třicet'), ('koní', 'koní.')],
    [('Dítě', 'Dítě'), ('na', 'na'), ('palubě', 'palubě.')],
    [('Levý', 'Levý'), ('pruh', 'pruh'), ('patří', 'patří'), ('jemu', 'jemu.')],
    [('Navždy', 'Navždy.')],
]


def record():
    import asyncio
    import edge_tts
    from faster_whisper import WhisperModel

    async def say(i, line):
        for attempt in range(4):
            try:
                marks, sound = [], b''
                async for part in edge_tts.Communicate(line, 'cs-CZ-AntoninNeural', rate='-3%', pitch='-7Hz',
                                                       boundary='WordBoundary').stream():
                    if part['type'] == 'audio':
                        sound += part['data']
                    elif part['type'] == 'WordBoundary':
                        marks.append([part['text'], part['offset']/1e7, (part['offset']+part['duration'])/1e7])
                assert marks and sound
                Path(f'cs{i:02d}.mp3').write_bytes(sound)
                return marks
            except Exception as error:
                print('retry', i, error, flush=True)
                await asyncio.sleep(3)
        raise RuntimeError(line)

    async def everything():
        return [await say(i, ' '.join(s for _, s in row)) for i, row in enumerate(sentences)]

    marks = asyncio.run(everything())
    model = WhisperModel('medium', device='cpu', compute_type='int8')
    heard = [' '.join(s.text.strip() for s in model.transcribe(f'cs{i:02d}.mp3', language='cs')[0]) for i in range(len(marks))]
    Path('cs.json').write_text(json.dumps({'marks': marks, 'heard': heard}, ensure_ascii=False, indent=1))


def build():
    """Return clips as (samples, start) and Czech captions as [text, start]."""
    import timeline
    slots = timeline.sentence_starts()
    marks = json.loads(Path('cs.json').read_text())['marks']
    said, times = zip(*timeline.build()[1])
    clips, captions, free = [], [], 0.
    for i, (row, spoken) in enumerate(zip(sentences, marks)):
        count = [len(s.split()) for _, s in row]
        assert len(spoken) == sum(count), (i, spoken)
        raw = sp.check_output(['ffmpeg', '-v', 'error', '-i', f'cs{i:02d}.mp3', '-af', f'atempo={tempo}',
                               '-ar', '48000', '-ac', '1', '-f', 'f32le', '-'])
        x = np.frombuffer(raw, 'f4')
        spoken = [(a/tempo, b/tempo) for _, a, b in spoken]
        # Split at commas and pin each specification to the moment its figure appears.
        first = [sum(count[:j]) for j in range(len(row)+1)]
        heads = [0]+[j+1 for j, (_, s) in enumerate(row[:-1]) if s.endswith(',')]
        for j, stop in zip(heads, heads[1:]+[len(row)]):
            onset, end = spoken[first[j]][0], spoken[first[stop]-1][1]
            a = 0. if j == 0 else timeline.quiet(x, spoken[first[j]-1][1], onset)
            b = len(x)/48000 if stop == len(row) else timeline.quiet(x, end, spoken[first[stop]][0])
            a, b = max(a, onset-.12), min(b, end+.2)
            start = slots[i]
            if j:
                word = same.get(row[j][0], row[j][0])
                start = next(t for w, t in zip(said, times) if w == word and t > slots[i])
            late = max(0., free-start)
            assert late < .4, (i, j, late)
            start += late
            free = start+end-onset+.04
            clips.append((x[round(a*48000):round(b*48000)], start-(onset-a)))
            captions += [[row[k][0], round(start+spoken[first[k]][0]-onset, 3)] for k in range(j, stop)]
            print(f'{start:6.2f}-{free:5.2f} late {late:.2f}', ' '.join(s for _, s in row[j:stop]))
    assert all(p[1] < q[1] for p, q in zip(captions, captions[1:]))
    return clips, captions


if __name__ == '__main__':
    if '--record' in sys.argv:
        record()
    else:
        Path('captions.json').write_text(json.dumps(build()[1], ensure_ascii=False))
