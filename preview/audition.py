"""Audio-only auditions. The reference stays off the runner."""
import asyncio
import subprocess as sp
import sys
import numpy as np


def master(source, output):
    filters = ('highpass=f=65,bass=g=2.8:f=155:w=0.9,'
               'equalizer=f=430:t=q:w=1:g=-1.6,equalizer=f=3600:t=q:w=1:g=2,'
               'acompressor=threshold=0.08:ratio=3:attack=8:release=100:makeup=2,'
               'loudnorm=I=-13:TP=-1.5:LRA=6')
    sp.run(['ffmpeg','-v','error','-y','-i',source,'-af',filters,
            '-ar','48000','-c:a','aac','-b:a','160k',output],check=True)


async def timed():
    import edge_tts
    import wave
    rate = 24000
    # Match the phrase breaks. Keep numbers and initials distinct.
    phrases = [
        (.10,1.52,'Sommer 2014.', '-9Hz'),
        (1.84,2.50,'Du bist in Deutschland auf der Autobahn unterwegs.', '-3Hz'),
        (4.72,2.13,'Du fährst einen Golf sieben, G T I.', '-6Hz'),
        (7.12,3.54,'Zwei Liter, Turbo, zweihundertzwanzig P S.', '-3Hz'),
    ]
    samples = np.zeros(11*rate)
    for i,(start,length,line,pitch) in enumerate(phrases):
        voice = edge_tts.Communicate(line,'de-DE-ConradNeural',rate='-4%',pitch=pitch,
                                     boundary='WordBoundary')
        await voice.save('line.mp3')
        data = np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','line.mp3',
                            '-ar',str(rate),'-f','f32le','-']),dtype='f4')
        voiced = np.flatnonzero(abs(data)>.009)
        segment = data[max(0,voiced[0]-720):voiced[-1]+1200]
        # Lower the resonance slightly while preserving the target phrase length.
        tempo = len(segment)/(rate*.94*length)
        pcm = np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(rate),
                        '-i','-','-af',f'asetrate=22560,aresample=24000,atempo={tempo}',
                        '-f','f32le','-'],input=segment.tobytes()),dtype='f4')
        pos = round(start*rate)
        samples[pos:pos+len(pcm)] = pcm
    with wave.open('opening.wav','wb') as out:
        out.setparams((1,2,rate,0,'NONE',''))
        out.writeframes((samples.clip(-1,1)*32767).astype('<i2').tobytes())
    master('opening.wav','A.m4a')


def baritone():
    import torch
    import soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(2)
    torch.manual_seed(2014)
    model = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',
                                          device_map='cpu',dtype=torch.bfloat16,
                                          attn_implementation='eager')
    wavs,sr = model.generate_voice_design(
        text='Sommer zweitausendvierzehn. Du bist in Deutschland auf der Autobahn unterwegs. Du fährst einen Golf sieben, G T I. Zwei Liter, Turbo, zweihundertzwanzig P S.',
        language='German',
        instruct='Native standard German male automotive documentary narrator, age 38. Warm, resonant low baritone, slightly grainy, with close studio microphone presence. Conversational, confident, a hint of suspense. Brisk flowing words with a clear short beat between sentences, crisp consonants and distinct numbers. No music.',
        max_new_tokens=280)
    sf.write('baritone.wav',wavs[0],sr)
    master('baritone.wav','B.m4a')


if __name__=='__main__':
    if len(sys.argv)>1:
        baritone()
    else:
        asyncio.run(timed())
