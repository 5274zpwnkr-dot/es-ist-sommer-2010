"""Continue the generated B audition. Spell out numbers for German speech."""
import sys
import subprocess as sp
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel
from audition import master

lines = [
    'Sommer zweitausendvierzehn. Du bist in Deutschland auf der Autobahn unterwegs. Du fährst einen Golf sieben, G T I. Zwei Liter, Turbo, zweihundertzwanzig P S.',
    'Dreihundertfünfzig Newtonmeter. In sechs Komma fünf Sekunden auf hundert. Du fährst zweihundertdreißig, linke Spur. Plötzlich: ein linker Blinker im Rückspiegel. Ein Audi R S vier.',
    'V acht, vier Komma zwei Liter, vierhundertfünfzig P S, vierhundertdreißig Newtonmeter. Und kein einziger Turbo. In vier Komma sieben Sekunden auf hundert. Du machst Platz.',
    'Doch selbst der R S vier muss plötzlich rechts rüber. Porsche neunhundertelf Turbo S. Drei Komma acht Liter Boxer, Biturbo. Fünfhundertsechzig P S. Siebenhundert Newtonmeter.',
    'In drei Komma eins Sekunden auf hundert. Schluss ist erst bei dreihundertachtzehn. Die linke Spur gehört ihm. Dachte er.'
]
part = int(sys.argv[1])
torch.set_num_threads(2)
torch.manual_seed(2014+part)
sp.run(['ffmpeg','-v','error','-i','B.m4a','-ar','24000','-ac','1','B.wav'],check=True)
model = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base',
                                      device_map='cpu',dtype=torch.bfloat16,
                                      attn_implementation='eager')
wav,sr = model.generate_voice_clone(text=lines[part],language='German',ref_audio='B.wav',
                                     ref_text=lines[0],max_new_tokens=340)
sf.write('spoken.wav',wav[0],sr)
master('spoken.wav',f'part{part}.m4a')
