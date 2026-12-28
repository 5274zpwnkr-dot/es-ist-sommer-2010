"""Place the chosen narration takes on a 60-second timeline and time every caption."""
import json
from pathlib import Path
import subprocess as sp

import numpy as np

from script import parts

rate = 48000
length = 60.
session = 'voice2001-52291865984'
takes = [2, 3, 3, 3, 3]
tempo = .935
# Silence before each sentence. The long ones leave the road to the cars.
pauses = [.3, .5, .6, .7, .78, .75, 1.9, .34, 1.1, .75, .78, .78, .8, 3., 2.9, .85, .8, .95, 1.4, 1.15]


def load(name):
    raw = sp.check_output(['ffmpeg', '-v', 'error', '-i', name+'.wav', '-af', f'atempo={tempo}',
                           '-ar', str(rate), '-ac', '1', '-f', 'f32le', '-'])
    return np.frombuffer(raw, 'f4')


def quiet(x, a, b):
    """The calmest moment between two words, in seconds."""
    i, j = round(a*rate), min(round(b*rate), len(x))
    if j-i < 960:
        return (a+b)/2
    power = np.convolve(x[i:j]**2, np.ones(480), 'same')
    return (i+int(power.argmin()))/rate


def build():
    """Return sentence clips as (samples, start) and captions as [text, start]."""
    clips, words, clock, number = [], [], 0., 0
    for part, take in enumerate(takes):
        name = f'part{part}-take{take}'
        x = load(name)
        marks = [[w, a/tempo, b/tempo] for w, a, b, _ in json.loads(Path(name+'.json').read_text())['words']]
        first = 0
        for i, (_, said) in enumerate(parts[part]):
            if said[-1] not in '.:':
                continue
            onset, end = marks[first][1], marks[i][2]
            follow = marks[i+1][1] if i+1 < len(marks) else len(x)/rate
            before = quiet(x, max(0, onset-.2), onset-.02) if onset > .2 else 0.
            after = quiet(x, end+.05, min(follow, end+.5))
            clock += pauses[number]
            clips.append((x[round(before*rate):round(after*rate)], clock-(onset-before)))
            words += [[w, round(clock+a-onset, 3)] for w, a, _ in marks[first:i+1]]
            clock += end-onset
            first, number = i+1, number+1
    assert number == len(pauses) and clock < length-.9, clock
    return clips, words, clock


def sentence_starts():
    """When each German sentence begins; other languages follow the same picture."""
    _, words, _ = build()
    said = [s for part in parts for _, s in part]
    return [t for i, (_, t) in enumerate(words) if i == 0 or said[i-1][-1] in '.:']


class Cues:
    """Look up when a word is spoken, e.g. at('Veyron', 1) for its second appearance."""

    def __init__(self, words):
        self.words, self.starts = zip(*words)

    def __call__(self, word, nth=0):
        return self.starts[[i for i, w in enumerate(self.words) if w == word][nth]]


if __name__ == '__main__':
    clips, words, end = build()
    Path('timing.json').write_text(json.dumps(words, ensure_ascii=False))
    print('speech ends', round(end, 2))
    print(' '.join(f'{w}@{t:.2f}' for w, t in words))
