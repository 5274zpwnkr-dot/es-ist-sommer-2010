"""Record one passage in the approved Voice B, check the words and time every one of them."""
import json
import re
import subprocess as sp
import sys

import soundfile as sf
import torch
import torchaudio
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

from episode import parts, show, spoken

part, take = int(sys.argv[1]), int(sys.argv[2])
name = f'part{part}-take{take}'
reference = ('Sommer zweitausendvierzehn. Du bist in Deutschland auf der Autobahn unterwegs. '
             'Du fährst einen Golf sieben, G T I. Zwei Liter, Turbo, zweihundertzwanzig P S.')
torch.set_num_threads(4)
torch.manual_seed(show.seed + 10*take + part)
character = getattr(show, 'voices', {}).get(part)
how = dict(device_map='cpu', dtype=torch.bfloat16, attn_implementation='eager')
if character:                                    # a voice made up from its description
    model = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', **how)
    wav, rate = model.generate_voice_design(text=spoken(part), language='German', instruct=character, max_new_tokens=300)
else:
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'B.m4a', '-ar', '24000', '-ac', '1', 'B.wav'], check=True)
    model = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', **how)
    wav, rate = model.generate_voice_clone(text=spoken(part), language='German', ref_audio='B.wav',
                                           ref_text=reference, max_new_tokens=300)
sf.write(name + '.wav', wav[0], rate)
del model

# Letters are spoken as syllables, so align those rather than the bare letter.
letters = {'p': 'pe', 's': 'es', 'v': 'fau', 'w': 'we', 't': 'te', 'd': 'de', 'b': 'be', 'm': 'em', 'f': 'ef', 'g': 'ge'}


def plain(word):
    word = word.lower().translate(str.maketrans({'ä': 'a', 'ö': 'o', 'ü': 'u', 'ß': 'ss'}))
    word = re.sub('[^a-z]', '', word)
    return letters.get(word, word)


bundle = torchaudio.pipelines.MMS_FA
sound = torch.from_numpy(wav[0]).float()[None]
sound = torchaudio.functional.resample(sound, rate, bundle.sample_rate)
flat = [(i, plain(w)) for i, (_, said) in enumerate(parts[part]) for w in said.split()]
with torch.inference_mode():
    emission, _ = bundle.get_model()(sound)
    spans = bundle.get_aligner()(emission[0], bundle.get_tokenizer()([w for _, w in flat]))
step = sound.shape[1]/emission.shape[1]/bundle.sample_rate
words = [[shown, None, None, 0.] for shown, _ in parts[part]]
for (i, _), span in zip(flat, spans):
    if words[i][1] is None:
        words[i][1] = round(span[0].start*step, 3)
    words[i][2] = round(span[-1].end*step, 3)
    words[i][3] = round(sum(s.score*len(s) for s in span)/sum(map(len, span)), 3)

# The 16 kHz samples themselves, so that no audio file library has to agree with another.
assert bundle.sample_rate == 16000
segments, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(
    sound[0].numpy(), language='de', beam_size=5)
heard = ' '.join(s.text.strip() for s in segments)
json.dump({'length': len(wav[0])/rate, 'heard': heard, 'words': words},
          open(name + '.json', 'w'), ensure_ascii=False, indent=1)
print(heard)
