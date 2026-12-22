I am not a coder and I'm on an iPhone. Explain in plain English and give me exact taps. Keep replies short.

GOAL: a ~60 s German TikTok, 1080x1920, 30 fps, "SOMMER 2014". Match the style in reference_storyboard.jpg (stylized clean 3D, a new shot about every 2 s). Don't copy its logo or name. Ignore the TikTok app buttons in it.

SETUP: You write the code. A manually started GitHub Actions workflow does all rendering and downloads. Never commit video, audio or 3D files to git. From the GitHub Release tagged "assets" take Gti.glb, rs4.glb, Porsche.glb (capital letters matter) and music.mp3 if present. Publish outputs to a separate Release so I can download MP4s in Safari.

HARD RULE: If a car model is missing or broken, STOP and tell me. Never substitute boxes or primitive shapes.

SCENE: sunny 3-lane Autobahn, Armco barriers, treeline, traffic, spinning wheels with motion blur, xenon headlights, flashing amber left indicator on approaching cars.
SHOTS: high drone swoop; low rear 3/4, grille, side and wheel close-ups; views back past the rear fender; overtakes.
Order: GTI, then RS4 approaches, then 911 Turbo S approaches. Final shot: unknown xenon lights behind the Porsche.

GRAPHICS: specs top-left, small gold label over wide bold white values, slide/fade in, stacking. Title "DEUTSCHLAND / SOMMER 2014" for the first 2 s. Captions: one word, ALL CAPS, white in a black pill, centered at 65% height; yellow #FFD43B pill with black text for 2014, RS4, Porsche, 318. Keep clear of TikTok's right and bottom buttons.

SPECS:
VW Golf VII GTI: 1.984 cm³, R4 Turbo, 220 PS, 350 Nm, 0–100 6,5 s, 246 km/h
Audi RS4 B8 Avant: 4.163 cm³, V8 Saugmotor, 0 Turbolader, 450 PS, 430 Nm, 4,7 s, 250 km/h
Porsche 911 Turbo S 991: 3.800 cm³, B6 Biturbo, 560 PS, 700 Nm, 7-Gang PDK, 3,1 s, 318 km/h

VOICE: edge-tts de-DE-ConradNeural, slightly slower and deeper, with boundary="WordBoundary" for caption timing. If it fails, use Piper German (thorsten) and align words with Whisper. Time shots and specs to the real voice audio, total 58–62 s.

SCRIPT (exact):
Sommer 2014. Du bist in Deutschland auf der Autobahn unterwegs. Du fährst einen Golf 7 GTI. Zwei Liter, Turbo, 220 PS, 350 Newtonmeter. In 6,5 Sekunden auf 100. Du fährst 230, linke Spur. Plötzlich: ein linker Blinker im Rückspiegel. Ein Audi RS4. V8, 4,2 Liter, 450 PS, 430 Newtonmeter. Und kein einziger Turbo. In 4,7 Sekunden auf 100. Du machst Platz. Doch selbst der RS4 muss plötzlich rechts rüber. Porsche 911 Turbo S. 3,8 Liter Boxer, Biturbo. 560 PS. 700 Newtonmeter. In 3,1 Sekunden auf 100. Schluss ist erst bei 318. Die linke Spur gehört ihm. Dachte er.

OUTPUTS: final.mp4 (voice + music if provided, about -12 LUFS, H.264/AAC), voice_only.mp4, separate audio stems. Loop music cleanly, with its drop near 0:04.

CHECKPOINTS (stop after each and wait for my OK):
1. Check assets and tools. Publish one still of each car so I can judge the models.
2. Publish a 10 s preview at 540x960. Time it and estimate the full render time and GitHub Actions minutes.
3. Full render, split into parallel chunks if needed. Verify length, resolution and audio, then give me the download link.
