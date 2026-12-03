import json, wave, os, sys, traceback
from piper import PiperVoice, SynthesisConfig
lines = json.load(open('tts/lines.json', encoding='utf-8'))
voices = sys.argv[1:]
os.makedirs('out', exist_ok=True)
log = open('out/log.txt', 'a', encoding='utf-8')
for v in voices:
    try:
        voice = PiperVoice.load(f'voices/{v}.onnx')
        for spd in ('0.92', '1.0'):
            for k, t in lines.items():
                fn = f'out/{v}__{spd}__{k}.wav'
                with wave.open(fn, 'wb') as wf:
                    voice.synthesize_wav(t, wf, syn_config=SynthesisConfig(length_scale=float(spd), noise_scale=0.6, noise_w_scale=0.8))
        log.write(f'{v}: ok\n')
    except Exception as e:
        log.write(f'{v}: FAIL {e}\n'); traceback.print_exc()
