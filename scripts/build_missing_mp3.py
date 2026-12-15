"""Generate missing public MP3s using locally installed espeak-ng and ffmpeg.
No cloud API, database access or private text. Run explicitly with --limit.
"""
import argparse
import hashlib
import json
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
def main():
    p = argparse.ArgumentParser()
    p.add_argument('--limit', type=int, default=20)
    args = p.parse_args()
    if not 1 <= args.limit <= 100:
        p.error('limit must be 1–100')
    bank = ROOT / 'audio_bank'
    bank.mkdir(exist_ok=True)
    rows = json.loads((ROOT / 'scripts/listening_audio.json').read_text())
    made = 0
    for row in rows:
        t, v = row['text'], row['voice']
        if v not in ('male', 'female') or not isinstance(t, str) or not 0 < len(t) <= 1200:
            continue
        key = hashlib.sha256((('public-Aoede-v1' if v == 'female' else 'public-male-v1') + chr(0) + t).encode()).hexdigest()
        target = bank / (key + '.mp3')
        if target.exists():
            continue
        with tempfile.TemporaryDirectory(dir=bank) as tmp:
            wav = pathlib.Path(tmp) / 'speech.wav'
            mp3 = pathlib.Path(tmp) / 'speech.mp3'
            subprocess.run(['espeak-ng', '-v', 'ko+' + ('f3' if v == 'female' else 'm3'), '-s', '145', '-w', str(wav), '--stdin'], input=t.encode(), check=True, timeout=30)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(wav), '-codec:a', 'libmp3lame', '-b:a', '48k', str(mp3)], check=True, timeout=30)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(mp3), '-f', 'null', '-'], check=True, timeout=30)
            if not 128 < mp3.stat().st_size <= 4000000:
                raise ValueError('Invalid audio size')
            if not target.exists():
                mp3.replace(target)
                made += 1
        if made >= args.limit:
            break
    print(f'New validated MP3 files: {made}')

if __name__ == '__main__':
    main()
