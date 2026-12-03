import glob, json
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
res = {}
for f in sorted(glob.glob('out/*__1.0__*.wav')) + sorted(glob.glob('out/*__0.92__s1_a.wav')):
    segs, _ = m.transcribe(f, language='fa', beam_size=3)
    res[f] = ' '.join(s.text for s in segs)
json.dump(res, open('out/asr.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
