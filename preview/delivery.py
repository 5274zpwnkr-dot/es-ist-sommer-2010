"""Shape the opening read without changing the displayed script."""
import subprocess as sp
import numpy as np

RATE = 24000


def delivery(audio, marks, words):
    # GTI is spoken as three separate letters. Keep one on-screen label.
    tokens = [text.lower().strip('.,!') for text,_,_ in marks]
    expected = 'sommer 2014 du bist in deutschland auf der autobahn unterwegs du fährst einen golf sieben ge te i zwei liter turbo zweihundertzwanzig ps'.split()
    if tokens[:23] != expected:
        raise ValueError(f'Unexpected opening boundaries: {tokens[:23]}')
    pcm = np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',audio,
                        '-ar',str(RATE),'-ac','1','-f','f32le','-']),dtype='f4')
    # Remove dead air at punctuation. Keep the inflection at the end of each phrase.
    sections = [(0,2,.07),(2,18,.26),(18,23,.32)]
    pieces, starts = [], []
    for first,end,pause in sections:
        a = max(0,marks[first][1]-.055)
        b = marks[end-1][1]+marks[end-1][2]+.09
        pieces.append(np.zeros(int(pause*RATE)))
        offset = sum(map(len,pieces))/RATE
        segment = pcm[round(a*RATE):round(b*RATE)].copy()
        segment[:240] *= np.linspace(0,1,240)
        segment[-240:] *= np.linspace(1,0,240)
        # A gentle pitch lift on stressed syllables, falling at the end of a thought.
        stress = {0:1.04,1:.99,2:1.02,5:1.065,8:1.04,9:.98,10:1.04,
                  13:1.065,15:1.015,17:.96,18:1.05,19:.99,20:1.04,21:1.02,22:.96}
        points = [(marks[i][1]-a,stress[i]) for i in range(first,end) if i in stress]
        source = np.arange(len(segment))/RATE
        speed = np.interp(source,*zip(*points))
        dest = np.cumsum(1/(speed*.965))/RATE
        pieces.append(np.interp(np.arange(0,dest[-1],1/RATE),dest,segment))
        for i in range(first,end):
            if i not in (16,17):
                starts.append(offset+np.interp(marks[i][1]-a,source,dest))
    read = np.concatenate(pieces).astype('f4')
    tempo = len(read)/RATE/9.93
    filters = (f'atempo={tempo},highpass=f=65,bass=g=4:f=145:w=0.8,'
               'equalizer=f=380:t=q:w=1:g=-1.8,equalizer=f=3200:t=q:w=1:g=2.3,'
               'acompressor=threshold=0.09:ratio=3:attack=6:release=90:makeup=2,'
               'loudnorm=I=-12:TP=-1.5:LRA=6,aresample=48000,asetpts=N/SR/TB,apad=whole_len=480000,atrim=end_sample=480000,afade=t=out:st=9.9:d=0.1')
    sp.run(['ffmpeg','-v','error','-y','-ar',str(RATE),'-ac','1','-f','f32le','-i','-',
            '-af',filters,'-ar','48000','voice.wav'],input=read.tobytes(),check=True)
    return [(word.rstrip('.,:'),round(t/tempo,3)) for word,t in zip(words,starts)]
