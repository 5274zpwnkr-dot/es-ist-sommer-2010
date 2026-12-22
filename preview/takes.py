import asyncio
import json
from pathlib import Path
import edge_tts


async def take(index, text, rate, pitch):
    marks = []
    voice = edge_tts.Communicate(text, 'de-DE-ConradNeural', rate=rate, pitch=pitch,
                                 boundary='WordBoundary')
    with open(f'take{index}.mp3','wb') as out:
        async for part in voice.stream():
            if part['type'] == 'audio':
                out.write(part['data'])
            elif part['type'] == 'WordBoundary':
                marks.append((part['text'],part['offset']/1e7,part['duration']/1e7))
    Path(f'marks{index}.json').write_text(json.dumps(marks))


async def main():
    await take(1,'Sommer 2014! Du bist in Deutschland auf der Autobahn unterwegs – du fährst einen Golf sieben Ge Te I. Zwei Liter, Turbo, zweihundertzwanzig PS! Plötzlich – ein linker Blinker im Rückspiegel!', '-6%', '+3Hz')
    await take(2,'Sommer, zweitausendvierzehn. Du bist in Deutschland auf der Autobahn unterwegs. Du fährst einen Golf sieben, G T I! Zwei Liter. Turbo. Zweihundertzwanzig PS. Plötzlich: ein linker Blinker im Rückspiegel.', '-11%', '-2Hz')
    await take(3,'Sommer 2014. Du bist in Deutschland – auf der Autobahn unterwegs! Du fährst einen Golf sieben GTI. Zwei Liter Turbo, 220 PS. Plötzlich, ein linker Blinker im Rückspiegel!', '-10%', '+7Hz')


asyncio.run(main())
