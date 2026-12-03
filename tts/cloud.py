import json, os, base64, requests, traceback
K = os.environ.get('PK', '')
lines = json.load(open('tts/lines.json', encoding='utf-8'))
os.makedirs('out', exist_ok=True)
log = open('out/log.txt', 'w', encoding='utf-8')
SYS = ('You are a professional young female Iranian radio voice actress recording an exciting advertisement teaser. '
       'Read the user message aloud EXACTLY as written, word for word, in fluent native Tehrani Persian (Farsi) with perfect pronunciation. '
       'Sound energetic, cheerful, warm and upbeat, like a radio ad. Do not add, translate or say anything else.')
H = {'Authorization': 'Bearer ' + K, 'Content-Type': 'application/json'}
def speech(voice):
    ok = 0
    for k, t in lines.items():
        r = requests.post('https://gen.pollinations.ai/v1/audio/speech', headers=H,
                          json={'model': 'openai-audio', 'voice': voice, 'input': t, 'instructions': SYS, 'response_format': 'wav'}, timeout=180)
        if r.status_code == 200 and len(r.content) > 4000 and r.content[:4] in (b'RIFF', b'ID3\x03', b'ID3\x04') or (r.status_code == 200 and len(r.content) > 4000 and r.content[:2] == b'\xff\xfb'):
            ext = 'wav' if r.content[:4] == b'RIFF' else 'mp3'
            open(f'out/sp-{voice}__{k}.{ext}', 'wb').write(r.content); ok += 1
        else:
            log.write(f'speech {voice} {k}: {r.status_code} {r.headers.get("content-type")} {r.text[:300]}\n'); break
    log.write(f'speech {voice}: {ok}\n')
def chat(voice):
    ok = 0
    for k, t in lines.items():
        body = {'model': 'openai-audio', 'modalities': ['text', 'audio'], 'audio': {'voice': voice, 'format': 'wav'},
                'messages': [{'role': 'system', 'content': SYS}, {'role': 'user', 'content': t}]}
        r = requests.post('https://gen.pollinations.ai/v1/chat/completions', headers=H, json=body, timeout=180)
        try:
            d = r.json()['choices'][0]['message']['audio']
            open(f'out/ch-{voice}__{k}.wav', 'wb').write(base64.b64decode(d['data'])); ok += 1
            log.write(f'  {voice} {k} transcript: {d.get("transcript","")}\n')
        except Exception as e:
            log.write(f'chat {voice} {k}: {r.status_code} {r.text[:400]}\n'); break
    log.write(f'chat {voice}: {ok}\n')
if not K: log.write('NO KEY\n')
for v in ('nova', 'coral', 'shimmer', 'sage'):
    for fn in (speech, chat):
        try: fn(v)
        except Exception: log.write(traceback.format_exc())
