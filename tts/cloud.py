import json, os, base64, wave, requests, traceback
K = os.environ.get('AK', '')
lines = json.load(open('tts/lines.json', encoding='utf-8'))
os.makedirs('out', exist_ok=True)
log = open('out/log.txt', 'w', encoding='utf-8')
STYLE_FA = 'با لحن یک گوینده‌ی زن پرانرژی، شاد و هیجان‌زده‌ی رادیو در یک تیزر تبلیغاتی، با تلفظ کاملاً درست و طبیعی فارسی تهرانی بگو: '
INSTR = 'You are an energetic, cheerful, young female Iranian radio host reading an exciting ad teaser. Speak natural, fluent Tehrani Persian (Farsi) with perfect native pronunciation, upbeat and warm, slightly fast.'
def oa(model, voice):
    ok = 0
    for k, t in lines.items():
        r = requests.post('https://api.avalai.ir/v1/audio/speech', headers={'Authorization': 'Bearer ' + K},
                          json={'model': model, 'voice': voice, 'input': t, 'instructions': INSTR, 'response_format': 'wav'}, timeout=120)
        if r.status_code == 200 and len(r.content) > 2000:
            open(f'out/oa-{model}-{voice}__{k}.wav', 'wb').write(r.content); ok += 1
        else:
            log.write(f'oa {model} {voice} {k}: {r.status_code} {r.text[:300]}\n'); break
    log.write(f'oa {model} {voice}: {ok}\n')
def gem(model, voice):
    ok = 0
    for k, t in lines.items():
        body = {'contents': [{'parts': [{'text': STYLE_FA + t}]}],
                'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
        r = None
        for url, hd in ((f'https://api.avalai.ir/v1beta/models/{model}:generateContent', {'x-goog-api-key': K}),
                        (f'https://api.avalai.ir/v1beta/models/{model}:generateContent', {'Authorization': 'Bearer ' + K})):
            try:
                r = requests.post(url, headers=hd, json=body, timeout=180)
                if r.status_code == 200: break
            except Exception as e:
                log.write(f'gem exc {e}\n')
        try:
            d = r.json(); b = d['candidates'][0]['content']['parts'][0]['inlineData']['data']
            pcm = base64.b64decode(b)
            w = wave.open(f'out/gem-{model}-{voice}__{k}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm); w.close(); ok += 1
        except Exception as e:
            log.write(f'gem {model} {voice} {k}: {r.status_code if r is not None else None} {r.text[:400] if r is not None else e}\n'); break
    log.write(f'gem {model} {voice}: {ok}\n')
if not K: log.write('NO KEY\n')
for m, v in (('gemini-2.5-pro-preview-tts', 'Leda'), ('gemini-2.5-pro-preview-tts', 'Zephyr'), ('gemini-2.5-pro-preview-tts', 'Aoede'), ('gemini-2.5-pro-preview-tts', 'Laomedeia'),
             ('gemini-2.5-flash-preview-tts', 'Leda'), ('gemini-2.5-flash-preview-tts', 'Zephyr'), ('gemini-2.5-flash-preview-tts', 'Kore'), ('gemini-2.5-flash-preview-tts', 'Despina')):
    try: gem(m, v)
    except Exception: log.write(traceback.format_exc())
for m, v in (('gpt-4o-mini-tts', 'coral'), ('gpt-4o-mini-tts', 'nova'), ('gpt-4o-mini-tts', 'shimmer')):
    try: oa(m, v)
    except Exception: log.write(traceback.format_exc())
