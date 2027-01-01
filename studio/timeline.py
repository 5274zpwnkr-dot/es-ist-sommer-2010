"""Place the chosen takes on a 60-second timeline.

Three moments are fixed for every episode, so picture and music always fit: the rival's name, the winner's
entrance and the last word. The pauses in between stretch or shrink to meet them.
"""
from functools import lru_cache
import json
from pathlib import Path
import subprocess as sp

import numpy as np

from episode import show

rate = 48000
length = float(getattr(show, 'length', 60))
fixed = getattr(show, 'fixed', [('rival.name', 24.87), ('winner', 44.75), ('end', 56.45)])
# Silence before each line at a natural pace. The long ones leave the road to the cars.
pauses = dict(year=.3, road=.5, hero=.6, sudden=1.9, flash=.34, rival=1.1, but=3., winner=2.9, gag=.9, gag2=.6,
              lane=1.1, forever=.95) | getattr(show, 'pauses', {})
pauses = {key: pauses.get(key, .78) for part in show.script for key, _ in part}


@lru_cache(None)
def load(name, tempo):
    deep = getattr(show, 'pitch', {}).get(int(name[4]), 1.)      # a bigger man, at the same pace
    change = f'aresample={rate},asetrate={round(rate*deep)},aresample={rate},atempo={tempo/deep}' if deep != 1 else f'atempo={tempo}'
    raw = sp.check_output(['ffmpeg', '-v', 'error', '-i', name+'.wav', '-af', change,
                           '-ar', str(rate), '-ac', '1', '-f', 'f32le', '-'])
    x = np.frombuffer(raw, 'f4')
    if hasattr(show, 'voices'):                      # every speaker equally loud
        x = x*.17/np.sqrt(np.mean(x[abs(x) > .02]**2))
    return x


def quiet(x, a, b):
    """The calmest moment between two words, in seconds."""
    i, j = round(a*rate), min(round(b*rate), len(x))
    if j-i < 960:
        return (a+b)/2
    power = np.convolve(x[i:j]**2, np.ones(480), 'same')
    return (i+int(power.argmin()))/rate


def recorded():
    """Each line as (key, words, take, marks) at the recorded speed, in the order of the film."""
    lines = list(as_read())
    if hasattr(show, 'order'):
        lines.sort(key=lambda row: show.order.index(row[0]))
    return lines


def as_read():
    for part, (lines, take) in enumerate(zip(show.script, show.takes)):
        name = f'part{part}-take{take}'
        marks = json.loads(Path(name+'.json').read_text())['words']
        k = 0
        for key, words in lines:
            if key not in getattr(show, 'dropped', []):      # recorded, but cut from the film
                yield key, words, name, marks, k
            k += len(words)


def pace(tempo):
    """How much every pause must be scaled between the fixed moments at this speaking speed."""
    scales, said, still, here, start = {}, 0., 0., [], 0.
    targets = iter(fixed)
    cue, when = next(targets)

    def close():
        nonlocal said, still, here, start, cue, when
        for key in here:
            scales[key] = (when-start-said)/still
        said, still, here, start = 0., 0., [], when
        cue, when = next(targets, (None, None))

    for key, words, _, marks, k in recorded():
        here.append(key)
        still += pauses[key]
        first = marks[k][1]
        for j, word in enumerate(words):
            if cue in (key if j == 0 else None, word[2] if len(word) > 2 else None):
                said += (marks[k+j][1]-first)/tempo
                close()
                first = marks[k+j][1]
        said += (marks[k+len(words)-1][2]-first)/tempo
    assert cue == 'end'
    close()
    return scales


def build():
    """Sentence clips as (samples, start), captions as [text, start], and named cues."""
    for tempo in [show.tempo] if hasattr(show, 'tempo') else np.arange(.9, 1.13, .01).round(2):
        scales = pace(tempo)
        if min(scales.values()) >= .85:
            break
    else:
        raise ValueError(f'Too many words for a minute: {scales}')
    clips, words, cues, clock = [], [], {}, 0.
    for key, line, name, marks, k in recorded():
        x = load(name, tempo)
        onset, end = marks[k][1]/tempo, marks[k+len(line)-1][2]/tempo
        follow = marks[k+len(line)][1]/tempo if k+len(line) < len(marks) else len(x)/rate
        earlier = marks[k-1][2]/tempo if k else 0.
        before = quiet(x, max(earlier, onset-.2), onset-.02) if onset > .2 else 0.
        after = quiet(x, end+.05, min(follow, end+.5))
        clock += pauses[key]*scales[key]
        clips.append((x[round(before*rate):round(after*rate)], clock-(onset-before)))
        cues[key] = round(clock, 3)
        for word, mark in zip(line, marks[k:]):
            start = round(clock+mark[1]/tempo-onset, 3)
            words.append([word[0], start])
            if len(word) > 2:
                cues[word[2]] = start
        clock += end-onset
    # Moments nobody speaks: a panel or a cut placed a little after a spoken cue.
    for key, (cue, later) in getattr(show, 'moments', {}).items():
        cues[key] = round(cues[cue]+later, 3)
    print('tempo', tempo, 'pauses', sorted({round(float(s), 2) for s in scales.values()}), 'speech ends', round(clock, 2))
    return clips, words, cues


if __name__ == '__main__':
    _, words, cues = build()
    Path('timing.json').write_text(json.dumps({'words': words, 'cues': cues}, ensure_ascii=False))
    print(' '.join(f'{w}@{t:.2f}' for w, t in words))
