"""Crea con una voz alemana local (Piper) los audios que falten en los mazos indicados.
Uso: python create-piper-audio.py <modelo.onnx> <mazo> [<mazo>...]"""
import hashlib, io, json, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from piper import PiperVoice, SynthesisConfig

ROOT = Path(__file__).resolve().parent.parent
voice = PiperVoice.load(sys.argv[1])
jobs = {}


def path_for(text):
    return 'audio/piper-thorsten-' + hashlib.sha256(text.encode('utf-8')).hexdigest()[:20] + '.mp3'


def encode(item):
    path, raw = item
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '-', '-af', 'volume=-3dB,aresample=48000,apad=pad_dur=0.3',
                    '-ac', '1', '-b:a', '64k', '-map_metadata', '-1', str(ROOT / path)], input=raw, check=True)


for name in sys.argv[2:]:
    file = ROOT / 'decks' / (name + '.json')
    deck = json.loads(file.read_text(encoding='utf-8'))
    for w in deck['words']:
        for field, target in (('de', 'audio'), ('plural', 'audioPlural')):
            if not w.get(field) or w.get(target) or (target == 'audioPlural' and w.get('audioBoth')):
                continue
            w[target] = path_for(w[field])
            jobs[w[target]] = w[field]
    file.write_text(json.dumps(deck, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

with ThreadPoolExecutor(6) as pool:
    done = []
    for path, text in jobs.items():
        sentence = ' ' in text and text[-1] in '.?!'
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as out:
            voice.synthesize_wav(text if text[-1] in '.?!' else text + '.', out, syn_config=SynthesisConfig(
                length_scale=1.2 if sentence else 1.5, noise_scale=0.4, noise_w_scale=0.5))
        done.append(pool.submit(encode, (path, buffer.getvalue())))
    for d in done:
        d.result()
print(len(jobs), 'audios')
